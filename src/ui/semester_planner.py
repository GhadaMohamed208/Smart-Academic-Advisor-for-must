import pandas as pd
import streamlit as st
from . import common
from ..modules.semester_planner import plan_semester, project

def render(kb):
    st.title("Personalized Semester Planner")
    s = common.student(kb)
    a, b = st.columns(2)
    term = a.selectbox("Term to plan", ["Fall", "Spring"])
    usual = kb.rules["planning"]["load"][term]
    load = b.slider("Preferred maximum credit hours", 9, 21, usual, key=f"load-{term}")
    st.caption(f"The curriculum charts show up to {usual} credit hours per semester. The official registration limit is not recorded; confirm your allowed load.")
    plan = plan_semester(kb, s, term, load)
    st.subheader(f"Proposed {term} plan: {plan['credits']} / {plan['limit']} credits")
    for n in plan["notes"]:
        st.info(n)
    if plan["courses"]:
        table = pd.DataFrame([{"Code": c["code"], "Category": c["category"], "Credits": c["credits"], "Priority score": c["priority"],
                               "Offering": "Documented" if c["offering_known"] else "Unknown"} for c in plan["courses"]])
        st.dataframe(table, hide_index=True, width="stretch")
        st.subheader("Why these courses")
        for c in plan["courses"]:
            st.write("• " + c["explanation"])
        st.download_button("Download plan (CSV)", table.to_csv(index=False), "semester_plan.csv", "text/csv")
    if plan["skipped"]:
        with st.expander("Eligible courses left out"):
            for code, why in plan["skipped"].items():
                st.write(f"• {kb.label(code)}: {why}")
    st.caption("Order: retakes first, then earlier chart semesters, then required courses, then longer prerequisite chains. The plan looks at most one chart semester ahead.")
    st.divider()
    if st.checkbox("Show the multi-semester projection"):
        out = project(kb, s, term, load)
        st.caption("Assumes every planned course is passed. Elective choices shown are examples.")
        for i, p in enumerate(out["semesters"], s["semester"]):
            st.markdown(f"**Semester {i} ({p['term']})**, {p['credits']} cr: " + (", ".join(c["code"] for c in p["courses"]) or "nothing can be scheduled"))
        if out["complete"]:
            st.success("All schedulable chart requirements are covered by this projection.")
        else:
            st.error("Could not be scheduled: " + ", ".join(out["outstanding"]))
        if out["separate"]:
            st.info("Arrange separately (conditions not recorded): " + ", ".join(out["separate"]))
