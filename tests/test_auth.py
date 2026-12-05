import sqlite3, pytest
from src.services.auth import Auth, AuthError, university_id, sso_identity, MAX_FAILS

PW = "a-long-app-password"
MAIL = "12345678@must.edu.eg"

@pytest.fixture
def clock():
    return [1000.0]

@pytest.fixture
def auth(tmp_path, clock):
    return Auth(str(tmp_path / "a.db"), clock=lambda: clock[0])

@pytest.mark.parametrize("bad", ["1234567@must.edu.eg", "123456789@must.edu.eg", "12345678@gmail.com", "abcdefgh@must.edu.eg",
                                 "12345678@must.edu.eg.evil.com", "", None])
def test_email_format(bad):
    assert university_id(bad) is None

def test_activation_and_login(auth):
    code = auth.issue_code("12345678")
    with pytest.raises(AuthError):
        auth.activate(MAIL, "WRONG", PW)
    with pytest.raises(AuthError):
        auth.activate(MAIL, code, "short")
    assert auth.activate(MAIL, code, PW) == "12345678"
    with pytest.raises(AuthError):
        auth.activate(MAIL, code, PW)  # single use
    assert auth.login(MAIL.upper(), PW) == "12345678"

def test_no_self_registration(auth):
    with pytest.raises(AuthError):
        auth.login("87654321@must.edu.eg", PW)
    with pytest.raises(AuthError):
        auth.activate("87654321@must.edu.eg", "ANY", PW)

def test_secrets_are_hashed(auth):
    code = auth.issue_code("12345678")
    auth.activate(MAIL, code, PW)
    dump = "\n".join(sqlite3.connect(auth.db.path).iterdump())
    assert PW not in dump and code not in dump

def test_lockout_expires(auth, clock):
    auth.activate(MAIL, auth.issue_code("12345678"), PW)
    for _ in range(MAX_FAILS):
        with pytest.raises(AuthError):
            auth.login(MAIL, "wrong-password")
    with pytest.raises(AuthError, match="Too many"):
        auth.login(MAIL, PW)
    clock[0] += 16 * 60
    assert auth.login(MAIL, PW)

def test_disable_reset_delete(auth):
    auth.activate(MAIL, auth.issue_code("12345678"), PW)
    auth.set_enabled("12345678", False)
    with pytest.raises(AuthError):
        auth.login(MAIL, PW)
    auth.set_enabled("12345678", True)
    auth.issue_code("12345678")  # reset removes the old password
    with pytest.raises(AuthError):
        auth.login(MAIL, PW)
    auth.delete_account("12345678")
    assert not auth.accounts()

def test_admin(auth, monkeypatch):
    monkeypatch.delenv("ADVISOR_ADMIN_PASSWORD", raising=False)
    with pytest.raises(AuthError):
        auth.admin_login("admin", "")
    monkeypatch.setenv("ADVISOR_ADMIN_PASSWORD", "s3cret-admin")
    assert auth.admin_login("admin", "s3cret-admin") == "admin"
    with pytest.raises(AuthError):
        auth.admin_login("admin", "x")

def test_sso_claims():
    url = "https://login.microsoftonline.com/11111111-2222/v2.0/.well-known/openid-configuration"
    assert sso_identity({"email": MAIL}, url) == "12345678"
    assert sso_identity({"preferred_username": MAIL}, url) == "12345678"
    assert sso_identity({"email": "x@gmail.com"}, url) is None
    assert sso_identity({"email": MAIL}, url.replace("11111111-2222", "common")) is None
    assert sso_identity({"email": MAIL}, "https://evil.example/") is None
