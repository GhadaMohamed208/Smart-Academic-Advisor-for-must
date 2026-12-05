"""Consistency checks for the knowledge base. Errors block loading/publishing."""
from collections import Counter

def find_cycle(graph):
    state, stack = {}, []
    def visit(node):
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if nxt not in state:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None
    for n in list(graph):
        if n not in state:
            found = visit(n)
            if found:
                return found
    return None

def validate(raw):
    """Return (errors, warnings)."""
    errors, warnings = [], []
    try:
        courses = raw["courses"]["courses"]
        for code, n in Counter(c["code"] for c in courses).items():
            if n > 1:
                errors.append(f"Duplicate course code: {code}")
        cmap = {c["code"]: c for c in courses}
        for c in courses:
            h = c.get("credits")
            if h is None:
                warnings.append(f"{c['code']}: credit hours require confirmation")
            elif not isinstance(h, int) or isinstance(h, bool) or h <= 0:
                errors.append(f"{c['code']}: credit hours must be a positive whole number or unknown, got {h!r}")
            if c.get("credits_status") == "provisional":
                warnings.append(f"{c['code']}: elective credit value is provisional")
        unnamed = sum(not c.get("name") for c in courses)
        if unnamed:
            warnings.append(f"{unnamed} courses have no official name (shown by code)")
        if not any(c.get("offered") for c in courses):
            warnings.append("Course offering terms are not recorded; all plans are provisional")
        if errors:
            return errors, warnings
        programs = {p["id"] for p in raw["programs"]["programs"]}
        prereq = {}
        for item in raw["prerequisites"]["prerequisites"]:
            key = (item["program"], item["course"])
            if key in prereq:
                errors.append(f"{key[0]} {key[1]}: more than one prerequisite record")
            prereq[key] = item
            if item["program"] not in programs:
                errors.append(f"Prerequisite record for unknown program {item['program']}")
            for ref in [item["course"]] + item.get("requires", []) + item.get("corequisites", []):
                if ref not in cmap:
                    errors.append(f"Prerequisite record for {item['course']} references unknown course {ref}")
            if item["course"] in item.get("corequisites", []):
                errors.append(f"{item['course']}: course cannot be its own corequisite")
        for p in sorted(programs):
            cycle = find_cycle({c: i.get("requires", []) for (q, c), i in prereq.items() if q == p})
            if cycle:
                errors.append(f"{p}: circular prerequisite chain: " + " -> ".join(cycle))
        seen = set()
        for req in raw["graduation_requirements"]["requirements"]:
            p = req["program"]
            seen.add(p)
            if p not in programs:
                errors.append(f"Requirements reference unknown program {p}")
            listed = [c for cat in req["categories"] for c in cat["courses"]]
            for code, n in Counter(listed).items():
                if n > 1:
                    errors.append(f"{p}: {code} appears in more than one category (double counting)")
            unknown = [c for c in listed if c not in cmap]
            if unknown:
                errors.append(f"{p}: unknown course(s) {', '.join(unknown)}")
                continue
            for cat in req["categories"]:
                if cat["type"] == "elective":
                    if not 0 < cat["required_courses"] <= len(cat["courses"]):
                        errors.append(f"{p}/{cat['id']}: required number of courses is impossible for this pool")
                elif cat["type"] != "mandatory":
                    errors.append(f"{p}/{cat['id']}: unknown category type {cat['type']}")
            total = req.get("total_credits")
            if total is None:
                warnings.append(f"{p}: total graduation credit hours require confirmation")
            else:
                most = sum(sum(cmap[c]["credits"] or 0 for c in cat["courses"]) if cat["type"] == "mandatory"
                           else cat["required_courses"] * max(cmap[c]["credits"] or 0 for c in cat["courses"]) for cat in req["categories"])
                if total > most:
                    errors.append(f"{p}: total_credits {total} cannot be reached; the listed requirements give at most {most}")
                elif total != most:
                    warnings.append(f"{p}: listed requirements give {most} credits but the stated total is {total}")
            for code in listed:
                item = prereq.get((p, code), {})
                for ref in item.get("requires", []) + item.get("corequisites", []):
                    if ref not in listed:
                        errors.append(f"{p}: {code} depends on {ref}, which is not part of the program")
        for p in sorted(programs - seen):
            errors.append(f"Program {p} has no graduation requirements")
        for plan in raw["study_plans"]["plans"]:
            done = set()
            for i, sem in enumerate(plan["semesters"], 1):
                for code in sem:
                    if code not in cmap:
                        errors.append(f"Study plan {plan['program']}: unknown course {code}")
                    for ref in prereq.get((plan["program"], code), {}).get("requires", []):
                        if ref not in done:
                            warnings.append(f"Study plan {plan['program']} semester {i}: {code} is placed before prerequisite {ref}")
                done.update(sem)
        for term, load in raw["academic_rules"]["planning"]["load"].items():
            if not isinstance(load, int) or load <= 0:
                errors.append(f"{term}: planning load must be a positive whole number")
        if raw["academic_rules"]["graduation"].get("min_gpa") is None:
            warnings.append("Minimum graduation GPA requires confirmation")
        if not raw["academic_rules"].get("academic_standing"):
            warnings.append("No academic standing / probation policy is recorded; the system does not assess it")
    except (KeyError, TypeError) as exc:
        errors.append(f"Malformed knowledge file, missing or invalid field: {exc}")
    return errors, warnings
