import copy, pytest
from src.modules.semester_planner import plan_semester, project
from src.modules.what_if_simulator import simulate
from src.modules.course_eligibility import Evaluation

def new(program):
    return {"student_id": "t", "program": program, "semester": 1, "completed": [], "failed": [], "gpa": None}

@pytest.mark.parametrize("term", ["Fall", "Spring"])
def test_plans_respect_rules(kb, students, term):
    for s in students.values():
        p = plan_semester(kb, s, term)
        codes = [c["code"] for c in p["courses"]]
        assert p["credits"] <= 18 and p["credits"] == kb.credits(codes)
        assert set(codes) <= set(Evaluation(kb, s).eligible) and "TRAINING" not in codes

@pytest.mark.parametrize("program", ["AI", "CS", "IS"])
def test_new_student_follows_the_chart(kb, program):
    first = plan_semester(kb, new(program))
    assert sorted(c["code"] for c in first["courses"]) == sorted(kb.plans[program]["semesters"][0])
    out = project(kb, new(program))
    done = set()
    for sem in out["semesters"]:
        codes = {c["code"] for c in sem["courses"]}
        for c in codes:
            assert set(kb.requires(c, program)) <= done
            assert kb.min_credits(c, program) <= kb.credits(done)
        done |= codes
    assert out["complete"] and len(out["semesters"]) == 8 and kb.credits(done) == 141 and out["separate"] == ["TRAINING"]

def test_load_preference(kb):
    assert plan_semester(kb, new("AI"), "Fall", 9)["credits"] <= 9

def test_what_if(kb, students):
    s = students["90000002"]
    before = copy.deepcopy(s)
    r = simulate(kb, s, "fail", "AI.201")
    assert s == before and "AI.414" in r["affected"] and r["delay"] >= 0
    p = simulate(kb, s, "pass", "AI.201")
    assert "AI.301" in p["newly_eligible"] and p["delay"] == 0
    assert "AI.201" not in [c["code"] for c in simulate(kb, s, "postpone", "AI.201")["alternative"]["semesters"][0]["courses"]]

def test_what_if_failing_completed_course_blocks(kb, students):
    r = simulate(kb, students["90000002"], "fail", "CS.212")
    assert "AI.201" in r["newly_blocked"] and r["credits_after"] < r["credits_before"]

def test_what_if_rejects_impossible(kb, students):
    for args in [("pass", "AI.466"), ("postpone", "CS.101"), ("fail", "IS.401")]:
        with pytest.raises(ValueError):
            simulate(kb, students["90000002"], *args)
