import re
import pandas as pd
import streamlit as st

def render(kb):
    st.title("Course Catalog")
    a, b, c, d = st.columns([2, 1, 1, 1])
    text = re.sub(r"[ .\-]", "", a.text_input("Search by course code").lower())
    program = b.selectbox("Program", ["All"] + list(kb.programs))
    cats = list(dict.fromkeys(cat["name"] for r in kb.requirements.values() for cat in r["categories"]))
    category = c.selectbox("Category", ["All"] + cats)
    semester = d.selectbox("Chart semester", ["All"] + list(range(1, 9)))
    rows = []
    for code, course in kb.courses.items():
        for p in kb.programs:
            if code not in kb.program_courses(p) or program not in ("All", p):
                continue
            cat = kb.category_of(p, code)
            plan = kb.plans[p]
            if cat["type"] == "mandatory":
                sems = [kb.chart_semester(p, code)]
            else:
                sems = sorted({s["semester"] for s in plan["slots"] if s["category"] == cat["id"]})
            if category not in ("All", cat["name"]) or (semester != "All" and semester not in sems):
                continue
            if text and text not in re.sub(r"[ .\-]", "", f"{code}{course['name']}".lower()):
                continue
            hours = "To be confirmed" if course["credits"] is None else str(course["credits"]) + (" (provisional)" if course["credits_status"] == "provisional" else "")
            need = list(kb.requires(code, p)) + ([f"{kb.min_credits(code, p)} credit hours"] if kb.min_credits(code, p) else [])
            rows.append({"Code": code, "Name": course["name"] or "-", "Program": p, "Category": cat["name"], "Credits": hours,
                         "Chart semester": ", ".join(map(str, sems)), "Prerequisites": ", ".join(need) or "None shown",
                         "Unlocks": ", ".join(kb.dependents(p, code)) or "-"})
    st.caption(f"{len({r['Code'] for r in rows})} course(s), {len(rows)} program entries. Elective semesters are the slots where the category appears.")
    if rows:
        table = pd.DataFrame(rows)
        st.dataframe(table, hide_index=True, width="stretch", height=520)
        st.download_button("Download as CSV", table.to_csv(index=False), "catalog.csv", "text/csv")
    else:
        st.info("No course matches these filters.")
