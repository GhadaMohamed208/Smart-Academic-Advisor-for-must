def progress(kb, student):
    """Progress against the chart requirements. Unknown official values are reported, never assumed."""
    program, done = student["program"], set(student.get("completed", []))
    cats = []
    for cat in kb.categories(program):
        got = sorted(done & set(cat["courses"]))
        if cat["type"] == "mandatory":
            need = len(cat["courses"])
            used = got
            required = kb.credits(cat["courses"])
            counted = kb.credits(used)
        else:
            need = cat["required_courses"]
            used = sorted(got, key=lambda c: (-(kb.courses[c]["credits"] or 0), c))[:need]
            nominal = max(kb.courses[c]["credits"] or 0 for c in cat["courses"])
            counted = kb.credits(used)
            required = counted + (need - len(used)) * nominal
        cats.append({"id": cat["id"], "name": cat["name"], "type": cat["type"], "required": required,
                     "counted": counted, "items_required": need, "items_done": len(used),
                     "surplus": kb.credits(got) - counted, "completed": got,
                     "remaining": sorted(set(cat["courses"]) - done) if len(used) < need else []})
    total = kb.requirements[program]["total_credits"]
    chart_sum = sum(c["counted"] for c in cats)
    counted = chart_sum if total is None else min(chart_sum, total)
    items_done = sum(c["items_done"] for c in cats)
    items_total = sum(c["items_required"] for c in cats)
    blockers = [f"{c['name']}: {c['items_required'] - c['items_done']} still to complete" for c in cats if c["items_done"] < c["items_required"]]
    if total is not None and counted < total:
        blockers.append(f"{total - counted} credit hours short of {total}")
    chart_complete = not blockers
    to_confirm = []
    if total is None:
        to_confirm.append(f"Total graduation credit hours for {program} are not recorded")
    min_gpa, gpa = kb.rules["graduation"].get("min_gpa"), student.get("gpa")
    if min_gpa is None:
        to_confirm.append("The minimum graduation GPA is not recorded")
    elif gpa is None:
        blockers.append(f"GPA not provided, so the minimum GPA of {min_gpa} cannot be confirmed")
    elif gpa < min_gpa:
        blockers.append(f"GPA {gpa} is below the required {min_gpa}")
    return {"total": total, "counted": counted, "remaining": None if total is None else total - counted,
            "percent": None if total is None else round(100 * counted / total, 1),
            "items_done": items_done, "items_total": items_total, "items_percent": round(100 * items_done / items_total, 1),
            "categories": cats, "chart_complete": chart_complete, "to_confirm": to_confirm,
            "remaining_mandatory": sorted(c for k in cats if k["type"] == "mandatory" for c in k["remaining"]),
            "elective_remaining": {k["id"]: k["items_required"] - k["items_done"] for k in cats if k["type"] == "elective"},
            "ready": not blockers and not to_confirm, "blockers": blockers}
