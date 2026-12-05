# Prolog vs Python

| Aspect | Prolog version | Python version |
|---|---|---|
| Knowledge representation | Facts and Horn clauses | JSON knowledge base turned into tuple facts and rule objects |
| Reasoning | Built-in backward chaining and unification | Custom forward and backward chaining |
| Conflict resolution | Clause order and cut | Salience, specificity, order; losers recorded |
| Interface | Interactive queries | Web application with student and admin logins |
| Data | Generated facts, dynamic predicates | JSON plus SQLite |
| Explainability | `explain/2` lists reasons | Rule chain and proof tree |
| Planning | Greedy single-semester plan | Same, plus multi-semester projection and load preference |
| Simulation | Assert/retract by hand | What-if module |
| Effort | Rules are very short | Engine had to be written |
| Extensibility | Add clauses | Add modules and pages |

Prolog can also provide web interfaces and advanced reasoning; Python was chosen for the application layer because of its integration libraries. Neither is more "intelligent": on shared functions they give the same answers.

Shared functions are compared on identical inputs: 8 test-record cases and 150 random records in `tests/test_prolog.py` (eligibility, plan, credits, remaining mandatory courses, readiness). See `comparison_results.md`. Risk analysis, what-if, advisor and assistant exist only in Python.
