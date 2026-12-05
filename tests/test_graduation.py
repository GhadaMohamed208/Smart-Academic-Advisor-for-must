from src.modules.graduation_tracker import progress
from src.database.db import Database
from src.modules.semester_planner import project

def rec(program, done=()):
    return {"student_id": "t", "program": program, "semester": 1, "completed": list(done), "failed": [], "gpa": 3.0}

def everything(kb, program):
    out = project(kb, rec(program))
    return [c["code"] for s in out["semesters"] for c in s["courses"]] + ["TRAINING"]

def test_ai_uses_140(kb, students):
    g = progress(kb, students["90000002"])
    assert (g["total"], g["counted"], g["remaining"]) == (140, 54, 86)
    full = progress(kb, rec("AI", everything(kb, "AI")))
    assert full["chart_complete"] and full["counted"] == 140 and not full["ready"]  # GPA rule unconfirmed

def test_training_required(kb):
    done = [c for c in everything(kb, "AI") if c != "TRAINING"]
    g = progress(kb, rec("AI", done))
    assert not g["chart_complete"] and g["remaining_mandatory"] == ["TRAINING"]

def test_unknown_totals_give_no_percentage(kb):
    g = progress(kb, rec("CS", everything(kb, "CS")))
    assert g["percent"] is None and g["remaining"] is None and g["chart_complete"] and not g["ready"]

def test_categories_not_merged_and_no_spill(kb):
    ue = "UCOMM101 UHUMN101 UHUMN102 UPRO101 UPL101".split()
    g = progress(kb, rec("AI", ue + ["UPL101"]))
    cats = {c["id"]: c for c in g["categories"]}
    assert cats["UE"]["counted"] == 6 and cats["UE"]["surplus"] == 4 and cats["OC"]["counted"] == 0 and g["counted"] == 6

def test_database_persists_resets_deletes(tmp_path, students):
    path = str(tmp_path / "a.db")
    Database(path).save(students["90000003"])
    got = Database(path).get("90000003")
    assert got["failed"] == ["CS.212"] and got["gpa"] == 1.8 and "CS.102" in got["completed"]
    Database(path).reset("90000003")
    assert Database(path).get("90000003")["completed"] == []
    Database(path).delete("90000003")
    assert Database(path).get("90000003") is None
