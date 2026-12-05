import copy
from ..core.rule_engine import elective_shortfall
from .course_eligibility import Evaluation

TERMS = ["Fall", "Spring"]
REASONS = {"retake_failed": "retake of a failed course that is still required",
           "mandatory_unlocks": "required course that unlocks later courses",
           "mandatory": "remaining required course",
           "elective_needed": "one possible choice for an elective slot you still need",
           "corequisite": "must be registered together with its corequisite",
           "requested": "included because you asked for it"}

def priority(kb, student, code):
    p = student["program"]
    sem = kb.chart_semester(p, code, student.get("completed", []))
    return (1000000 * (code in student.get("failed", [])) + 1000 * (9 - sem) + 100 * (code in kb.mandatory(p))
            + 10 * kb.chain_height(p, code) + len(kb.descendants(p, code)))

def window(kb, student):
    """Planning policy: look at most one chart semester ahead of where the student is."""
    p, done = student["program"], set(student.get("completed", []))
    short = elective_shortfall(kb, p, done)
    wanted = [c for c in kb.program_courses(p) if c not in done and c not in kb.unknown_conditions()
              and (c in kb.mandatory(p) or short.get(kb.category_of(p, c)["id"], 0) > 0)]
    sems = [kb.chart_semester(p, c, done) for c in wanted]
    return max(student.get("semester", 1), min(sems, default=1)) + 1

def offered_in(kb, code, term):
    terms = kb.courses[code].get("offered")
    return not terms or term in terms

def plan_semester(kb, student, term="Fall", max_credits=None, exclude=(), include=()):
    if term not in TERMS:
        raise ValueError(f"Unknown term {term!r}")
    limit = max_credits or kb.rules["planning"]["load"][term]
    ev = Evaluation(kb, student)
    p, done = student["program"], set(student.get("completed", []))
    short = elective_shortfall(kb, p, done)
    cats = {c: cat["id"] for cat in kb.categories(p) if cat["type"] == "elective" for c in cat["courses"]}
    ahead = window(kb, student)
    skipped = {}
    candidates = []
    for c in ev.recommendations:
        if c in exclude or not offered_in(kb, c, term):
            continue
        if c not in student.get("failed", []) and kb.chart_semester(p, c, done) > ahead:
            skipped[c] = "the chart places it in a later semester"
            continue
        candidates.append(c)
    candidates.sort(key=lambda c: (-priority(kb, student, c), c))
    forced = [c for c in include if c in ev.eligible and offered_in(kb, c, term)]
    candidates = forced + [c for c in candidates if c not in forced]
    chosen, total = [], 0
    for code in candidates:
        if code in chosen:
            continue
        if code in cats and sum(cats.get(x) == cats[code] for x in chosen) >= short[cats[code]] and code not in forced:
            continue
        extra = [d for d in kb.coreqs(code, p) if d not in done and d not in chosen]
        if any(d not in ev.eligible or d in exclude or not offered_in(kb, d, term) for d in extra):
            skipped[code] = "its corequisite is not available"
            continue
        bundle = [code] + extra
        if total + kb.credits(bundle) > limit:
            skipped[code] = f"would exceed {limit} credits"
            continue
        chosen += bundle
        total += kb.credits(bundle)
    courses = []
    for c in sorted(chosen, key=lambda c: (-priority(kb, student, c), c)):
        reason = ev.recommendations.get(c, "corequisite")
        if c in include:
            reason = "requested"
        sem = kb.chart_semester(p, c, done)
        text = f"{kb.label(c)} is selected: {REASONS[reason]} (chart semester {sem})."
        if kb.requires(c, p):
            text += f" Prerequisites completed: {', '.join(kb.requires(c, p))}."
        if kb.dependents(p, c):
            text += f" Passing it helps unlock {', '.join(kb.dependents(p, c))}."
        courses.append({"code": c, "name": kb.courses[c]["name"], "credits": kb.courses[c]["credits"],
                        "category": kb.category_of(p, c)["id"], "priority": priority(kb, student, c), "reason": reason,
                        "explanation": text, "offering_known": bool(kb.courses[c].get("offered"))})
    notes = []
    options = {}
    for c in courses:
        if c["category"] in short and c["category"] != "core":
            options[c["category"]] = [x for x in ev.eligible if kb.category_of(p, x)["id"] == c["category"]]
    for cat, opts in options.items():
        notes.append(f"{cat} courses are your choice. The plan shows one option; eligible alternatives: {', '.join(opts)}.")
    unknown = [c["code"] for c in courses if not c["offering_known"]]
    if unknown:
        notes.append("Provisional: course offering terms are not recorded. Confirm availability before registering.")
    if any(kb.courses[c["code"]].get("credits_status") == "provisional" for c in courses):
        notes.append("Elective credit values are provisional: one elective is worth 2 hours and it is not yet identified.")
    if not courses:
        notes.append("No course can be recommended from the recorded rules.")
    return {"term": term, "courses": courses, "credits": total, "limit": limit,
            "provisional": bool(unknown), "notes": notes, "skipped": skipped}

def outstanding(kb, student):
    """Requirements the planner can still schedule (items with unknown conditions are excluded)."""
    p, done = student["program"], set(student.get("completed", []))
    left = [c for c in kb.mandatory(p) if c not in done and c not in kb.unknown_conditions()]
    short = elective_shortfall(kb, p, done)
    return sorted(left) + [f"{k} x{n}" for k, n in short.items() if n]

def project(kb, student, start="Fall", max_credits=None, fail_once=(), postpone_first=(), include_first=(), horizon=20):
    """Plan semesters forward, assuming every planned course is passed."""
    s = copy.deepcopy(student)
    s.setdefault("completed", [])
    s.setdefault("failed", [])
    s.setdefault("semester", 1)
    term = start
    semesters, idle = [], 0
    pending = set(fail_once)  # each fails the first time it is planned
    for i in range(horizon):
        if not outstanding(kb, s):
            break
        plan = plan_semester(kb, s, term, max_credits, exclude=set(postpone_first) if i == 0 else (),
                             include=tuple(include_first) if i == 0 else ())
        failing = [c["code"] for c in plan["courses"] if c["code"] in pending]
        pending -= set(failing)
        passed = [c["code"] for c in plan["courses"] if c["code"] not in failing]
        s["failed"] = [c for c in s["failed"] if c not in passed] + [c for c in failing if c not in s["failed"]]
        s["completed"] += passed
        s["semester"] += 1
        semesters.append(plan)
        idle = 0 if plan["courses"] else idle + 1
        if idle >= 3:
            break
        term = "Spring" if term == "Fall" else "Fall"
    left = outstanding(kb, s)
    return {"semesters": semesters, "complete": not left, "outstanding": left,
            "separate": sorted(kb.unknown_conditions() & set(kb.program_courses(s["program"])) - set(s["completed"])),
            "provisional": any(p["provisional"] for p in semesters)}
