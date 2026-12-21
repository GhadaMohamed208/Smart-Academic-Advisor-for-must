<div align="center">

# 🎓 MUST Academic Advising System

**A rule-based Expert System that tells new students what they can register, why, and how far they are from graduating.**

For the **AI, CS and IS** programs · built on the MUST curriculum

[![Live demo](https://img.shields.io/badge/Live%20demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://smart-academic-advisor-2-4av64juxywn4bhrvgb89bv.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-implementation-blue)
![Tests](https://img.shields.io/badge/tests-141%20pytest%20%2B%2019%20plunit-brightgreen)

### 👉 [Try it live](https://smart-academic-advisor-2-4av64juxywn4bhrvgb89bv.streamlit.app/) &nbsp;·&nbsp; sign in with **any email and any password** (demo access)

<img src="screenshots/dashboard.png" alt="Dashboard of the MUST Academic Advising System" width="900">

</div>

---

## Table of contents
1. [The problem](#-the-problem)
2. [What the system does](#-what-the-system-does)
3. [Screenshots](#-screenshots)
4. [How it works](#-how-it-works)
5. [Two implementations, one knowledge base](#-two-implementations-one-knowledge-base)
6. [Project structure](#-project-structure)
7. [Run it locally](#-run-it-locally)
8. [Prolog version](#-prolog-version)
9. [Tests](#-tests)
10. [Data status and limitations](#-data-status-and-limitations)

---

## 🧩 The problem
New students do not know which courses they may register, which prerequisites they are missing, or how their choices affect graduation. Registering the wrong course can delay a whole chain of later courses.

## ✨ What the system does
| Feature | What the student gets |
|---|---|
| **Course Eligibility** | "Can I take this course?" with a clear yes/no and the missing prerequisites |
| **Explanation** | A step-by-step explanation of *why* (which rules fired, which facts were used) |
| **Semester Planner** | A suggested plan for Fall or Spring within 18 credit hours, with the reason for every course |
| **Graduation Progress** | Completed / remaining credit hours and a breakdown by category (Core, UE, OC, EC, Training) |
| **Academic Risk** | High / Medium / Low alerts, such as failed courses that block later ones |
| **What-If Simulator** | "What if I fail this course?" and how many semesters it adds, without changing the saved record |
| **Program Advisor** | A 9-question questionnaire that suggests AI, CS or IS for undecided students |
| **Academic Assistant** | Ask questions such as "Why can't I take AI.466?" |
| **Student Profile** | Saved profile (program, semester, GPA, passed and failed courses) in SQLite |
| **Knowledge Management** *(admin)* | Edit courses and prerequisites, import data, publish changes with history |

## 📸 Screenshots

### Sign in
<img src="screenshots/login.png" alt="Sign in page" width="520">

### Dashboard: progress, suggested courses and alerts
<img src="screenshots/dashboard.png" alt="Dashboard" width="900">

### Course Eligibility with a step-by-step explanation
The system explains *why* `AI.466` is blocked: the rules that fired and the facts they used.

<img src="screenshots/eligibility.png" alt="Course Eligibility with explanation" width="900">

### Semester Planner
<img src="screenshots/planner.png" alt="Semester Planner" width="900">

### Graduation Progress
<img src="screenshots/graduation.png" alt="Graduation Progress" width="900">

### Academic Risk and What-If Simulator
<table>
<tr>
<td width="50%"><img src="screenshots/risk.png" alt="Academic Risk"></td>
<td width="50%"><img src="screenshots/whatif.png" alt="What-If Simulator"></td>
</tr>
</table>

### Academic Assistant
<img src="screenshots/assistant.png" alt="Academic Assistant" width="760">

## 🧠 How it works
The system is a classic **Expert System**: knowledge (facts and rules) is separated from the reasoning that uses it.

| Component | In this project |
|---|---|
| **Knowledge acquisition** | Transcribed from the official MUST curriculum charts of AI, CS and IS into JSON. Anything not confirmed is marked, never invented |
| **Knowledge representation** | **Facts** (courses, credit hours, prerequisites, study plans) and **12 rules (R1–R12)** |
| **Inference engine** | Python: forward chaining by strata, conflict resolution and a backward-chaining proof tree. Prolog: native backward chaining |
| **Explanation facility** | Every decision comes with the rules and facts behind it |
| **User interface** | Streamlit web app (Python) and the SWI-Prolog console |
| **Tools** | Python, Streamlit, SQLite, pandas, Plotly, pytest, SWI-Prolog, plunit |

<div align="center">
<img src="screenshots/architecture.png" alt="System architecture" width="820">
<br><sub>Architecture: JSON knowledge base → Python engine and Streamlit UI, and → generated Prolog facts.</sub>
<br><br>
<img src="screenshots/inference.png" alt="Inference cycle" width="760">
<br><sub>Inference cycle: match rules, resolve conflicts, fire the best rule, repeat by stratum.</sub>
</div>

### The rules in one table
| Rule | Meaning |
|---|---|
| R1 / R2 | A prerequisite, or the required completed credit hours, is missing |
| R3 – R7 | The course is **blocked** (by a prerequisite, by credits, or by a corequisite) |
| R8 | The course is **eligible**: in the program, not completed, not blocked, conditions known |
| R9 | **Retake** a failed course (highest priority) |
| R10 | Mandatory course that **unlocks** other courses |
| R11 | Mandatory course |
| R12 | Elective the student still needs |

## 🔁 Two implementations, one knowledge base
Both versions read the **same JSON files in `data/`**, so the knowledge is written once.

| | **SWI-Prolog** | **Python + Streamlit** |
|---|---|---|
| Reasoning | Backward chaining (SLD resolution, unification) | Forward chaining + backward-chaining proof tree |
| Conflict resolution | Clause order and cuts | Salience, specificity, declaration order |
| Interface | Console queries | Full web app (11 student pages + admin) |
| Stores student data | In memory | SQLite |
| Extras | Compact, readable rules | Planner, risk, what-if, advisor, assistant, charts, admin tools |
| Tests | 19 plunit tests | 141 pytest tests |

The two engines give **identical results** on the same students: `scripts/compare.py` checks the 4 test records for Fall and Spring, and the pytest suite checks 150 more random records.

## 📁 Project structure
```
├── app.py                  Streamlit entry point
├── data/                   Knowledge base (JSON): programs, courses, prerequisites,
│                           graduation requirements, study plans, rules, advisor questions
├── prolog/                 Prolog version
│   ├── main.pl             entry point and help
│   ├── knowledge_base.pl   facts, GENERATED from data/*.json
│   ├── academic_rules.pl   eligibility rules and explain/2
│   ├── recommendation_rules.pl   recommend/3, priority, plan_semester/4
│   ├── student_rules.pl    student records and graduation progress
│   ├── sample_students.pl  invented test records
│   └── test_queries.pl     plunit tests
├── src/
│   ├── core/               knowledge base, rule engine, inference engine, explanations
│   ├── modules/            eligibility, planner, graduation, risk, what-if, advisor, assistant
│   ├── ui/                 one Streamlit page per feature
│   ├── database/           SQLite profiles
│   └── services/           data loading, validation, login, admin tools, Prolog bridge
├── scripts/                export_prolog.py, compare.py and report/data helpers
├── tests/                  pytest suite
├── docs/                   knowledge acquisition, representation, inference, architecture, comparison
└── reports/                report draft, SWOT/PEST, presentation outline
```

## 🚀 Run it locally
Requires **Python 3.10+**.

```bash
git clone https://github.com/GhadaMohamed208/Smart-Academic-Advisor-for-must.git
cd Smart-Academic-Advisor-for-must
pip install -r requirements.txt
streamlit run app.py
```

Then open <http://localhost:8501> and sign in with any email and any password.

> **Demo access:** the student login is for demonstration only. Anyone who types the same email opens the same profile, so please do not enter real personal data.

**Administrator** (edits the knowledge base): set `ADVISOR_ADMIN_PASSWORD` before starting; the username is `admin`. After 5 wrong attempts the login locks for 15 minutes.

### Deploy on Streamlit Community Cloud
Main file: `app.py`. Optionally add `ADVISOR_ADMIN_PASSWORD` under *Settings → Secrets*. Cloud storage is not permanent, so saved profiles can be erased on restart.

## 🟣 Prolog version
Install [SWI-Prolog](https://www.swi-prolog.org/), then from the project folder:

```bash
swipl prolog/main.pl
```

Type each query and end it with a period:

```prolog
?- report('90000002', 'Fall').                      % full report for a student
?- eligible_courses('90000002', Courses).           % what the student can register
?- explain('90000002', 'AI.466').                   % why a course is blocked
?- plan_semester('90000002', 'Fall', Plan, Credits).% suggested plan
?- recommend('90000003', C, Why).                   % recommendations with reasons
?- progress('90000002', Completed, Total).          % graduation progress
?- halt.
```

`9000000x` are **invented test records** (a new student, a student after semester 3, a student who failed a course, and a final-year student), not real students.

<img src="screenshots/prolog-queries.png" alt="Prolog queries in the SWI-Prolog console" width="820">

## ✅ Tests
```bash
python -m pytest -q                                  # 141 Python tests
swipl -g run_tests -t halt prolog/test_queries.pl    # 19 Prolog tests
python scripts/compare.py                            # Python vs Prolog on the same students
```

<img src="screenshots/prolog-tests.png" alt="Prolog tests passing" width="820">

## ⚠️ Data status and limitations
The knowledge base is marked **`CHART-EXTRACTED`**: it was transcribed from the curriculum charts and is pending faculty verification. The system never invents academic facts. Items still to be confirmed (listed in `docs/extraction_report.md`):

- Total graduation credit hours for CS and IS (AI uses 140).
- The minimum GPA for graduation and academic-standing rules.
- Training: credit hours and eligibility conditions.
- The 18 credit-hour planning load is the usual chart load, **not** an official registration limit.
- Courses with no arrow in the chart are treated as having no prerequisite.

The suggestions are guidance only. Please confirm important decisions with your academic advisor.
