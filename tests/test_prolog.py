"""Prolog tests and Prolog/Python consistency on identical inputs."""
import random, subprocess, pytest
from src.services import prolog_bridge
from src.services.data_loader import ROOT
from src.modules.course_eligibility import Evaluation
from src.modules.semester_planner import plan_semester
from src.modules.graduation_tracker import progress

pytestmark = pytest.mark.skipif(not prolog_bridge.available(), reason="SWI-Prolog not installed")

def compare(kb, s, term):
    pl = prolog_bridge.evaluate(s, term)
    plan = plan_semester(kb, s, term)
    g = progress(kb, s)
    assert pl["eligible"] == Evaluation(kb, s).eligible
    assert pl["plan"] == sorted(c["code"] for c in plan["courses"])
    assert pl["plan_credits"] == plan["credits"]
    assert (pl["counted"], pl["total"]) == (g["counted"], g["total"] or "unknown")
    assert pl["remaining_mandatory"] == g["remaining_mandatory"]
    assert pl["ready"] == g["ready"]

def test_prolog_unit_tests():
    r = subprocess.run(["swipl", "-g", "run_tests", "-t", "halt", str(ROOT / "prolog" / "test_queries.pl")], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr

@pytest.mark.parametrize("term", ["Fall", "Spring"])
@pytest.mark.parametrize("sid", ["90000001", "90000002", "90000003", "90000004"])
def test_samples_agree(kb, students, sid, term):
    compare(kb, students[sid], term)

def test_random_records_agree(kb):
    rng = random.Random(303)
    for i in range(150):
        program = rng.choice(sorted(kb.programs))
        done = []
        for _ in range(rng.randint(0, 48)):
            ready = [c for c in kb.program_courses(program) if c not in done and set(kb.requires(c, program)) <= set(done)]
            if ready:
                done.append(rng.choice(ready))
        rest = [c for c in kb.program_courses(program) if c not in done]
        s = {"student_id": f"RND-{i}", "program": program, "semester": rng.randint(1, 10), "completed": done,
             "failed": rng.sample(rest, min(len(rest), rng.randint(0, 3))), "gpa": rng.choice([None, 1.5, 2.0, 3.4])}
        compare(kb, s, rng.choice(["Fall", "Spring"]))
