"""Generates prolog/knowledge_base.pl from the JSON data."""
from .data_loader import ROOT, load_raw

def q(text):
    return "'" + str(text).replace("\\", "\\\\").replace("'", "\\'") + "'"

def lst(items):
    return "[" + ", ".join(q(i) for i in items) + "]"

def render(raw):
    out = ["% GENERATED FILE - do not edit. Source: data/*.json  (python scripts/export_prolog.py)",
           f"% Data status: {raw['courses']['meta']['status']}", ""]
    arity = {"data_status": 1, "program": 2, "course": 3, "offered": 2, "prerequisite": 3, "corequisite": 3,
             "min_credits_required": 3, "category": 4, "category_course": 3, "total_credits": 2, "study_plan": 3,
             "elective_slot": 4, "planning_load": 2, "min_gpa": 1, "conditions_unknown": 1, "credits_unknown": 1}
    blocks = {k: [] for k in arity}
    add = lambda k, s: blocks[k].append(f"{k}({s}).")
    add("data_status", q(raw["courses"]["meta"]["status"]))
    for p in raw["programs"]["programs"]:
        add("program", f"{q(p['id'])}, {q(p['name'])}")
    for c in raw["courses"]["courses"]:
        add("course", f"{q(c['code'])}, {q(c['name'] or c['code'])}, {c['credits'] or 0}")
        if c["credits"] is None:
            add("credits_unknown", q(c["code"]))
        for t in c.get("offered") or []:
            add("offered", f"{q(c['code'])}, {q(t)}")
    for i in raw["prerequisites"]["prerequisites"]:
        head = f"{q(i['program'])}, {q(i['course'])}"
        for r in i.get("requires", []):
            add("prerequisite", f"{head}, {q(r)}")
        for r in i.get("corequisites", []):
            add("corequisite", f"{head}, {q(r)}")
        if i.get("min_completed_credits"):
            add("min_credits_required", f"{head}, {i['min_completed_credits']}")
    for r in raw["graduation_requirements"]["requirements"]:
        if r["total_credits"] is not None:
            add("total_credits", f"{q(r['program'])}, {r['total_credits']}")
        for cat in r["categories"]:
            add("category", f"{q(r['program'])}, {q(cat['id'])}, {cat['type']}, {cat.get('required_courses', 0)}")
            for code in cat["courses"]:
                add("category_course", f"{q(r['program'])}, {q(cat['id'])}, {q(code)}")
    for plan in raw["study_plans"]["plans"]:
        for n, sem in enumerate(plan["semesters"], 1):
            add("study_plan", f"{q(plan['program'])}, {n}, {lst(sem)}")
        for s in plan["slots"]:
            add("elective_slot", f"{q(plan['program'])}, {s['semester']}, {q(s['category'])}, {s['count']}")
    rules = raw["academic_rules"]
    for t, v in rules["planning"]["load"].items():
        add("planning_load", f"{q(t)}, {v}")
    if rules["graduation"].get("min_gpa") is not None:
        add("min_gpa", rules["graduation"]["min_gpa"])
    for c in rules.get("unknown_conditions", []):
        add("conditions_unknown", q(c))
    for name, facts in blocks.items():
        out.append(f":- dynamic {name}/{arity[name]}.")
        out += facts + [""]
    return "\n".join(out)

def export(raw=None, path=ROOT / "prolog" / "knowledge_base.pl"):
    path.write_text(render(raw or load_raw()), encoding="utf-8")
    return path
