# UTI and antibiotics in All of Us: feasibility and gap check

Nov 28, 2026 · @Jonathan

## Bottom line

Dropping cancer fixes the power problem. The cancer outcome had 30 to 35 events. Recurrence is common: about 18% of treated people have another qualifying UTI within a year, so the same cohort gives roughly 1,000 to 1,300 recurrence events per pairwise antibiotic comparison today, and more once the cancer-specific rules are removed. Two questions are strong full manuscripts: **(1) who gets which antibiotic** and **(2) which first antibiotic leads to less recurrence**. A third, **prophylaxis agents including methenamine**, is a good second paper or poster. Everything here is an assessment from masked counts already produced; no new analysis was run, and each chosen study needs its own protocol before any results.

## What the data already hold (masked counts, v9 C2025Q4R6)

| Item | Count | Source |
| --- | --- | --- |
| UTI episodes coded / qualifying | 299,768 / 158,012 | F03.1 |
| Qualifying episodes confirmed by antibiotic / by urine culture | 95.7% / 17.2% | F03.1 |
| People with ≥1 qualifying UTI / ≥2 | 67,046 / 29,096 | F03.2 |
| People whose index UTI was treated with one study class | 52,686 | F04 Q2 flow |
| Current Q2 arms (age ≥40, cancer rules, 2-year latency) | nitrofurantoin/fosfomycin 3,615; TMP-SMX 2,529; fluoroquinolone 3,545; β-lactam 2,684 | F04.arms |
| Recurrence (≥2 episodes) within the first year, Q1 cohort | 17.9% | F04.arms |
| Prophylaxis periods (repeat-start rule) | TMP 5,174; cephalexin 4,760; nitrofurantoin 3,071; methenamine 349 | F03.4 |
| Creatinine tests usable for eGFR | 3.6 million in 91,296 people | F03.5 |
| Survey: Hispanic / Puerto Rican share of Q1 cohort | 14% / 2.9% | F04.table1 |

**Variable completeness (Q1 cohort, Table 1):** education not answered 2.4%; income not answered 19%; insurance not answered 11%; BMI missing 27%; eGFR missing 32%; penicillin allergy and resistant-organism codes are present but rare. The cohort is about 81% women.

**Known data limits:** days supply is mostly missing (2.2% of prescription-written records, 6% of EHR prescription records, 96% of pharmacy-dispensed records), so **regimen duration** (for example 3 vs 5 vs 7 days) is weak. 309 of 1,554 EHR site-years have visits but no drug records. Care outside the participating health system is missed, so recurrence is under-counted (a "well observed" restriction can test this). Survey SES is measured at enrollment, often after the UTI. Urine culture is recorded for about 17% of episodes; organism and susceptibility results are sparse.

## Rough power (Schoenfeld, two-sided α 0.05, 80% power, 12-month recurrence 18%)

| Comparison | People | Minimum detectable HR |
| --- | --- | --- |
| Fluoroquinolone vs nitrofurantoin/fosfomycin, current arms | 7,160 | 1.17 |
| TMP-SMX vs nitrofurantoin/fosfomycin, current arms | 6,144 | 1.19 |
| β-lactam vs nitrofurantoin/fosfomycin, current arms | 6,299 | 1.18 |
| Any pair, broader eligibility (\~7,500 per arm) \[estimate\] | 15,000 | 1.11 |
| Within Hispanic participants (\~1,000 per arm) \[estimate\] | 2,000 | 1.34 |
| Within Puerto Rican participants (\~220 per arm) \[estimate\] | 440 | 1.9 (descriptive only) |
| Methenamine vs nitrofurantoin prophylaxis (40% breakthrough/yr assumed) | 3,420 | 1.28 |

For "who gets which antibiotic" the outcome is the prescription itself, so power is high: a 1.6 percentage-point difference in fluoroquinolone share is detectable between Hispanic (\~7,000) and non-Hispanic White (\~30,000) participants, and about 3.2 points for Puerto Rican participants (\~1,500) \[estimates from the 52,686 pool\].

"Broader eligibility" means adults ≥18, no cancer exclusions, no 2-year latency, which the cancer question needed and a UTI question does not. The 7,500-per-arm figure is an estimate, not a count.

## Literature gap check (scoping, not systematic)

Searched the web (US search engine) on 2026-11-28 with strings on: race/ethnicity and antibiotic choice for UTI; nitrofurantoin vs TMP-SMX vs fluoroquinolone recurrence or treatment failure; All of Us and UTI; methenamine vs antibiotic prophylaxis real-world; recurrent UTI and eGFR decline; fluoroquinolone prescribing after the 2016 FDA warning. PubMed itself could not be queried from this environment, so these are leads read on their pages, not a full search.

