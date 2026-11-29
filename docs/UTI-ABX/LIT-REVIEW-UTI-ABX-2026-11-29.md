---
name: lit-review-uti-abx
description: Stage 2 (STUDY-LIFECYCLE) for UTI-ABX - scoping literature review of UTI antibiotic choice, disparities, the 2016 FDA fluoroquinolone change, comparative effectiveness and prophylaxis; every citation checked in PubMed on 2026-11-29
---

# LIT-REVIEW — UTI-ABX

> Stage 2. No counts and no participant data in this file. Citation rule (BRAIN STRATEGY D7): each PMID and DOI below was read from the PubMed record (NCBI E-utilities esummary/efetch) on 2026-11-29. Anything not found there is marked `UNCONFIRMED (looked: <where>, <date>)`. Results quoted are as the abstract reports them; full texts were not read, so methods detail beyond the abstract is a lead for the next pass.

**Scope.** This is a scoping search (PubMed, title/abstract fields, relevance sort, first 12 records per string screened by title), not a systematic review. "Few studies found" below is an estimate from that screen, not a count.

## 1. Search log

| Date | Connector | Query (PubMed syntax) | Records | Screened / kept |
|---|---|---|---|---|
| 2026-11-29 | PubMed E-utilities | `(urinary tract infection[tiab] OR cystitis[tiab]) AND (race[tiab] OR ethnicity[tiab] OR Hispanic[tiab] OR disparit*[tiab]) AND (antibiotic*[tiab] OR antimicrobial*[tiab]) AND (prescrib*[tiab] OR treatment[tiab])` | 58 | 12 / 3 (39444033, 34189179, 38743691) |
| 2026-11-29 | PubMed | `(urinary tract infection[tiab] OR cystitis[tiab]) AND nitrofurantoin[tiab] AND (fluoroquinolone*[tiab] OR trimethoprim[tiab]) AND (recurren*[tiab] OR treatment failure[tiab]) AND (cohort[tiab] OR claims[tiab] OR comparative[tiab])` | 28 | 12 / 5 (33783918, 39888618, 39325730, 36225854, 36823068) |
| 2026-11-29 | PubMed | `"All of Us"[tiab] AND (urinary tract infection[tiab] OR cystitis[tiab])` | 1 | 1 / 0 (40266617 is about detection bias in dementia studies) |
| 2026-11-29 | PubMed | `methenamine[tiab] AND prophyla*[tiab] AND urinary tract infection*[tiab]` | 78 | 12 / 4 (35264408, 35535708, 37986168, 40669691) |
| 2026-11-29 | PubMed | `(fluoroquinolone*[tiab] OR quinolone*[tiab]) AND (FDA[tiab] OR Food and Drug Administration[tiab]) AND (urinary tract infection*[tiab] OR cystitis[tiab]) AND (prescrib*[tiab] OR trend*[tiab])` | 18 | 12 / 3 (33871571, 38148474, 32390266) |
| 2026-11-29 | PubMed | `urinary tract infection*[tiab] AND urine culture[tiab] AND (guideline concordan*[tiab] OR appropriate*[tiab]) AND (outpatient*[tiab] OR primary care[tiab])` | 74 | 12 / 0 new (reviews and inpatient studies) |
| 2026-11-29 | PubMed (by ID) | Guidelines: IDSA/ESCMID 2010, AUA/CUA/SUFU 2019, AGS Beers 2023, guideline review 2022 | — | 4 kept |
| 2026-11-28 | Web search (feasibility check) | see `FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md` | — | leads, rechecked here |

Still to search before submission: Embase or Scopus; the All of Us publications list (Research Hub); "antibiotic stewardship" AND "Medicaid" AND UTI; Puerto Rico UTI resistance; urine culture ordering by race.

## 2. Paper table

