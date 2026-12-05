# Demonstration scenarios

Preparation: sign in as admin, create an account for a test ID (e.g. 90000002), activate it, then create the profile: AI, semester 4, tick every course of chart semesters 1-3 (for UE and OC: UCOMM101, UHUMN101, UHUMN102, UMART101, UEGY101, UPA101), GPA 3.1.

| # | Steps | Expected |
|---|---|---|
| 1 | Dashboard | 54 / 140 credits, 86 remaining |
| 2 | Eligibility: AI.466 | Not eligible: AI.201 and MATH301 missing |
| 3 | Eligibility: AI.201 | Eligible (CS.212 passed) |
| 4 | Semester Planner, Fall | AI.201, AI.230, CS.231, CS.251, IS.220, MATH241 (18) |
| 5 | What-If: fail AI.201 | Dependent courses listed; record unchanged |
| 6 | Graduation Progress | Core and elective categories shown separately; GPA rule listed as awaiting confirmation |
| 7 | Assistant: "How much are the tuition fees?" | Unavailable |
| 8 | Admin: add CS.212 as a prerequisite of CS.102 (draft) | Circular chain error; publishing blocked; discard |
| 9 | Student account | No admin pages exist in the menu |
| 10 | Prolog: `explain('90000002','AI.466').` | Same two missing prerequisites |
