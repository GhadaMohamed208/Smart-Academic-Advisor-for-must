from src.core.inference_engine import InferenceEngine, Rule, unify
from src.modules.course_eligibility import Evaluation

def test_unify():
    assert unify(("p", "?x", "?x"), ("p", 1, 1), {}) == {"?x": 1}
    assert unify(("p", "?x", "?x"), ("p", 1, 2), {}) is None

def test_forward_and_backward_recursion():
    rules = [Rule("base", (("parent", "?x", "?y"),), ("anc", "?x", "?y"), ""),
             Rule("step", (("parent", "?x", "?z"), ("anc", "?z", "?y")), ("anc", "?x", "?y"), "")]
    facts = [("parent", "a", "b"), ("parent", "b", "c")]
    e = InferenceEngine(rules)
    assert ("anc", "a", "c") in e.forward(facts)[0]["anc"]
    assert next(e.prove(("anc", "a", "c"), facts), None)
    assert next(e.prove(("anc", "c", "a"), facts), None) is None

def test_conflict_resolution(kb, students):
    ev = Evaluation(kb, students["90000003"])
    assert ev.recommendations["CS.212"] == "retake_failed"
    assert "R10-mandatory-unlocks" in ev.derivations[("recommend", "CS.212", "retake_failed")].overridden

def test_forward_equals_backward(kb, students):
    for s in students.values():
        ev = Evaluation(kb, s)
        for code in kb.program_courses(s["program"]):
            assert (ev.proof(code) is not None) == (code in ev.eligible), (s["student_id"], code)
