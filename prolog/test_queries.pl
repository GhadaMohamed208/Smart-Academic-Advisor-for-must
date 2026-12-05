% Run:  swipl -g run_tests -t halt prolog/test_queries.pl
% Student ids 9000000x are invented test records.
:- use_module(library(plunit)).
:- ensure_loaded(main).

:- begin_tests(advisor).
test(no_arrow_eligible, nondet) :- eligible('90000001', 'CS.102').
test(arrow_blocks, set(R == ['CS.102'])) :- missing_prereq('90000001', 'CS.212', R).
test(blocked_not_eligible, fail) :- eligible('90000001', 'CS.212').
test(two_prerequisites, set(R == ['AI.201', 'MATH301'])) :- missing_prereq('90000002', 'AI.466', R).
test(program_specific_ai, set(R == ['AI.201'])) :- prerequisite('AI', 'AI.342', R).
test(program_specific_is, set(R == ['AI.201', 'CS.212'])) :- prerequisite('IS', 'AI.342', R).
test(completed_not_eligible, fail) :- eligible('90000002', 'CS.101').
test(other_program_not_eligible, fail) :- eligible('90000002', 'IS.401').
test(training_unknown, fail) :- eligible('90000004', 'TRAINING').
test(retake_first, nondet) :- recommend('90000003', 'CS.212', retake_failed).
test(credit_threshold, nondet) :- reason('90000001', 'AI.465', needs_completed_credits(98, 0)).
test(first_semester_plan, nondet) :-
    plan_semester('90000001', 'Fall', ['CS.101','CS.102','MATH101','PHY101','UARAB101','UCOMP101','UENGL101'], 18).
test(load_limit, forall(member(S, ['90000001','90000002','90000003','90000004']))) :-
    plan_semester(S, 'Fall', _, Cr), planning_load('Fall', M), Cr =< M.
test(ai_total) :- progress('90000002', 54, 140).
test(cs_total_unknown) :- progress('90000003', _, unknown).
test(never_ready_without_gpa_rule, fail) :- graduation_ready('90000004').
:- end_tests(advisor).
