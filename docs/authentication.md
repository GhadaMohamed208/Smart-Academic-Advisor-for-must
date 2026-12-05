# Authentication

## University single sign-on
No public single sign-on documentation for third-party apps was found in a web search (5 December 2026). The application is therefore **not connected** to MUST SSO.
It is ready for Microsoft Entra ID (OpenID Connect) *if* MUST uses it and its IT department agrees to register the app. This path has not been tested against any real tenant.

Ask MUST IT for: tenant ID, client ID, client secret, and registration of the redirect URL `https://YOUR-APP/oauth2callback`. Put them in secrets (see `.streamlit/secrets.toml.example`).
Only a tenant-specific address is trusted, and only `8digits@must.edu.eg` identities are accepted.

## Local accounts (current method)
1. Set `ADVISOR_ADMIN_PASSWORD` and sign in on the Administrator tab (username `admin`).
2. Student Accounts: enter the 8-digit ID, then give the one-time code to that student privately.
3. The student activates the account and chooses an **application** password (10+ characters).

The administrator is responsible for checking the student's identity before handing over a code. The email format alone proves nothing, and no email is sent.

## Protections and limits
Salted scrypt hashes; one-time activation codes; 15-minute lock after 5 failures; role-based pages; 30-minute idle timeout (applied on the next action). University passwords are never requested.
Limits: a page refresh signs the user out; one shared admin account; someone can deliberately lock an account by failing five times; HTTPS must be provided by the host; no independent security review. On Streamlit Community Cloud the SQLite file can be erased on restart, which removes accounts and profiles: use persistent hosting for real use.
