import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from src.services.data_loader import ROOT, load_sample_students
from src.services.prolog_bridge import student_term
lines = ["% GENERATED - INVENTED test records, not real students."]
lines += [f":- {student_term(s)}." for s in load_sample_students()]
(ROOT / "prolog" / "sample_students.pl").write_text("\n".join(lines) + "\n")
print("written")
