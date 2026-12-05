import streamlit as st
from . import common
from ..modules.graduation_tracker import progress
from ..modules.risk_detection import analyse
from ..modules.semester_planner import plan_semester

def render(kb):
    st.title("🎓 MUST Academic Advising System")
    s = common.student(kb)
    g = progress(kb, s)
    st.subheader(f"Welcome, {s['name']}")
    st.caption(f"{kb.programs[s['program']]['name']} · Semester {s['semester']} · GPA {s['gpa'] if s['gpa'] is not None else 'not provided'}")
    a, b, c, d = st.columns(4)
    common.card(a, "Program", s["program"])
    common.card(b, "Credits counted", f"{g['counted']} / {g['total']}" if g["total"] else g["counted"])
    common.card(c, "Credits remaining", g["remaining"] if g["total"] else "To be confirmed")
    common.card(d, "Completion" if g["total"] else "Chart items done", f"{g['percent']}%" if g["total"] else f"{g['items_done']} / {g['items_total']}")
    st.progress(min((g["percent"] if g["total"] else g["items_percent"]) / 100, 1.0))
    if not g["total"]:
        st.caption(f"The total graduation credit hours for {s['program']} are not recorded yet, so progress is shown by chart requirements.")
    term = st.radio("Upcoming term", ["Fall", "Spring"], horizontal=True)
    left, right = st.columns(2)
    with left:
        st.subheader("Recommendations")
        plan = plan_semester(kb, s, term)
        for course in plan["courses"][:6]:
            with st.expander(f"{kb.label(course['code'])} ({course['credits']} cr)"):
                st.write(course["explanation"])
        for n in plan["notes"]:
            st.info(n)
    with right:
        st.subheader("Academic alerts")
        alerts = analyse(kb, s, term)
        if not alerts:
            st.success("No risks detected by the documented rules.")
        for r in alerts[:5]:
            {"High": st.error, "Medium": st.warning, "Low": st.info}[r["level"]](f"**{r['level']}: {r['issue']}**\n\n{r['action']}")
