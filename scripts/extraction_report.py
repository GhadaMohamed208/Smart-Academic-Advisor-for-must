"""Writes docs/extraction_report.md and .docx from the knowledge base."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from src.core.knowledge_base import KnowledgeBase
from src.services.data_loader import ROOT
from scripts.build_curriculum_data import SOURCE

kb = KnowledgeBase.load()
blocks = []  # ("h", text) | ("p", text) | ("t", rows)
H = lambda t: blocks.append(("h", t))
P = lambda t: blocks.append(("p", t))
T = lambda r: blocks.append(("t", r))

P(f"{len(kb.courses) - 1} course codes plus Training. Data status: {kb.status}. Course names were not supplied.")
H("Sources")
T([["Program", "Chart"]] + [[p, SOURCE[p]] for p in SOURCE])
P("Method: the arrows and semesters were transcribed from the images, then transcribed a second time independently by a separate AI reader. "
  "The two readings matched on all semesters, all 97 grid arrows, all elective prerequisite boxes and both U-course lists. "
  "This is not a substitute for checking by faculty staff. Box fill colours differ between the images and were treated as highlighting with no academic meaning.")
H("Course codes and credit hours")
rows = [["Code", "Credits", "Basis", "Charts"]]
for c in sorted(kb.courses.values(), key=lambda c: c["code"]):
    hours = "CONFIRM" if c["credits"] is None else str(c["credits"]) + (" (provisional)" if c["credits_status"] == "provisional" else "")
    rows.append([c["code"], hours, c["credit_basis"], ", ".join(c["sources"])])
T(rows)
for p in ("AI", "CS", "IS"):
    H(f"{kb.programs[p]['name']} ({p})")
    P(f"Source: {SOURCE[p]}. Total graduation credits: {kb.requirements[p]['total_credits'] or 'REQUIRES CONFIRMATION'}.")
    plan = kb.plans[p]
    rows = [["Semester", "Courses", "Elective slots"]]
    for n, sem in enumerate(plan["semesters"], 1):
        slots = ", ".join(f"{s['category']} x{s['count']}" for s in plan["slots"] if s["semester"] == n)
        rows.append([str(n), ", ".join(sem), slots or "-"])
    T(rows)
    rows = [["Category", "Choose", "Options"]]
    for cat in kb.categories(p):
        if cat["type"] == "elective":
            rows.append([cat["id"], str(cat["required_courses"]), ", ".join(cat["courses"])])
    T(rows)
    rows = [["Course", "Requires (all)", "Where on the chart"]]
    for c in kb.program_courses(p):
        need = kb.requires(c, p) + (["98 credit hours"] if kb.min_credits(c, p) else [])
        if need:
            where = "Elective box" if kb.category_of(p, c)["id"] == "EC" else "Arrows in semester grid"
            rows.append([c, ", ".join(need), where])
    T(rows)
    none = [c for c in kb.categories(p)[0]["courses"] if not kb.requires(c, p)]
    P("Core courses with no incoming arrow: " + ", ".join(none) + ".")
H("Requires confirmation")
T([["#", "Item"]] + [[str(i), t] for i, t in enumerate(kb.rules["needs_confirmation"], 1)])

md = ["# Curriculum extraction report", ""]
for kind, v in blocks:
    if kind == "h":
        md += [f"## {v}", ""]
    elif kind == "p":
        md += [v, ""]
    else:
        md += ["| " + " | ".join(v[0]) + " |", "|" + "---|" * len(v[0])] + ["| " + " | ".join(r) + " |" for r in v[1:]] + [""]
(ROOT / "docs" / "extraction_report.md").write_text("\n".join(md), encoding="utf-8")

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
except ImportError:
    sys.exit("Markdown written; install python-docx for the Word version.")
d = Document()
for m in ("left_margin", "right_margin"):
    setattr(d.sections[0], m, Cm(2))
for name, size, colour in [("Normal", 10, RGBColor(0, 0, 0)), ("Heading 1", 13, RGBColor(11, 42, 111)), ("Title", 20, RGBColor(11, 42, 111))]:
    d.styles[name].font.name, d.styles[name].font.size, d.styles[name].font.color.rgb = "Calibri", Pt(size), colour
d.add_heading("Curriculum Extraction Report", 0)
for kind, v in blocks:
    if kind == "h":
        d.add_heading(v, 1)
    elif kind == "p":
        d.add_paragraph(v)
    else:
        t = d.add_table(rows=len(v), cols=len(v[0]))
        t.style = "Light Grid Accent 1"
        for i, row in enumerate(v):
            for j, x in enumerate(row):
                cell = t.cell(i, j)
                cell.text = x
                for run in cell.paragraphs[0].runs:
                    run.font.size = Pt(8.5)
                    run.font.color.rgb = RGBColor(11, 42, 111) if i == 0 else RGBColor(0, 0, 0)
        d.add_paragraph()
d.save(ROOT / "docs" / "extraction_report.docx")
print("extraction report written")
