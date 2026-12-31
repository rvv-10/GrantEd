# Profile field registry (v0)

**Status: implemented and tested (Day 12, 25 Dec 2026).** Every question field a rule may use, its type and its allowed values. Rules can only use names and values from this table, so a typo fails CI instead of quietly giving every student UNKNOWN (R5).

The API uses the same list in `backend/app/profile/fields.py`, and a test fails if the two differ. `validate_research.py` checks every rule against that file.

## How answers work

- **Every question can be skipped or answered "Not sure".** Both leave the field out of the profile, and a missing field gives UNKNOWN, never TRUE or FALSE.
- **Facts about the college aren't asked for.** GrantEd looks them up from the college the student picks, and refuses them in a request. If it doesn't hold one, the result lists it as something to check.
- **Answers are never stored or logged** (ADR 0001). They exist only in the browser and in the request. The student's tab keeps a copy until it closes (ADR 0013).
- **Ask only what a rule needs.** No date of birth, PPS or National Insurance number, bank details, income documents or diagnoses.

## Fields

| Field | Type | Allowed values | Question | Used by |
| --- | --- | --- | --- | --- |
| `study_jurisdiction` | enum | `ROI`, `NI`, `GB`, `other` | Where is your college or university? | SCL, SF, SM, TFR student, TFR parent, TFL, TFLF, NM, DSA, FSD, SPF, SPM, SAA, UV |
| `study_level` | enum | `undergraduate`, `postgraduate` | What level is your course? | SCL, SF, SM, TFR student, TFR parent, DSA, SAF, 1916, FSD, CNF, TA, QB, SPF, SPM, UV, DCU, MU, TUD, TCD, NUI |
| `study_mode` | enum | `full_time`, `part_time` | Do you study full-time or part-time? | SCL, SF, SM, TFR student, TFR parent, TFL, TFLF, NM, DSA, FSD, CNF, QB, SPF, SPM, DCU, MU, TUD, TCD |
| `course_qualification` | enum | `first_degree`, `foundation_degree`, `cert_he`, `dip_he`, `hnc`, `hnd`, `pgce_or_ite`, `graduate_entry_medicine`, `other` | What will your course lead to? | SCL, TFL, TFLF, NM, DSA, QB, UV |
| `institution_publicly_funded` | boolean | `true`, `false` | Not asked. Filled in from `institutions` when the student picks their college | SCL, SM, TFR student, TFR parent, NM, DSA, FSD |
| `ordinary_residence` | enum | `ROI`, `NI`, `GB`, `other` | Where do you normally live, when you're not away studying? | SCL, TFL, TFLF, NM, DSA, QB, UFAF, SAA, DCU, TCD |
| `lived_in_uk_ci_iom_3_years_before_course` | boolean | `true`, `false` | Did you live in the UK, the Channel Islands or the Isle of Man for the 3 years before your course started? | SCL, TFL, TFLF, NM, DSA |
| `lived_in_uk_eea_ch_3_years_before_course` | boolean | `true`, `false` | Did you live in the UK, the EEA (which includes Ireland) or Switzerland for the 3 years before your course started? | TFLF |
| `rent_payer` | enum | `student`, `parent`, `other`, `nobody` | Who pays your rent? | RTC student, RTC parent |
| `rental_property_in_state` | boolean | `true`, `false` | Is the home you rent in the Republic of Ireland? | RTC student, RTC parent |
| `rental_is_sole_residence` | boolean | `true`, `false` | Is it the only home available to you? | RTC student |
| `rental_is_term_time_residence` | boolean | `true`, `false` | Is it where you live during term? | RTC parent |
| `landlord_relationship` | enum | `none`, `parent`, `other_relative` | Is your landlord related to you or your family? | RTC student, RTC parent |
| `landlord_is_housing_body` | boolean | `true`, `false` | Is your landlord a council, a housing association (Approved Housing Body), a Government Minister or the Office of Public Works? A university or college isn't one of these | RTC student, RTC parent |
| `receives_state_housing_support` | boolean | `true`, `false` | Is your rent supported by HAP, Rent Supplement or the Rental Accommodation Scheme? | RTC student, RTC parent, SAA |
| `course_on_revenue_approved_list` | boolean | `true`, `false` | Is your course on Revenue's approved list for tuition fee relief? | RTC student, RTC parent, TFR student, TFR parent |
| `age_at_start_of_first_course_tax_year` | integer | 0 to 120 | How old were you on 1 January of the year you first started an approved course? | RTC parent |
| `student_has_income_tax_liability` | boolean | `true`, `false` | Will you pay any Income Tax in Ireland for this tax year? | RTC student, TFR student |
| `parent_has_income_tax_liability` | boolean | `true`, `false` | Does the parent who pays your rent or fees pay Income Tax in Ireland? | RTC parent, TFR parent |
| `dependent_children` | integer | 0 to 20 | How many dependent children are in your household? | SF, SM, 1916, TA, SPF, SPM |
| `other_household_students` | integer | 0 to 20 | How many other people in your household are in full-time college or further education (or an approved part-time course) this year? | SF, SM, 1916, TA, SPF, SPM |
| `household_income_eur` | money | `EUR` | What was your household's total income before tax in 2025? Leave out Child Benefit. If you were 23 or over when you started college and live away from your parents, count your own income and your partner's. Otherwise, count your own and your parents' or guardians'. Schemes for 2026/27 look at 2025 | SF, SM, 1916, CNF, TA, SPF, SPM |
| `citizenship` | enum | `irish`, `uk`, `eu_eea_swiss`, `other` | What's your citizenship? If you have more than one, pick the first that applies | SF, SCL, SM, TFL, TFLF, NM, DSA, FSD, SPF, SPM, UV, DCU, MU, TCD |
| `residence_last_5_years` | enum | `roi`, `uk_eu_eea_swiss`, `other` | In the 5 years before your course, where did you live for at least 3 of them? Pick the first one that's true | SF, SM, 1916, FSD, CNF, TA, SPF, SPM, UV, MU |
| `course_on_susi_approved_list` | boolean | `true`, `false` | Are your course and college on SUSI's approved list? | SF, SM, SPF, SPM |
| `course_above_highest_award` | boolean | `true`, `false` | Will your course give you a higher qualification than any you already have? | SF, SM, SAF, SPF, SPM |
| `is_repeating` | boolean | `true`, `false` | Are you repeating any part of your course this year? | SF, SM, TA, SPF, SPM, DCU, MU |
| `uk_immigration_status` | enum | `settled`, `pre_settled`, `other`, `none` | Do you have settled or pre-settled status in the UK? | SCL, TFL, TFLF, NM, DSA |
| `highest_qualification` | enum | `none_from_college`, `below_degree`, `ordinary_degree`, `honours_degree`, `postgraduate` | What's the highest college or university qualification you already have? | SCL, TFR student, TFR parent, TFL, TFLF, NM, TA, UV |
| `course_length_years` | integer | 0 to 10 | How many years does your course last? Round down, so 18 months is 1 | SM, TFR student, TFR parent, SAF, 1916, FSD, SPF, SPM, SAA, MU |
| `receives_btea_or_vtos` | boolean | `true`, `false` | Do you get the Back to Education Allowance (BTEA) or a VTOS payment? | SM, SPM |
| `student_tuition_fees_eur` | money | `EUR` | How much do you pay yourself in tuition fees and student contribution this tax year? Leave out levies and anything a grant, scholarship or employer paid, and count at most €7,000 a course | TFR student |
| `parent_tuition_fees_eur` | money | `EUR` | How much does your parent pay in tuition fees and student contributions this tax year, for you and any other students? Leave out levies and anything a grant, scholarship or employer paid, and count at most €7,000 a course | TFR parent |
| `age_at_course_start` | integer | 0 to 120 | How old were you on the first day of your course's first academic year? | NM |
| `household_income_gbp` | money | `GBP` | What was your household's total income before tax in the 2024-25 tax year? Count your parents' income too, unless Student Finance NI classes you as an independent student. Then count your partner's. Schemes for 2026/27 look at 2024-25 | NM, QB |
| `has_disability_affecting_study` | boolean | `true`, `false` | Do you have a disability, long-term health condition, mental-health condition or learning difficulty that affects your studies? You can skip this | DSA, FSD, MU, TCD, NUI |
| `college_in_saf` | boolean | `true`, `false` | Not asked. Filled in from `institutions` when the student picks their college | SAF |
| `course_nfq_level` | integer | 1 to 10 | What level is your course on the National Framework of Qualifications (NFQ)? An honours degree is 8 | SF, SM, SAF, 1916, FSD, SPF, SPM, SAA, MU, TUD, TCD, NUI |
| `fee_status` | enum | `free_fees`, `eu`, `international` | What kind of tuition fees are you charged? | SAF, CNF, SAA, DCU, MU, TCD |
| `college_in_1916` | boolean | `true`, `false` | Not asked. Filled in from `institutions` when the student picks their college | 1916 |
| `first_time_in_higher_education` | boolean | `true`, `false` | Is your current course your first time in higher education? | SF, SM, 1916, TA |
| `household_long_term_welfare_payment` | boolean | `true`, `false` | Did you or anyone in your household get a long-term social welfare payment in 2025? Schemes for 2026/27 look at 2025 | 1916 |
| `college_in_fsd` | boolean | `true`, `false` | Not asked. Filled in from `institutions` when the student picks their college | FSD |
| `college` | enum | `dcu`, `maynooth`, `qub`, `tcd`, `tudublin`, `ucd`, `other` | Which college or university are you at, or starting at? | CNF, TA, QB, UFAF, SAA, DCU, MU, TUD, TCD, NUI |
| `is_first_year` | boolean | `true`, `false` | Are you starting, or in, the first year of your course? | SF, SM, CNF, TA, UV, DCU, MU, TUD, TCD, NUI |
| `is_woman` | boolean | `true`, `false` | Do you identify as female? You can skip this | TA, DCU, MU, TUD, TCD |
| `age_on_1_january_of_entry_year` | integer | 0 to 120 | How old were you on 1 January of the year you started this course? | TA, UV, DCU |
| `assessed_by_uk_funding_body` | boolean | `true`, `false` | Has a UK funding body, such as Student Finance NI, assessed you for student finance this year? | UFAF |
| `studies_by_distance_learning` | boolean | `true`, `false` | Do you study by distance learning? | UFAF |
| `study_area` | enum | `arts`, `business`, `computing`, `creative`, `education`, `engineering`, `health`, `hospitality`, `law`, `science`, `social` | What do you study, or plan to study? If your course mixes two of these, or none fits, choose “Not sure” so you don't miss anything | DCU, MU, TUD, TCD |

