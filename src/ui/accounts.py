import pandas as pd
import streamlit as st
from . import common
from ..services.auth import Auth, AuthError

def render(kb):
    common.require("admin")
    st.title("Student Accounts")
    auth = Auth()
    with st.form("issue"):
        uid = st.text_input("University ID (8 digits)")
        if st.form_submit_button("Create account / reset password", type="primary"):
            try:
                code = auth.issue_code(uid.strip())
                st.success(f"One-time activation code for {uid.strip()}. Give it to the student privately; it is shown only now.")
                st.code(code, language=None)
            except AuthError as exc:
                st.error(str(exc))
    rows = auth.accounts()
    if not rows:
        st.info("No student accounts yet.")
        return
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    pick = st.selectbox("Manage account", [r["University ID"] for r in rows])
    a, b, c = st.columns(3)
    if a.button("Disable"):
        auth.set_enabled(pick, False)
        st.rerun()
    if b.button("Enable"):
        auth.set_enabled(pick, True)
        st.rerun()
    sure = st.checkbox("Confirm permanent deletion of this account and its profile")
    if c.button("Delete", disabled=not sure):
        auth.delete_account(pick)
        st.rerun()