| # | Citation | Data source and cohort | Exposure / groups | Outcome | Analysis | Main result as reported (abstract) | Gap for UTI-ABX |
|---|---|---|---|---|---|---|---|
| P1 | Gupta K et al. IDSA/ESCMID guideline. Clin Infect Dis 2011;52:e103-20. PMID 21292654, doi:10.1093/cid/ciq257 | Guideline | — | — | — | First-line for acute uncomplicated cystitis in women: nitrofurantoin, TMP-SMX (where resistance is low), fosfomycin; fluoroquinolones as alternatives; beta-lactams when others cannot be used [from the guideline's recommendations; full text not reread on this date] | Reference standard for concordance |
| P2 | Anger J et al. AUA/CUA/SUFU guideline, recurrent uncomplicated UTI in women. J Urol 2019;202:282-289. PMID 31042112, doi:10.1097/JU.0000000000000296 | Guideline | — | — | — | Defines recurrent UTI (≥ 2 in 6 months or ≥ 3 in 12 months) and recommends a urine culture before treating each episode in recurrent UTI [UNCONFIRMED wording; recheck full text] | Culture in recurrent UTI (Q-A secondary) |
| P3 | AGS Beers Criteria Update Expert Panel. J Am Geriatr Soc 2023;71:2052-2081. PMID 37139824, doi:10.1111/jgs.18372 | Guideline | — | — | — | Lists nitrofurantoin with low CrCl and long-term nitrofurantoin as potentially inappropriate; cautions on fluoroquinolones in older adults [UNCONFIRMED thresholds; recheck table] | Beers checks |
| P4 | Kwok M et al. Guideline of guidelines, recurrent UTI in women. BJU Int 2022;130 Suppl 3:11-22. PMID 35579121, doi:10.1111/bju.15756 | Review of guidelines | — | — | — | Summary of recurrent-UTI guidelines (abstract not read in full) | Background |
| P5 | Butler AM et al. Pharmacoepidemiol Drug Saf 2021;30:1360-1370. PMID 33783918, doi:10.1002/pds.5237 | US commercial claims (MarketScan, per feasibility check), non-pregnant premenopausal women, uncomplicated lower UTI | Index antibiotic | 30-day pyelonephritis, prescription switch | Propensity-weighted Kaplan–Meier risk differences | 44% fluoroquinolones, 28% TMP-SMX, 24% nitrofurantoin; pyelonephritis and switch risk higher with TMP-SMX than nitrofurantoin | Commercial insurance only; no race or SES; 30 days |
| P6 | Jones N et al. JAMA Netw Open 2025;8:e2456950. PMID 39888618, doi:10.1001/jamanetworkopen.2024.56950 | Independence Blue Cross claims 2012–2021 in OMOP; non-pregnant women ≥ 18 with uncomplicated non-recurrent outpatient UTI | First-line vs fluoroquinolone vs oral beta-lactam | Effectiveness and adverse events | Retrospective cohort (machine learning per title) | Abstract truncated in this read; results to extract | One regional insurer; no race or SES found in abstract. Likely the published version of the medRxiv preprint in the feasibility check (doi:10.1101/2024.08.18.24312104) [UNCONFIRMED link] |
| P7 | Abdul-Mutakabbir JC et al. OFID abstract P-779, doi:10.1093/ofid/ofaf695.990 | Large US cohort of women (per feasibility check) | Race and ethnicity | Treatment selection and failure | Descriptive | UNCONFIRMED (looked: PubMed, 2026-11-29; meeting abstracts are not indexed) | Closest prior work on race; abstract only; no Hispanic subgroups or survey SES |
| P8 | Valentine-King MA et al. Antimicrob Steward Healthc Epidemiol 2022;2:e8. PMID 36310787, doi:10.1017/ash.2021.224 | One academic center, women with recurrent UTI by AUA criteria, 2016–2018 | Patient and visit factors | Guideline-concordant choice, duration, culture | GEE | 61.5% first-line (nitrofurantoin 39.7%, TMP-SMX 21.5%), fluoroquinolones 27.2%, beta-lactams 11% | Small, one site |
| P9 | Tran PT et al. JAMA Intern Med 2021;181:808-816. PMID 33871571, doi:10.1001/jamainternmed.2021.1154 | MarketScan, privately insured outpatients 2015–2018 | Time around the May 2016 FDA label change | Monthly oral quinolone use in uUTI episodes | Interrupted time series | Quinolone use in treated uUTI fell after the label change (abstract truncated in this read; extract effect sizes) | Private insurance only; no race or SES |
| P10 | Brant A et al. J Gen Intern Med 2024;39:1414-1422. PMID 38148474, doi:10.1007/s11606-023-08559-9 | Hospital encounters with UTI 2000–2020 | FDA label changes 2008–2016 | Fluoroquinolone and other antibiotic use; resistance | Interrupted time series | Fluoroquinolone use fell from 61.7% to 11.7% (2008–2020); ceftriaxone rose from 26.4% to 63.6% | Hospital-treated; no results by race in abstract |
| P11 | Bratsman A et al. Pharmacoepidemiol Drug Saf 2020;29:701-707. PMID 32390266, doi:10.1002/pds.5018 | One academic outpatient center 2013–2018 | May 2016 boxed warning | Fluoroquinolone prescriptions for uUTI, sinusitis, bronchitis | Interrupted time series | No significant change after the warning; most inappropriate fluoroquinolone use was for uUTI | One center; shows the FDA effect is not uniform |
| P12 | Kon S et al. Ther Adv Infect Dis 2022;9:20499361221129415. PMID 36225854, doi:10.1177/20499361221129415 | Ambulatory patients, one system (per title) | Fluoroquinolone-sparing strategies | Long-term outcomes | — | Abstract not read | Lead |
| P13 | Casey JA et al. Open Forum Infect Dis 2021;8:ofab276. PMID 34189179, doi:10.1093/ofid/ofab276 | EHR of 2 California systems 2015–2017 | Medicaid, interpreter use, tract deprivation | UTI and multidrug-resistant UTI | Case–control, relative risks | All three factors linked to more MDR UTI; e.g. interpreter use RR 1.36 (1.31–1.40) and 1.28 (1.22–1.34) | Resistance, not prescribing |
| P14 | Chan CW et al. Int J Equity Health 2024;23:219. PMID 39444033, doi:10.1186/s12939-024-02308-y | One Boston hospital, outpatient urine cultures 2015–2020 | Sociodemographics | Resistant cultures | Cross-sectional | Sociodemographic differences in resistance (see feasibility check: public insurance linked to first-line resistance) | Resistance; one site. Matters for TMP-SMX concordance by group |
| P15 | Ku JH et al. J Infect Dis 2024;230:e1344-e1354. PMID 38743691, doi:10.1093/infdis/jiae233 | Kaiser Permanente Southern California, culture-confirmed index uUTI 2016–2020; 44% Hispanic | — | Later culture-confirmed UTI and resistance | Retrospective cohort | 19% had a later culture-confirmed UTI (median 300 days); non-susceptibility to ≥ 1 class 57% at the index UTI | External check on recurrence frequency (Q-B) |
| P16 | Joshi AV et al. PLoS One 2024;19:e0304318. PMID 39325730, doi:10.1371/journal.pone.0304318 | Online survey of US women with uUTI | Antibiotic allergy | Prescribed drug, guideline alignment | Descriptive | TMP-SMX 38.7%, ciprofloxacin 22.7%, nitrofurantoin 18.9% | Allergy as a reason for non-first-line choice (confounder for Q-A interpretation) |
| P17 | Platteel TN et al. Br J Gen Pract 2023;73:e204-e210. PMID 36823068, doi:10.3399/BJGP.2022.0354 | Dutch primary care, men | Nitrofurantoin | Failure | Observational cohort | Abstract not read | Men: guideline groups differ (all male UTI complicated) |
| P18 | Harding C et al. ALTAR trial. BMJ 2022;376:e068229. PMID 35264408, doi:10.1136/bmj-2021-0068229 (DOI as in PubMed) | 8 UK centres, 240 women with recurrent UTI | Methenamine vs daily antibiotic prophylaxis | Antibiotic-treated UTIs during 12 months | Open-label non-inferiority RCT | Non-inferiority margin one UTI per person-year; methenamine non-inferior [per feasibility check; extract numbers] | Q-C reference trial; full report: Health Technol Assess 2022;26:1-172, PMID 35535708, doi:10.3310/QOIZ6538 |
| P19 | Heltveit-Olsen SR et al. ImpresU. Clin Microbiol Infect 2025;31:1873-1879. PMID 40669691, doi:10.1016/j.cmi.2025.07.006 | Older women, placebo-controlled phase IV RCT | Methenamine vs placebo | Recurrent UTI | RCT | Abstract not read | Q-C |
| P20 | Li JM et al. Pharmacotherapy 2024;44:197-206. PMID 37986168, doi:10.1002/phar.2895 | Systematic review to June 2023 | Methenamine | UTI prevention, safety | PRISMA review | Abstract read in part; conclusions to extract | Q-C |

Leads in the feasibility check not checked yet: PMC11833481, PMC6130857, PMC9854843, PMC6199984, PMC11776738, PMC7655801 (UNCONFIRMED, looked: PubMed by ID not run, 2026-11-29).

## 3. Methods the field uses
- **Descriptive prescribing by group:** row percentages of the first antibiotic (P5, P8, P16); GEE for visit-level factors (P8).
- **FDA 2016 effect:** interrupted time series with level and slope change (P9, P10, P11). UTI-ABX uses segmented logistic regression on the index-UTI date with a placebo date (2012-05-12) as a negative control.
- **Comparative effectiveness (Q-B):** active-comparator new-user design with propensity weighting (P5).
- **Disparities:** relative risks from Poisson-type models (P13). For a common outcome such as first-line treatment (about half), prevalence ratios read better than odds ratios; UTI-ABX reports both.

## 4. How similar cohorts were built
- P5: non-pregnant premenopausal women with uncomplicated lower UTI and an oral antibiotic with uropathogen activity; complicating conditions excluded.
- P6: non-pregnant women ≥ 18, uncomplicated, non-recurrent, outpatient, treated with first-line, fluoroquinolone or oral beta-lactam.
- P9: new uUTI episodes treated with antibiotics; complicating conditions, recent hospitalization and other infections excluded.
- P8: women meeting AUA recurrent-UTI criteria; complicated UTI and pyelonephritis codes excluded.
UTI-ABX follows the same pattern for its uncomplicated-cystitis subset, and keeps all treated adults as the wider cohort.

## 5. Results and discussion points that bear on this study
- Fluoroquinolone share for UTI fell after the FDA changes in insured and hospital data (P9, P10) but not in every center (P11). Whether the fall was the same across race, ethnicity and SES groups is the question no screened paper answered.
- Prior estimates of first-line use vary widely by setting (P5, P8, P16). The UTI-ABX estimate will be compared with these, with the caveat that EHR prescriptions are not dispensings.
- Resistance is higher with Medicaid, interpreter use and deprivation (P13, P14). Lower first-line (TMP-SMX) use in those groups could therefore be appropriate, not a gap. UTI-ABX shows nitrofurantoin and TMP-SMX separately for this reason.

## 6. Limitations reported in prior work (carried to EXPECTED-LIMITATIONS)
- Commercial insurance only, no race or SES (P5, P6, P9): the gap UTI-ABX fills, not a limitation it shares.
- Single site (P8, P11, P14): UTI-ABX has many EHR sites but site differences (AL7).
- Prescriptions vs dispensings, and missing outside care (P5 uses dispensings; EHR has orders): L-candidate on drug capture.
- Local resistance not known: UTI-ABX cannot judge whether TMP-SMX was appropriate for a given person (culture results sparse).
