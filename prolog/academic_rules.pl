% Eligibility rules (backward chaining + unification).
program_course(P, C) :- category_course(P, _, C).
mandatory_course(P, C) :- category(P, Cat, mandatory, _), category_course(P, Cat, C).

% A prerequisite counts only when the course was successfully completed.
missing_prereq(S, C, R) :- student(S, P, _, _), prerequisite(P, C, R), \+ completed(S, R).

missing_credits(S, C, Need, Have) :-
    student(S, P, _, _), min_credits_required(P, C, Need), completed_credits(S, Have), Have < Need.

prereq_blocked(S, C) :- missing_prereq(S, C, _).
prereq_blocked(S, C) :- missing_credits(S, C, _, _).

coreq_unmet(S, C, D) :- student(S, P, _, _), corequisite(P, C, D), \+ completed(S, D), prereq_blocked(S, D).

blocked(S, C) :- prereq_blocked(S, C).
blocked(S, C) :- coreq_unmet(S, C, _).

eligible(S, C) :-
    student(S, P, _, _), program_course(P, C),
    \+ completed(S, C), \+ conditions_unknown(C), \+ blocked(S, C).

eligible_courses(S, Courses) :- findall(C, eligible(S, C), L), sort(L, Courses).

% ---- Explanation facility ----
reason(S, C, not_in_program) :- student(S, P, _, _), \+ program_course(P, C).
reason(S, C, already_completed) :- completed(S, C).
reason(S, C, conditions_not_recorded) :- \+ completed(S, C), conditions_unknown(C).
reason(S, C, missing_prerequisite(R)) :- \+ completed(S, C), missing_prereq(S, C, R).
reason(S, C, needs_completed_credits(N, H)) :- \+ completed(S, C), missing_credits(S, C, N, H).
reason(S, C, corequisite_unavailable(D)) :- \+ completed(S, C), coreq_unmet(S, C, D).

explain(S, C) :- eligible(S, C), !,
    format("~w is ALLOWED for ~w.~n", [C, S]),
    student(S, P, _, _),
    forall(prerequisite(P, C, R), format("  prerequisite ~w is completed~n", [R])),
    forall((corequisite(P, C, D), \+ completed(S, D)), format("  must be registered together with ~w~n", [D])).
explain(S, C) :-
    format("~w is NOT ALLOWED for ~w.~n", [C, S]),
    forall(reason(S, C, W), format("  because: ~w~n", [W])).
