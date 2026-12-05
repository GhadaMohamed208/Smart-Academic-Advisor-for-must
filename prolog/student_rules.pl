% Student records and graduation progress.
:- dynamic student/4, completed/2, failed/2.

add_student(S, P, Sem, Gpa, Done, Failed) :-
    remove_student(S),
    assertz(student(S, P, Sem, Gpa)),
    forall(member(C, Done), assertz(completed(S, C))),
    forall(member(C, Failed), assertz(failed(S, C))).
remove_student(S) :-
    retractall(student(S, _, _, _)), retractall(completed(S, _)), retractall(failed(S, _)).

% Credits actually earned (each course once).
completed_credits(S, Total) :-
    findall(C-H, (completed(S, C), course(C, _, H)), L0), sort(L0, L),
    findall(H, member(_-H, L), Hs), sum_list(Hs, Total).

done_in(S, Cat, Courses) :-
    student(S, P, _, _),
    findall(C, (category_course(P, Cat, C), once(completed(S, C))), L), sort(L, Courses).

credit_list(Cs, Hs) :- findall(H, (member(C, Cs), course(C, _, H)), Hs).

% Mandatory: every completed course counts. Elective: only the required number.
counted_credits(S, Cat, N) :-
    student(S, P, _, _), category(P, Cat, Type, Need), done_in(S, Cat, Cs),
    credit_list(Cs, Hs0),
    ( Type == mandatory -> Hs = Hs0
    ; msort(Hs0, Asc), reverse(Asc, Desc), length(Desc, Len), K is min(Len, Need),
      length(Hs, K), append(Hs, _, Desc) ),
    sum_list(Hs, N).

% Total is the atom unknown when the official figure is not recorded.
progress(S, Counted, Total) :-
    student(S, P, _, _),
    findall(N, counted_credits(S, _, N), Ns), sum_list(Ns, Sum),
    ( total_credits(P, Total) -> Counted is min(Sum, Total) ; Total = unknown, Counted = Sum ).

remaining_credits(S, R) :- progress(S, C, T), T \== unknown, R is T - C.

remaining_mandatory(S, C) :- student(S, P, _, _), mandatory_course(P, C), \+ completed(S, C).

elective_needed(S, Cat, Need) :-
    student(S, P, _, _), category(P, Cat, elective, Req),
    done_in(S, Cat, Cs), length(Cs, N), Need is max(0, Req - N).

chart_requirements_met(S) :-
    student(S, P, _, _), \+ remaining_mandatory(S, _),
    \+ (elective_needed(S, _, N), N > 0),
    ( total_credits(P, T) -> progress(S, C, T), C >= T ; true ).

% Readiness is claimed only when the total and the GPA rule are recorded.
graduation_ready(S) :-
    student(S, P, _, G), total_credits(P, _), chart_requirements_met(S),
    min_gpa(M), number(G), G >= M.
