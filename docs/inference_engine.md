# Inference engine

## Rule base (src/core/rule_engine.py)
| Rule | IF | THEN |
|---|---|---|
| R1 | prerequisite(c,p) and not completed(p) | missing_prereq(c,p) |
| R2 | min_credits(c,n) and earned < n | missing_credits(c,n) |
| R3, R4 | missing_prereq or missing_credits | prereq_blocked(c) |
| R5 | corequisite(c,d), not completed(d), prereq_blocked(d) | coreq_unmet(c,d) |
| R6, R7 | prereq_blocked or coreq_unmet | blocked(c) |
| R8 | program_course(c), not completed(c), not blocked(c), not conditions_unknown(c) | eligible(c) |
| R9 | eligible, failed, required_now | recommend(c, retake_failed) |
| R10 | eligible, mandatory, unlocks something | recommend(c, mandatory_unlocks) |
| R11 | eligible, mandatory | recommend(c, mandatory) |
| R12 | eligible, elective still needed | recommend(c, elective_needed) |

## Forward chaining
Match all rules in the lowest stratum, build the conflict set, fire one instance, repeat until nothing new, then move up. Strata make negation safe: `not blocked` is tested only after all blocking facts exist.

## Conflict resolution
Order: salience, then specificity (number of conditions), then declaration order. Recommendation rules are exclusive per course; losing rules are recorded and shown to the user.

## Backward chaining
`InferenceEngine.prove(goal, facts)` unifies the goal with facts or rule heads and proves the conditions recursively (negation as failure), returning a proof tree. A test checks that it agrees with forward chaining. It has a depth limit and no memoisation.

## Prolog
Native SLD resolution with unification and negation as failure. Conflict resolution is clause order with cuts in `reason_for/3`.

## Outside the rule engine
Planning (greedy selection), credit arithmetic, the program-advisor score and assistant intent matching are ordinary algorithms that use the engine's conclusions.
