import html
import streamlit as st
from . import session
from ..core.knowledge_base import KnowledgeBase
from ..database.db import Database
from ..services.data_loader import DataError, FILES, DATA_DIR
from ..modules.course_eligibility import check_record

CSS = """<style>
.block-container{padding-top:3.5rem;max-width:1200px}
h1,h2,h3{color:#0b2a6f}
.card{border:1px solid #dbe3f3;border-top:4px solid #1d4ed8;border-radius:10px;padding:14px 16px;background:#fff;margin-bottom:12px}
.card .k{font-size:.8rem;color:#475569;text-transform:uppercase;letter-spacing:.04em}
.card .v{font-size:1.6rem;font-weight:700;color:#0f172a}
</style>"""

def style():
    st.markdown(CSS, unsafe_allow_html=True)

@st.cache_resource
def _load(stamp):
    return KnowledgeBase.load()

def get_kb():
    try:
        return _load(tuple((DATA_DIR / f"{f}.json").stat().st_mtime_ns for f in FILES))
    except (DataError, OSError) as exc:
        st.error(f"The knowledge base could not be loaded, so no recommendations are shown.\n\n{exc}")
        st.stop()

def db():
    return Database()

def require(role):
    user = st.session_state.get("user")
    if not user or user["role"] != role:
        st.error("You do not have permission to view this page.")
        st.stop()
    return user

def banner(kb):
    if kb.status == "SYNTHETIC":
        st.warning("**SYNTHETIC DEMONSTRATION DATA.** Not official MUST information.")

def sidebar(kb):
    user = st.session_state["user"]
    with st.sidebar:
        st.markdown(f"**Signed in:** {'Administrator' if user['role'] == 'admin' else user['id'] + '@must.edu.eg'}")
        if st.button("Sign out", width="stretch"):
            session.sign_out()
        st.caption("Course structure from MUST study-plan charts. Confirm decisions with your academic advisor. Student course project.")

def student(kb):
    """The signed-in student's own record, or stop the page with guidance."""
    user = require("student")
    s = db().get(user["id"])
    if not s:
        st.info("Complete your **Student Profile** first.")
        st.stop()
    if s["program"] not in kb.programs:
        st.error(f"Your profile refers to an unknown program ({s['program']}). Please edit it.")
        st.stop()
    problems = check_record(kb, s)
    if problems:
        st.error("Please verify your record before relying on any result:\n\n- " + "\n- ".join(problems))
    return s

def card(column, label, value):
    column.markdown(f'<div class="card"><div class="k">{html.escape(str(label))}</div>'
                    f'<div class="v">{html.escape(str(value))}</div></div>', unsafe_allow_html=True)

def steps(items):
    for n, s in enumerate(items, 1):
        st.markdown(f"**Step {n}. Rule `{s['rule']}`**: {s['description']}")
        st.markdown("Facts used: " + "; ".join(f"`{f}`" for f in s["facts"]))
        st.markdown(f"Conclusion: `{s['conclusion']}`")
        if s["overridden"]:
            st.caption("Conflict resolution: this rule took priority over " + ", ".join(s["overridden"]))
