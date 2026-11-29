---
name: protocol-uti-cer
description: Stage 4 (STUDY-LIFECYCLE) for UTI-CER, paper 2 - first antibiotic class vs failure, 12-month recurrence and pyelonephritis (new-user active comparator, IPTW), prophylaxis agents vs breakthrough UTI; a record of the analysis as run in U01 v4
---

# PROTOCOL — UTI-CER, paper 2: which first antibiotic leads to less recurrence (v0.1, record of the analysis as run, for the PI)

> No counts and no participant data. Results: `RESULTS-SUMMARY-UTI-CER-2026-11-29.md`. Analyses: `ANALYSIS-MAP-UTI-CER-2026-11-29.csv`. Shared with paper 1: cohort build, code sets (`MEASURES-UTI-ABX`, `VARIABLE_DEFINITIONS-UTI-ABX`), data and disclosure plan, IRB record and run log.

## 0. Prespecification status (read first)
This protocol is written **after** the analysis. Every analysis below was run in U01 v4 (code `269ef38612d7`, 2026-11-28; masked output `workbench_outputs/2026-11-28_U01v4_complete_output.txt`, PR #17), and its estimates were seen (DEV0 in `AMENDMENTS-UTI-CER-2026-11-29.md`). It records what was done so the paper can be reported and audited honestly. All estimates are **exploratory**. No new Workbench run is planned. The primary analysis named in §8 is the one the code labels primary (12-month recurrence); its main presentation (lower UTI only) is chosen after the balance table was seen, and the paper must say so.

## 1. Header
- Study ID: UTI-CER (paper 2 of the UTI program; paper 1 is UTI-ABX)
- PI: Dra. Yaritza Inostroza-Nieves · Protocol: Valeria Román · Workspace and code: Jonathan
- Data: All of Us Controlled Tier, CDR C2025Q4R6 (data through 2025-01-01), workspace `wb-silky-artichoke-2408`
- Code: RUTI-RCC `pipeline/U01_uti_study.py`, `pipeline/uti_study.py` (`build_cer`, `build_proph`, `iptw_cox`), version label `UTI-ABX-2026.11.28-v4`

## 2. Objectives
1. Primary (Q-B): among new users treated with one study class for an incident UTI, compare the hazard of a recurrent UTI within 12 months for TMP-SMX, fluoroquinolone and beta-lactam vs nitrofurantoin/fosfomycin.
2. Secondary (Q-B): 30-day treatment failure; recurrence over all follow-up; pyelonephritis within 12 months; the same in uncomplicated cystitis (women 18–64); 12-month recurrence by sex, race and ethnicity, Hispanic origin, age, income, education and insurance.
3. Secondary (Q-C): among people who start prophylaxis after the index UTI, compare breakthrough UTI on treatment and over 12 months for trimethoprim (± SMX), cephalexin and methenamine vs nitrofurantoin.
4. Descriptive (Q-R): who has a recurrence within 12 months (adjusted HRs by group).

## 3. Design table (new-user, active-comparator cohort; target-trial framing)
| Element | Target trial | Emulation in U01 v4 |
|---|---|---|
| Eligibility | Adults with an incident UTI, no antibiotic in the 90 d before | Paper 1 cohort (≥ 18, first qualifying episode 2008–2023, observed 365 d before, no ESRD/dialysis/transplant, sex F/M, treated ±3 d) with **one** study class, no course of any class in 90 d before T0, follow-up after T0 |
| Strategies | Start nitrofurantoin/fosfomycin, TMP-SMX, a fluoroquinolone or a beta-lactam | First course class (RxNorm ingredient, name-checked) |
| Assignment | Random | IPTW from a multinomial propensity model on `PS_COVS` (24 covariates, §5); stabilized, truncated at p1/p99 |
| Time zero | Treatment start | T0 = start of the index course |
| Outcomes | §4 | §4 |
| Follow-up end | Outcome, death, loss to follow-up, admin end | Outcome, death (competing in the CIF), last EHR activity, ESRD, 2025-01-01, or the outcome window |
| Contrast | Intention to treat | Initial-class (ITT-like); switching not censored |
| Analysis | Cox, CIF | IPTW Cox stratified by EHR site, robust SE; doubly robust Cox; IPTW Aalen–Johansen CIF with death competing; IPTW logistic for 30-d failure |

Q-C: first prophylaxis period (RUTI-RCC protocol §6.5 rules, 90-day blocks) starting after the index UTI and by 2023-12-31; T0 = period start; agent as arm; on-treatment (to period end) and 12-month ITT windows.

## 4. Outcomes
| Outcome | Definition | Window |
|---|---|---|
| Treatment failure | A new urinary-indicated antibiotic course (UTI code ±3 d) or an upper-UTI code | days 4–30 after T0 |
| Recurrence (primary) | Start of the next qualifying UTI episode after the index episode | 12 months after T0 |
| Recurrence, all follow-up | Same | to end of follow-up |
| Pyelonephritis | Next qualifying **upper-tract** episode | 12 months |
| Breakthrough UTI (Q-C) | A qualifying episode starting > 7 d after the prophylaxis start | on treatment; 12 months ITT |
| Positive controls | C. difficile (A04.7*, 008.45); tendon rupture or tendinitis (M66.2–9*, M76.6*, 727.6*, 726.71), none in 90 d before | 90 d; 12 months |
| Negative control | Cataract diagnosis (ICD title is a cataract), none ever before | 12 months |

## 5. Confounders and DAG
`PS_COVS`: age, sex, index year, care setting, lower or upper UTI, race and ethnicity, income, education, insurance, smoking, BMI category, hypertension, diabetes, CKD, eGFR category, kidney stones, immunosuppression, penicillin allergy, resistant organism, prior UTI episodes, prior antibiotic courses, visits in the prior year, urine culture, complicated UTI. Missing BMI, eGFR and survey answers are levels. EHR site is the Cox stratum. DAG: `dag-UTI-CER.txt`.

## 6. Design timeline
Look-back −365 d to T0 (covariates, eligibility); washout −90 d to T0 (no antibiotic); T0; failure window days 4–30; recurrence and pyelonephritis to day 365; recurrence over all follow-up to the end. Controls: exclusion look-back 90 d (C. difficile, tendon) or ever (cataract).

## 7. Cohort flow
`U01.cer_flow` (index UTIs with one study class → new users with follow-up) and `U01.proph_flow`. The packet builder (`reporting/make_packet.py`) draws the figure.

## 8. Analysis plan (as run; IDs in the analysis map)
- B1 primary: IPTW Cox, 12-month recurrence, each class vs nitrofurantoin/fosfomycin. **Main presentation: lower UTI only** (B4), because weighting left upper vs lower UTI imbalanced in the all-adult model (|SMD| up to 0.16), and the lower-only models balance every term. Both are reported.
- B2 doubly robust; B3 recurrence all follow-up; B5 pyelonephritis; B6 30-day failure (IPTW logistic); B7 CIF; B8 uncomplicated cystitis; B9 strata (weights refitted per stratum; no interaction test); B10 balance; B11 controls.
- C1–C4 prophylaxis: IPTW Cox on treatment and 12-month ITT, doubly robust, without periods starting within 7 d of a UTI code, controls, balance.
- R1 recurrence predictors: Cox with site strata, mutually adjusted for the group variables and clinical factors.
- Estimates are shown only when each compared arm has ≥ 21 events (O19).

## 9. Feasibility thresholds
≥ 21 events in each compared arm (masking rule and minimum for an estimate). Met for B1–B8 overall; not met for C. difficile, most tendon contrasts, methenamine on treatment and many Hispanic-origin and small strata.

## 10. Version criteria
v4 is final. A new version would need a new run and a dated amendment, and would be reported as such: for example a validated prophylaxis rule, a failure definition that excludes planned second doses, or interaction tests for B9.

## 11. Disclosure
Shared plan `DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md`. `U01.cer_rates` and `U01.proph_rates` are the only tables with event counts by arm; stratum and sensitivity tables carry no counts.

## 12. Decisions for the PI (D#)
| D# | Decision | Proposed |
|---|---|---|
| D1 | Paper 2 scope: Q-B main, Q-C secondary, Q-R as a section; Q-D stays parked | yes |
| D2 | Report lower-UTI-only as the main Q-B result, all-adult as sensitivity, and say this was chosen after seeing balance | yes |
| D3 | Report every estimate as exploratory (DEV0) | yes |
| D4 | Report the failed positive controls in the main text | yes |
| D5 | Do not interpret methenamine (poor balance); report it as not estimable | yes |
| D6 | Present stratum HRs as descriptive with the number of strata tested; no subgroup claims | yes |
| D7 | Accept v4 as final; no new run before submission | yes |
| D8 | Journal and preprint (with paper 1; see the IRB and publication record) | PI |

## 13. Timeline
PI sign-off on D1–D8 → draft manuscript from the packet tables → second-person disclosure check of every table used → All of Us notice ≥ 2 weeks before any submission or talk → submission. Credits end 2026-12-24; nothing in this plan needs the Workbench.

## Sign-off (prespecification stamp)
PI: Dra. Yaritza Inostroza-Nieves · Date: ____ (not yet signed)
