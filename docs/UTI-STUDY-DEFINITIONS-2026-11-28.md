# UTI, recurrence and antibiotics in All of Us: definitions (U01, v2, 2026-11-28)

**Why this exists.** On 2026-11-28 the PI and the group dropped the kidney-cancer outcome (35 and 30 events; no comparison could be shown, README L14) and moved the study to UTI, recurrence and antibiotics. The PI asked for one final cohort and every table in a single run, with no blinding and no staged gate. Every estimate is therefore **exploratory**, and a written protocol for the chosen paper(s) should follow before submission. Code: `pipeline/uti_study.py` (definitions) and `pipeline/U01_uti_study.py` (the cell). It reuses the F02/F03 state of the RUTI-RCC run: UTI episodes, antibiotic courses, prophylaxis periods, eGFR, survey.

## Cohort (incident UTI)

| Item | Definition |
|---|---|
| UTI episode | As RUTI-RCC P§5: 31-day fixed window; qualifying = UTI code + urinary-active antibiotic within ±3 d, or + urine culture within ±7 d |
| Index UTI (E1) | First qualifying episode per person with no coded UTI episode in the 365 d before it, dated 2008-01-01 to 2023-12-31 |
| Eligibility | Age ≥ 18 at E1; first EHR activity ≥ 365 d before E1, ≥ 1 EHR visit and EHR condition + drug data in that year; no ESRD, dialysis or kidney transplant before E1; sex recorded as female or male (v2); an antibiotic course started within ±3 d of E1 (v2: index UTIs confirmed by a culture alone, with no antibiotic, are left out) |
| Index antibiotic | Antibiotic course(s) started within ±3 d of E1. One class: nitrofurantoin, fosfomycin, TMP-SMX, fluoroquinolone, penicillin, cephalosporin, carbapenem/aztreonam, other class. Two or more classes are their own group (v2: no untreated group; they are excluded) |
| Guideline groups | First-line = nitrofurantoin, fosfomycin, TMP-SMX (IDSA/ESCMID 2010, Gupta et al., Clin Infect Dis 2011;52:e103, doi:10.1093/cid/ciq257, PMID 21292654); fluoroquinolone (alternative; FDA Drug Safety Communication 2016-05-12); beta-lactam (when others cannot be used); other or several; none |
| Uncomplicated cystitis | Women 18–64, lower-tract episode, outpatient or ED, no UTI-in-pregnancy code within 30 d, no catheter, neurogenic bladder, congenital urologic anomaly, kidney transplant status, stones or immunosuppression before E1. Women ≥ 65 otherwise uncomplicated are shown separately |
| Urine culture | Culture procedure or culture lab within ±7 d of a code in the index episode |
| Stratifiers | Overall; sex; race and ethnicity (non-Hispanic White, non-Hispanic Black, Hispanic, any other group with ≥ 500 people on its own, other, not answered); Hispanic origin among Hispanic participants (Puerto Rican, Mexican, Dominican, Cuban, ...); age 18–44 / 45–64 / 65+; income; education; insurance (survey, at enrollment) |

## Questions and analyses

| Q | Population | Exposure | Outcome | Method |
|---|---|---|---|---|
| Q-A who gets which antibiotic | Incident UTI cohort; uncomplicated-cystitis subset | Stratifiers | Index antibiotic; first-line vs not; fluoroquinolone; urine culture | Row % by stratifier; mutually adjusted logistic ORs (sex, age group, race and ethnicity, income, education, insurance, year, setting); yearly mix; segmented logistic regression around 2016-05-12; Beers 2023 checks (nitrofurantoin with eGFR < 30; fluoroquinolones at 65+; nitrofurantoin prophylaxis) |
| Q-B which first antibiotic | Index UTI treated with one study class; new users (no course of any class in 90 d before) | Nitrofurantoin/fosfomycin (ref), TMP-SMX, fluoroquinolone, beta-lactam | Failure by day 30 (new urinary-indicated course or upper-UTI code on days 4–30); recurrence (next qualifying episode) within 12 months (primary) and over all follow-up; pyelonephritis within 12 months | Stabilized IPTW (multinomial PS, truncated 1st/99th pct), Cox with site strata and robust SE; IPTW 12-month cumulative incidence with death competing; HRs within each stratum with weights refitted |
| Q-C prophylaxis | First prophylaxis period after E1 (RUTI-RCC P§6.5 rules) | Nitrofurantoin (ref), trimethoprim ± SMX, cephalexin, methenamine | Breakthrough qualifying UTI > 7 d after start: on treatment, and 12 months ITT | IPTW Cox; plus who gets prophylaxis within 2 years among people with recurrent UTI (≥ 2 in 180 d or ≥ 3 in 365 d) |
| Q-D kidney function | Landmark at E1 + 365 d; recurrent vs single UTI in the first year; eGFR in the 2 years before the landmark; no ESRD | Recurrent (ref single) | eGFR < 60 on 2 tests ≥ 90 d apart or CKD code (baseline eGFR ≥ 60, no CKD); ≥ 40% decline on 2 tests ≥ 90 d apart; eGFR slope over 5 years | IPTW Cox; IPTW weighted mean slope difference |
| Who has a recurrence | Incident UTI cohort | Stratifiers | Recurrence within 12 months of E1 | Mutually adjusted Cox |

