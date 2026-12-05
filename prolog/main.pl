% Entry point:  swipl prolog/main.pl
:- use_module(library(lists)).
:- discontiguous student/4.
:- ensure_loaded(knowledge_base).
:- ensure_loaded(student_rules).
:- ensure_loaded(academic_rules).
:- ensure_loaded(recommendation_rules).
:- ensure_loaded(sample_students).

help_advisor :-
    data_status(St), format("~nSmart Academic Advisor (data status: ~w)~n", [St]),
    writeln("Queries (end each with a period):"),
    writeln("  report('90000002', 'Fall')."),
    writeln("  eligible('90000002', C)."),
    writeln("  explain('90000002', 'AI.301')."),
    writeln("  recommend('90000002', C, Why)."),
    writeln("  plan_semester('90000002', 'Fall', Plan, Credits)."),
    writeln("  remaining_mandatory('90000002', C)."),
    writeln("  graduation_ready('90000004')."),
    writeln("  help_advisor.   halt.").

report(S, Term) :-
    student(S, P, Sem, _), !, program(P, Name),
    format("~nStudent ~w - ~w, semester ~w~n", [S, Name, Sem]),
    progress(S, C, T), format("Progress: ~w credits counted; required total: ~w~n", [C, T]),
    eligible_courses(S, E), format("Eligible: ~w~n", [E]),
    plan_semester(S, Term, Plan, Cr), format("~w plan (~w credits): ~w~n", [Term, Cr, Plan]),
    forall(member(X, Plan), (recommend(S, X, W) -> format("  ~w: ~w~n", [X, W]) ; format("  ~w: corequisite~n", [X]))).
report(S, _) :- format("Unknown student: ~w~n", [S]), fail.

:- initialization(help_advisor).
