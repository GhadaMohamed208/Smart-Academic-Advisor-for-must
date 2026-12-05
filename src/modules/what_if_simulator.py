"""Hypothetical scenarios. Works only on copies; never writes to the database."""
import copy
from .course_eligibility import Evaluation
from .semester_planner import project, plan_semester, offered_in
from .graduation_tracker import progress

SCENARIOS = {"fail": "I fail this course", "postpone": "I postpone this course", "pass": "I pass this course next semester"}

def simulate(kb, student, scenario, code, term="Fall"):
    if scenario not in SCENARIOS:
        raise ValueError("Unknown scenario")
    if code not in kb.program_courses(student["program"]):
        raise ValueError(f"{code} is not part of the {student['program']} program")
    original = copy.deepcopy(student)
    s = copy.deepcopy(student)
    done = set(s.get("completed", []))
    before = Evaluation(kb, original)
    base = project(kb, original, term)
    notes, kwargs = [], {}
    if scenario == "pass":
        if code in done:
            notes.append("This course is already completed, so nothing changes.")
        elif code not in before.eligible:
            raise ValueError(f"You are not eligible for {code}, so passing it next semester cannot be simulated.")
        else:
            bundle = [code] + [d for d in kb.coreqs(code, s["program"]) if d not in done]
            s["completed"] = sorted(done | set(bundle))
            s["failed"] = [c for c in s.get("failed", []) if c not in bundle]
        after_state = s
        if code in done:
            alt = base
        else:
            if not offered_in(kb, code, term):
                raise ValueError(f"{code} is not offered in {term}.")
            alt = project(kb, original, term, include_first={code})
            notes.append("The scenario path puts this course in your next semester and fills the rest of that semester as usual.")
        alt_count = len(alt["semesters"])
    else:
        if code in done:
            if scenario == "postpone":
                raise ValueError("A completed course cannot be postponed.")
            s["completed"] = sorted(done - {code})
            s["failed"] = sorted(set(s.get("failed", [])) | {code})
            notes.append("Hypothesis: the completed course is treated as failed.")
            after_state = s
        else:
            if scenario == "fail":
                first = plan_semester(kb, original, term)
                if code not in [c["code"] for c in first["courses"]]:
                    notes.append("The course is not in your next recommended plan; the simulation fails it the first time it is scheduled.")
                s["failed"] = sorted(set(s.get("failed", [])) | {code})
                kwargs = {"fail_once": {code}}
            else:
                if code not in [c["code"] for c in plan_semester(kb, original, term)["courses"]]:
                    notes.append("The course is not in your next recommended plan, so postponing it changes nothing.")
                kwargs = {"postpone_first": {code}}
            after_state = s
        alt = project(kb, after_state if code in done else original, term, **kwargs)
        alt_count = len(alt["semesters"])
    after = Evaluation(kb, after_state)
    return {"scenario": SCENARIOS[scenario], "course": code, "baseline": base, "alternative": alt,
            "baseline_semesters": len(base["semesters"]), "alternative_semesters": alt_count,
            "delay": alt_count - len(base["semesters"]),
            "affected": sorted(kb.descendants(student["program"], code) - done),
            "newly_blocked": sorted(set(before.eligible) - set(after.eligible) - set(after_state["completed"])),
            "newly_eligible": sorted(set(after.eligible) - set(before.eligible)),
            "credits_before": progress(kb, original)["counted"], "credits_after": progress(kb, after_state)["counted"],
            "notes": notes}
