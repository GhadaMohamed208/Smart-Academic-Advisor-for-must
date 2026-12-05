from ..core.rule_engine import ENGINE, build_facts
from ..core.explanation_engine import chain

def check_record(kb, student):
    """Problems in a student record. Unknown data is reported, never ignored."""
    problems = []
    if student.get("program") not in kb.programs:
        problems.append(f"Unknown or missing program: {student.get('program')!r}")
        return problems
    done = set(student.get("completed", []))
    for c in sorted(done | set(student.get("failed", []))):
        if c not in kb.courses:
            problems.append(f"Unknown course code in record: {c}")
    for c in sorted(done & set(student.get("failed", []))):
        problems.append(f"{c} is listed as both completed and failed; it is treated as completed")
    for c in sorted(done):
        for p in kb.requires(c, student["program"]):
            if p not in done:
                problems.append(f"{c} is marked completed but its prerequisite {p} is not; please verify the record")
    gpa = student.get("gpa")
    if gpa is not None and not 0 <= gpa <= 4:
        problems.append("GPA must be between 0 and 4")
    if student.get("semester", 0) < 1:
        problems.append("Current semester must be 1 or higher")
    return problems

class Evaluation:
    """One forward-chaining run for one student."""
    def __init__(self, kb, student):
        if student.get("program") not in kb.programs:
            raise ValueError(f"Cannot evaluate: unknown program {student.get('program')!r}")
        self.kb, self.student = kb, student
        self.initial = build_facts(kb, student)
        self.facts, self.derivations, self.trace = ENGINE.forward(self.initial)
        self.eligible = sorted(f[1] for f in self.facts.get("eligible", {}))
        self.recommendations = {f[1]: f[2] for f in self.facts.get("recommend", {})}

    def check(self, code):
        kb, program = self.kb, self.student["program"]
        done = set(self.student.get("completed", []))
        out = {"course": code, "allowed": False, "reasons": [], "completed_prerequisites": [],
               "missing_prerequisites": [], "register_with": [], "unlocks": [], "steps": []}
        if code not in kb.courses:
            out["reasons"].append("This course code is not in the knowledge base. Please ask your academic advisor.")
            return out
        out["completed_prerequisites"] = [p for p in kb.requires(code, program) if p in done]
        out["missing_prerequisites"] = sorted(f[2] for f in self.facts.get("missing_prereq", {}) if f[1] == code)
        if code not in kb.program_courses(program):
            out["reasons"].append(f"The course is not part of the {program} program requirements.")
            return out
        out["unlocks"] = kb.dependents(program, code)
        if code in done:
            out["reasons"].append("You have already completed this course.")
            return out
        if code in kb.unknown_conditions():
            out["reasons"].append("Eligibility cannot be determined: its conditions are not in the curriculum charts. Please ask your academic advisor.")
            return out
        out["allowed"] = ("eligible", code) in self.facts.get("eligible", {})
        if out["allowed"]:
            out["register_with"] = [d for d in kb.coreqs(code, program) if d not in done]
            met = out["completed_prerequisites"]
            out["reasons"].append("All prerequisites are completed: " + ", ".join(met) if met else "The curriculum chart shows no prerequisite for this course.")
            out["reasons"].append(f"The chart places it in semester {kb.chart_semester(program, code, done)}.")
            if out["register_with"]:
                out["reasons"].append("Register together with: " + ", ".join(out["register_with"]))
            out["steps"] = chain(self.derivations, ("eligible", code))
            if code in self.recommendations:
                out["steps"] = chain(self.derivations, ("recommend", code, self.recommendations[code]))
        else:
            out["reasons"] += [f"Missing prerequisite: {kb.label(p)}" for p in out["missing_prerequisites"]]
            for f in self.facts.get("missing_credits", {}):
                if f[1] == code:
                    out["reasons"].append(f"Requires {f[2]} completed credits; you have {kb.credits(done)}.")
            out["reasons"] += [f"Corequisite {kb.label(f[2])} cannot be taken yet." for f in self.facts.get("coreq_unmet", {}) if f[1] == code]
            out["steps"] = chain(self.derivations, ("blocked", code))
        return out

    def proof(self, code):
        """Backward-chaining proof of eligibility, or None."""
        found = next(ENGINE.prove(("eligible", code), self.initial), None)
        return found[1] if found else None