Follow-up ends at death, last EHR activity, ESRD or 2025-01-01. Missing survey answers and missing BMI or eGFR are their own category (no imputation in this run).

## Disclosure

Every table goes through `aou_core.show` (counts 1–20 as `<=20`, complementary cells hidden, percentages blanked with their count). An OR, HR, risk or CIF is shown only when each compared group has ≥ 21 events (and ≥ 21 non-events for ORs). Event counts by arm appear once per question (`U01.cer_rates`, `U01.proph_rates`, `U01.kid_rates`). A second person checks the output before it leaves the Workbench.

## Known limits

Antibiotics and UTIs outside the participating health systems are missed (L2); days supply is mostly missing, so treatment duration is not analysed; culture results (organism, susceptibility) are sparse, so local resistance cannot be used to judge TMP-SMX; pregnancy is identified only by UTI-in-pregnancy codes; SES is measured at enrollment, often after the UTI (L3); birth year only (L11); site-years with no drug records (L12).

## v2 changes (2026-11-28, after the first exploratory U01 run)

The first run (code `ef5eafb80530`) was read in the cloud project and not committed: in a few places a count of 1–20 could be recovered from other cells. v2 fixes that and adds the checks a paper needs.

| Change | Why |
|---|---|
| People with no recorded sex are left out (flow step) | the tiny third sex level forced complementary hiding of the Male cells, which other tables then revealed |
| Row percentages are blanked whenever the row total `n` is hidden | a percentage next to a hidden total gives the total back |
| Trend tables use the index-UTI year | the antibiotic start year produced a 2024 row outside the 2008–2023 window |
| Q-B flow: washout and "alive after the start" are one step | the arm totals in `cer_rates` would recover a small exclusion |
| Q-A models adjust for EHR site (fixed effect; sites with < 300 people or < 21 events or non-events pooled); `or_nonfirst_nosite` and `or_culture_nosite` keep the version without site | separates person-level gaps from differences between health systems |
| Recurrence predictor model drops diverged non-SES terms and refits; a diverged level is "not estimable" | the first run's model did not converge |
| Balance tables `cer_balance`, `proph_balance`, `kid_balance` (max \|SMD\| before and after weighting, terms over 0.1, weight p1/p50/p99) | IPTW diagnostics |
| `cer_uncomp`: Q-B in women 18–64 with uncomplicated cystitis | the guideline and trial population |
| Q-C: rows without prophylaxis periods that start within 7 d of a UTI code | repeated treatment can look like prophylaxis |
| Q-D: weights include the number of eGFR tests in the 2 years before the landmark; `kid_hr_tested` repeats the HRs in people with ≥ 4 tests | detection bias from more testing after recurrent UTI |
| An IPTW Cox HR whose fit diverged is blanked, not shown with a note | |

### v2, second set (Jonathan's answers, 2026-11-28)

