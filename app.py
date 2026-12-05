import streamlit as st
from src.ui import (common, session, login, accounts, dashboard, profile, program_advisor, course_catalog, course_eligibility,
                    semester_planner, graduation_progress, risk_analysis, what_if, assistant, admin, about)

st.set_page_config(page_title="MUST Academic Advising System", page_icon="🎓", layout="wide")
common.style()
kb = common.get_kb()

STUDENT = [(dashboard, "Dashboard", "dashboard", "🏠"), (profile, "Student Profile", "profile", "👤"),
           (program_advisor, "Program Advisor", "advisor", "🧭"), (course_catalog, "Course Catalog", "catalog", "📚"),
           (course_eligibility, "Course Eligibility", "eligibility", "✅"), (semester_planner, "Semester Planner", "planner", "🗓️"),
           (graduation_progress, "Graduation Progress", "graduation", "🎯"), (risk_analysis, "Academic Risk Analysis", "risk", "⚠️"),
           (what_if, "What-If Simulator", "whatif", "🔀"), (assistant, "Academic Assistant", "assistant", "💬"),
           (about, "About the System", "about", "ℹ️")]
ADMIN = [(accounts, "Student Accounts", "accounts", "👥"), (admin, "Knowledge Management", "knowledge", "🛠️"),
         (course_catalog, "Course Catalog", "catalog", "📚"), (about, "About the System", "about", "ℹ️")]

def page(i, entry):
    module, title, path, icon = entry
    return st.Page(lambda: module.render(kb), title=title, url_path=path, icon=icon, default=i == 0)

user = session.current()
if not user:
    st.navigation([st.Page(login.render, title="Sign in")], position="hidden").run()
else:
    # Pages are registered per role, so students never receive the admin pages.
    nav = st.navigation([page(i, e) for i, e in enumerate(ADMIN if user["role"] == "admin" else STUDENT)])
    common.sidebar(kb)
    common.banner(kb)
    nav.run()
