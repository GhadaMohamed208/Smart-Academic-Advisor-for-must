% Recommendation and semester planning.
dependent(P, C, D) :- prerequisite(P, D, C), program_course(P, D).

chain_height(P, C, H) :-
    findall(H1, (dependent(P, C, D), chain_height(P, D, H0), H1 is H0 + 1), L),
    max_list([0|L], H).

descendant(P, C, D) :- dependent(P, C, D).
descendant(P, C, D) :- dependent(P, C, M), descendant(P, M, D).

elective_course_needed(S, C) :-
    elective_needed(S, Cat, N), N > 0, student(S, P, _, _), category_course(P, Cat, C).

% Clause order + cuts = conflict resolution: one reason per course.
recommend(S, C, Reason) :- eligible(S, C), reason_for(S, C, Reason).
reason_for(S, C, retake_failed) :- failed(S, C), required_now(S, C), !.
reason_for(S, C, mandatory_unlocks) :- student(S, P, _, _), mandatory_course(P, C), dependent(P, C, _), !.
reason_for(S, C, mandatory) :- student(S, P, _, _), mandatory_course(P, C), !.
reason_for(S, C, elective_needed) :- elective_course_needed(S, C), !.

required_now(S, C) :- student(S, P, _, _), mandatory_course(P, C), !.
required_now(S, C) :- elective_course_needed(S, C).

% Semester shown in the chart; electives use the next unfilled slot.
chart_semester(S, C, N) :-
    student(S, P, _, _), mandatory_course(P, C), !,
    study_plan(P, N, L), memberchk(C, L), !.
chart_semester(S, C, N) :-
    student(S, P, _, _), category_course(P, Cat, C), !,
    findall(Sem, (elective_slot(P, Sem, Cat, K), between(1, K, _)), L0), msort(L0, Slots),
    done_in(S, Cat, Done), length(Done, D), length(Slots, Len), I is min(D, Len - 1),
    nth0(I, Slots, N).

priority(S, C, Score) :-
    student(S, P, _, _),
    ( failed(S, C) -> F = 1000000 ; F = 0 ),
    ( mandatory_course(P, C) -> M = 100 ; M = 0 ),
    chart_semester(S, C, Sem),
    chain_height(P, C, H),
    findall(D, descendant(P, C, D), Ds0), sort(Ds0, Ds), length(Ds, N),
    Score is F + 1000 * (9 - Sem) + M + 10 * H + N.

% Planning policy: look at most one chart semester ahead.
window(S, W) :-
    student(S, P, Cur, _),
    findall(N, ( program_course(P, C), \+ completed(S, C), \+ conditions_unknown(C),
                 required_now(S, C), chart_semester(S, C, N) ), L),
    ( L == [] -> Min = 1 ; min_list(L, Min) ),
    W is max(Cur, Min) + 1.

in_window(S, C) :- failed(S, C), !.
in_window(S, C) :- chart_semester(S, C, N), window(S, W), N =< W.

available_in(C, Term) :- offered(C, Term), !.
available_in(C, _) :- \+ offered(C, _).   % unknown offering: plan is provisional

plan_semester(S, Term, Plan, Credits) :-
    planning_load(Term, Max),
    findall(K-C, (recommend(S, C, _), available_in(C, Term), in_window(S, C), priority(S, C, Pr), K is -Pr), L0),
    sort(L0, L),
    findall(C, member(_-C, L), Cands),
    fill(Cands, S, Term, Max, [], 0, Plan0, Credits),
    sort(Plan0, Plan).

bundle(S, Term, Sel, C, Bundle) :-
    student(S, P, _, _),
    findall(D, (corequisite(P, C, D), \+ completed(S, D), \+ memberchk(D, Sel)), Ds),
    forall(member(D, Ds), (eligible(S, D), available_in(D, Term))),
    sort([C|Ds], Bundle).

elective_room(S, _, C) :- student(S, P, _, _), mandatory_course(P, C), !.
elective_room(S, Sel, C) :-
    student(S, P, _, _), category_course(P, Cat, C), elective_needed(S, Cat, N),
    findall(X, (member(X, Sel), category_course(P, Cat, X)), Taken), length(Taken, K), K < N.

fill([], _, _, _, Sel, Cr, Sel, Cr).
fill([C|Cs], S, Term, Max, Sel, Cr, Out, Total) :-
    (   \+ memberchk(C, Sel), elective_room(S, Sel, C), bundle(S, Term, Sel, C, B),
        credit_list(B, Hs), sum_list(Hs, Add), Cr + Add =< Max
    ->  append(Sel, B, Sel1), Cr1 is Cr + Add
    ;   Sel1 = Sel, Cr1 = Cr ),
    fill(Cs, S, Term, Max, Sel1, Cr1, Out, Total).
