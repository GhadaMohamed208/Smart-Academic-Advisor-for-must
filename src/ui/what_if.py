import streamlit as st
from . import common
from ..modules.what_if_simulator import simulate, SCENARIOS

def render(kb):
    st.title("What-If Academic Simulator")
    s = common.student(kb)
    st.info("Simulations never change your saved record.")
    a, b, c = st.columns(3)
    scenario = a.selectbox("Scenario", list(SCENARIOS), format_func=SCENARIOS.get)
    code = b.selectbox("Course", sorted(kb.program_courses(s["program"]), key=lambda x: x in s["completed"]), format_func=kb.label)
    term = c.selectbox("Next term", ["Fall", "Spring"])
    if not st.button("Run simulation", type="primary"):
        return
    try:
        r = simulate(kb, s, scenario, code, term)
    except ValueError as exc:
        st.error(str(exc))
        return
    x, y, z = st.columns(3)
    common.card(x, "Semesters (current path)", r["baseline_semesters"])
    common.card(y, "Semesters (scenario)", r["alternative_semesters"])
    common.card(z, "Change", f"{r['delay']:+d}")
    if not r["alternative"]["complete"]:
        st.error("The scenario projection cannot schedule all requirements.")
    if r["alternative"]["provisional"]:
        st.warning("Provisional: some course offering terms are not documented.")
    for n in r["notes"]:
        st.caption(n)
    st.markdown("**Later courses that depend on this one:** " + (", ".join(r["affected"]) or "none"))
    st.markdown("**No longer eligible:** " + (", ".join(r["newly_blocked"]) or "none"))
    st.markdown("**Newly eligible:** " + (", ".join(r["newly_eligible"]) or "none"))
    st.markdown(f"**Counted credits:** {r['credits_before']} → {r['credits_after']}")
    for col, title, data in zip(st.columns(2), ["Current path", "Scenario path"], [r["baseline"], r["alternative"]]):
        col.subheader(title)
        for i, p in enumerate(data["semesters"], s["semester"]):
            col.markdown(f"**Semester {i} ({p['term']})**: " + (", ".join(c["code"] for c in p["courses"]) or "nothing scheduled"))
