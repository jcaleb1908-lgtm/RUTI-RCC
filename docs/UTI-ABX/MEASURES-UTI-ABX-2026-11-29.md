---
name: measures-uti-abx
description: Stage 4 (STUDY-LIFECYCLE) variable document for UTI-ABX paper 1; the rows live in VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv
---

# MEASURES — UTI-ABX

> Stage 4. No counts and no participant data. The full table (32 variables, template columns) is `VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv`; the variable-definitions PDF (deliverable 1) is built from it. Code sets are the RUTI-RCC sets in `pipeline/_config.py` `CODE_SETS`, resolved by name in the CDR by F00 (M2); nothing is typed as a concept ID.

## Rules that apply to every variable
- **Absence of a record is "no recorded evidence"**, never "absent" (M43). A complicating factor not coded before the index UTI counts as not present, which is why the uncomplicated group may hold some complicated cases (L9).
- **Survey non-response is a level** ("Not answered"), never a deletion (M9).
- **Race and ethnicity** come from a printed crosswalk with Hispanic origin first; no substring matching (M10).
- **Windows** are relative to the index UTI (E1) or the index antibiotic start (T0, within ±3 d of E1); each is written once in `uti_study.SPEC`.
- **Birth year only** (RUTI-RCC O6): age is accurate to about ±1 year.

## Groups of variables
| Group | Variables | Role |
|---|---|---|
| Cohort | uti_episode, index_uti_E1, ep_type, esrd, sex | population and exclusions |
| Primary subset | uncomplicated_cystitis and its factors (pregnancy_code, catheter, neuro_bladder, congenital_uro, kidney_tx, stones, immunosuppression); uncomplicated_women_65plus | population |
| Outcomes | index_abx, guideline_group, nonfirst_line (primary), culture_done | outcome |
| Groups compared | race_group, hisp_origin, age_group, income, education, insurance, sex | exposure (descriptive) |
| Adjusters | t0_year, setting, ehr_site (primary); pcn_allergy, diabetes, ckd_egfr, prior_abx_courses (A10 only) | adjustment |
| Sensitivity | years_t0_to_enrollment | S6 |

## New for UTI-ABX (not in the RUTI-RCC protocol)
uncomplicated_cystitis, uncomplicated_women_65plus, pregnancy_code, nonfirst_line, guideline_group, hisp_origin groups beyond Puerto Rican, ehr_site pooling. Each passes the F00 name check and its resolved names are printed in the U01 output before the confirmatory run.
