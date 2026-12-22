# Profile field registry (v0)

**Status: designed (Day 5, 22 Dec 2026).** Every question field a rule may use, its type and its allowed values. Rules can only use names and values from this table, so a typo fails CI instead of quietly giving every student UNKNOWN (R5).

`validate_research.py` reads the table below. In Week 2 it becomes a Python module in `backend/app/profile/`, and this page describes it.

## How answers work

- **Every question can be skipped or answered "Not sure".** Both leave the field out of the profile, and a missing field gives UNKNOWN, never TRUE or FALSE.
- **Answers are never stored or logged** (ADR 0001). They exist only in the browser and in the request.
- **Ask only what a rule needs.** No date of birth, PPS or National Insurance number, bank details, income documents or diagnoses.

## Fields

| Field | Type | Allowed values | Question | Used by |
| --- | --- | --- | --- | --- |
| `study_jurisdiction` | enum | `ROI`, `NI`, `GB`, `other` | Where is your college or university? | SCL |
| `study_level` | enum | `undergraduate`, `postgraduate` | What level is your course? | SCL |
| `study_mode` | enum | `full_time`, `part_time` | Do you study full-time or part-time? | SCL |
| `course_qualification` | enum | `first_degree`, `foundation_degree`, `cert_he`, `dip_he`, `hnc`, `hnd`, `other` | What will your course lead to? | SCL |
| `institution_publicly_funded` | boolean | `true`, `false` | Not asked. Filled in from `institutions` when the student picks their college | SCL |
| `nationality_status` | enum | `uk_citizen`, `irish_citizen`, `uk_settled_status`, `other` | Which of these describes you? | SCL |
| `ordinary_residence` | enum | `ROI`, `NI`, `GB`, `other` | Where do you normally live, when you're not away studying? | SCL |
| `lived_in_uk_ci_iom_3_years_before_course` | boolean | `true`, `false` | Did you live in the UK, the Channel Islands or the Isle of Man for the 3 years before your course started? | SCL |
| `has_previous_honours_degree` | boolean | `true`, `false` | Do you already have an honours degree? | SCL |
| `rent_payer` | enum | `student`, `parent`, `other`, `nobody` | Who pays your rent? | RTC student, RTC parent |
| `rental_property_in_state` | boolean | `true`, `false` | Is the home you rent in the Republic of Ireland? | RTC student, RTC parent |
| `rental_is_sole_residence` | boolean | `true`, `false` | Is it the only home available to you? | RTC student |
| `rental_is_term_time_residence` | boolean | `true`, `false` | Is it where you live during term? | RTC parent |
| `landlord_relationship` | enum | `none`, `parent`, `other_relative` | Is your landlord related to you or your family? | RTC student, RTC parent |
| `landlord_is_housing_body` | boolean | `true`, `false` | Is your landlord a Housing Association or Approved Housing Body? | RTC student, RTC parent |
| `receives_state_housing_support` | boolean | `true`, `false` | Is your rent supported by HAP, Rent Supplement or the Rental Accommodation Scheme? | RTC student, RTC parent |
| `course_on_revenue_approved_list` | boolean | `true`, `false` | Is your course on Revenue's approved list for tuition fee relief? | RTC student, RTC parent |
| `age_at_start_of_first_course_tax_year` | integer | 0 to 120 | How old were you on 1 January of the year you first started an approved course? | RTC parent |
| `student_has_income_tax_liability` | boolean | `true`, `false` | Will you pay any Income Tax in Ireland for this tax year? | RTC student |
| `parent_has_income_tax_liability` | boolean | `true`, `false` | Does the parent who pays your rent pay Income Tax in Ireland? | RTC parent |

| `dependent_children` | integer | 0 to 20 | How many dependent children are in your household? | not used yet |
| `other_household_students` | integer | 0 to 20 | How many other people in your household are in full-time college or further education (or an approved part-time course) this year? | not used yet |
| `household_income_eur` | money | `EUR` | What was your household's total income before tax last calendar year? | not used yet |

RTC = Rent Tax Credit. SCL = SFNI Student Contribution Loan.

## Design notes

- **`study_level` and `study_mode` were one field** (`study_level_and_mode`). Two facts in one field can't be half-known: a student who knows they're an undergraduate but hasn't chosen a mode would have given UNKNOWN for both. Other schemes also need them separately.
- **Places use the same codes everywhere:** `ROI`, `NI`, `GB`, `other`. GB is separate from NI because funding differs between them.
- **`age_at_start_of_first_course_tax_year` asks for an age, not a date of birth.** It's the only thing the rule needs.
- **Someone with both UK and Irish citizenship** can pick either. The rule accepts both.
- **`landlord_relationship`** covers the parent's relatives too, because Revenue excludes a parent's claim if the landlord is related to either of them "in any way". If only the parent is related, the answer is `other_relative`.
- **`money` is a band, not an exact figure** (ADR 0009). The form builds the bands from the limits in the recorded rules, after asking about children and other students, so no band straddles a limit. An exact figure is optional.
- **`household_income_eur` is only as exact as the question.** SUSI counts *reckonable* income, which leaves out some payments, such as Child Benefit. Results close to a limit must say so.

## Adding a field

1. Check that no existing field already covers it.
2. Add a row here with a question a student can answer without help.
3. Use it in a rule. CI fails if the name or value doesn't match.
