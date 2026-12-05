"""Builds reports/project_report_draft.docx (needs python-docx)."""
import pathlib
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
R = pathlib.Path(__file__).resolve().parent.parent / "reports"
BLUE, BLACK = RGBColor(0x0B, 0x2A, 0x6F), RGBColor(0, 0, 0)
d = Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.3))
for name, size, colour in [("Normal", 11, BLACK), ("Heading 1", 15, BLUE), ("Heading 2", 12, BLUE), ("Title", 22, BLUE)]:
    st = d.styles[name]
    st.font.name, st.font.size, st.font.color.rgb = "Calibri", Pt(size), colour
H = lambda t, l=1: d.add_heading(t, l)
def P(t):
    p = d.add_paragraph(t)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p
def T(rows):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = v
            for run in c.paragraphs[0].runs:
                run.font.size, run.font.color.rgb = Pt(9), BLUE if i == 0 else BLACK
    d.add_paragraph()
def F(path, caption, width=6.2):
    d.add_picture(str(R / path), width=Inches(width))
    p = d.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True
    p.runs[0].font.size = Pt(9)

d.add_heading("Smart Academic Advisor: A Rule-Based Academic Guidance Expert System", 0)
P("AI 303 · Faculty of Information Technology, Misr University for Science and Technology")
P("Team members: ______________________    Instructor: ______________________")
P("Draft status: curriculum structure transcribed from the MUST study-plan charts; pending faculty verification.").runs[0].bold = True
H("Abstract")
P("Students need reliable help with prerequisites, study plans and graduation requirements. This project presents a rule-based advising expert system built twice, in SWI-Prolog and in Python with a web interface, over one knowledge base transcribed from the AI, CS and IS curriculum charts. The Python version adds logins, explanations, planning, progress tracking, risk detection, what-if simulation and knowledge management. Both versions gave identical results on the compared cases. Several official rules still await confirmation.")
H("Keywords")
P("Expert systems; academic advising; rule-based reasoning; SWI-Prolog; Python; explainability.")
H("Acknowledgement")
P("We thank our course instructor and the Faculty of Information Technology for their guidance in the AI 303 course.")
H("1. Introduction")
P("Academic advising requires combining program structure, prerequisite chains, credit limits and a student's own record. A mistake, such as postponing a course that unlocks several others, can delay graduation. Expert systems suit this task because the knowledge can be written as explicit rules and every conclusion can be explained [1], [2].")
P("The objectives are to represent the AI, Computer Science and Information Systems programs in a knowledge base; to decide eligibility and remaining requirements deterministically; to justify recommendations; and to compare a logic-programming implementation with an extended Python application. The system gives guidance only and does not replace the academic advisor or official regulations.")
H("2. Literature Review")
P("An expert system separates domain knowledge from the inference procedure that applies it, and usually offers an explanation facility [1], [2]. Production systems reason forward from facts to conclusions, while logic programming typically reasons backward from a goal using unification [3]. Efficient matching of many rules against many facts motivated the Rete algorithm [4]; the small rule base here does not require it. SWI-Prolog is a widely used, freely available Prolog environment [5].")
P("Course advising is an established application. Kamarthi et al. described ADVISOR, an expert system for course selection that produced a course plan aimed at completing degree requirements in few semesters and also kept course and student records [6]. A data-driven alternative was studied by Shatnawi et al., who applied association rule mining to past registrations to suggest courses [7]. Mined associations reflect what students have done, whereas hand-written rules state what regulations permit.")
P("Retrieval-augmented generation combines document retrieval with text generation [8]. It can make documents easier to query, but generated text is not a guarantee of regulatory correctness. This project therefore keeps decisions in a deterministic engine and uses a simple intent-and-lookup assistant without a generative model. The contribution is an educational comparison of two implementations sharing one knowledge source, with automated checks that their shared decisions agree.")
H("3. Knowledge Acquisition Phase")
P("The sources are the three curriculum charts for the AI, Computer Science and Information Systems majors, together with credit-hour rules and the 140-hour AI total supplied by the project team. The charts give course codes, eight semesters, prerequisite arrows, three elective groups and a training item. They give no course names, bylaws or offering terms.")
P("Boxes, semesters and arrows were transcribed manually and then compared with a second independent AI reading of the images, which matched on all semesters, 97 grid arrows and all elective prerequisites. A validator checks references, cycles and ordering. Verification by faculty staff is still required.")
T([["Knowledge item", "Source", "Status"], ["98 course codes and Training", "Charts", "Transcribed"], ["Prerequisites and semesters", "Charts", "Transcribed"], ["Credit hours", "Team rules", "One 2-hour elective unidentified"], ["Elective groups UE 3, OC 3, EC 4", "Chart slots", "Transcribed"], ["Graduation total", "Team", "AI 140; CS and IS unconfirmed"], ["GPA, load limits, standing", "Not supplied", "Not assumed"]])
H("4. Knowledge Representation Phase")
P("Knowledge is held as facts and production rules. JSON files are the single source of truth. A validator rejects duplicate codes, unknown references, invalid credits, circular prerequisites and inconsistent credit totals. An exporter generates the Prolog facts from the same files, so the two systems cannot hold different facts unless the export is skipped, which a test detects.")
F("figures/architecture.png", "Figure 1. System architecture")
T([["Concept", "Prolog", "Python"], ["Prerequisite", "prerequisite(P, C, R).", "(\"prerequisite\", C, R)"], ["Passed course", "completed(S, C).", "(\"completed\", C)"], ["Eligibility rule", "eligible(S,C) :- ..., \\+ blocked(S,C).", "Rule R8 with negated conditions"], ["Elective group", "category(P, Cat, elective, N).", "elective_needed facts"]])
H("5. Inference Engine Phase")
H("5.1 Prolog", 2)
P("The Prolog version uses SWI-Prolog's backward chaining, unification and negation as failure. A course is eligible when it belongs to the student's program, is not completed and is not blocked by a missing prerequisite, a credit threshold or an unavailable corequisite. explain/2 prints the reasons, and plan_semester/4 selects courses within the term limit.")
H("5.2 Python", 2)
P("The Python engine implements pattern matching over tuple facts with twelve rules. Forward chaining runs stratum by stratum so that negated conditions are tested only after the relevant facts are complete. Conflicts are resolved by salience, specificity and declaration order; for each course only one recommendation reason survives, and the overridden rules are shown. A backward chainer over the same rules produces proof trees.")
F("figures/inference.png", "Figure 2. Forward-chaining cycle")
T([["Rules", "Purpose"], ["R1–R2", "Detect missing prerequisites and credit thresholds"], ["R3–R7", "Derive blocked courses, including corequisites"], ["R8", "Derive eligible courses"], ["R9–R12", "Recommend: retake, unlocking, mandatory, elective"]])
H("5.3 Planning and decision support", 2)
P("The planner orders retakes first, then earlier chart semesters, required courses and longer prerequisite chains, and fills a load of 18 hours by default (the load drawn in the charts, not an official limit), looking at most one chart semester ahead. It is not guaranteed to be optimal. Graduation progress counts each requirement group separately. Where a total is not recorded, no percentage of credit hours is shown.")
H("6. User Interface Design")
P("The Streamlit application uses a light theme with blue and black text. Students sign in with a university email and an application password activated by an administrator code; university passwords are never collected and single sign-on is not yet connected. Students see only their own data, while administrators manage accounts and the knowledge base.")
for i, cap in [(1, "Dashboard"), (6, "Semester planner"), (7, "Graduation progress")]:
    F(f"screenshots/{i:02d}.png", f"Figure {len(d.inline_shapes) + 1}. {cap} (test record)", 5.8)
