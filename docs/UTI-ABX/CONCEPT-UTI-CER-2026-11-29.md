---
name: concept-uti-cer
description: Stage 1 (STUDY-LIFECYCLE) for UTI-CER (paper 2 of the UTI program) - which first antibiotic for an incident UTI leads to less treatment failure and recurrence in All of Us, with prophylaxis agents as a secondary question
---

# CONCEPT — UTI-CER (paper 2: which first antibiotic leads to less recurrence)

> Stage 1. No counts and no participant data in this file. Feasibility numbers are in `FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md`.
>
> **The numbers already exist.** Every paper 2 analysis was run in U01 v4 (code `269ef38612d7`, 2026-11-28; masked output `workbench_outputs/2026-11-28_U01v4_complete_output.txt`, PR #17), tables `U01.cer_*`, `U01.proph_*` and `U01.recur_*`. This document set records the study as run; no new Workbench run is planned. Results and caveats: `RESULTS-SUMMARY-UTI-CER-2026-11-29.md`.

**How the two papers split (Jonathan, 2026-11-29).** U01 already produced the numbers for the whole UTI cohort. They are divided into two papers: **paper 1** is descriptive, like RUTI-RCC (who gets which antibiotic and a culture, by group, against the guidelines: `PROTOCOL-UTI-ABX-...`). **Paper 2, this file**, is the comparative part: what happens after the first antibiotic (U01 part Q-B), with prophylaxis (Q-C) as a secondary question. Kidney function (Q-D) stays parked (`../PAPER2-RECURRENT-UTI-KIDNEY-PLAN-2026-11-28.md`; that file's "paper 2" label predates this split).

## 1. Question in one sentence
Among adult All of Us participants with EHR who start one antibiotic class for an incident UTI and had no antibiotic in the 90 days before, is TMP-SMX, a fluoroquinolone or a beta-lactam, compared with nitrofurantoin or fosfomycin, followed by more or less treatment failure within 30 days, recurrence within 12 months and pyelonephritis within 12 months? Does the answer differ by sex, race and ethnicity, Hispanic origin, age and SES?

## 2. PECO
| Element | Definition | Data domain |
|---|---|---|
| Population | Paper 1 cohort (adults ≥ 18, incident qualifying UTI 2008–2023, observed the year before, no ESRD, sex female or male, treated within ±3 d) restricted to index UTIs treated with **one** study class, **new users** (no antibiotic course of any class in the 90 d before the start), alive with EHR activity after the start. Main subset: uncomplicated cystitis, women 18–64 (the guideline and trial population) | condition, drug, visit |
| Exposure | First antibiotic class: TMP-SMX; fluoroquinolone; beta-lactam (penicillins, cephalosporins, carbapenems/aztreonam) | drug (RxNorm ingredients) |
| Comparator | Nitrofurantoin or fosfomycin (first-line, IDSA/ESCMID 2010, PMID 21292654) | drug |
| Outcomes | (1) Treatment failure: a new urinary-indicated antibiotic course or an upper-UTI code on days 4–30; (2) **recurrence: the next qualifying UTI episode within 12 months (primary)**; (3) recurrence over all follow-up; (4) pyelonephritis (next upper-tract qualifying episode) within 12 months | condition, drug |
| Time zero | Start of the index antibiotic course (T0) | — |

Secondary question (Q-C): among people with recurrent UTI who start prophylaxis, is trimethoprim (± SMX), cephalexin or methenamine followed by more or less breakthrough UTI than nitrofurantoin, on treatment and over 12 months?

## 3. How the outcomes are measured
A UTI episode is a UTI code in a 31-day fixed window confirmed by an antibiotic within ±3 d or a urine culture within ±7 d (RUTI-RCC protocol §5). Recurrence is the start of the next qualifying episode. Failure uses antibiotic courses with a urinary indication (a UTI code within ±3 d). No reference test exists; UTIs treated outside the participating health system are missed (AL2), which under-counts recurrence equally across arms unless arms differ in outside care.

## 4. Novelty (scan; see `LIT-REVIEW-UTI-CER-2026-11-29.md`)
Real-world comparisons of first antibiotics for UTI use commercial or regional claims and outcomes up to 30 days (Butler 2021, PMID 33783918; Jones 2025, PMID 39888618). A 12-month recurrence outcome in a cohort with Medicaid, uninsured, Hispanic origin and survey SES was not found in the scan. Methenamine evidence is from trials (ALTAR, PMID 35264408; ImpresU, PMID 40669691) and a systematic review (PMID 37986168); no US real-world head-to-head was found. Not "the first": scan only.

## 5. Measurable in All of Us?
| Element | Field | Coverage |
|---|---|---|
| First antibiotic and washout | drug_exposure | Yes; site-years without drug records (RUTI-RCC L12) → sensitivity |
| Later UTI episodes, pyelonephritis | condition_occurrence + drug | Yes (F03 episodes) |
| Follow-up end | death, last EHR activity, ESRD, CDR cutoff 2025-01-01 | Yes |
| Confounders | condition, drug, measurement, survey | Yes; BMI and eGFR often missing (missing as a level) |
| Prophylaxis periods | drug (repeat-start rules, RUTI-RCC P§6.5) | Yes, rules not validated; methenamine numbers small |

## 6. Data tier
Controlled Tier, C2025Q4R6, workspace `wb-silky-artichoke-2408`, same as paper 1 (unshifted dates for follow-up against the CDR cutoff; Hispanic origin).

## 7. Limitations that apply
AL1, AL2 (outside care; under-counted recurrence), AL4 (survey after the UTI), AL5 (index before enrollment), AL6, AL7 (sites), AL8 (death under-ascertained: competing risk), AL9 (UTI phenotype), AL10, AL12. See `EXPECTED-LIMITATIONS-UTI-CER-2026-11-29.md`.

## Sign-off
PI: Dra. Yaritza Inostroza-Nieves · Date: ____ (not yet signed)
