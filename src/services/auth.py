"""Authentication. University passwords are never requested or stored.

Students: Microsoft single sign-on when the university IT department has registered
the app (see docs/authentication.md); otherwise a local account activated with a
one-time code issued by the administrator. Passwords are salted scrypt hashes.
"""
import hashlib, hmac, os, re, secrets, time
from ..database.db import Database

EMAIL = re.compile(r"(\d{8})@must\.edu\.eg", re.I)
MAX_FAILS, LOCK_SECONDS, MIN_PASSWORD = 5, 15 * 60, 10
GENERIC = "Sign-in failed. Check your details, or ask the administrator."

class AuthError(Exception):
    pass

def university_id(email):
    m = EMAIL.fullmatch((email or "").strip())
    return m.group(1) if m else None

def _hash(secret, salt):
    return hashlib.scrypt(secret.encode(), salt=salt, n=2**14, r=8, p=1)

class Auth:
    def __init__(self, path=None, clock=time.time):
        self.db, self.clock = Database(path), clock
        with self.db.connect() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS accounts(uid TEXT PRIMARY KEY, salt BLOB, pw BLOB,
                code_salt BLOB, code BLOB, active INTEGER NOT NULL DEFAULT 1)""")
            c.execute("CREATE TABLE IF NOT EXISTS throttle(key TEXT PRIMARY KEY, fails INTEGER NOT NULL, until REAL NOT NULL)")

    # ----- lockout -----
    def _check_lock(self, key):
        with self.db.connect() as c:
            row = c.execute("SELECT until FROM throttle WHERE key=?", (key,)).fetchone()
        if row and row[0] > self.clock():
            raise AuthError("Too many failed attempts. Try again in 15 minutes.")

    def _fail(self, key):
        with self.db.connect() as c:
            row = c.execute("SELECT fails FROM throttle WHERE key=?", (key,)).fetchone()
            fails = (row[0] if row else 0) + 1
            until = self.clock() + LOCK_SECONDS if fails >= MAX_FAILS else 0
            c.execute("INSERT OR REPLACE INTO throttle VALUES(?,?,?)", (key, 0 if until else fails, until))

    def _clear(self, key):
        with self.db.connect() as c:
            c.execute("DELETE FROM throttle WHERE key=?", (key,))

    # ----- administrator actions -----
    def issue_code(self, uid):
        """Create an account, or reset one. Returns the one-time code (shown once)."""
        if not re.fullmatch(r"\d{8}", uid or ""):
            raise AuthError("The University ID must be exactly 8 digits.")
        code, salt = secrets.token_hex(6).upper(), secrets.token_bytes(16)
        with self.db.connect() as c:
            c.execute("""INSERT INTO accounts(uid, code_salt, code) VALUES(?,?,?) ON CONFLICT(uid) DO UPDATE SET
                code_salt=excluded.code_salt, code=excluded.code, pw=NULL, salt=NULL""", (uid, salt, _hash(code, salt)))
        self._clear(uid)
        return code

    def accounts(self):
        with self.db.connect() as c:
            return [{"University ID": u, "Activated": bool(p), "Enabled": bool(a)}
                    for u, p, a in c.execute("SELECT uid, pw, active FROM accounts ORDER BY uid")]

    def set_enabled(self, uid, enabled):
        with self.db.connect() as c:
            c.execute("UPDATE accounts SET active=? WHERE uid=?", (int(enabled), uid))

    def delete_account(self, uid):
        with self.db.connect() as c:
            c.execute("DELETE FROM accounts WHERE uid=?", (uid,))
        self.db.delete(uid)

    def is_disabled(self, uid):
        with self.db.connect() as c:
            row = c.execute("SELECT active FROM accounts WHERE uid=?", (uid,)).fetchone()
        return bool(row) and not row[0]

    def exists(self, uid):
        with self.db.connect() as c:
            return c.execute("SELECT 1 FROM accounts WHERE uid=?", (uid,)).fetchone() is not None

    # ----- student actions -----
    def activate(self, email, code, password):
        uid = university_id(email)
        if not uid:
            raise AuthError("Use your university email: 8-digit ID followed by @must.edu.eg")
        if len(password) < MIN_PASSWORD:
            raise AuthError(f"Choose a password of at least {MIN_PASSWORD} characters (not your university password).")
        self._check_lock(uid)
        with self.db.connect() as c:
            row = c.execute("SELECT code_salt, code, active FROM accounts WHERE uid=?", (uid,)).fetchone()
        if not row or not row[1] or not row[2] or not hmac.compare_digest(_hash(code.strip().upper(), row[0]), row[1]):
            self._fail(uid)
            raise AuthError(GENERIC)
        salt = secrets.token_bytes(16)
        with self.db.connect() as c:
            c.execute("UPDATE accounts SET salt=?, pw=?, code=NULL, code_salt=NULL WHERE uid=?", (salt, _hash(password, salt), uid))
        self._clear(uid)
        return uid

    def login(self, email, password):
        uid = university_id(email)
        if not uid:
            raise AuthError("Use your university email: 8-digit ID followed by @must.edu.eg")
        self._check_lock(uid)
        with self.db.connect() as c:
            row = c.execute("SELECT salt, pw, active FROM accounts WHERE uid=?", (uid,)).fetchone()
        salt, stored = (row[0], row[1]) if row and row[1] else (b"0" * 16, b"")
        ok = hmac.compare_digest(_hash(password, salt), stored)  # same work for unknown IDs
        if not ok or not row[2]:
            self._fail(uid)
            raise AuthError(GENERIC)
        self._clear(uid)
        return uid

    def admin_login(self, username, password):
        self._check_lock("admin")
        user = os.environ.get("ADVISOR_ADMIN_USER", "admin")
        expected = os.environ.get("ADVISOR_ADMIN_PASSWORD", "")
        good = hmac.compare_digest(username.encode(), user.encode()) & hmac.compare_digest(password.encode(), expected.encode())
        if not expected or not good:
            self._fail("admin")
            raise AuthError(GENERIC)
        self._clear("admin")
        return user

def sso_identity(claims, metadata_url):
    """University ID from verified single sign-on claims, or None."""
    url = (metadata_url or "").lower()
    if not url.startswith("https://login.microsoftonline.com/") or any(f"/{t}/" in url for t in ("common", "organizations", "consumers")):
        return None  # only a single, specific tenant is trusted
    return university_id(claims.get("email") or claims.get("preferred_username"))
