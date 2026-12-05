import pytest
from src.modules.course_eligibility import Evaluation, check_record
from src.modules import risk_detection, program_advisor, academic_assistant as aa

def rec(program, done=(), **kw):
    return {"student_id": "t", "program": program, "semester": 1, "completed": list(done), "failed": [], "gpa": None, **kw}

def test_arrow_means_passed(kb):
    ev = Evaluation(kb, rec("AI"))
    assert ev.check("CS.102")["allowed"] and not ev.check("CS.212")["allowed"]
    assert Evaluation(kb, rec("AI", ["CS.102"])).check("CS.212")["allowed"]
    assert not Evaluation(kb, rec("AI", failed=["CS.102"])).check("CS.212")["allowed"]

def test_all_prerequisites_needed(kb):
    r = Evaluation(kb, rec("CS", ["PHY102", "ECE202", "CS.251"])).check("CS.411")
    assert not r["allowed"] and r["missing_prerequisites"] == ["CS.211"] and r["steps"]

def test_credit_threshold(kb, students):
    r = Evaluation(kb, rec("IS")).check("IS.471")
    assert not r["allowed"] and "98" in r["reasons"][0]
    assert Evaluation(kb, students["90000004"]).check("IS.471")["allowed"]

def test_not_allowed_cases(kb, students):
    ev = Evaluation(kb, students["90000002"])
    for code in ("CS.101", "IS.401", "NOPE"):
        assert not ev.check(code)["allowed"]
    assert "cannot be determined" in ev.check("TRAINING")["reasons"][0]

def test_invalid_records(kb, students):
    with pytest.raises(ValueError):
        Evaluation(kb, {"program": "XX"})
    bad = rec("AI", ["CS.212", "ZZZ"], gpa=9)
    text = " ".join(check_record(kb, bad))
    assert "ZZZ" in text and "prerequisite" in text and "GPA" in text

def test_risks(kb, students):
    r = risk_detection.analyse(kb, students["90000003"], "Spring")
    assert "Failed course" in r[0]["issue"] and r[0]["level"] == "High"
    assert not any("GPA below" in x["issue"] for x in r)  # no GPA rule recorded
    reg = risk_detection.analyse(kb, rec("AI"), "Fall", ["CS.101", "CS.102", "MATH101", "PHY101", "IS.101", "MATH251", "MATH241", "CS.212"])
    issues = " ".join(x["issue"] for x in reg)
    assert "Load above" in issues and "Not allowed" in issues

def test_program_advisor(kb):
    base = {q["id"]: 3 for q in kb.questions}
    assert not program_advisor.recommend(kb, base)["clear"]
    out = program_advisor.recommend(kb, dict(base, databases=5, business=5, analyst_career=5))
    assert out["ranking"][0]["program"] == "IS" and out["ranking"][0]["supporting"]
    with pytest.raises(ValueError):
        program_advisor.recommend(kb, {})

@pytest.mark.parametrize("q,needle", [
    ("What are the graduation requirements for AI?", "140"),
    ("What are the graduation requirements for CS?", "not recorded"),
    ("What are the prerequisites for AI.414?", "AI.201, CS.231"),
    ("prerequisites of ai 342", "AI.201"),
    ("How many credit hours do I have remaining?", "86 of 140"),
    ("What courses can I register for next semester?", "Eligible courses"),
    ("What is the difference between AI, CS, and IS?", "Information Systems"),
    ("Why am I not eligible for AI.466?", "not eligible"),
    ("How many credit hours is MATH241?", "credit hours: 3")])
def test_assistant(kb, students, q, needle):
    r = aa.answer(kb, q, students["90000002"])
    assert r["found"] and needle in r["answer"], r["answer"]

@pytest.mark.parametrize("q", ["How much are the tuition fees?", "What is the probation policy?", "Who is the dean?",
                               "prerequisites of quantum cooking?", "What is the maximum credit load?", "prerequisites for training", ""])
def test_assistant_refuses_unknown(kb, students, q):
    assert not aa.answer(kb, q, students["90000002"])["found"]