RTC = Rent Tax Credit. SCL = SFNI Student Contribution Loan. SF = SUSI fee grant. SM = SUSI maintenance grant. TFR = tuition fee tax relief. TFL = SFNI Tuition Fee Loan. NM = SFNI Maintenance Loan and Grant. DSA = Disabled Students' Allowance (NI). SAF = Student Assistance Fund. 1916 = 1916 Bursary. FSD = Fund for Students with Disabilities. CNF = UCD Cothrom na Féinne. TA = UCD Think Again. QB = Queen's Bursary. UFAF = University Financial Assistance Fund (QUB). SPF = SUSI postgraduate fee grant. SPM = SUSI postgraduate maintenance grant. SAA = Student Accommodation Assistance. UV = Uversity. DCU, MU, TCD and TUD = at least one of the awards of Dublin City University, Maynooth University, Trinity College Dublin or TU Dublin. NUI = the National University of Ireland's two grants.

## Design notes

- **The order, topics and choice labels are in `backend/app/profile/questionnaire.py`.** They're wording only, so they can't change a result. The first topic holds the questions that rule out the most others.
- **`residence_last_5_years`:** `roi` means at least 3 years in the Republic of Ireland. `uk_eu_eea_swiss` means at least 3 years in total across those places, but not 3 in the Republic.
- **`fee_status`:** `free_fees` means the State pays the tuition fees.
- **`study_jurisdiction` isn't asked if the student picks a college GrantEd knows.** It's filled in from the college.
- **`study_level` and `study_mode` were one field** (`study_level_and_mode`). Two facts in one field can't be half-known: a student who knows they're an undergraduate but hasn't chosen a mode would have given UNKNOWN for both. Other schemes also need them separately.
- **Places use the same codes everywhere:** `ROI`, `NI`, `GB`, `other`. GB is separate from NI because funding differs between them.
- **`age_at_start_of_first_course_tax_year` asks for an age, not a date of birth.** It's the only thing the rule needs.
- **`citizenship` and `uk_immigration_status` were one field** (`nationality_status`). An EU citizen with UK settled status fitted two of its answers, and SUSI and SFNI care about different ones.
- **More than one citizenship:** the form lists Irish first, then UK, then EU, EEA or Swiss. Every rule that accepts a later one accepts the earlier ones, so picking the first loses nothing.
- **`landlord_relationship`** covers the parent's relatives too, because Revenue excludes a parent's claim if the landlord is related to either of them "in any way". If only the parent is related, the answer is `other_relative`.
- **`money` is a band, not an exact figure** (ADR 0009). The form builds the bands from the limits in the recorded rules, after asking about children and other students, so no band straddles a limit. An exact figure is optional.
- **`household_income_eur` is only as exact as the question.** SUSI counts *reckonable* income, which leaves out some payments, such as Child Benefit. The question's hint follows SUSI's [applicant classes](https://www.susi.ie/eligibility-criteria/income/), the income rules' notes say what isn't counted, and a result just over a limit says to ask (`near_limit`).
- **`has_disability_affecting_study` is sensitive.** It's only a yes or no, never which condition, the student can skip it, and like every answer it's never stored (ADR 0001). It's health data, so the API accepts it only with `agrees_to_health_use: true`, and the browser never saves it (ADR 0012). Skipping it gives UNKNOWN, so the scheme still shows as one to check. The owner agreed to it on 22 Dec 2026.
- **`is_woman` is optional too.** Only UCD Think Again needs it, so ask it only when that scheme could still apply. Skipping it gives UNKNOWN. The owner agreed to it on 22 Dec 2026.

- **`study_area` is broad on purpose.** Colleges name thousands of courses, and a list of them would soon be out of date. An award accepts every area its courses could sensibly come under, so only a clear mismatch gives a no, and the exact course is still a check. There's no "something else" choice: a course that's a mix, or that none fits, is answered with "Not sure", which gives UNKNOWN and hides nothing.

## Adding a field

1. Check that no existing field already covers it.
2. Add a row here with a question a student can answer without help.
3. Add it to `backend/app/profile/fields.py`.
4. Use it in a rule. CI fails if the name or value doesn't match.
