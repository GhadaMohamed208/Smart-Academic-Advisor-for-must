import streamlit as st
from . import common
from ..modules.risk_detection import analyse

def render(kb):
    st.title("Academic Risk Analysis")
    s = common.student(kb)
    term = st.selectbox("Upcoming term", ["Fall", "Spring"])
    chosen = st.multiselect("Optional: check an intended registration", [c for c in kb.program_courses(s["program"]) if c not in s["completed"]], format_func=kb.label)
    st.caption(f"Selected: {kb.credits(chosen)} credits")
    risks = analyse(kb, s, term, chosen or None)
    cols = st.columns(3)
    for col, level in zip(cols, ["High", "Medium", "Low"]):
        common.card(col, f"{level} risks", sum(r["level"] == level for r in risks))
    if not risks:
        st.success("No risks detected by the documented rules.")
    for r in risks:
        with st.container(border=True):
            st.markdown(f"{ {'High': '🔴', 'Medium': '🟠', 'Low': '🔵'}[r['level']]} **{r['level']} risk: {r['issue']}**")
            st.write(r["explanation"])
            st.markdown(f"**Suggested action:** {r['action']}")
    st.caption("Probation, warning, dismissal, GPA and official registration-limit rules are not assessed until they are recorded.")
