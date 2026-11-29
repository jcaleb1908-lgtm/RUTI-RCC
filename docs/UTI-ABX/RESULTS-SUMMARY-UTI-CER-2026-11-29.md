---
name: results-summary-uti-cer
description: Paper 2 (UTI-CER) results as already produced in U01 v4 (2026-11-28) - first antibiotic vs failure, recurrence and pyelonephritis, prophylaxis agents vs breakthrough UTI, recurrence predictors - with the caveats that limit them
---

# RESULTS SUMMARY — UTI-CER (paper 2), from U01 v4

> Source: `workbench_outputs/2026-11-28_U01v4_complete_output.txt` (masked, committed in PR #17), code `269ef38612d7`, CDR C2025Q4R6. Only estimates and masked aggregates already in that file appear here; no count of 1–20 is shown. Every estimate is exploratory (DEV0). Table names are given so each number can be traced.

## 1. Cohort (`U01.cer_flow`, `U01.cer_rates`)
- Index UTIs treated with one study class: 31,413. New users (no antibiotic in the 90 d before) alive with follow-up: 24,302.
- Arms: nitrofurantoin/fosfomycin 7,163; TMP-SMX 4,811; fluoroquinolone 6,213; beta-lactam 6,115.
- Crude 12-month recurrence rates per 100 person-years are close across arms (18.3 to 19.9).

## 2. Treatment failure by day 30 (`U01.cer_fail30`, `U01.cer_uncomp`)
| Arm | All adults: weighted risk %, OR (95% CI) | Uncomplicated cystitis, women 18–64 |
|---|---|---|
| Nitrofurantoin/fosfomycin | 9.4, reference | 5.9, reference |
| TMP-SMX | 6.6, 0.69 (0.57–0.83) | 4.2, 0.71 (0.55–0.91) |
| Fluoroquinolone | 5.1, 0.52 (0.43–0.63) | 2.8, 0.46 (0.34–0.63) |
| Beta-lactam | 6.9, 0.72 (0.61–0.85) | 4.0, 0.67 (0.49–0.90) |

The first-line reference had the **highest** 30-day failure. Failure is a new urinary antibiotic or an upper-UTI code on days 4–30, so a short nitrofurantoin course followed by a second prescription counts as failure. Fosfomycin single dose and nitrofurantoin's 5-day course may drive this (see L4 in `EXPECTED-LIMITATIONS-UTI-CER`).

## 3. Recurrence within 12 months, primary (`U01.cer_hr`, `U01.cer_cif`)
| Comparison vs nitrofurantoin/fosfomycin | IPTW HR (95% CI) | Doubly robust | Lower UTI only, DR |
|---|---|---|---|
| TMP-SMX | 0.90 (0.81–1.00) | 0.89 (0.80–0.99) | 0.89 (0.80–0.99) |
| Fluoroquinolone | 0.91 (0.83–1.01) | 0.90 (0.81–1.00) | 0.88 (0.80–0.98) |
| Beta-lactam | 0.89 (0.80–0.99) | 0.87 (0.78–0.97) | 0.86 (0.77–0.96) |

- 12-month cumulative incidence (IPTW, death competing): 18.7% nitrofurantoin/fosfomycin, 16.8% TMP-SMX, 17.4% fluoroquinolone, 16.7% beta-lactam.
- Over all follow-up every HR is about 0.97 with CIs crossing 1, so the 12-month difference does not persist.
- Uncomplicated cystitis, women 18–64: beta-lactam 0.82 (0.71–0.96); TMP-SMX 0.91 (0.80–1.03); fluoroquinolone 0.90 (0.78–1.03).

## 4. Pyelonephritis within 12 months (`U01.cer_hr`)
No class differs from the reference (all CIs include 1; e.g. TMP-SMX DR 0.68, 0.42–1.11).

## 5. Balance and controls (`U01.cer_balance`, `U01.cer_controls`)
- All adults: after weighting the worst term was upper vs lower UTI (max |SMD| 0.14–0.16), because nitrofurantoin is not given for pyelonephritis. In lower-UTI-only models every term was ≤ 0.1 (max 0.05–0.06). **Report the lower-UTI-only models as the main result.**
- Positive controls failed: C. difficile had < 21 events in an arm for every contrast (not estimable); tendon injury within 12 months for fluoroquinolone was HR 0.61 (0.35–1.08), the wrong direction. The data cannot show that the model detects a known drug harm.
- Negative control (cataract within 12 months): HRs 0.84–1.04, all CIs include 1. No sign of differential care contact.

## 6. Effect modification, 12-month recurrence (`U01.cer_hr_strata`)
Weights refitted in each stratum; no interaction test was run, so these are descriptive.
- Lower HRs (CI excluding 1): fluoroquinolone in non-Hispanic Black 0.70 (0.52–0.94); fluoroquinolone in Puerto Rican 0.51 (0.27–0.99); TMP-SMX in income < 25k 0.74 (0.59–0.92) and in Medicaid 0.74 (0.59–0.92).
- Higher HRs: beta-lactam in uninsured 2.57 (1.46–4.52); beta-lactam in more than one race 1.80 (1.09–2.97).
- About 130 stratum estimates were made, so a few at p < 0.05 are expected by chance. Treat these as hypotheses.

## 7. Prophylaxis (Q-C) (`U01.proph_*`)
- Cohort: 4,014 people with a first prophylaxis period after the index UTI. Arms: nitrofurantoin 1,351; trimethoprim 1,302; cephalexin 1,257; methenamine 104.
- Breakthrough UTI over 12 months (ITT, DR) vs nitrofurantoin: trimethoprim 0.77 (0.66–0.90); cephalexin 0.63 (0.54–0.74); methenamine 0.75 (0.51–1.11).
- On treatment, DR: trimethoprim 0.68 (0.52–0.89); cephalexin 0.62 (0.47–0.82); methenamine not shown (< 21 events in an arm).
- Excluding periods that start within 7 d of a UTI code (possible repeated treatment; 29% of nitrofurantoin periods, 12–22% of others): trimethoprim 0.66, cephalexin 0.55 (12-month ITT), same direction.
- Balance: good for trimethoprim and cephalexin (max |SMD| ≤ 0.03); **methenamine poor** (max 0.35, 16 terms over 0.1). Methenamine is not interpretable.
- Nitrofurantoin's crude on-treatment breakthrough rate is high (98.6 per 100 PY). With the 29% share of periods starting at a UTI code, this suggests the prophylaxis rule picks up repeated treatment, more often for nitrofurantoin. The rules are not validated.
- Controls: cataract HRs include 1; C. difficile not estimable.

## 8. Who has a recurrence (`U01.recur_predictors`)
Adjusted HRs for 12-month recurrence (site strata, adjusted for the clinical factors listed in the table):
- Male vs female 0.82 (0.76–0.89); non-Hispanic Black vs White 0.82 (0.75–0.89); Hispanic 0.97 (0.89–1.05).
- Income < 25k vs 100–200k 1.11 (1.01–1.23); income not answered 1.15 (1.04–1.26).
- Medicaid vs private 1.18 (1.09–1.28); Medicare 1.13 (1.05–1.23).
- Education and age group: no difference.

## 9. What paper 2 can and cannot claim
- **Can:** a small 12-month recurrence difference favouring TMP-SMX, fluoroquinolone and beta-lactam over nitrofurantoin/fosfomycin (about 10–14% lower hazard), robust to lower-UTI restriction and doubly robust adjustment, not lasting beyond 12 months. Lower 30-day failure for every class vs the first-line reference. Trimethoprim and cephalexin prophylaxis with fewer breakthrough UTIs than nitrofurantoin. Medicaid, low income and female sex linked to recurrence.
- **Cannot:** that guideline-first-line drugs are worse (failure definition, course length, outside refills, no culture results, failed positive controls); any methenamine finding; that any subgroup truly differs (no interaction tests, many strata).
- These results do not change the guideline reasoning: fluoroquinolone harms (FDA 2016) are not measured well here (tendon control failed) and resistance is not measured.
