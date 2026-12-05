import streamlit as st
from . import common
from ..modules.course_eligibility import Evaluation
from ..core.explanation_engine import proof_text

def render(kb):
    st.title("Course Eligibility Checker")
    s = common.student(kb)
    ev = Evaluation(kb, s)
    code = st.selectbox("Choose a course", sorted(kb.program_courses(s["program"]), key=lambda x: x in s["completed"]), format_func=kb.label)
    r = ev.check(code)
    st.caption(f"{kb.category_of(s['program'], code)['name']} · chart semester {kb.chart_semester(s['program'], code, s['completed'])}")
    (st.success if r["allowed"] else st.error)(f"**{'Eligible' if r['allowed'] else 'Not eligible'}**: {kb.label(code)}")
    for reason in r["reasons"]:
        st.write("• " + reason)
    a, b, c = st.columns(3)
    a.markdown("**Completed prerequisites**\n\n" + (", ".join(r["completed_prerequisites"]) or "None"))
    b.markdown("**Missing prerequisites**\n\n" + (", ".join(r["missing_prerequisites"]) or "None"))
    c.markdown("**Unlocks**\n\n" + (", ".join(r["unlocks"]) or "None"))
    if r["steps"]:
        with st.expander("Reasoning chain (forward chaining)", expanded=True):
            common.steps(r["steps"])
    proof = ev.proof(code)
    with st.expander("Goal-driven proof (backward chaining)"):
        if proof:
            st.code(proof_text(proof), language=None)
        else:
            st.write(f"The goal `eligible({code})` cannot be proven from the current facts.")
    st.subheader("All courses you are eligible for")
    st.write(", ".join(ev.eligible) or "None")
