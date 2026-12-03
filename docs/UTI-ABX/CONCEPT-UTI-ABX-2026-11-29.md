---
name: concept-uti-abx
description: Stage 1 (STUDY-LIFECYCLE) for UTI-ABX - who gets which antibiotic for an incident UTI in All of Us, by sex, race and ethnicity, Hispanic origin and SES, against the guidelines
---

# CONCEPT — UTI-ABX (paper 1: who gets which antibiotic)

> Stage 1 of BRAIN `projects/all-of-us/STUDY-LIFECYCLE.md`. No counts and no participant data in this file. Feasibility numbers are in `FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md` (masked aggregates from RUTI-RCC runs).

**Origin.** RUTI-RCC (recurrent UTI, antibiotics and kidney cancer) could not answer its question: too few kidney cancer events after the 2-year latency (RUTI-RCC README L14). On 2026-11-28 the PI and the group dropped cancer and refocused on UTI, recurrence and antibiotics. The main paper is "who gets which antibiotic" (U01 part Q-A). Other questions from the same cohort are separate papers with their own protocols (STUDY-LIFECYCLE disposition rule (c)); see §8.

## 1. Question in one sentence
Among adult All of Us participants with EHR who are treated for an incident urinary tract infection, does the antibiotic chosen (first-line vs fluoroquinolone vs beta-lactam), and whether a urine culture is ordered, differ by sex, race and ethnicity, Hispanic origin, age, income, education and insurance? How does that compare with the IDSA/ESCMID guideline, the 2016 FDA fluoroquinolone communication and the 2023 Beers Criteria?

## 2. PECO

This is a descriptive and disparities question. The "exposure" is a person's group and the "outcome" is the prescribing decision. No causal effect of a treatment is estimated in paper 1.

| Element | Definition | Data domain |
|---|---|---|
| Population | Adults aged ≥ 18 at their first qualifying UTI episode (no UTI episode in the 365 days before), 2008-01-01 to 2023-12-31, observed in the EHR in the year before, no ESRD, dialysis or kidney transplant before, sex recorded female or male, treated with an antibiotic within ±3 days. Adults, because guidelines for adult cystitis are the reference; no upper age limit, because Beers checks need people ≥ 65 (M11) | condition, drug, visit, observation_period, person |
| Main subset | Uncomplicated cystitis: women 18–64, lower-tract episode, outpatient or ED, no complicating factor before the index UTI (pregnancy code within 30 days, catheter, neurogenic bladder, congenital urologic anomaly, kidney transplant status, stones, immunosuppression). This is where the guideline applies directly | condition, drug, visit |
| Exposure (groups compared) | Sex; race and ethnicity (non-Hispanic White, non-Hispanic Black, Hispanic, any other group with ≥ 500 people on its own, other, not answered); Hispanic origin among Hispanic participants (Puerto Rican, Mexican, Dominican, Cuban and others); age group; household income; education; insurance (survey at enrollment); index year; care setting; EHR site | survey (The Basics), person, visit |
| Comparator | Reference levels: non-Hispanic White, female, age 18–44, income 100–200k, college graduate, private insurance; Mexican for Hispanic origin | survey |
| Outcome | (1) Index antibiotic by drug and by guideline group (first-line = nitrofurantoin, fosfomycin, TMP-SMX; fluoroquinolone; beta-lactam; other or several); (2) a non-first-line antibiotic (fluoroquinolone or beta-lactam); (3) fluoroquinolone vs first-line; (4) urine culture within ±7 days; (5) Beers checks (nitrofurantoin with eGFR < 30; fluoroquinolone at ≥ 65) | drug, measurement, procedure |

## 3. How the outcome is measured
The index antibiotic is the course (7-day merge of drug records, RUTI-RCC protocol §6) that starts within ±3 days of the index UTI. The class is set by RxNorm ingredient, name-checked in the CDR (no typed concept IDs, M2). Urine culture is a culture procedure (CPT or SNOMED) or a culture lab (LOINC) within ±7 days of a UTI code in the index episode. There is no reference test. Known misclassification: prescriptions filled outside the participating health system are missed (AL2), which can make a person look untreated (they are then out of the cohort) or show the wrong first drug; days supply is mostly missing, so duration is not studied.

## 4. Novelty (scan, not systematic; see LIT-REVIEW)
US work on UTI antibiotic choice comes from commercially insured claims (MarketScan, regional insurers), single centers or hospital databases. It seldom has race and ethnicity, and none found has Hispanic origin subgroups or survey income and education together with Medicaid and uninsured people. A PubMed title/abstract search for "All of Us" with urinary tract infection or cystitis on 2026-11-29 returned one record, which is not about UTI treatment (PMID 40266617). This does not support calling the study "the first"; it only says the scan found no All of Us paper on this question.

## 5. Measurable in All of Us?
| PECO element | Field | Coverage known? |
|---|---|---|
| UTI episode | condition_occurrence (ICD-9/10, SNOMED) | Yes, F03.1 (RUTI-RCC final output) |
| Index antibiotic | drug_exposure (RxNorm ingredients) | Yes; 309 of 1,554 EHR site-years have visits but no drugs (RUTI-RCC L12): sensitivity restricted to site-years with drug data |
| Urine culture | measurement (LOINC), procedure (CPT, SNOMED) | Yes, F01 and F03.1 |
| Setting | visit_occurrence | Yes |
| Race, ethnicity, Hispanic origin, income, education, insurance | The Basics survey | Yes, F01 survey inventory; income and insurance have "not answered" levels |
| eGFR (Beers check) | measurement (creatinine) | Yes, F03.5 |
| Complicating factors | condition, procedure | Yes, codes from RUTI-RCC protocol Appendix A |

## 6. Data tier
- Tier: **Controlled**
- Why: unshifted dates (the FDA 2016 interrupted time series needs real calendar dates) and Hispanic origin subgroups including Puerto Rico residents; the RUTI-RCC workspace is already Controlled Tier.
- Controlled Tier needs: unshifted dates; no genomics; zip3 deprivation not planned.
- CDR: **C2025Q4R6** (v9, data through 2025-01-01), the CDR of the existing workspace `wb-silky-artichoke-2408`. A newer CDR would mean a new analysis, the PI's decision (AL11).

## 7. Limitations that apply
AL1 (volunteer cohort), AL2 (partial EHR capture of prescriptions), AL3 and AL4 (survey SES at enrollment, often after the UTI), AL5 (index before enrollment), AL6 (one year look-back), AL7 (site differences), AL9 (UTI phenotype), AL10 (ICD-9 era), AL11 (CDR version), AL12 (derivable counts). Each is a candidate L# in `EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md`.

## 8. Other questions from the same cohort (separate papers)
| Question | Status | Where |
|---|---|---|
| Q-B: which first antibiotic leads to less failure and recurrence | Candidate paper (strong in the feasibility check); needs its own protocol | U01 part Q-B |
| Q-C: prophylaxis agent (including methenamine) vs breakthrough UTI | Poster or paper if the prophylaxis rules validate | U01 part Q-C |
| Q-D: recurrent UTI and kidney function decline | Paper 2, parked | `docs/PAPER2-RECURRENT-UTI-KIDNEY-PLAN-2026-11-28.md` |
| Who has a recurrence | Section of Q-B or a poster | U01 `recur_predictors` |

## Sign-off
PI: Dra. Yaritza Inostroza-Nieves · Signed 2026-12-02 (PI read and signed; recorded by Jonathan). The commit that records this signature is the signing record.