H("7. Programming Languages and Tools for Implementation")
T([["Tool", "Role"], ["SWI-Prolog", "Logic-based expert system and plunit tests"], ["Python 3", "Inference engine and modules"], ["Streamlit, Plotly, pandas", "Web interface, charts and tables"], ["SQLite", "Accounts and student profiles"], ["JSON", "Shared knowledge base"], ["pytest", "Automated tests"]])
H("7.1 Comparison of the two implementations", 2)
T([["Aspect", "Prolog", "Python"], ["Reasoning", "Native backward chaining", "Custom forward and backward chaining"], ["Interface", "Queries", "Web application with logins"], ["Data", "Generated facts", "JSON and SQLite"], ["Explainability", "Listed reasons", "Rule chain and proof tree"], ["Planning", "One semester", "One semester and projection"], ["Simulation", "Manual assert/retract", "What-if module"]])
P("Eligibility, semester plans, counted credits, remaining mandatory courses and graduation readiness were compared on four invented test records in two terms and on 150 randomly generated records; the outputs were identical. This shows consistency between the implementations, not correctness against official regulations. The Python version offers more application features; this does not make the language inherently more capable of reasoning.")
H("7.2 Testing", 2)
P("Automated tests cover knowledge validation, both chaining directions, eligibility, planning limits, graduation arithmetic, risk rules, simulation, database persistence, assistant refusals, administration and page rendering. Student acceptance testing and verification against official documents remain to be done.")
H("8. Conclusion and Future Work")
P("The project delivers a working advisory expert system in Prolog and Python over a shared chart-based knowledge base with explainable decisions. Future work includes faculty verification, official course names and bylaws, university single sign-on, persistent hosting, an Arabic interface and evaluation with students and advisors.")
H("References and Bibliography")
for r in ["[1] P. Jackson, Introduction to Expert Systems, 3rd ed. Addison-Wesley, 1999.",
          "[2] J. C. Giarratano and G. D. Riley, Expert Systems: Principles and Programming, 4th ed. Thomson Course Technology, 2005.",
          "[3] I. Bratko, Prolog Programming for Artificial Intelligence, 4th ed. Pearson, 2012.",
          "[4] C. L. Forgy, \"Rete: A fast algorithm for the many pattern/many object pattern match problem,\" Artificial Intelligence, vol. 19, no. 1, pp. 17–37, 1982.",
          "[5] J. Wielemaker, T. Schrijvers, M. Triska and T. Lager, \"SWI-Prolog,\" Theory and Practice of Logic Programming, vol. 12, no. 1–2, pp. 67–96, 2012.",
          "[6] S. V. Kamarthi, A. Valbuena, M. Velou, S. Kumara and E. Enscore, \"ADVISOR: An expert system for the selection of courses,\" Expert Systems with Applications, vol. 5, no. 1–2, pp. 153–165, 1992.",
          "[7] R. Shatnawi, Q. Althebyan, B. Ghaleb and M. Al-Maolegi, \"A student advising system using association rule mining,\" International Journal of Web-Based Learning and Teaching Technologies, vol. 16, no. 3, pp. 65–78, 2021.",
          "[8] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" Advances in Neural Information Processing Systems, vol. 33, 2020."]:
    d.add_paragraph(r)
d.save(R / "project_report_draft.docx")
