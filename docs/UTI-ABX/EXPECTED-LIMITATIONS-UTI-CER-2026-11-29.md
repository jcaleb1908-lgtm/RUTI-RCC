---
name: expected-limitations-uti-cer
description: Stage 3 (STUDY-LIFECYCLE) for UTI-CER (paper 2) - limitations L1-L14, each with its source, the v4 analysis or table that bears on it, and a draft paragraph
---

# EXPECTED-LIMITATIONS — UTI-CER

> Written after U01 v4 (DEV0), so the "what v4 shows" column uses the masked output. Analysis IDs refer to `ANALYSIS-MAP-UTI-CER-2026-11-29.csv`.

| L# | Limitation | Source | What v4 shows / answering analysis | Draft paragraph |
|---|---|---|---|---|
| L1 | Volunteer cohort | AL1 | paragraph only | All of Us participants volunteer; comparisons are internal to the cohort and are less affected than prevalence estimates, but may not transport to all US adults. |
| L2 | Outside care missed: prescriptions and UTIs treated elsewhere are not seen, so recurrence and failure are under-counted | AL2; RUTI-RCC L2, L12 | Under-counting is non-differential unless arms differ in outside care; the cataract negative control (HRs 0.84–1.04) does not suggest differential contact | Recurrences and second prescriptions outside the participating health systems are missed. This lowers absolute risks; it biases the HRs only if the arms differ in outside care, which the negative-control outcome did not suggest. |
| L3 | Confounding by indication: fluoroquinolones and beta-lactams go to sicker or upper-tract UTIs | Lit (P5, P6) | B10: upper vs lower UTI imbalanced after weighting; B4 lower UTI only balances every term (|SMD| ≤ 0.06) and gives similar HRs | Clinicians choose broader agents for more severe infections. Weighting left upper-tract UTI imbalanced, so our main estimates are restricted to lower UTI, where all covariates balanced; results were similar. |
| L4 | Failure definition counts a planned or early second prescription as failure; course length unknown (days supply mostly missing) | RUTI-RCC F01 days-supply; protocol §4 | B6: nitrofurantoin/fosfomycin had the highest weighted 30-d failure. Short courses (fosfomycin single dose, 5-d nitrofurantoin) may produce early re-prescriptions without true failure | Failure was any new urinary antibiotic or upper-UTI code on days 4–30. Without duration or symptoms we cannot separate true failure from re-prescribing after short first-line courses. |
| L5 | No susceptibility results; resistance is an unmeasured confounder and effect modifier | Lit (P13, P14) | `resistant_org` code only | Culture susceptibility is not available in a usable form, so we could not account for resistant organisms beyond coded resistance, which is rare and incomplete. |
| L6 | Positive controls failed | v4 B11 | C. difficile not estimable (< 21 events); tendon FQ HR 0.61 (0.35–1.08) | Known harms (C. difficile, tendon injury) were too rare to estimate or went in the wrong direction, so we cannot show that the data detect known drug effects; small HRs for recurrence should be read with this in mind. |
| L7 | Small effects with p near 0.05; recurrence benefit does not persist | v4 B1–B3 | 12-month HRs 0.86–0.91; all-follow-up HRs about 0.97 | The 12-month differences were small and disappeared over longer follow-up, consistent with a modest early effect or residual confounding. |
| L8 | Many stratum estimates, no interaction tests | v4 B9 | ~130 stratum HRs; a few with CI excluding 1 | Subgroup estimates are descriptive; with this many strata some nominal differences are expected by chance. |
| L9 | Prophylaxis rules not validated; repeated treatment may count as prophylaxis | RUTI-RCC P§6.5; v4 C3 | 29% of nitrofurantoin periods start within 7 d of a UTI code; results hold when these are removed | Prophylaxis was inferred from repeated prescriptions. Some periods, especially for nitrofurantoin, may be repeated treatment; excluding periods that start at a UTI code gave the same direction. |
| L10 | Methenamine numbers small and poorly balanced | v4 C4 | max |SMD| 0.35 | Methenamine users were few and differed from the others after weighting, so no methenamine comparison is interpreted. |
| L11 | Survey SES at enrollment, often after T0 | AL3, AL4 | paragraph | Income, education and insurance come from the enrollment survey, which for many people came after the index UTI. |
| L12 | T0 before enrollment (left truncation) and one-year look-back | AL5, AL6 | paragraph | Many index UTIs precede enrollment; the 365-day look-back may miss earlier UTIs, so some "incident" episodes are recurrences. |
| L13 | Site differences in drug capture | AL7; RUTI-RCC L12 | Cox stratified by site | 309 of 1,554 EHR site-years have visits but no drugs; site strata absorb site-level differences in baseline risk. |
| L14 | Death under-ascertained | AL8 | death competing in the CIF | Deaths outside linked sources are missed, which slightly inflates follow-up time. |
