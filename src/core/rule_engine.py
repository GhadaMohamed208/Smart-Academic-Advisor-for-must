"""The academic rule base, mirrored one-for-one by prolog/*.pl."""
from .inference_engine import Rule, InferenceEngine

RULES = [
    Rule("R1-missing-prerequisite", (("prerequisite", "?c", "?p"), ("not", ("completed", "?p"))),
         ("missing_prereq", "?c", "?p"), "A required prerequisite has not been completed.", 1),
    Rule("R2-missing-credits", (("min_credits", "?c", "?n"), ("earned_credits", "?h"),
         ("test", "{h} completed credits is below the required {n}", lambda b: b["?h"] < b["?n"])),
         ("missing_credits", "?c", "?n"), "Not enough completed credit hours.", 1),
    Rule("R3-blocked-by-prerequisite", (("missing_prereq", "?c", "?p"),),
         ("prereq_blocked", "?c"), "A missing prerequisite blocks the course.", 2),
    Rule("R4-blocked-by-credits", (("missing_credits", "?c", "?n"),),
         ("prereq_blocked", "?c"), "The credit threshold blocks the course.", 2),
    Rule("R5-corequisite-unavailable", (("corequisite", "?c", "?d"), ("not", ("completed", "?d")), ("prereq_blocked", "?d")),
         ("coreq_unmet", "?c", "?d"), "A corequisite cannot be taken yet.", 3),
    Rule("R6-blocked", (("prereq_blocked", "?c"),), ("blocked", "?c"), "The course is blocked.", 4),
    Rule("R7-blocked-by-corequisite", (("coreq_unmet", "?c", "?d"),), ("blocked", "?c"), "The course is blocked by a corequisite.", 4),
    Rule("R8-eligible", (("program_course", "?c"), ("not", ("completed", "?c")), ("not", ("blocked", "?c")), ("not", ("conditions_unknown", "?c"))),
         ("eligible", "?c"), "It belongs to the program, is not yet completed and nothing blocks it.", 5),
    Rule("R9-retake-failed", (("eligible", "?c"), ("failed", "?c"), ("required_now", "?c")),
         ("recommend", "?c", "retake_failed"), "A failed course that is still required should be retaken first.", 6, 40, True),
    Rule("R10-mandatory-unlocks", (("eligible", "?c"), ("mandatory", "?c"), ("unlocks", "?c", "?d")),
         ("recommend", "?c", "mandatory_unlocks"), "A mandatory course that unlocks later courses.", 6, 30, True),
    Rule("R11-mandatory", (("eligible", "?c"), ("mandatory", "?c")),
         ("recommend", "?c", "mandatory"), "A remaining mandatory course.", 6, 20, True),
    Rule("R12-elective-needed", (("eligible", "?c"), ("elective_needed", "?c")),
         ("recommend", "?c", "elective_needed"), "Elective credits are still required and this course counts.", 6, 10, True),
]
ENGINE = InferenceEngine(RULES)

def elective_shortfall(kb, program, completed):
    """{category id: number of courses still needed}."""
    return {c["id"]: max(0, c["required_courses"] - len(set(c["courses"]) & completed))
            for c in kb.categories(program) if c["type"] == "elective"}

def build_facts(kb, student):
    program, done = student["program"], set(student.get("completed", []))
    facts = [("completed", c) for c in sorted(done)]
    facts += [("failed", c) for c in sorted(set(student.get("failed", [])))]
    facts.append(("earned_credits", kb.credits(done)))
    short = elective_shortfall(kb, program, done)
    needed = {c for cat in kb.categories(program) if short.get(cat["id"], 0) > 0 for c in cat["courses"]}
    mandatory = kb.mandatory(program)
    for c in kb.program_courses(program):
        facts += [("prerequisite", c, p) for p in kb.requires(c, program)]
        facts += [("corequisite", c, d) for d in kb.coreqs(c, program)]
        if kb.min_credits(c, program):
            facts.append(("min_credits", c, kb.min_credits(c, program)))
        facts.append(("program_course", c))
        if c in kb.unknown_conditions():
            facts.append(("conditions_unknown", c))
        if c in mandatory:
            facts.append(("mandatory", c))
        if c in needed:
            facts.append(("elective_needed", c))
        if c in mandatory or c in needed:
            facts.append(("required_now", c))
        facts += [("unlocks", c, d) for d in kb.dependents(program, c)]
    return facts
