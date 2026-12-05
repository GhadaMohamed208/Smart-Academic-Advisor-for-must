"""Builds data/*.json from the transcription of the three MUST curriculum charts.
Re-running OVERWRITES the knowledge files (including later admin edits)."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
META = {"status": "CHART-EXTRACTED", "version": "1.0",
        "notice": "Transcribed from the three MUST curriculum charts; credit hours follow rules supplied by the project team. Pending faculty verification."}
SOURCE = {"AI": "Artificial Intelligence Major chart (IMG_5784.jpeg)",
          "IS": "Information Systems Major chart (1796477640739_image.jpeg)",
          "CS": "Computer Science Major chart (1796477728304_image.jpeg)"}
W = str.split
FIRST = "MATH101 PHY101 UCOMP101 CS.101 CS.102 UENGL101 UARAB101"
SECOND = "MATH102 CS.103 IS.101 PHY102"
SEMS = {
 "AI": [FIRST, SECOND, "CS.212 CS.211 MATH251 ECE202", "AI.201 CS.231 IS.220 MATH241 CS.251 AI.230",
        "MATH301 AI.301 AI.342 IS.311 CS.351 AI.331", "AI.343 CS.383 CS.341 CS.381 AI.332",
        "AI.414 CS.498 AI.401 AI.461", "AI.466 AI.483 AI.462 CS.499"],
 "IS": [FIRST, SECOND, "CS.212 MATH251 CS.211 ECE202", "CS.231 AI.201 IS.220 MATH241 CS.251 AI.230",
        "MATH301 AI.342 IS.311 IS.301 CS.351", "IS.322 CS.341 IS.341 IS.321 CS.381",
        "IS.421 IS.498 IS.401 IS.402 IS.467", "IS.431 IS.432 IS.499 IS.466"],
 "CS": [FIRST, SECOND, "CS.212 MATH251 CS.211 ECE202", "AI.201 CS.231 MATH241 IS.220 CS.251 AI.230",
        "MATH301 CS.302 IS.311 CS.321 CS.351", "AI.343 CS.383 CS.341 IS.341 CS.381",
        "AI.414 CS.401 CS.498 CS.411 CS.482", "CS.481 CS.499 CS.452 CS.484"]}
EC_SLOTS = {"AI": [6, 7, 7, 8], "IS": [5, 6, 7, 8], "CS": [5, 6, 7, 8]}
UE = "UCOMM101 UHUMN101 UHUMN102 UPRO101 UPL101 UFA101 UCNI101"
OC = "UMART101 UEGY101 UPA101 ULM101 UPES101 UCC101 UWEB101"
# "TARGET<PREREQ,PREREQ" ; 98CH = 98 completed credit hours
COMMON = "MATH102<MATH101 CS.212<CS.102 CS.103<CS.102 CS.211<CS.102 ECE202<PHY102 MATH301<MATH102 CS.251<ECE202 AI.230<ECE202 AI.201<CS.212 CS.231<CS.212 IS.220<CS.212 IS.311<IS.220 CS.341<IS.311,CS.103 CS.351<CS.251 CS.381<CS.251 "
PRE = {
 "AI": COMMON + "AI.301<AI.201 AI.342<AI.201 AI.331<AI.230 AI.343<AI.201,MATH301 CS.383<MATH301,CS.212 AI.332<AI.331 AI.414<AI.201,CS.231 AI.461<AI.230 AI.466<MATH301,AI.201 AI.483<CS.383,AI.201 AI.462<AI.201 CS.499<CS.498",
 "IS": COMMON + "AI.342<AI.201,CS.212 IS.341<CS.103 IS.322<AI.201,MATH301 IS.321<MATH241 IS.421<IS.322 IS.402<IS.301 IS.431<MATH301,CS.231 IS.432<IS.322 IS.499<IS.498 IS.466<CS.351",
 "CS": COMMON + "CS.302<CS.212,MATH241 CS.321<MATH251,CS.211 IS.341<CS.103 AI.343<AI.201,MATH301 CS.383<MATH301,CS.212 AI.414<AI.201,CS.231 CS.411<CS.211,CS.251 CS.482<CS.381 CS.481<CS.231,CS.383 CS.499<CS.498 CS.452<CS.381 CS.484<CS.351"}
EC = {
 "AI": "CS.371<MATH241,CS.102 AI.303<AI.201 AI.352<AI.301,AI.230 AI.402<AI.301,CS.231 AI.412<AI.301 AI.441<AI.301 AI.442<AI.201 AI.445<AI.331 AI.446<AI.331 AI.449<AI.301 AI.464<AI.343 AI.465<MATH301,98CH",
 "IS": "CS.371<MATH241,CS.102 CS.312<CS.103 CS.441<CS.341 CS.442<CS.341 CS.482<CS.381 CS.484<CS.351 IS.343<IS.220 IS.361<CS.103 IS.411<IS.322 IS.413<IS.220 IS.462<IS.322 IS.471<98CH",
 "CS": "CS.311<CS.251 CS.312<CS.103 CS.371<MATH241,CS.102 CS.441<CS.341 CS.442<CS.341 CS.451<CS.351 IS.321<MATH241 IS.322<MATH301,AI.201 IS.431<MATH301,CS.231 AI.483<CS.383,AI.201 AI.464<AI.343"}

def credit(code):
    if code == "TRAINING":
        return None, "unknown", "Not given by the charts or the supplied rules"
    for prefix, hours, basis in [("UENGL", 2, "English course"), ("UARAB", 2, "Arabic course"), ("UCOMP", 2, "Computer Skills"),
                                 ("U", 2, "U-prefixed university course (generally 2)"), ("MATH", 3, "Mathematics"), ("PHY", 3, "Physics"),
                                 ("CS.", 3, "Computer Science (generally 3)"), ("AI.", 3, "Artificial Intelligence"),
                                 ("IS.", 3, "Information Systems"), ("ECE", 3, "ECE / embedded")]:
        if code.startswith(prefix):
            return hours, "rule", basis
    raise ValueError(code)

def parse(text):
    return {t.split("<")[0]: t.split("<")[1].split(",") for t in text.split()}

def main():
    courses, prereqs, reqs, plans = {}, [], [], []
    for p in ("AI", "CS", "IS"):
        core = [c for s in SEMS[p] for c in W(s)]
        ec = parse(EC[p])
        rules = {**parse(PRE[p]), **ec}
        for c in core + W(UE) + W(OC) + list(ec) + ["TRAINING"]:
            hours, status, basis = credit(c)
            item = courses.setdefault(c, {"code": c, "name": "", "credits": hours, "credits_status": status,
                                          "credit_basis": basis, "offered": None, "description": "", "sources": []})
            if p not in item["sources"]:
                item["sources"].append(p)
            if c in ec and c not in core:
                item["credits_status"] = "provisional"
        for target, needed in rules.items():
            prereqs.append({"program": p, "course": target, "requires": [n for n in needed if n != "98CH"], "corequisites": [],
                            "min_completed_credits": 98 if "98CH" in needed else 0, "source": SOURCE[p]})
        reqs.append({"program": p, "total_credits": 140 if p == "AI" else None,
                     "total_source": "Stated by the project team" if p == "AI" else "Not supplied",
                     "categories": [
                         {"id": "core", "name": "Core courses", "type": "mandatory", "courses": core},
                         {"id": "UE", "name": "University Electives (UE)", "type": "elective", "required_courses": 3, "courses": W(UE)},
                         {"id": "OC", "name": "Optional Courses (OC)", "type": "elective", "required_courses": 3, "courses": W(OC)},
                         {"id": "EC", "name": "Elective Courses (EC)", "type": "elective", "required_courses": 4, "courses": list(ec)},
                         {"id": "training", "name": "Training", "type": "mandatory", "courses": ["TRAINING"]}]})
        semesters = [W(s) for s in SEMS[p]]
        semesters[7].append("TRAINING")
        slots = [{"semester": 2, "category": "UE", "count": 3}, {"semester": 3, "category": "OC", "count": 3}]
        slots += [{"semester": n, "category": "EC", "count": EC_SLOTS[p].count(n)} for n in sorted(set(EC_SLOTS[p]))]
        plans.append({"program": p, "source": SOURCE[p], "semesters": semesters, "slots": slots})

    def dump(name, body):
        (D / f"{name}.json").write_text(json.dumps({"meta": META, **body}, indent=1), encoding="utf-8")
    dump("courses", {"courses": list(courses.values())})
    dump("prerequisites", {"prerequisites": prereqs})
    names = {"AI": "Artificial Intelligence", "CS": "Computer Science", "IS": "Information Systems"}
    dump("programs", {"programs": [{"id": p, "name": n, "description": ""} for p, n in names.items()]})
    dump("graduation_requirements", {"requirements": reqs})
    dump("study_plans", {"plans": plans})
    dump("academic_rules", {
        "planning": {"load": {"Fall": 18, "Spring": 18}, "basis": "Usual semester load shown by the charts. NOT an official registration limit."},
        "graduation": {"min_gpa": None, "nominal_semesters": 8}, "academic_standing": None,
        "unknown_conditions": ["TRAINING"],
        "needs_confirmation": [
            "Which single elective is worth 2 credit hours. Until then every elective keeps the general value.",
            "Training: credit hours, eligibility conditions and when it may be taken.",
            "Total graduation credit hours for CS and IS.",
            "AI: the chart slots add up to 141 credits at the supplied values; 140 fits if one 3-credit elective is 2 and Training carries 0. Please confirm.",
            "Minimum GPA for graduation, official registration limits (minimum, maximum, summer) and academic standing rules.",
            "Where an arrow box lists two prerequisites, both are treated as required (not either one).",
            "AI.342: the IS chart draws arrows from AI.201 and CS.212; the AI chart only from AI.201. Each program follows its own chart.",
            "CS.498, CS.499, IS.498, IS.499 and courses without arrows may have conditions not drawn on the charts.",
            "Course names, descriptions, offering terms and corequisites were not supplied.",
            "UE and OC credit values follow the general 2-credit rule for U-prefixed courses."]})
    heur = json.loads((D / "advisor_heuristics.json").read_text())
    dump("advisor_heuristics", {"note": heur["note"], "questions": heur["questions"]})
    print(len(courses) - 1, "course codes + Training;", len(prereqs), "prerequisite records")

if __name__ == "__main__":
    main()