| Paper | What it did | Gap it leaves |
| --- | --- | --- |
| Butler 2021, Pharmacoepidemiol Drug Saf, PMID 33783918, doi:10.1002/pds.5237 | MarketScan, 1.14 M premenopausal women, active-comparator new-user; TMP-SMX had more 30-day pyelonephritis and switches than nitrofurantoin | 30 days only; commercially insured; no race, Medicaid or uninsured |
| Jones 2024, medRxiv preprint, doi:10.1101/2024.08.18.24312104 | One regional insurer, 57,585 episodes; first-line agents had lower 30-day revisit than fluoroquinolones | Not peer reviewed; 30 days; no race or SES |
| Abdul-Mutakabbir 2026, OFID abstract P-779, doi:10.1093/ofid/ofaf695.990 | 1.37 M women; treatment selection and failure by race and ethnicity, descriptive | Abstract only; unadjusted; no Hispanic subgroups, no income or education |
| Valentine-King 2022, ASHE, PMID 36310787, doi:10.1017/ash.2021.224 | One Houston center, 214 women with rUTI; 61.5% first-line, 27% fluoroquinolone, half with no culture | Small; no recurrence outcome |
| Tran 2021, JAMA Intern Med, PMID 33871571, doi:10.1001/jamainternmed.2021.1154 | Interrupted time series: quinolone use fell after the 2016 FDA label change | Privately insured only; no race or SES |
| Brant 2024, J Gen Intern Med, doi:10.1007/s11606-023-08559-9 | Premier hospitals 2000–2020; fluoroquinolone share fell from 61.7% to 11.7% | Inpatient; no results by race |
| Chan 2024, Int J Equity Health, PMID 39444033, doi:10.1186/s12939-024-02308-y | Boston, 1,306 outpatients; public insurance linked to first-line resistance | Resistance, not prescribing or recurrence; one site |
| Harding 2022 (ALTAR), BMJ, PMID 35264408, doi:10.1136/bmj-2021-068229 | UK RCT, 240 women; methenamine non-inferior to antibiotic prophylaxis | 240 women; UK; no head-to-head by agent; no US real-world data in this scan |

Not read (page blocked): PMC11833481 (an All of Us UTI paper per its search listing) and PMC6130857 \[UNCONFIRMED\]. The coordinator's leads PMC9854843, PMC6199984 and PMC11776738 were not checked. Nothing here supports calling any idea "the first"; the gaps below are what this scan did not find.

## Ranked options

| Rank | Question | Feasibility | Novelty (scan) | Output |
| --- | --- | --- | --- | --- |
| 1 | **Who gets which antibiotic.** First-line (nitrofurantoin, fosfomycin, TMP-SMX) vs fluoroquinolone vs β-lactam for the index UTI, and whether a urine culture is ordered, by ethnicity (Hispanic, Puerto Rican, other Hispanic groups), income, education and insurance; with an interrupted time series around the 2016 FDA warning | High: 52,686 treated index episodes; outcome is the prescription | Moderate to high: prior US work is commercial-only or lacks Hispanic subgroups and survey SES | Full manuscript |
| 2 | **Which first antibiotic leads to less recurrence.** Active-comparator new-user design; outcomes 30-day treatment failure, 12-month recurrence, time to next UTI, pyelonephritis; effect modification by ethnicity and SES | High overall (HR ≈1.11–1.19 detectable); within Hispanic ≈1.34; Puerto Rican descriptive | Moderate: 30-day failure is studied; long-term recurrence in a diverse, Medicaid-inclusive cohort was not found | Full manuscript |
| 3 | **Prophylaxis agent vs breakthrough UTI**, including methenamine vs nitrofurantoin, TMP and cephalexin | Moderate: methenamine n = 349 under the loosest rule; prophylaxis definitions need validation | High in US real-world data \[estimate from this scan\] | Manuscript if the definitions hold, else poster |
| 4 | **Recurrent UTI and kidney function decline** (eGFR slope, incident CKD) | High: 91,296 people with creatinine | Moderate: CKD-population studies exist (e.g. PMC7655801), general-population data fewer | Manuscript or strong poster |
| 5 | **Who develops recurrence**: SES, ethnicity, diabetes, menopause age, prior antibiotics | High | Low to moderate: many risk-factor papers | Poster, or a section of #2 |
| 6 | **Methods posters**: UTI phenotype in All of Us (antibiotic vs culture confirmation), drug-record pitfalls in v9 (days supply, site-years with no drugs), Puerto Rican participants' EHR coverage | Ready now from existing outputs | Useful to other AoU users | Posters |

**Not recommended now:** regimen **duration** comparisons (days supply missing) and susceptibility-guided analyses (culture results sparse).

## What each depends on

- All need All of Us Controlled Tier time before the credits end on 2026-12-24, and a new protocol (the RUTI-RCC protocol and D1–D21 do not carry over). F02 and F03 code is reusable; F04 needs a new cohort builder without the cancer rules.
- \#1 and #2 depend on Valeria or a co-author for the protocol and a second reviewer for outputs; #3 needs a clinician mentor to validate the prophylaxis rules.
- \#1 needs a prespecified definition of "uncomplicated cystitis in women" so guideline concordance is fair, and handling of the 19% missing income.

## Suggested next step

Pick #1 and #2 as one combined protocol (same cohort, two papers): run them through the Research Ideas gates and a proper PubMed search, then write the protocol. The methods posters can be drafted now from outputs already committed.
