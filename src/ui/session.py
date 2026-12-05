import os, time
import streamlit as st
from ..services.auth import Auth, sso_identity

IDLE_SECONDS = 30 * 60

def load_admin_secrets():
    for key in ("ADVISOR_ADMIN_USER", "ADVISOR_ADMIN_PASSWORD"):
        try:
            if key in st.secrets:
                os.environ.setdefault(key, str(st.secrets[key]))
        except Exception:
            pass  # no secrets file

def sso_url():
    try:
        return str(st.secrets["auth"]["microsoft"]["server_metadata_url"])
    except Exception:
        return None

def sign_in(role, uid, method="local"):
    st.session_state.clear()
    st.session_state["user"] = {"role": role, "id": uid, "method": method, "seen": time.time()}

def sign_out():
    method = st.session_state.get("user", {}).get("method")
    st.session_state.clear()
    if method == "sso":
        st.logout()
    st.rerun()

def current():
    user = st.session_state.get("user")
    if user:
        expired = time.time() - user["seen"] > IDLE_SECONDS
        if expired or (user["role"] == "student" and Auth().is_disabled(user["id"])):
            st.session_state.clear()
            return None
        user["seen"] = time.time()
        return user
    url = sso_url()
    if url and getattr(st.user, "is_logged_in", False):
        uid = sso_identity(st.user.to_dict(), url)
        if uid and not Auth().is_disabled(uid):
            sign_in("student", uid, "sso")
            return st.session_state["user"]
    return None
