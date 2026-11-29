---
name: protocol-uti-abx
description: Stage 4 (STUDY-LIFECYCLE) protocol v0.1 for UTI-ABX paper 1 - who gets which antibiotic and a urine culture for an incident UTI in All of Us, by sex, race and ethnicity, Hispanic origin and SES, against IDSA 2010, FDA 2016 and Beers 2023
---

# PROTOCOL — UTI-ABX, paper 1: who gets which antibiotic (v0.1, draft for the PI)

> Stage 4. No counts and no participant data. Variables: `MEASURES-UTI-ABX-2026-11-29.md` and `VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv`. Analyses: `ANALYSIS-MAP-UTI-ABX-2026-11-29.csv`. DAG: `dag-UTI-ABX.txt`. Changes after the PI signs go in `AMENDMENTS-UTI-ABX-2026-11-29.md`.

## 0. Prespecification status (read first)

This protocol is **not prespecified in the strict sense**. The U01 code that implements it already ran four times on the real cohort (exploratory runs v1–v4, 2026-11-28), and estimates from v1–v3 were seen in the project while fixing disclosure problems. This was the PI's decision (no blinding or staged gate). The protocol therefore:
- fixes the definitions and the primary analysis **now**, before the confirmatory run (U01 v5), so the paper reports what this file says and not a choice made after seeing more results;
- labels every analysis primary, secondary or exploratory here, and the manuscript states that earlier exploratory runs existed (DEV0 in the amendments file);
- uses the commit SHA of the PI-signed version as its stamp. Any later change is an amendment with "estimate visible: yes".

## 1. Header
- Study: UTI-ABX (paper 1 of the UTI, recurrence and antibiotics program; successor of RUTI-RCC) · Repo: `jcaleb1908-lgtm/RUTI-RCC` (canonical repo for both, M40)
- Tier: Controlled · CDR: C2025Q4R6 (v9, data through 2025-01-01) · Workspace: `wb-silky-artichoke-2408`
- Team: PI Dra. Yaritza Inostroza-Nieves; protocol Valeria Román; workspace and code Jonathan
- Concept: `CONCEPT-UTI-ABX-2026-11-29.md` · Literature: `LIT-REVIEW-UTI-ABX-2026-11-29.md` · Limitations: `EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md` · Feasibility: `FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md`
- Code: `pipeline/U01_uti_study.py` part Q-A, definitions in `pipeline/uti_study.py` (`SPEC`); reuses the RUTI-RCC F02/F03 state
- Reporting: STROBE and RECORD (RECORD-PE for the drug data)

## 2. Objectives
1. **Primary.** In women 18–64 with uncomplicated cystitis, estimate how often the index antibiotic is not first-line (fluoroquinolone or beta-lactam), overall and by race and ethnicity, age, income, education and insurance, as adjusted prevalence ratios and adjusted percentages.
2. **Secondary.** (a) The same for fluoroquinolone vs first-line; (b) the index antibiotic in all treated adults, women ≥ 65 and men; (c) urine culture within 7 days; (d) Hispanic origin among Hispanic participants; (e) change in fluoroquinolone use at the FDA communication of 2016-05-12, overall and by group; (f) Beers 2023 checks.
3. **Exploratory.** Between-site share of each gap (models with and without EHR site); trends 2008–2023 by group.

## 3. Design table (descriptive cross-sectional study at the index UTI)

