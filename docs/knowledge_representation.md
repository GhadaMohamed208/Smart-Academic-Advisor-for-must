# Knowledge representation

| Concept | JSON | Prolog fact | Python fact |
|---|---|---|---|
| Course | `courses.json` | `course(Code, Name, Credits)` | lookup table |
| Prerequisite | `prerequisites.json` | `prerequisite(Program, C, R)` | `("prerequisite", C, R)` |
| Corequisite | same | `corequisite(Program, C, D)` | `("corequisite", C, D)` |
| Credit threshold | same | `min_credits_required(Program, C, N)` | `("min_credits", C, N)` |
| Requirement category | `graduation_requirements.json` | `category/4`, `category_course/3` | `("mandatory", C)` etc. |
| Study plan | `study_plans.json` | `study_plan/3`, `elective_slot/4` | list |
| Load limits | `academic_rules.json` | `planning_load(Term, N)` | number |
| Student | SQLite | `student/4`, `completed/2`, `failed/2` | `("completed", C)`, `("failed", C)` |

Representation used: facts plus production rules (IF conditions THEN conclusion). Prerequisites form a directed acyclic graph, checked by the validator.
