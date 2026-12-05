"""Structured knowledge base built from the shared JSON data."""
from functools import cached_property
from ..services.data_loader import load_raw, DataError
from ..services.validation import validate

class KnowledgeBase:
    def __init__(self, raw):
        errors, self.warnings = validate(raw)
        if errors:
            raise DataError("Knowledge base is invalid:\n- " + "\n- ".join(errors))
        self.raw = raw
        self.status = raw["courses"]["meta"]["status"]
        self.courses = {c["code"]: c for c in raw["courses"]["courses"]}
        self.programs = {p["id"]: p for p in raw["programs"]["programs"]}
        self.prereqs = {(i["program"], i["course"]): i for i in raw["prerequisites"]["prerequisites"]}
        self.requirements = {r["program"]: r for r in raw["graduation_requirements"]["requirements"]}
        self.rules = raw["academic_rules"]
        self.plans = {p["program"]: p for p in raw["study_plans"]["plans"]}
        self.questions = raw["advisor_heuristics"]["questions"]

    @classmethod
    def load(cls, data_dir=None):
        return cls(load_raw(data_dir) if data_dir else load_raw())

    # Prerequisites are program-specific: each chart is followed as drawn.
    def requires(self, code, program):
        return self.prereqs.get((program, code), {}).get("requires", [])

    def coreqs(self, code, program):
        return self.prereqs.get((program, code), {}).get("corequisites", [])

    def min_credits(self, code, program):
        return self.prereqs.get((program, code), {}).get("min_completed_credits", 0)

    def categories(self, program):
        return self.requirements[program]["categories"]

    def program_courses(self, program):
        return [c for cat in self.categories(program) for c in cat["courses"]]

    def mandatory(self, program):
        return {c for cat in self.categories(program) if cat["type"] == "mandatory" for c in cat["courses"]}

    def category_of(self, program, code):
        return next((cat for cat in self.categories(program) if code in cat["courses"]), None)

    def credits(self, codes):
        """Sum of known credit hours; unknown values add nothing."""
        return sum(self.courses[c]["credits"] or 0 for c in set(codes) if c in self.courses)

    def dependents(self, program, code):
        return sorted(d for d in self.program_courses(program) if code in self.requires(d, program))

    def descendants(self, program, code):
        seen, todo = set(), [code]
        while todo:
            for d in self.dependents(program, todo.pop()):
                if d not in seen:
                    seen.add(d)
                    todo.append(d)
        return seen

    def chain_height(self, program, code):
        return max((1 + self.chain_height(program, d) for d in self.dependents(program, code)), default=0)

    def chart_semester(self, program, code, completed=()):
        """Semester in the chart. Electives: semester of the next unfilled slot of their category."""
        plan = self.plans[program]
        cat = self.category_of(program, code)
        if cat["type"] == "mandatory":
            return next((n for n, sem in enumerate(plan["semesters"], 1) if code in sem), None)
        slots = sorted(s["semester"] for s in plan["slots"] if s["category"] == cat["id"] for _ in range(s["count"]))
        return slots[min(len(set(cat["courses"]) & set(completed)), len(slots) - 1)]

    def unknown_conditions(self):
        return set(self.rules.get("unknown_conditions", []))

    def label(self, code):
        c = self.courses.get(code)
        return f"{code} {c['name']}" if c and c.get("name") else code