| Element | Specification |
|---|---|
| Eligibility | (1) A qualifying UTI episode (RUTI-RCC protocol §5: UTI code, 31-day fixed window, confirmed by a urinary-active antibiotic within ±3 d or a urine culture within ±7 d) with no UTI episode in the 365 d before; (2) index date 2008-01-01 to 2023-12-31; (3) age ≥ 18; (4) in the 365 d before: ≥ 1 EHR visit and EHR condition and drug data; (5) no ESRD, dialysis or kidney transplant before; (6) sex recorded female or male; (7) an antibiotic course started within ±3 d. One index UTI per person (the first that passes) |
| Primary population | Uncomplicated cystitis: women 18–64, lower-tract episode, outpatient or ED setting, none of: UTI-in-pregnancy code within 30 d, catheter, neurogenic bladder, congenital urologic anomaly, kidney transplant status, kidney stones, immunosuppression (all before or at the index UTI) |
| Groups compared | Race and ethnicity, Hispanic origin, age group, income, education, insurance (survey, The Basics), sex (in all-adult analyses), index year, setting |
| Outcome | Index antibiotic class (course start within ±3 d): nitrofurantoin, fosfomycin, TMP-SMX, fluoroquinolone, penicillin, cephalosporin, carbapenem/aztreonam, other, two or more classes. Guideline group: first-line (nitrofurantoin, fosfomycin, TMP-SMX; Gupta 2011, PMID 21292654), fluoroquinolone, beta-lactam, other or several. Urine culture within ±7 d |
| Time point | The index UTI (no follow-up needed for paper 1) |
| Target population | All of Us participants with EHR who were treated for an incident UTI at a participating site (AL1, M41) |
| Estimand | Adjusted prevalence ratio and adjusted percentage (standardized to the observed covariate distribution) of a non-first-line antibiotic for each group level vs its reference |
| Adjustment | Mutual adjustment for the group variables plus index year, setting and EHR site (fixed effect; sites with < 300 people or < 21 events or non-events pooled). See §5 for why this is a description of gaps, not a causal effect |
| Missing data | Survey non-response ("skip", "prefer not to answer", "don't know") is its own level (M9). No imputation; complete-case version as a sensitivity |

## 4. Concept roots
Every code set is taken unchanged from the RUTI-RCC protocol (Appendix A) and resolved by name in the CDR by F00 (no typed IDs, M2): UTI codes (§5.1), urine culture LOINC and SNOMED (§5.3, O14), antibiotic ingredients by class (§6.1, Appendix A.3), ESRD/dialysis/transplant (§4), complicating factors (catheter, neurogenic bladder, congenital urologic anomaly, kidney transplant status Z94.0 / V42.0, stones, immunosuppression; Appendix A.1, A.5), UTI-in-pregnancy codes (ICD-10 O23.*, O86.2*; ICD-9 pregnancy UTI codes are not used, a gap to note under L9), creatinine LOINC 2160-0 and 38483-4 (O9). New sets for UTI-ABX are listed in `MEASURES` with "new" in the source column and must pass the F00 name check before the confirmatory run.

## 5. DAG
`dag-UTI-ABX.txt` (dagitty, 2026-11-29). For paper 1 the question is descriptive: does prescribing differ by group, and how much remains after accounting for where and when people were treated? Race, ethnicity and SES are not treated as causes that can be intervened on. Adjusting for clinical factors that lie on the path from group to prescribing (for example allergy, which can be more common in some groups because of past care) would hide part of a real gap, so the primary model adjusts only for the other group variables, year, setting and site. A clinical-adjusted model (adding penicillin allergy, diabetes, CKD, prior antibiotic courses) is a secondary row, labelled as such (M22).

## 6. Design timeline
Look-back 365 d → index UTI (day 0) → antibiotic window −3 to +3 d → culture window −7 to +7 d. No follow-up. Survey answers come from enrollment, which may be before or after day 0 (L5).

## 7. Planned cohort-flow figure
Steps, in order, as in `U01.flow`: qualifying UTI with no UTI in the prior 365 d → index 2008–2023 → age ≥ 18 → observed in the year before → no ESRD, dialysis or transplant → sex female or male → treated within ±3 d → [split] uncomplicated cystitis women 18–64 / women ≥ 65 otherwise uncomplicated / everyone else. Numbers come from the masked flow (`aou_core.flow_mask`).

## 8. Analysis plan (detail in the analysis map)
| ID | Label | What |
|---|---|---|
| A1 | descriptive | Index antibiotic by drug and guideline group, all treated adults, overall and by each stratifier (`abx_all`, `guide_all`) |
| A2 | descriptive (main table) | The same in uncomplicated cystitis (`guide_uncomp`, `abx_uncomp`); women ≥ 65 (`guide_uncomp65`); men (`guide_men`) |
| A3 | **primary** | Modified Poisson (log link, SE clustered by site): non-first-line vs first-line in uncomplicated cystitis; adjusted PR and adjusted % by race and ethnicity, age, income, education, insurance; plus year, setting, site (`pr_nonfirst`); logistic ORs alongside (`or_nonfirst`) |
| A4 | secondary | Fluoroquinolone vs first-line, uncomplicated (`pr_fq_uncomp`) and all adults with clinical terms (`pr_fq_all`) |
| A5 | secondary | Urine culture within 7 d (`culture`, `culture_uncomp`, `pr_culture`) |
| A6 | exploratory | Without the site term (`or_nonfirst_nosite`, `or_culture_nosite`) |
| A7 | secondary | Hispanic origin among Hispanic participants, reference Mexican (`or_fq_hisp`; PR version to add) |
| A8 | secondary | Interrupted time series at 2016-05-12, overall and by race and ethnicity, insurance, income (`its`); placebo date 2012-05-12 (`its_placebo`, negative control) |
| A9 | descriptive | Beers 2023 checks (`beers`); yearly mix (`trend_all`, `trend_uncomp`) |
| A10 | secondary | Clinical-adjusted A3 (adds penicillin allergy, diabetes, CKD, prior antibiotic courses) **to add** |
| S1–S8 | sensitivity | See the analysis map; S2–S8 are **to add to U01** before the confirmatory run |

