import streamlit as st
from . import session
from ..services.auth import Auth, AuthError

def render():
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.title("🎓 MUST Academic Advising System")
        st.caption("Faculty of Information Technology · AI, CS and IS programs")
        student, activate, admin = st.tabs(["Student sign in", "Activate account", "Administrator"])
        with student:
            if session.sso_url():
                st.button("Sign in with your university Microsoft account", on_click=st.login, args=("microsoft",), type="primary")
                if getattr(st.user, "is_logged_in", False):
                    st.error("This account is not permitted. Use your 8-digit @must.edu.eg account.")
                    st.button("Sign out of that account", on_click=st.logout)
                st.divider()
            else:
                st.info("University single sign-on is not connected. Use the local account for this application.")
            with st.form("student-login"):
                email = st.text_input("University email", placeholder="12345678@must.edu.eg")
                password = st.text_input("Application password", type="password")
                if st.form_submit_button("Sign in", type="primary"):
                    try:
                        session.sign_in("student", Auth().login(email, password))
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))
            st.warning("Never type your university email password here. This application has its own password.")
        with activate:
            st.write("First time? Ask the administrator for a one-time activation code.")
            with st.form("activate"):
                email = st.text_input("University email ", placeholder="12345678@must.edu.eg")
                code = st.text_input("Activation code")
                first = st.text_input("New application password (10+ characters)", type="password")
                again = st.text_input("Repeat the new password", type="password")
                if st.form_submit_button("Activate"):
                    try:
                        if first != again:
                            raise AuthError("The two passwords do not match.")
                        session.sign_in("student", Auth().activate(email, code, first))
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))
        with admin:
            session.load_admin_secrets()
            with st.form("admin-login"):
                name = st.text_input("Administrator username")
                password = st.text_input("Administrator password", type="password")
                if st.form_submit_button("Administrator sign in"):
                    try:
                        session.sign_in("admin", Auth().admin_login(name, password))
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))
        st.caption("Student course project (AI 303). Not an official university service.")
