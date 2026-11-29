---
name: expected-limitations-uti-abx
description: Stage 3 (STUDY-LIFECYCLE) for UTI-ABX - candidate limitations L1-L16 with their source, the analysis that answers each, and a draft paragraph
---

# EXPECTED-LIMITATIONS — UTI-ABX

> Stage 3. No counts and no participant data. Analysis IDs refer to `ANALYSIS-MAP-UTI-ABX-2026-11-29.csv`. Unlike the lifecycle's ideal order, the U01 code and four exploratory runs exist already (see `AMENDMENTS-UTI-ABX-2026-11-29.md` DEV0); these limitations are written from the literature, AL1–AL12 and what RUTI-RCC taught, not from any estimate.

| L# | Limitation | Source | Answering analysis | Answerable in the CDR? | Draft paragraph |
|---|---|---|---|---|---|
| L1 | Volunteer cohort; results describe All of Us participants with EHR, not the US | AL1; M41 | paragraph only | no | Participants volunteer and are not a random sample of US adults. Our estimates describe prescribing for All of Us participants with EHR data and should not be read as national rates. |
| L2 | Prescriptions and UTIs outside the participating health system are missed | AL2; RUTI-RCC L2 | S4 (well-observed people), S5 (site-years with drug data) | partly | EHR data cover care at participating sites only. A UTI treated at an urgent care or telehealth service outside the system is not seen, and a prescription written elsewhere is missed. We repeated the main models in people with a visit in each year and in site-years with drug records. |
| L3 | EHR drug records are orders, not dispensings or adherence | AL2; P5 | paragraph only | no | We observe what was prescribed, not what was dispensed or taken. Our outcome is the prescribing decision, which is the decision guidelines address. |
| L4 | Days supply mostly missing, so duration is not studied | RUTI-RCC F01 | none (outside scope) | no | Treatment duration could not be assessed because days supply is missing for most records. |
| L5 | Survey SES and insurance measured at enrollment, often after the UTI | AL3, AL4; RUTI-RCC L3 | S6 (index UTI after enrollment only) | yes | Income, education and insurance come from the enrollment survey, which for many people came after the index UTI. We repeated the models in index UTIs after enrollment. |
| L6 | Income and insurance often not answered | AL3; feasibility check | "not answered" kept as a level (M9); S7 complete case | yes | Non-response was kept as its own group rather than deleted; complete-case results are in the supplement. |
| L7 | Race and ethnicity are self-reported survey groups; small groups combined | AL1; M10 | explicit crosswalk; groups ≥ 500 shown alone | yes | Race and ethnicity were taken from the survey with Hispanic origin first, using a printed crosswalk. Smaller groups were combined, which hides differences within them. |
| L8 | UTI phenotype from codes plus antibiotic or culture; culture-only index UTIs are out | AL9; RUTI-RCC protocol §5 | S2 (culture-confirmed index UTIs) | partly | A UTI was a diagnosis code confirmed by an antibiotic within 3 days or a culture within 7 days. Because the study is about treatment, untreated UTIs are out of the cohort; results describe treated UTIs. |
| L9 | "Uncomplicated" is identified from codes; pregnancy only from UTI-in-pregnancy codes | AL9; P1 | S3 (stricter definition: no prior UTI in 2 years) | partly | Complicating factors were identified from coded diagnoses before the index UTI. Pregnancy was identified only by pregnancy-specific UTI codes, so some pregnant women may be in the uncomplicated group. |
| L10 | Local resistance and culture results unknown, so a TMP-SMX choice cannot be judged appropriate for the person | P13, P14; RUTI-RCC (culture results sparse) | nitrofurantoin and TMP-SMX shown separately (A3) | no | Guidelines advise against TMP-SMX where local resistance is high. Culture results and local antibiograms were not available, so a lower TMP-SMX share in a group may be appropriate. |
| L11 | Allergy and intolerance are under-coded | P16 | penicillin allergy code as covariate (A5) | partly | Recorded allergies explain some non-first-line choices; uncoded allergies remain. |
| L12 | Differences between health systems | AL7 | A5 with EHR site, A6 without site | yes | Practice differs between participating health systems. Models adjusted for EHR site, and the model without site shows how much of each gap lies between systems. |
| L13 | Coding era: ICD-9 before October 2015 | AL10 | S8 (ICD-10 era only, index ≥ 2015-10-01) | yes | Index UTIs before October 2015 were coded in ICD-9; results restricted to the ICD-10 era are in the supplement. |
| L14 | Birth year only, so age is accurate to about ±1 year | RUTI-RCC L11 | paragraph only | no | Only the birth year is available, so ages near the 18, 45, 65 cut-offs may be off by one year. |
| L15 | Index UTI before enrollment (left truncation) | AL5 | S6 | yes | Many index UTIs came before enrollment, when the person had to survive to join. Restricting to index UTIs after enrollment tests this. |
| L16 | Small groups (for example Puerto Rican men) cannot be shown | AL12; RUTI-RCC O19 | masked as `<=20`; descriptive only | no | Results for groups with 20 or fewer people or events are not shown under the All of Us dissemination policy. |
