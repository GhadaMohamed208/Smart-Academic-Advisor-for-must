import json
import pandas as pd
import streamlit as st
from ..services import knowledge_admin as ka
from ..services.data_loader import DATA_DIR, FILES
from ..services.validation import validate
from . import common

def render(kb):
    common.require("admin")
    st.title("Knowledge Management")
    flash = st.session_state.pop("admin_flash", None)
    if flash:
        st.success(flash)
    draft = st.session_state.get("draft") or kb.raw
    tabs = st.tabs(["Review", "Courses", "Prerequisites", "Programs", "Import", "Publish & history", "Graduation & load rules"])
    with tabs[0]:
        errors, warnings = validate(draft)
        st.metric("Validation errors", len(errors))
        for e in errors:
            st.error(e)
        with st.expander(f"Missing information and warnings ({len(warnings)})", expanded=True):
            for w in warnings:
                st.write("• " + w)
        with st.expander("Items requiring faculty confirmation", expanded=True):
            for w in draft["academic_rules"].get("needs_confirmation", []):
                st.write("• " + w)
        name = st.selectbox("Browse records", FILES)
        st.json(draft[name], expanded=2)
        st.download_button("Download this file", json.dumps(draft[name], indent=1), f"{name}.json")
    courses = {c["code"]: c for c in draft["courses"]["courses"]}
    def stage(new):
        st.session_state["draft"] = new
        st.session_state["admin_flash"] = "Change added to the draft. Review it and publish."
        st.rerun()
    with tabs[1]:
        pick = st.selectbox("Course", ["(new course)"] + list(courses))
        c = courses.get(pick, {})
        with st.form(f"course-{pick}"):
            code = st.text_input("Code", c.get("code", ""), disabled=bool(c))
            title = st.text_input("Name", c.get("name", ""))
            hours = st.number_input("Credit hours (0 = not yet confirmed)", 0, 12, (c.get("credits") or 0) if c else 3)
            offered = st.multiselect("Offered in (leave empty if unknown)", ["Fall", "Spring"], default=c.get("offered") or [])
            desc = st.text_area("Description", c.get("description", ""))
            if st.form_submit_button("Add to draft"):
                if not c and code.strip() in courses:
                    st.error("That course code already exists. Select it from the list to edit it.")
                    st.stop()
                try:
                    stage(ka.upsert_course(draft, c.get("code") or code, title, int(hours) or None, offered, desc))
                except ValueError as exc:
                    st.error(str(exc))
        st.caption("A new course counts toward a program only after it is listed in graduation_requirements (use Import).")
    with tabs[2]:
        pid = st.selectbox("Program", [p["id"] for p in draft["programs"]["programs"]], key="pre-program")
        listed = [x for r in draft["graduation_requirements"]["requirements"] if r["program"] == pid for cat in r["categories"] for x in cat["courses"]]
        target = st.selectbox("Course to edit", listed)
        item = next((i for i in draft["prerequisites"]["prerequisites"] if (i["program"], i["course"]) == (pid, target)), {})
        others = [x for x in listed if x != target]
        with st.form(f"pre-{pid}-{target}"):
            req = st.multiselect("Prerequisites", others, default=[x for x in item.get("requires", []) if x in others])
            co = st.multiselect("Corequisites", others, default=[x for x in item.get("corequisites", []) if x in others])
            minimum = st.number_input("Minimum completed credits", 0, 250, item.get("min_completed_credits", 0))
            if st.form_submit_button("Add to draft"):
                stage(ka.set_prerequisites(draft, pid, target, req, co, int(minimum)))
    with tabs[3]:
        progs = {p["id"]: p for p in draft["programs"]["programs"]}
        pid = st.selectbox("Program", list(progs))
        with st.form(f"program-{pid}"):
            text = st.text_area("Official description", progs[pid]["description"], help="Paste from the official specification only.")
            if st.form_submit_button("Add to draft"):
                stage(ka.set_program_description(draft, pid, text))
    with tabs[4]:
        st.write('Upload a JSON bundle shaped like `{"courses": {...}, "prerequisites": {...}}`. Each key replaces that whole file.')
        up = st.file_uploader("Knowledge bundle", type="json")
        if up and st.button("Load into draft"):
            try:
                new = ka.import_bundle(draft, json.loads(up.getvalue().decode("utf-8")))
                errors = validate(new)[0]
                if errors:
                    st.error("Rejected:\n\n- " + "\n- ".join(errors))
                else:
                    stage(new)
            except (ValueError, UnicodeDecodeError) as exc:
                st.error(f"Could not import: {exc}")
    with tabs[5]:
        changed = ka.changed_files(kb.raw, draft)
        st.write("Unpublished changes in: " + (", ".join(changed) or "nothing"))
        editor = st.text_input("Your name")
        reason = st.text_input("Reason and source document (e.g. title, page)")
        a, b = st.columns(2)
        if a.button("Validate and publish", type="primary", disabled=not changed):
            try:
                files = ka.publish(draft, editor, reason)
                st.session_state.pop("draft", None)
                st.session_state["admin_flash"] = "Published: " + ", ".join(files)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        if b.button("Discard draft", disabled=not changed):
            st.session_state.pop("draft", None)
            st.rerun()
        log = DATA_DIR / "change_log.json"
        if log.exists():
            st.dataframe(pd.DataFrame(json.loads(log.read_text())).astype(str), hide_index=True, width="stretch")
        else:
            st.caption("No published changes yet.")
    with tabs[6]:
        st.caption("Enter values only from official faculty documents. 0 means not yet confirmed.")
        reqs = draft["graduation_requirements"]["requirements"]
        rules = draft["academic_rules"]
        with st.form("rules"):
            totals = {r["program"]: int(st.number_input(f"{r['program']} total graduation credit hours", 0, 250, r["total_credits"] or 0)) or None for r in reqs}
            gpa = st.number_input("Minimum graduation GPA", 0.0, 4.0, float(rules["graduation"]["min_gpa"] or 0.0), step=0.05)
            loads = {t: int(st.number_input(f"{t} planning load (credit hours)", 3, 30, v)) for t, v in rules["planning"]["load"].items()}
            if st.form_submit_button("Add to draft"):
                stage(ka.set_graduation_rules(draft, totals, gpa or None, loads))
