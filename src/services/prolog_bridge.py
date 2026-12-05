"""Optional bridge: runs the SWI-Prolog implementation as a subprocess."""
import json, shutil, subprocess, tempfile
from pathlib import Path
from .data_loader import ROOT
from .prolog_export import q, lst

def available():
    return shutil.which("swipl") is not None

def student_term(s):
    gpa = "unknown" if s.get("gpa") is None else float(s["gpa"])
    return (f"add_student({q(s['student_id'])}, {q(s['program'])}, {int(s['semester'])}, {gpa}, "
            f"{lst(s.get('completed', []))}, {lst(s.get('failed', []))})")

def evaluate(student, term="Fall", kb_path=None):
    """Return Prolog's answers for a student, as a dict."""
    if not available():
        raise RuntimeError("SWI-Prolog (swipl) is not installed or not on PATH.")
    pl = ROOT / "prolog"
    kb = Path(kb_path) if kb_path else pl / "knowledge_base.pl"
    sid = q(student["student_id"])
    loads = "\n".join(f":- ensure_loaded({q(Path(p).as_posix())})." for p in
                      [kb, pl / "student_rules.pl", pl / "academic_rules.pl", pl / "recommendation_rules.pl"])
    program = f""":- use_module(library(lists)).
:- use_module(library(http/json)).
{loads}
run :- {student_term(student)},
    eligible_courses({sid}, E), plan_semester({sid}, {q(term)}, Plan, Cr),
    progress({sid}, C, T),
    findall(M, remaining_mandatory({sid}, M), M0), sort(M0, Rem),
    ( graduation_ready({sid}) -> G = true ; G = false ),
    json_write(current_output, json{{eligible:E, plan:Plan, plan_credits:Cr, counted:C, total:T,
        remaining_mandatory:Rem, ready: @(G)}}, [width(0)]).
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "query.pl"
        path.write_text(program, encoding="utf-8")
        done = subprocess.run(["swipl", "-q", "-g", "run", "-t", "halt", str(path)],
                              capture_output=True, text=True, timeout=60)
    if done.returncode != 0 or not done.stdout.strip():
        raise RuntimeError(f"Prolog query failed: {done.stderr.strip()[:500]}")
    return json.loads(done.stdout)
