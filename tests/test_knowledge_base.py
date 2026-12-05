import shutil, pytest
from src.services.validation import validate
from src.services.data_loader import DATA_DIR, DataError, load_raw
from src.services import knowledge_admin as ka
from src.services.prolog_export import render
from src.core.knowledge_base import KnowledgeBase

def test_valid(raw, kb):
    assert validate(raw)[0] == [] and kb.status == "CHART-EXTRACTED"

def test_complete_catalog(kb):
    assert len(kb.courses) == 99  # 98 course codes + Training
    for code in ("AI.342", "CS.231", "IS.220", "UWEB101", "ECE202", "IS.471"):
        assert code in kb.courses

def test_chart_structure(kb):
    for p in kb.programs:
        cats = {c["id"]: c for c in kb.categories(p)}
        assert [cats[k]["required_courses"] for k in ("UE", "OC", "EC")] == [3, 3, 4]
        sems = kb.plans[p]["semesters"]
        assert len(sems) == 8
        slots = {s: 0 for s in range(1, 9)}
        for slot in kb.plans[p]["slots"]:
            slots[slot["semester"]] += slot["count"] * (2 if slot["category"] in ("UE", "OC") else 3)
        loads = [kb.credits(sems[i]) + slots[i + 1] for i in range(8)]
        assert loads == [18] * 7 + [15] and sum(loads) == 141

def test_selected_arrows(kb):
    assert kb.requires("AI.342", "AI") == ["AI.201"]
    assert kb.requires("AI.342", "IS") == ["AI.201", "CS.212"]
    assert kb.requires("CS.411", "CS") == ["CS.211", "CS.251"]
    assert kb.requires("AI.466", "AI") == ["MATH301", "AI.201"]
    assert kb.min_credits("IS.471", "IS") == kb.min_credits("AI.465", "AI") == 98

def test_unknowns_not_invented(kb):
    assert kb.requirements["AI"]["total_credits"] == 140
    assert kb.requirements["CS"]["total_credits"] is None and kb.requirements["IS"]["total_credits"] is None
    assert kb.rules["graduation"]["min_gpa"] is None and kb.courses["TRAINING"]["credits"] is None
    assert all(not c["name"] for c in kb.courses.values())
    assert any("require confirmation" in w for w in kb.warnings)

def test_duplicate_code(raw):
    raw["courses"]["courses"].append(dict(raw["courses"]["courses"][0]))
    assert any("Duplicate" in e for e in validate(raw)[0])

def test_cycle(raw):
    bad = ka.set_prerequisites(raw, "AI", "CS.102", ["CS.212"], [], 0)
    assert any("circular" in e for e in validate(bad)[0])

def test_unknown_reference(raw):
    assert any("unknown course" in e for e in validate(ka.set_prerequisites(raw, "AI", "CS.103", ["NOPE"], [], 0))[0])

@pytest.mark.parametrize("credits", [0, -1, "3", 2.5])
def test_bad_credits(raw, credits):
    raw["courses"]["courses"][0]["credits"] = credits
    assert validate(raw)[0]

def test_unreachable_total(raw):
    raw["graduation_requirements"]["requirements"][0]["total_credits"] = 200
    with pytest.raises(DataError):
        KnowledgeBase(raw)

def test_missing_file(tmp_path):
    with pytest.raises(DataError):
        load_raw(tmp_path)

def test_generated_prolog_is_current(raw):
    from src.services.data_loader import ROOT
    assert (ROOT / "prolog" / "knowledge_base.pl").read_text() == render(raw)

def test_publish_is_traceable_and_validated(tmp_path, raw):
    shutil.copytree(DATA_DIR, tmp_path / "d")
    d = tmp_path / "d"
    new = ka.set_graduation_rules(raw, {"CS": 141}, 2.0, {"Fall": 18, "Spring": 18})
    with pytest.raises(ValueError):
        ka.publish(new, "", "", d)
    assert ka.publish(new, "tester", "unit test", d, tmp_path / "kb.pl") == ["graduation_requirements", "academic_rules"]
    assert (d / "change_log.json").exists() and list((d / "history").glob("*/academic_rules.json"))
    assert "total_credits('CS', 141)." in (tmp_path / "kb.pl").read_text()
    with pytest.raises(ValueError):
        ka.publish(ka.set_prerequisites(new, "CS", "CS.103", ["NOPE"], [], 0), "t", "r", d)

def test_editing_course_keeps_sources(raw):
    new = ka.upsert_course(raw, "AI.303", "", 2, [], "")
    c = next(c for c in new["courses"]["courses"] if c["code"] == "AI.303")
    assert c["credits"] == 2 and c["sources"] == ["AI"] and c["credits_status"] == "confirmed"
