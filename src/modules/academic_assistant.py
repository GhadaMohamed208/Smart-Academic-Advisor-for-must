"""Question answering over the knowledge base. Intent rules + retrieval; no text generation."""
import re
from .course_eligibility import Evaluation
from .graduation_tracker import progress
from .semester_planner import plan_semester

UNKNOWN = "That information is not available in the knowledge base. Please ask your academic advisor."
ALIASES = {"AI": r"\bai\b|artificial intelligence", "CS": r"\bcs\b|computer science", "IS": r"\bIS\b|(?i:information systems)"}

def find_courses(kb, q):
    """Course codes in any spelling: AI.342, ai342, AI 342."""
    found = []
    for m in re.finditer(r"(?<![A-Za-z])([A-Za-z]{2,6})[ .\-]?(\d{3})(?!\d)", q):
        letters, number = m.group(1).upper(), m.group(2)
        for code in (letters + number, f"{letters}.{number}"):
            if code in kb.courses and code not in found:
                found.append(code)
    if re.search(r"\btraining\b", q, re.I):
        found.append("TRAINING")
    return found

def find_programs(q):
    out = []
    for pid, pat in ALIASES.items():
        flags = 0 if pid == "IS" else re.I
        if re.search(pat, q, flags):
            out.append(pid)
    return out

def answer(kb, question, student=None, term="Fall"):
    q = question.strip()
    low = q.lower()
    reply = lambda text, src: {"answer": text, "source": src, "found": True}
    unknown = {"answer": UNKNOWN, "source": None, "found": False}
    if not q:
        return unknown
    # Policies the knowledge base does not hold must never be guessed.
    if re.search(r"tuition|fees?\b|scholarship|attendance|probation|dismiss|withdraw|transfer|exam date|schedule of exams", low):
        return unknown
    courses = find_courses(kb, q)
    programs = find_programs(re.sub(r"(?i)(?<![a-z])(ai|cs|is)[ .\-]?\d{3}", " ", q))
    needs_profile = {"answer": "Please select a student profile first.", "source": None, "found": False}
    if re.search(r"why.*(not|can't|cannot)|am i eligible|can i (take|register for)\b", low) and courses:
        if not student:
            return needs_profile
        r = Evaluation(kb, student).check(courses[0])
        verdict = "You are eligible for" if r["allowed"] else "You are not eligible for"
        return reply(f"{verdict} {kb.label(courses[0])}. " + " ".join(r["reasons"]), "Inference engine: eligibility rules")
    if re.search(r"prerequisite|pre-requisite|require(s|d)? before|need before", low):
        if not courses:
            return unknown
        parts = []
        for c in courses:
            if c in kb.unknown_conditions():
                return unknown
            ids = [p for p in (programs or ([student["program"]] if student else list(kb.programs))) if c in kb.program_courses(p)]
            if not ids:
                ids = [p for p in kb.programs if c in kb.program_courses(p)]
            for pid in ids:
                pre = kb.requires(c, pid)
                t = f"{kb.label(c)} ({pid}): prerequisites: {', '.join(pre) if pre else 'none shown in the chart'}."
                if kb.min_credits(c, pid):
                    t += f" Minimum completed credits: {kb.min_credits(c, pid)}."
                parts.append(t)
        return reply("\n".join(parts), "MUST curriculum charts (prerequisite arrows)")
    if re.search(r"remaining|left|how many.*(i|my)\b", low) and re.search(r"credit|hour|course", low):
        if not student:
            return needs_profile
        g = progress(kb, student)
        head = (f"You have {g['remaining']} of {g['total']} credit hours remaining ({g['percent']}% complete)." if g["total"]
                else f"You have {g['counted']} credit hours counted. The total required for {student['program']} is not recorded, so the remainder cannot be stated.")
        return reply(head + f" Chart requirements completed: {g['items_done']} of {g['items_total']}. "
                     f"Remaining required courses: {', '.join(g['remaining_mandatory']) or 'none'}. Elective choices still needed: "
                     + ", ".join(f"{k} {v}" for k, v in g["elective_remaining"].items()) + ".", "Inference engine: graduation rules")
    if re.search(r"(can|should) i (register|take)|next semester|recommend", low):
        if not student:
            return needs_profile
        p = plan_semester(kb, student, term)
        ev = Evaluation(kb, student)
        return reply(f"Eligible courses: {', '.join(ev.eligible) or 'none'}.\nSuggested {term} plan ({p['credits']} credits): "
                     f"{', '.join(c['code'] for c in p['courses']) or 'none'}. " + " ".join(p["notes"]),
                     "Inference engine: eligibility and planning rules")
    if re.search(r"difference|compare|versus|\bvs\b", low):
        ids = programs if len(programs) >= 2 else list(kb.programs)
        parts = []
        for pid in ids:
            core = lambda x: set(kb.categories(x)[0]["courses"])
            only = sorted(core(pid) - set().union(*(core(o) for o in ids if o != pid)))
            total = kb.requirements[pid]["total_credits"]
            parts.append(f"{kb.programs[pid]['name']} (total credits: {total or 'not recorded'}). "
                         f"Core courses not in the other compared programs' core: {', '.join(only) or 'none'}.")
        return reply("\n\n".join(parts), "MUST curriculum charts")
    if re.search(r"graduat|degree requirement", low):
        ids = programs or ([student["program"]] if student else [])
        if not ids:
            return {"answer": "Which program: AI, CS or IS?", "source": None, "found": False}
        parts = []
        for pid in ids:
            total = kb.requirements[pid]["total_credits"]
            lines = [f"{kb.programs[pid]['name']}: total credit hours: {total or 'not recorded, please confirm with the faculty'}."]
            for cat in kb.categories(pid):
                if cat["type"] == "elective":
                    lines.append(f"- {cat['name']}: choose {cat['required_courses']} from {', '.join(cat['courses'])}")
                else:
                    lines.append(f"- {cat['name']}: {', '.join(cat['courses'])}")
            gpa = kb.rules["graduation"].get("min_gpa")
            lines.append(f"- Minimum GPA: {gpa if gpa is not None else 'not recorded'}")
            parts.append("\n".join(lines))
        return reply("\n".join(parts), "MUST curriculum charts")
    if re.search(r"max|maximum|limit|minimum load|how many credits can", low) and re.search(r"credit|load|register|hour", low):
        return unknown
    if courses and re.search(r"what is|about|describe|credit|tell me|semester", low):
        c = kb.courses[courses[0]]
        where = ", ".join(f"{p} semester {kb.chart_semester(p, c['code'])} ({kb.category_of(p, c['code'])['name']})" for p in c["sources"])
        hours = "not recorded" if c["credits"] is None else f"{c['credits']}" + (" (provisional)" if c["credits_status"] == "provisional" else "")
        return reply(f"{kb.label(c['code'])}: credit hours: {hours}. Appears in: {where}. "
                     + ("" if c["name"] else "The official course name was not supplied."), "MUST curriculum charts and supplied credit rules")
    return unknown