| Change | Why |
|---|---|
| **Cohort exclusions, in order:** qualifying UTI with no UTI in the prior 365 d → index 2008–2023 → age ≥ 18 → observed in the year before → no ESRD/dialysis/transplant → **sex recorded as female or male** → **an antibiotic course within ±3 d of the index UTI** | each step is a row of `U01.flow`; the untreated (culture-only) index UTIs are out because the study is about antibiotic treatment |
| Q-A: adjusted prevalence ratios and adjusted percentages (`U01.pr_*`), modified Poisson with SE clustered by EHR site, alongside the ORs | first-line treatment is common (about half), so ORs overstate the size of a gap; PRs and adjusted percentages read directly |
| Doubly robust rows (IPTW + every PS covariate in the outcome model) in `cer_hr`, `proph_hr`, `kid_hr` | weights may leave some imbalance (see the balance tables); the outcome model adjusts what is left |
| Controls. Q-A: FDA communication = positive control; `its_placebo` = placebo date 2012-05-12 (negative). Q-B `cer_controls`: C. difficile and tendon injury within 90 d (positive), cataract within 12 months (negative). Q-C: cataract (negative), C. difficile (positive) in `proph_hr`. Q-D `kid_controls`: cataract after the landmark (negative outcome), diabetes → eGFR < 60 or CKD (positive exposure) | a positive control shows the design can find a known effect; a negative control shows bias where no effect is expected |
| Control codes: C. difficile ICD-10 A04.7x, ICD-9 008.45; tendon rupture or tendinitis ICD-10 M66.2–M66.9, M76.6x, ICD-9 727.6x, 726.71; every code must also pass a name check, and U01 prints each resolved name for review. Cataract = the existing NCO set | |
| `kid_other_labs`: share of the Q-D cohort with a cystatin C or urine albumin/creatinine test (LOINC by name) | creatinine eGFR (CKD-EPI 2021) stays the main measure; these tell whether a cystatin C eGFR or an albuminuria outcome is possible |

## v3 changes (2026-11-28, after the U01 v2 run)

The v2 run (code `f870a3d9bfe0`) finished with no failed part. It is not committed, for one disclosure reason and two analysis reasons.

1. **Cross-table subtraction.** Some cells in a nested table (uncomplicated cystitis, or the Q-B cohort) were 1 to 20 persons smaller than the same cell in the parent table (all treated adults). Subtracting the two gave a count of 1 to 20, mostly in small Hispanic-origin groups and once for Non-Hispanic Asian participants. v3 keeps every shown count cell of `crosstab()` and `table1()` as the set of persons it counts (inside the Workbench only). A new cell is hidden, along with its complementary cells, when its persons are a subset or superset of a cell already shown and the two differ by 1 to 20 (`uti_study.nested_show`, `aou_core.suppress(force=...)`). The test checks this on the synthetic CDR.
2. **Recurrence predictors.** In v2 every term was "not estimable": statsmodels PHReg did not converge on the real cohort. v3 uses the same Cox code as Q-B (`analysis.cox`), with EHR-site strata and robust SE.
3. **Q-B balance.** After weighting, upper UTI stayed imbalanced (|SMD| 0.14 to 0.16; few upper UTIs get nitrofurantoin). v3 adds Q-B HRs in lower UTIs only (IPTW and doubly robust), plus their balance rows.
4. **Positive controls.** In v2 C. difficile and tendon injury had fewer than 21 events per arm at 90 days, so no HR could be shown. v3 adds 12-month windows.
5. **Output file.** The notebook cell now saves only the newest U01 section of ALL_TABLES.txt (`U01v3_TABLES.txt`). Earlier runs had appended v1 and F00 to F10 tables to the same file.

## v4 changes (2026-11-28, after the U01 v3 run)

The v3 run (masked file, 55 tables) finished with no failed part. Every table had its Method line, and the v2 cross-table leaks were gone. One new kind of leak was found, so v3 is not committed either.

1. **Group total minus its drugs.** `guide_all` (first-line total) and `abx_all` (nitrofurantoin, fosfomycin, TMP-SMX) were masked separately. When fosfomycin alone was hidden, subtracting the shown drugs from the first-line total gave it back exactly. This happened in many strata, in both all treated adults and uncomplicated cystitis. v4 builds the drug table and the group table as **one** masked table, with partitions n = sum of groups and group = sum of its drugs. The group table is a column slice of that masked result, so both tables hide the same cells (`uti_study.crosstab_drug_and_group`).
2. **Nested cells inside one table** (e.g. women and uncomplicated cystitis in Table 1) are now checked too, not only against earlier tables.
3. **Complementary hiding avoids cells already shown elsewhere** (`aou_core.suppress(protect=...)`), because hiding a cell another table shows protects nothing.
4. **New last table `U01.disclosure_check`.** It lists any cell hidden in one table whose exact persons are shown in an earlier table. It should say "none found".
