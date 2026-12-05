import streamlit as st
from ..services import prolog_bridge
from ..modules.semester_planner import plan_semester
from ..modules.course_eligibility import Evaluation
from ..core.rule_engine import RULES
from . import common
from ..services.data_loader import load_sample_students

def render(kb):
    st.title("About the System")
    st.markdown("""A rule-based expert system for academic advising (course AI 303).

**Architecture:** JSON knowledge base → working memory (student facts) → inference engine (forward and backward chaining) → explanation facility → web interface. An independent SWI-Prolog implementation reads facts generated from the same JSON files.

**Source:** course codes, semesters and prerequisite arrows were transcribed from the three MUST curriculum charts; credit hours follow rules supplied by the project team. This is a student course project, not an official university service.

**Limitations:** advisory only; no timetable or seat data; records are self-reported; multi-semester projections assume planned courses are passed.""")
    with st.expander("Items awaiting faculty confirmation"):
        for item in kb.rules.get("needs_confirmation", []):
            st.write("• " + item)
    st.markdown(f"**Data status:** `{kb.status}` · {len(kb.courses)} courses · {len(kb.programs)} programs · {len(RULES)} Python rules")
    st.subheader("Rule base")
    st.table([{"Rule": r.name, "Stratum": r.stratum, "Salience": r.salience, "Meaning": r.description} for r in RULES])
    st.subheader("Live Prolog vs Python comparison")
    if not prolog_bridge.available():
        st.info("SWI-Prolog is not installed on this computer, so the live comparison is unavailable. All other features work.")
        return
    if st.session_state["user"]["role"] == "admin":
        samples = {s["name"]: s for s in load_sample_students()}
        s = samples[st.selectbox("Test record", list(samples))]
    else:
        s = common.student(kb)
    term = st.selectbox("Term", ["Fall", "Spring"])
    if st.button("Run both engines"):
        try:
            pl = prolog_bridge.evaluate(s, term)
        except Exception as exc:
            st.error(str(exc))
            return
        py_e = Evaluation(kb, s).eligible
        py_p = sorted(c["code"] for c in plan_semester(kb, s, term)["courses"])
        st.table([{"Result": "Eligible courses", "Prolog": ", ".join(pl["eligible"]), "Python": ", ".join(py_e), "Match": "✅" if pl["eligible"] == py_e else "❌"},
                  {"Result": "Semester plan", "Prolog": ", ".join(pl["plan"]), "Python": ", ".join(py_p), "Match": "✅" if pl["plan"] == py_p else "❌"}])