Planned subgroups (M25): every A3 level is reported, including "not estimable" rows; the Hispanic-origin analysis covers Puerto Rican, Mexican, Dominican, Cuban, Salvadoran, Colombian, Spanish, Ecuadorian, Honduran, more than one, other or not stated.

Interpretation rule, fixed now: a gap is described as present when the 95% CI of the adjusted PR excludes 1 in A3. No multiplicity correction for the primary (one model); secondary and exploratory results are reported as estimates with CIs, without significance language.

## 9. Feasibility thresholds
- Every PR, OR or level change is shown only when each compared level has ≥ 21 events and ≥ 21 non-events (O19 carried over).
- Events per parameter ≥ 10 for each model; parameters counted as levels minus 1 per categorical term, plus 1 for year, plus site levels after pooling (M26).
- The feasibility check (masked aggregates) expects these to pass for the main groups and to fail for small Hispanic origins and Puerto Rican men; those stay descriptive (L16).

## 10. Version criteria (fixed before the confirmatory run)
A definition may change only if (a) a name check in F00 shows a wrong or missing concept, (b) a disclosure check fails, or (c) the PI or a reviewer asks for it in writing. Each change is an amendment with its reason and "estimate visible" column. No change is made because a result looks weak or strong.

## 11. Disclosure
All of Us Data and Statistics Dissemination Policy: no count 1–20 shown or derivable. Every table goes through `aou_core.show` (counts 1–20 as `<=20`, complementary hiding, percentages blanked with their count), flows through `flow_mask`, and the U01 cross-table guard (`nested_show`, `crosstab_drug_and_group`, `disclosure_check`). The unmasked copy stays inside the Workbench (`internal_unmasked/`). Threshold to recheck against the current policy page before submission (date of check to be recorded here). Plan: `DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md`.

## 12. Decisions for the PI (D#)
| D# | Decision | Proposed |
|---|---|---|
| D1 | Paper 1 is Q-A only; Q-B, Q-C and Q-D get their own protocols | yes |
| D2 | Primary population uncomplicated cystitis, women 18–64 | yes |
| D3 | Primary measure adjusted PR (ORs in the supplement) | yes |
| D4 | Primary model adjusts for group variables, year, setting, site; clinical-adjusted model secondary | yes |
| D5 | Index window 2008–2023; one-year look-back | yes |
| D6 | Culture-only (untreated) index UTIs left out | yes |
| D7 | Race and ethnicity groups: NH White, NH Black, Hispanic, any other ≥ 500, other, not answered | yes |
| D8 | Sensitivities S2–S8 added to U01 before the confirmatory run | yes |
| D9 | Confirmatory run = U01 v5 on C2025Q4R6 before the credits end (2026-12-24) | yes |
| D10 | Target journal chosen at stage 12 (JOURNAL-SELECTION) | later |

## 13. Timeline
| Date | Step |
|---|---|
| 2026-11-29 | Protocol v0.1 to the PI and Valeria |
| by 2026-12-05 | PI signs (or amends); S2–S8 coded; synthetic test passes |
| by 2026-12-12 | U01 v5 confirmatory run; second-person disclosure check |
| by 2026-12-19 | Results tables and packet; copy outputs out of the Workbench |
| 2026-12-24 | Free credits end (buckets may be deleted) |
| ≥ 2 weeks before any abstract, poster or submission | Notify the All of Us program |

## Sign-off (prespecification stamp)
PI: Dra. Yaritza Inostroza-Nieves · Signed: ____ · Commit SHA: ____ (filled after the signing commit)
