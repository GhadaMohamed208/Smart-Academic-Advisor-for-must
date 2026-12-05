import streamlit as st
from . import common
from ..database.models import Student
from ..modules.course_eligibility import check_record

def render(kb):
    user = common.require("student")
    uid = user["id"]
    st.title("Student Profile")
    st.caption(f"University ID {uid}. You can view and edit only your own record. Course results are self-reported.")
    store = common.db()
    flash = st.session_state.pop("flash", None)
    if flash:
        st.success(flash)
    current = store.get(uid)
    ids = list(kb.programs)
    program = st.selectbox("Academic program", ids, index=ids.index(current["program"]) if current and current["program"] in ids else 0,
                           format_func=lambda p: kb.programs[p]["name"])
    courses = kb.program_courses(program)
    with st.form(f"profile-{program}-{bool(current)}"):
        name = st.text_input("Name", value=current["name"] if current else "")
        semester = st.number_input("Current semester", 1, 20, current["semester"] if current else 1)
        gpa_text = st.text_input("GPA on a 4.0 scale (optional)", value=str(current["gpa"]) if current and current["gpa"] is not None else "")
        def known(field):
            return [c for c in (current[field] if current else []) if c in courses]
        done = st.multiselect("Successfully completed courses (passed)", courses, default=known("completed"), format_func=kb.label,
                              help="Do not include courses you are only registered in.")
        failed = st.multiselect("Failed courses not yet passed", courses, default=known("failed"), format_func=kb.label)
        prefs = st.text_area("Academic preferences / notes", value=current["preferences"] if current else "")
        if current and any(c not in courses for c in current["completed"] + current["failed"]):
            st.warning("Saving will remove courses that do not belong to the selected program.")
        submitted = st.form_submit_button("Save profile", type="primary")
    if submitted:
        try:
            gpa = float(gpa_text) if gpa_text.strip() else None
            if gpa is not None and not 0 <= gpa <= 4:
                raise ValueError("GPA must be between 0 and 4.")
            if set(done) & set(failed):
                raise ValueError("A course cannot be both completed and failed: " + ", ".join(sorted(set(done) & set(failed))))
            record = Student(uid, name, program, int(semester), done, failed, gpa, prefs).to_dict()
            store.save(record)
            warnings = check_record(kb, record)
            st.session_state["flash"] = "Profile saved." + (" Please check: " + "; ".join(warnings) if warnings else "")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    if current:
        st.metric("Completed credit hours", kb.credits(current["completed"]))
        st.divider()
        st.subheader("Reset or delete")
        sure = st.checkbox("I understand this cannot be undone")
        a, b = st.columns(2)
        if a.button("Reset academic record", disabled=not sure):
            store.reset(uid)
            st.session_state["flash"] = "Academic record reset."
            st.rerun()
        if b.button("Delete my academic profile", disabled=not sure):
            store.delete(uid)
            st.session_state["flash"] = "Profile deleted."
            st.rerun()
