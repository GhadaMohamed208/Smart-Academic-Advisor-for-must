% GENERATED FILE - do not edit. Source: data/*.json  (python scripts/export_prolog.py)
% Data status: CHART-EXTRACTED

:- dynamic data_status/1.
data_status('CHART-EXTRACTED').

:- dynamic program/2.
program('AI', 'Artificial Intelligence').
program('CS', 'Computer Science').
program('IS', 'Information Systems').

:- dynamic course/3.
course('MATH101', 'MATH101', 3).
course('PHY101', 'PHY101', 3).
course('UCOMP101', 'UCOMP101', 2).
course('CS.101', 'CS.101', 3).
course('CS.102', 'CS.102', 3).
course('UENGL101', 'UENGL101', 2).
course('UARAB101', 'UARAB101', 2).
course('MATH102', 'MATH102', 3).
course('CS.103', 'CS.103', 3).
course('IS.101', 'IS.101', 3).
course('PHY102', 'PHY102', 3).
course('CS.212', 'CS.212', 3).
course('CS.211', 'CS.211', 3).
course('MATH251', 'MATH251', 3).
course('ECE202', 'ECE202', 3).
course('AI.201', 'AI.201', 3).
course('CS.231', 'CS.231', 3).
course('IS.220', 'IS.220', 3).
course('MATH241', 'MATH241', 3).
course('CS.251', 'CS.251', 3).
course('AI.230', 'AI.230', 3).
course('MATH301', 'MATH301', 3).
course('AI.301', 'AI.301', 3).
course('AI.342', 'AI.342', 3).
course('IS.311', 'IS.311', 3).
course('CS.351', 'CS.351', 3).
course('AI.331', 'AI.331', 3).
course('AI.343', 'AI.343', 3).
course('CS.383', 'CS.383', 3).
course('CS.341', 'CS.341', 3).
course('CS.381', 'CS.381', 3).
course('AI.332', 'AI.332', 3).
course('AI.414', 'AI.414', 3).
course('CS.498', 'CS.498', 3).
course('AI.401', 'AI.401', 3).
course('AI.461', 'AI.461', 3).
course('AI.466', 'AI.466', 3).
course('AI.483', 'AI.483', 3).
course('AI.462', 'AI.462', 3).
course('CS.499', 'CS.499', 3).
course('UCOMM101', 'UCOMM101', 2).
course('UHUMN101', 'UHUMN101', 2).
course('UHUMN102', 'UHUMN102', 2).
course('UPRO101', 'UPRO101', 2).
course('UPL101', 'UPL101', 2).
course('UFA101', 'UFA101', 2).
course('UCNI101', 'UCNI101', 2).
course('UMART101', 'UMART101', 2).
course('UEGY101', 'UEGY101', 2).
course('UPA101', 'UPA101', 2).
course('ULM101', 'ULM101', 2).
course('UPES101', 'UPES101', 2).
course('UCC101', 'UCC101', 2).
course('UWEB101', 'UWEB101', 2).
course('CS.371', 'CS.371', 3).
course('AI.303', 'AI.303', 3).
course('AI.352', 'AI.352', 3).
course('AI.402', 'AI.402', 3).
course('AI.412', 'AI.412', 3).
course('AI.441', 'AI.441', 3).
course('AI.442', 'AI.442', 3).
course('AI.445', 'AI.445', 3).
course('AI.446', 'AI.446', 3).
course('AI.449', 'AI.449', 3).
course('AI.464', 'AI.464', 3).
course('AI.465', 'AI.465', 3).
course('TRAINING', 'TRAINING', 0).
course('CS.302', 'CS.302', 3).
course('CS.321', 'CS.321', 3).
course('IS.341', 'IS.341', 3).
course('CS.401', 'CS.401', 3).
course('CS.411', 'CS.411', 3).
course('CS.482', 'CS.482', 3).
course('CS.481', 'CS.481', 3).
course('CS.452', 'CS.452', 3).
course('CS.484', 'CS.484', 3).
course('CS.311', 'CS.311', 3).
course('CS.312', 'CS.312', 3).
course('CS.441', 'CS.441', 3).
course('CS.442', 'CS.442', 3).
course('CS.451', 'CS.451', 3).
course('IS.321', 'IS.321', 3).
course('IS.322', 'IS.322', 3).
course('IS.431', 'IS.431', 3).
course('IS.301', 'IS.301', 3).
course('IS.421', 'IS.421', 3).
course('IS.498', 'IS.498', 3).
course('IS.401', 'IS.401', 3).
course('IS.402', 'IS.402', 3).
course('IS.467', 'IS.467', 3).
course('IS.432', 'IS.432', 3).
course('IS.499', 'IS.499', 3).
course('IS.466', 'IS.466', 3).
course('IS.343', 'IS.343', 3).
course('IS.361', 'IS.361', 3).
course('IS.411', 'IS.411', 3).
course('IS.413', 'IS.413', 3).
course('IS.462', 'IS.462', 3).
course('IS.471', 'IS.471', 3).

:- dynamic offered/2.

:- dynamic prerequisite/3.
prerequisite('AI', 'MATH102', 'MATH101').
prerequisite('AI', 'CS.212', 'CS.102').
prerequisite('AI', 'CS.103', 'CS.102').
prerequisite('AI', 'CS.211', 'CS.102').
prerequisite('AI', 'ECE202', 'PHY102').
prerequisite('AI', 'MATH301', 'MATH102').
prerequisite('AI', 'CS.251', 'ECE202').
prerequisite('AI', 'AI.230', 'ECE202').
prerequisite('AI', 'AI.201', 'CS.212').
prerequisite('AI', 'CS.231', 'CS.212').
prerequisite('AI', 'IS.220', 'CS.212').
prerequisite('AI', 'IS.311', 'IS.220').
prerequisite('AI', 'CS.341', 'IS.311').
prerequisite('AI', 'CS.341', 'CS.103').
prerequisite('AI', 'CS.351', 'CS.251').
prerequisite('AI', 'CS.381', 'CS.251').
prerequisite('AI', 'AI.301', 'AI.201').
prerequisite('AI', 'AI.342', 'AI.201').
prerequisite('AI', 'AI.331', 'AI.230').
prerequisite('AI', 'AI.343', 'AI.201').
prerequisite('AI', 'AI.343', 'MATH301').
prerequisite('AI', 'CS.383', 'MATH301').
prerequisite('AI', 'CS.383', 'CS.212').
prerequisite('AI', 'AI.332', 'AI.331').
prerequisite('AI', 'AI.414', 'AI.201').
prerequisite('AI', 'AI.414', 'CS.231').
prerequisite('AI', 'AI.461', 'AI.230').
prerequisite('AI', 'AI.466', 'MATH301').
prerequisite('AI', 'AI.466', 'AI.201').
prerequisite('AI', 'AI.483', 'CS.383').
prerequisite('AI', 'AI.483', 'AI.201').
prerequisite('AI', 'AI.462', 'AI.201').
prerequisite('AI', 'CS.499', 'CS.498').
prerequisite('AI', 'CS.371', 'MATH241').
prerequisite('AI', 'CS.371', 'CS.102').
prerequisite('AI', 'AI.303', 'AI.201').
prerequisite('AI', 'AI.352', 'AI.301').
prerequisite('AI', 'AI.352', 'AI.230').
prerequisite('AI', 'AI.402', 'AI.301').
prerequisite('AI', 'AI.402', 'CS.231').
prerequisite('AI', 'AI.412', 'AI.301').
prerequisite('AI', 'AI.441', 'AI.301').
prerequisite('AI', 'AI.442', 'AI.201').
prerequisite('AI', 'AI.445', 'AI.331').
prerequisite('AI', 'AI.446', 'AI.331').
prerequisite('AI', 'AI.449', 'AI.301').
prerequisite('AI', 'AI.464', 'AI.343').
prerequisite('AI', 'AI.465', 'MATH301').
prerequisite('CS', 'MATH102', 'MATH101').
prerequisite('CS', 'CS.212', 'CS.102').
prerequisite('CS', 'CS.103', 'CS.102').
prerequisite('CS', 'CS.211', 'CS.102').
prerequisite('CS', 'ECE202', 'PHY102').
prerequisite('CS', 'MATH301', 'MATH102').
prerequisite('CS', 'CS.251', 'ECE202').
prerequisite('CS', 'AI.230', 'ECE202').
prerequisite('CS', 'AI.201', 'CS.212').
prerequisite('CS', 'CS.231', 'CS.212').
prerequisite('CS', 'IS.220', 'CS.212').
prerequisite('CS', 'IS.311', 'IS.220').
prerequisite('CS', 'CS.341', 'IS.311').
prerequisite('CS', 'CS.341', 'CS.103').
prerequisite('CS', 'CS.351', 'CS.251').
prerequisite('CS', 'CS.381', 'CS.251').
prerequisite('CS', 'CS.302', 'CS.212').
prerequisite('CS', 'CS.302', 'MATH241').
prerequisite('CS', 'CS.321', 'MATH251').
prerequisite('CS', 'CS.321', 'CS.211').
prerequisite('CS', 'IS.341', 'CS.103').
prerequisite('CS', 'AI.343', 'AI.201').
prerequisite('CS', 'AI.343', 'MATH301').
prerequisite('CS', 'CS.383', 'MATH301').
prerequisite('CS', 'CS.383', 'CS.212').
prerequisite('CS', 'AI.414', 'AI.201').
prerequisite('CS', 'AI.414', 'CS.231').
prerequisite('CS', 'CS.411', 'CS.211').
prerequisite('CS', 'CS.411', 'CS.251').
prerequisite('CS', 'CS.482', 'CS.381').
prerequisite('CS', 'CS.481', 'CS.231').
prerequisite('CS', 'CS.481', 'CS.383').
prerequisite('CS', 'CS.499', 'CS.498').
prerequisite('CS', 'CS.452', 'CS.381').
prerequisite('CS', 'CS.484', 'CS.351').
prerequisite('CS', 'CS.311', 'CS.251').
prerequisite('CS', 'CS.312', 'CS.103').
prerequisite('CS', 'CS.371', 'MATH241').
prerequisite('CS', 'CS.371', 'CS.102').
prerequisite('CS', 'CS.441', 'CS.341').
prerequisite('CS', 'CS.442', 'CS.341').
prerequisite('CS', 'CS.451', 'CS.351').
prerequisite('CS', 'IS.321', 'MATH241').
prerequisite('CS', 'IS.322', 'MATH301').
prerequisite('CS', 'IS.322', 'AI.201').
prerequisite('CS', 'IS.431', 'MATH301').
prerequisite('CS', 'IS.431', 'CS.231').
prerequisite('CS', 'AI.483', 'CS.383').
prerequisite('CS', 'AI.483', 'AI.201').
prerequisite('CS', 'AI.464', 'AI.343').
prerequisite('IS', 'MATH102', 'MATH101').
prerequisite('IS', 'CS.212', 'CS.102').
prerequisite('IS', 'CS.103', 'CS.102').
prerequisite('IS', 'CS.211', 'CS.102').
prerequisite('IS', 'ECE202', 'PHY102').
prerequisite('IS', 'MATH301', 'MATH102').
prerequisite('IS', 'CS.251', 'ECE202').
prerequisite('IS', 'AI.230', 'ECE202').
prerequisite('IS', 'AI.201', 'CS.212').
prerequisite('IS', 'CS.231', 'CS.212').
prerequisite('IS', 'IS.220', 'CS.212').
prerequisite('IS', 'IS.311', 'IS.220').
prerequisite('IS', 'CS.341', 'IS.311').
prerequisite('IS', 'CS.341', 'CS.103').
prerequisite('IS', 'CS.351', 'CS.251').
prerequisite('IS', 'CS.381', 'CS.251').
prerequisite('IS', 'AI.342', 'AI.201').
prerequisite('IS', 'AI.342', 'CS.212').
prerequisite('IS', 'IS.341', 'CS.103').
prerequisite('IS', 'IS.322', 'AI.201').
prerequisite('IS', 'IS.322', 'MATH301').
prerequisite('IS', 'IS.321', 'MATH241').
prerequisite('IS', 'IS.421', 'IS.322').
prerequisite('IS', 'IS.402', 'IS.301').
prerequisite('IS', 'IS.431', 'MATH301').
prerequisite('IS', 'IS.431', 'CS.231').
prerequisite('IS', 'IS.432', 'IS.322').
prerequisite('IS', 'IS.499', 'IS.498').
prerequisite('IS', 'IS.466', 'CS.351').
prerequisite('IS', 'CS.371', 'MATH241').
prerequisite('IS', 'CS.371', 'CS.102').
prerequisite('IS', 'CS.312', 'CS.103').
prerequisite('IS', 'CS.441', 'CS.341').
prerequisite('IS', 'CS.442', 'CS.341').
prerequisite('IS', 'CS.482', 'CS.381').
prerequisite('IS', 'CS.484', 'CS.351').
prerequisite('IS', 'IS.343', 'IS.220').
prerequisite('IS', 'IS.361', 'CS.103').
prerequisite('IS', 'IS.411', 'IS.322').
prerequisite('IS', 'IS.413', 'IS.220').
prerequisite('IS', 'IS.462', 'IS.322').

:- dynamic corequisite/3.

:- dynamic min_credits_required/3.
min_credits_required('AI', 'AI.465', 98).
min_credits_required('IS', 'IS.471', 98).

:- dynamic category/4.
category('AI', 'core', mandatory, 0).
category('AI', 'UE', elective, 3).
category('AI', 'OC', elective, 3).
category('AI', 'EC', elective, 4).
category('AI', 'training', mandatory, 0).
category('CS', 'core', mandatory, 0).
category('CS', 'UE', elective, 3).
category('CS', 'OC', elective, 3).
category('CS', 'EC', elective, 4).
category('CS', 'training', mandatory, 0).
category('IS', 'core', mandatory, 0).
category('IS', 'UE', elective, 3).
category('IS', 'OC', elective, 3).
category('IS', 'EC', elective, 4).
category('IS', 'training', mandatory, 0).

:- dynamic category_course/3.
category_course('AI', 'core', 'MATH101').
category_course('AI', 'core', 'PHY101').
category_course('AI', 'core', 'UCOMP101').
category_course('AI', 'core', 'CS.101').
category_course('AI', 'core', 'CS.102').
category_course('AI', 'core', 'UENGL101').
category_course('AI', 'core', 'UARAB101').
category_course('AI', 'core', 'MATH102').
category_course('AI', 'core', 'CS.103').
category_course('AI', 'core', 'IS.101').
category_course('AI', 'core', 'PHY102').
category_course('AI', 'core', 'CS.212').
category_course('AI', 'core', 'CS.211').
category_course('AI', 'core', 'MATH251').
category_course('AI', 'core', 'ECE202').
category_course('AI', 'core', 'AI.201').
category_course('AI', 'core', 'CS.231').
category_course('AI', 'core', 'IS.220').
category_course('AI', 'core', 'MATH241').
category_course('AI', 'core', 'CS.251').
category_course('AI', 'core', 'AI.230').
category_course('AI', 'core', 'MATH301').
category_course('AI', 'core', 'AI.301').
category_course('AI', 'core', 'AI.342').
category_course('AI', 'core', 'IS.311').
category_course('AI', 'core', 'CS.351').
category_course('AI', 'core', 'AI.331').
category_course('AI', 'core', 'AI.343').
category_course('AI', 'core', 'CS.383').
category_course('AI', 'core', 'CS.341').
category_course('AI', 'core', 'CS.381').
category_course('AI', 'core', 'AI.332').
category_course('AI', 'core', 'AI.414').
category_course('AI', 'core', 'CS.498').
category_course('AI', 'core', 'AI.401').
category_course('AI', 'core', 'AI.461').
category_course('AI', 'core', 'AI.466').
category_course('AI', 'core', 'AI.483').
category_course('AI', 'core', 'AI.462').
category_course('AI', 'core', 'CS.499').
category_course('AI', 'UE', 'UCOMM101').
category_course('AI', 'UE', 'UHUMN101').
category_course('AI', 'UE', 'UHUMN102').
category_course('AI', 'UE', 'UPRO101').
category_course('AI', 'UE', 'UPL101').
category_course('AI', 'UE', 'UFA101').
category_course('AI', 'UE', 'UCNI101').
category_course('AI', 'OC', 'UMART101').
category_course('AI', 'OC', 'UEGY101').
category_course('AI', 'OC', 'UPA101').
category_course('AI', 'OC', 'ULM101').
category_course('AI', 'OC', 'UPES101').
category_course('AI', 'OC', 'UCC101').
category_course('AI', 'OC', 'UWEB101').
category_course('AI', 'EC', 'CS.371').
category_course('AI', 'EC', 'AI.303').
category_course('AI', 'EC', 'AI.352').
category_course('AI', 'EC', 'AI.402').
category_course('AI', 'EC', 'AI.412').
category_course('AI', 'EC', 'AI.441').
category_course('AI', 'EC', 'AI.442').
category_course('AI', 'EC', 'AI.445').
category_course('AI', 'EC', 'AI.446').
category_course('AI', 'EC', 'AI.449').
category_course('AI', 'EC', 'AI.464').
category_course('AI', 'EC', 'AI.465').
category_course('AI', 'training', 'TRAINING').
category_course('CS', 'core', 'MATH101').
category_course('CS', 'core', 'PHY101').
category_course('CS', 'core', 'UCOMP101').
category_course('CS', 'core', 'CS.101').
category_course('CS', 'core', 'CS.102').
category_course('CS', 'core', 'UENGL101').
category_course('CS', 'core', 'UARAB101').
category_course('CS', 'core', 'MATH102').
category_course('CS', 'core', 'CS.103').
category_course('CS', 'core', 'IS.101').
category_course('CS', 'core', 'PHY102').
category_course('CS', 'core', 'CS.212').
category_course('CS', 'core', 'MATH251').
category_course('CS', 'core', 'CS.211').
category_course('CS', 'core', 'ECE202').
category_course('CS', 'core', 'AI.201').
category_course('CS', 'core', 'CS.231').
category_course('CS', 'core', 'MATH241').
category_course('CS', 'core', 'IS.220').
category_course('CS', 'core', 'CS.251').
category_course('CS', 'core', 'AI.230').
category_course('CS', 'core', 'MATH301').
category_course('CS', 'core', 'CS.302').
category_course('CS', 'core', 'IS.311').
category_course('CS', 'core', 'CS.321').
category_course('CS', 'core', 'CS.351').
category_course('CS', 'core', 'AI.343').
category_course('CS', 'core', 'CS.383').
category_course('CS', 'core', 'CS.341').
category_course('CS', 'core', 'IS.341').
category_course('CS', 'core', 'CS.381').
category_course('CS', 'core', 'AI.414').
category_course('CS', 'core', 'CS.401').
category_course('CS', 'core', 'CS.498').
category_course('CS', 'core', 'CS.411').
category_course('CS', 'core', 'CS.482').
category_course('CS', 'core', 'CS.481').
category_course('CS', 'core', 'CS.499').
category_course('CS', 'core', 'CS.452').
category_course('CS', 'core', 'CS.484').
category_course('CS', 'UE', 'UCOMM101').
category_course('CS', 'UE', 'UHUMN101').
category_course('CS', 'UE', 'UHUMN102').
category_course('CS', 'UE', 'UPRO101').
category_course('CS', 'UE', 'UPL101').
category_course('CS', 'UE', 'UFA101').
category_course('CS', 'UE', 'UCNI101').
category_course('CS', 'OC', 'UMART101').
category_course('CS', 'OC', 'UEGY101').
category_course('CS', 'OC', 'UPA101').
category_course('CS', 'OC', 'ULM101').
category_course('CS', 'OC', 'UPES101').
category_course('CS', 'OC', 'UCC101').
category_course('CS', 'OC', 'UWEB101').
category_course('CS', 'EC', 'CS.311').
category_course('CS', 'EC', 'CS.312').
category_course('CS', 'EC', 'CS.371').
category_course('CS', 'EC', 'CS.441').
category_course('CS', 'EC', 'CS.442').
category_course('CS', 'EC', 'CS.451').
category_course('CS', 'EC', 'IS.321').
category_course('CS', 'EC', 'IS.322').
category_course('CS', 'EC', 'IS.431').
category_course('CS', 'EC', 'AI.483').
category_course('CS', 'EC', 'AI.464').
category_course('CS', 'training', 'TRAINING').
category_course('IS', 'core', 'MATH101').
category_course('IS', 'core', 'PHY101').
category_course('IS', 'core', 'UCOMP101').
category_course('IS', 'core', 'CS.101').
category_course('IS', 'core', 'CS.102').
category_course('IS', 'core', 'UENGL101').
category_course('IS', 'core', 'UARAB101').
category_course('IS', 'core', 'MATH102').
category_course('IS', 'core', 'CS.103').
category_course('IS', 'core', 'IS.101').
category_course('IS', 'core', 'PHY102').
category_course('IS', 'core', 'CS.212').
category_course('IS', 'core', 'MATH251').
category_course('IS', 'core', 'CS.211').
category_course('IS', 'core', 'ECE202').
category_course('IS', 'core', 'CS.231').
category_course('IS', 'core', 'AI.201').
category_course('IS', 'core', 'IS.220').
category_course('IS', 'core', 'MATH241').
category_course('IS', 'core', 'CS.251').
category_course('IS', 'core', 'AI.230').
category_course('IS', 'core', 'MATH301').
category_course('IS', 'core', 'AI.342').
category_course('IS', 'core', 'IS.311').
category_course('IS', 'core', 'IS.301').
category_course('IS', 'core', 'CS.351').
category_course('IS', 'core', 'IS.322').
category_course('IS', 'core', 'CS.341').
category_course('IS', 'core', 'IS.341').
category_course('IS', 'core', 'IS.321').
category_course('IS', 'core', 'CS.381').
category_course('IS', 'core', 'IS.421').
category_course('IS', 'core', 'IS.498').
category_course('IS', 'core', 'IS.401').
category_course('IS', 'core', 'IS.402').
category_course('IS', 'core', 'IS.467').
category_course('IS', 'core', 'IS.431').
category_course('IS', 'core', 'IS.432').
category_course('IS', 'core', 'IS.499').
category_course('IS', 'core', 'IS.466').
category_course('IS', 'UE', 'UCOMM101').
category_course('IS', 'UE', 'UHUMN101').
category_course('IS', 'UE', 'UHUMN102').
category_course('IS', 'UE', 'UPRO101').
category_course('IS', 'UE', 'UPL101').
category_course('IS', 'UE', 'UFA101').
category_course('IS', 'UE', 'UCNI101').
category_course('IS', 'OC', 'UMART101').
category_course('IS', 'OC', 'UEGY101').
category_course('IS', 'OC', 'UPA101').
category_course('IS', 'OC', 'ULM101').
category_course('IS', 'OC', 'UPES101').
category_course('IS', 'OC', 'UCC101').
category_course('IS', 'OC', 'UWEB101').
category_course('IS', 'EC', 'CS.371').
category_course('IS', 'EC', 'CS.312').
category_course('IS', 'EC', 'CS.441').
category_course('IS', 'EC', 'CS.442').
category_course('IS', 'EC', 'CS.482').
category_course('IS', 'EC', 'CS.484').
category_course('IS', 'EC', 'IS.343').
category_course('IS', 'EC', 'IS.361').
category_course('IS', 'EC', 'IS.411').
category_course('IS', 'EC', 'IS.413').
category_course('IS', 'EC', 'IS.462').
category_course('IS', 'EC', 'IS.471').
category_course('IS', 'training', 'TRAINING').

:- dynamic total_credits/2.
total_credits('AI', 140).

:- dynamic study_plan/3.
study_plan('AI', 1, ['MATH101', 'PHY101', 'UCOMP101', 'CS.101', 'CS.102', 'UENGL101', 'UARAB101']).
study_plan('AI', 2, ['MATH102', 'CS.103', 'IS.101', 'PHY102']).
study_plan('AI', 3, ['CS.212', 'CS.211', 'MATH251', 'ECE202']).
study_plan('AI', 4, ['AI.201', 'CS.231', 'IS.220', 'MATH241', 'CS.251', 'AI.230']).
study_plan('AI', 5, ['MATH301', 'AI.301', 'AI.342', 'IS.311', 'CS.351', 'AI.331']).
study_plan('AI', 6, ['AI.343', 'CS.383', 'CS.341', 'CS.381', 'AI.332']).
study_plan('AI', 7, ['AI.414', 'CS.498', 'AI.401', 'AI.461']).
study_plan('AI', 8, ['AI.466', 'AI.483', 'AI.462', 'CS.499', 'TRAINING']).
study_plan('CS', 1, ['MATH101', 'PHY101', 'UCOMP101', 'CS.101', 'CS.102', 'UENGL101', 'UARAB101']).
study_plan('CS', 2, ['MATH102', 'CS.103', 'IS.101', 'PHY102']).
study_plan('CS', 3, ['CS.212', 'MATH251', 'CS.211', 'ECE202']).
study_plan('CS', 4, ['AI.201', 'CS.231', 'MATH241', 'IS.220', 'CS.251', 'AI.230']).
study_plan('CS', 5, ['MATH301', 'CS.302', 'IS.311', 'CS.321', 'CS.351']).
study_plan('CS', 6, ['AI.343', 'CS.383', 'CS.341', 'IS.341', 'CS.381']).
study_plan('CS', 7, ['AI.414', 'CS.401', 'CS.498', 'CS.411', 'CS.482']).
study_plan('CS', 8, ['CS.481', 'CS.499', 'CS.452', 'CS.484', 'TRAINING']).
study_plan('IS', 1, ['MATH101', 'PHY101', 'UCOMP101', 'CS.101', 'CS.102', 'UENGL101', 'UARAB101']).
study_plan('IS', 2, ['MATH102', 'CS.103', 'IS.101', 'PHY102']).
study_plan('IS', 3, ['CS.212', 'MATH251', 'CS.211', 'ECE202']).
study_plan('IS', 4, ['CS.231', 'AI.201', 'IS.220', 'MATH241', 'CS.251', 'AI.230']).
study_plan('IS', 5, ['MATH301', 'AI.342', 'IS.311', 'IS.301', 'CS.351']).
study_plan('IS', 6, ['IS.322', 'CS.341', 'IS.341', 'IS.321', 'CS.381']).
study_plan('IS', 7, ['IS.421', 'IS.498', 'IS.401', 'IS.402', 'IS.467']).
study_plan('IS', 8, ['IS.431', 'IS.432', 'IS.499', 'IS.466', 'TRAINING']).

:- dynamic elective_slot/4.
elective_slot('AI', 2, 'UE', 3).
elective_slot('AI', 3, 'OC', 3).
elective_slot('AI', 6, 'EC', 1).
elective_slot('AI', 7, 'EC', 2).
elective_slot('AI', 8, 'EC', 1).
elective_slot('CS', 2, 'UE', 3).
elective_slot('CS', 3, 'OC', 3).
elective_slot('CS', 5, 'EC', 1).
elective_slot('CS', 6, 'EC', 1).
elective_slot('CS', 7, 'EC', 1).
elective_slot('CS', 8, 'EC', 1).
elective_slot('IS', 2, 'UE', 3).
elective_slot('IS', 3, 'OC', 3).
elective_slot('IS', 5, 'EC', 1).
elective_slot('IS', 6, 'EC', 1).
elective_slot('IS', 7, 'EC', 1).
elective_slot('IS', 8, 'EC', 1).

:- dynamic planning_load/2.
planning_load('Fall', 18).
planning_load('Spring', 18).

:- dynamic min_gpa/1.

:- dynamic conditions_unknown/1.
conditions_unknown('TRAINING').

:- dynamic credits_unknown/1.
credits_unknown('TRAINING').
