# Paper 2 (parked): recurrent UTI and kidney function decline in All of Us

**Status.** Parked on 2026-11-28 by the PI's group (Jonathan): work on the main paper (who gets which antibiotic for an incident UTI, guideline concordance, the FDA 2016 fluoroquinolone change, and gaps by SES and Hispanic origin) comes first. This file holds what is needed to restart paper 2 afterwards. The analysis code already runs inside `pipeline/U01_uti_study.py` (part 7, Q-D), so restarting needs no new cohort.

## Question (PECO)

| | |
|---|---|
| Population | Adults with an incident, antibiotic-treated UTI (U01 cohort, 2008–2023) who are alive, under EHR follow-up and free of ESRD one year later, with an eGFR in the 2 years before that point |
| Exposure | Recurrent UTI in the first year (≥ 2 episodes in 180 d or ≥ 3 in 365 d, AUA definition) |
| Comparator | A single UTI in the first year (the intermediate group is left out) |
| Outcomes | (1) incident eGFR < 60 on 2 tests ≥ 90 d apart or a CKD code, among people with baseline eGFR ≥ 60 and no CKD; (2) ≥ 40% eGFR decline from baseline on 2 tests ≥ 90 d apart; (3) eGFR slope over 5 years |
| Time zero | Landmark at the index UTI + 365 d |
| Design | Landmark cohort, stabilized truncated IPTW, Cox with EHR-site strata and robust SE; doubly robust version; IPTW weighted slope difference |

## What the first exploratory run showed (U01 v1, not committed; v2 rerun pending)

- 32,102 people in the kidney cohort (v1 definitions, before the v2 exclusions).
- Recurrent vs single UTI: HR 1.21 (1.10–1.33) for new eGFR < 60 or CKD, and HR 1.28 (1.15–1.42) for a ≥ 40% decline.
- No difference in the 5-year eGFR slope: −0.11 (−0.33 to 0.11) ml/min/1.73 m² per year.
- Every number above is exploratory (DEV2). The v2 run changes the cohort (treated only, sex recorded) and adds the checks below, so the numbers will move.

## Main threats and how v2 already tests them

| Threat | Check in U01 v2 | Table |
|---|---|---|
| Detection: recurrent UTI brings more blood tests, so a CKD threshold is crossed sooner | weights include the number of eGFR tests in the 2 years before the landmark; HRs repeated in people with ≥ 4 tests | `kid_hr`, `kid_hr_tested` |
| More care contact or residual confounding | negative control outcome: cataract after the landmark (should be HR ≈ 1) | `kid_controls` |
| Outcome definition does not work | positive control exposure: baseline diabetes → eGFR < 60 or CKD (should be HR clearly > 1) | `kid_controls` |
| Imbalance left by the weights | balance table, doubly robust HRs | `kid_balance`, `kid_hr` |
| Reverse causation: early CKD causes recurrent UTI | baseline eGFR ≥ 60 and no CKD for outcome 1; baseline eGFR category in the weights | `kid_rates` |
| Only creatinine is measured | availability of cystatin C and urine albumin/creatinine | `kid_other_labs` |

## Still to do when paper 2 restarts

1. **Literature and gap check.** Run it through the Research Ideas gates (BRAIN `GATES.md`). Search PubMed for recurrent UTI and CKD incidence or eGFR decline in adults, and for cohort studies of pyelonephritis and kidney scarring in adults. Nothing is cited here yet: every source must be found and given a PMID or DOI, and the network block in the cloud container means the search runs from Perplexity's Research Scout or a browser.
2. **Decide the definitions with the PI:**
   - whether the intermediate group stays out;
   - whether upper-tract episodes count separately;
   - whether to add an albuminuria outcome if `kid_other_labs` shows enough tests.
3. **Sensitivity analyses to add:**
   - ESRD and death as competing risks (Fine–Gray, or a cause-specific CIF);
   - exposure counted over 2 years instead of 1;
   - people with diabetes or hypertension analysed separately;
   - leaving out people with stones or a urologic anomaly;
   - a cystatin C eGFR, if available.
4. **Stratified results** (sex, race and ethnicity, Hispanic origin, age, income, education, insurance) use the same `U.STRATA` loop as Q-B.
5. **Write a short protocol** before the confirmatory run (STUDY-LIFECYCLE stage 4), because v1 and v2 are exploratory.

## Limitations to carry into the paper

The All of Us limits in the README (L1–L6, L11, L12) apply. Specific to this paper:
- eGFR testing is not random: it depends on care and comorbidity;
- UTIs and antibiotics outside the participating health systems are missed (L2), so some single-UTI people actually had a recurrence;
- the survey's SES variables were measured at enrollment, often after the UTI (L3).
