"""Rule-based risk analysis. Only checks things the knowledge base documents."""
from .course_eligibility import Evaluation, check_record
from .graduation_tracker import progress
from .semester_planner import project

ORDER = {"High": 0, "Medium": 1, "Low": 2}

def analyse(kb, student, term="Fall", registration=None):
    risks = []
    def add(level, issue, why, action):
        risks.append({"level": level, "issue": issue, "explanation": why, "action": action})
    for p in check_record(kb, student):
        add("High", "Record inconsistency", p, "Correct the profile or confirm it with your academic advisor.")
    ev = Evaluation(kb, student)
    program, done = student["program"], set(student.get("completed", []))
    for c in sorted(set(student.get("failed", [])) - done):
        if c in kb.program_courses(program):
            blocked = sorted(kb.descendants(program, c))
            add("High" if len(blocked) >= 3 else "Medium", f"Failed course not yet passed: {kb.label(c)}",
                f"It holds back {len(blocked)} later course(s)" + (": " + ", ".join(blocked) if blocked else "."),
                "Retake it at the first opportunity." if c in ev.eligible else "Complete its prerequisites, then retake it.")
    nominal = kb.rules["graduation"].get("nominal_semesters")
    forecast = project(kb, student, term)
    if not forecast["complete"]:
        add("High", "No complete path to graduation found",
            "These requirements cannot be scheduled with the recorded rules: " + ", ".join(forecast["outstanding"]), "Meet your academic advisor.")
    elif nominal:
        finish = student.get("semester", 1) + len(forecast["semesters"]) - 1
        if finish > nominal:
            add("High", "Graduation may be delayed",
                f"The projection (at the chart's usual load) finishes in semester {finish}; the chart has {nominal}. It excludes summer terms.",
                "Review prerequisite chains with your academic advisor.")
    sems = kb.plans[program]["semesters"]
    due = {c for sem in sems[:max(0, student.get("semester", 1) - 1)] for c in sem} - done - kb.unknown_conditions()
    behind = sorted(c for c in due if kb.chain_height(program, c) >= 2)
    if behind:
        add("Medium", "Delayed prerequisite chain",
            "These courses from earlier chart semesters start long chains: " + ", ".join(behind),
            "Give them priority in your next registration.")
    elif due:
        add("Low", "Behind the study-plan chart", "Not yet completed: " + ", ".join(sorted(due)), "Include them in upcoming semesters.")
    if registration:
        usual = kb.rules["planning"]["load"][term]
        load = kb.credits(registration)
        if load > usual:
            add("Medium", "Load above the chart's usual semester",
                f"{load} credits selected; the charts show up to {usual}. The official registration limit is not recorded.",
                "Confirm the limit with your academic advisor.")
        for c in registration:
            res = ev.check(c)
            if not res["allowed"]:
                add("High", f"Not allowed to register: {kb.label(c)}", " ".join(res["reasons"]), "Remove it, or confirm with your advisor.")
            else:
                missing = [d for d in res["register_with"] if d not in registration]
                if missing:
                    add("High", f"Corequisite missing for {c}", "Must be taken with " + ", ".join(missing), "Add the corequisite.")
    g = progress(kb, student)
    min_gpa, gpa = kb.rules["graduation"].get("min_gpa"), student.get("gpa")
    if min_gpa is not None and gpa is not None and gpa < min_gpa:
        add("High", "GPA below graduation requirement", f"GPA {gpa} is below {min_gpa}.", "Discuss an improvement plan with your advisor.")
    if min_gpa is not None and gpa is None:
        add("Low", "GPA not provided", "The graduation GPA requirement cannot be checked.", "Add your GPA to your profile.")
    if not g["chart_complete"]:
        add("Low", "Graduation requirements incomplete", "; ".join(g["blockers"]) + ".", "Use the semester planner.")
    return sorted(risks, key=lambda r: ORDER[r["level"]])
