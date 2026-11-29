---
name: lit-review-uti-cer
description: Stage 2 (STUDY-LIFECYCLE) for UTI-CER - comparative effectiveness of first antibiotics for UTI and of prophylaxis agents; builds on the paper 1 search log, citations checked in PubMed 2026-11-29
---

# LIT-REVIEW — UTI-CER

> Stage 2. No counts and no participant data. The search log and the full paper table (P1–P20) are in `LIT-REVIEW-UTI-ABX-2026-11-29.md`; every PMID and DOI there was read from PubMed on 2026-11-29. This file draws out what bears on paper 2. Results are as the abstracts report them; full texts not read.

## 1. Searches that feed paper 2
PubMed 2026-11-29: the nitrofurantoin vs TMP-SMX or fluoroquinolone recurrence/failure string (28 records) and the methenamine prophylaxis string (78 records); see the paper 1 log for the exact syntax. Still to search: `(urinary tract infection*[tiab]) AND (recurren*[tiab]) AND (beta-lactam*[tiab] OR cephalexin[tiab] OR amoxicillin[tiab]) AND cohort[tiab]`; target trial emulation of UTI antibiotics; antibiotic prophylaxis comparative cohorts (cephalexin vs nitrofurantoin vs TMP); Embase.

## 2. Papers that bear on paper 2
| Ref | Citation | Design | Comparison | Outcome and window | Result as reported | What paper 2 adds |
|---|---|---|---|---|---|---|
| P5 | Butler AM et al. Pharmacoepidemiol Drug Saf 2021;30:1360-1370. PMID 33783918, doi:10.1002/pds.5237 | Active-comparator cohort, propensity-weighted Kaplan–Meier, premenopausal women with uncomplicated lower UTI | Index antibiotics vs nitrofurantoin | Pyelonephritis and prescription switch, 30 d | TMP-SMX: higher pyelonephritis (RD 0.2%) and switch (RD 1.6%) than nitrofurantoin | 12-month recurrence; Medicaid and uninsured; race, Hispanic origin and SES modification |
| P6 | Jones N et al. JAMA Netw Open 2025;8:e2456950. PMID 39888618, doi:10.1001/jamanetworkopen.2024.56950 | Claims cohort (Independence Blue Cross, OMOP), women ≥ 18, uncomplicated non-recurrent outpatient UTI | First-line vs fluoroquinolone vs oral beta-lactam | Effectiveness and adverse events | Results to extract from the full text | Other payers, longer outcome, group differences |
| P15 | Ku JH et al. J Infect Dis 2024;230:e1344-e1354. PMID 38743691, doi:10.1093/infdis/jiae233 | KPSC cohort, culture-confirmed uUTI | — | Later culture-confirmed UTI | 19% had a later culture-confirmed UTI (median 300 days) | External benchmark for 12-month recurrence frequency |
| P17 | Platteel TN et al. Br J Gen Pract 2023;73:e204-e210. PMID 36823068, doi:10.3399/BJGP.2022.0354 | Primary care cohort, men | Nitrofurantoin | Failure | Abstract not read | Men analysed separately (all male UTI complicated) |
| P13, P14 | Casey 2021 PMID 34189179; Chan 2024 PMID 39444033 | EHR / hospital cultures | SES groups | Resistance | More resistant UTI with Medicaid, interpreter use, deprivation, public insurance | Resistance as an unmeasured confounder and a reason effects may differ by SES |
| P18 | Harding C et al. ALTAR. BMJ 2022;376:e068229. PMID 35264408, doi:10.1136/bmj-2021-0068229; HTA report PMID 35535708, doi:10.3310/QOIZ6538 | Open-label non-inferiority RCT, 240 women | Methenamine vs daily antibiotic prophylaxis | Antibiotic-treated UTIs over 12 months | Non-inferior (margin one UTI per person-year) | Q-C: real-world US comparison by agent |
| P19 | Heltveit-Olsen SR et al. ImpresU. Clin Microbiol Infect 2025;31:1873-1879. PMID 40669691, doi:10.1016/j.cmi.2025.07.006 | Placebo-controlled RCT, older women | Methenamine vs placebo | Recurrent UTI | Abstract not read | Q-C, older women |
| P20 | Li JM et al. Pharmacotherapy 2024;44:197-206. PMID 37986168, doi:10.1002/phar.2895 | Systematic review to June 2023 | Methenamine | Prevention and safety | Conclusions to extract | Q-C |

## 3. Methods the field uses
- Active-comparator new-user design with propensity weighting (P5); 30-day risk differences.
- For recurrence over a year, death and loss of EHR contact compete; paper 2 uses cause-specific Cox with IPTW and Aalen–Johansen cumulative incidence with death as a competing event.
- Positive and negative control outcomes are not reported in the screened abstracts; paper 2 adds them (C. difficile and tendon injury expected to differ; cataract not).

## 4. How similar cohorts were built
P5 and P6: non-pregnant women with uncomplicated outpatient UTI, an oral antibiotic with uropathogen activity, complicating conditions excluded. Paper 2's main subset (uncomplicated cystitis, women 18–64) matches them; the all-adult cohort is wider and adjusts for UTI type, setting and complicating factors.

## 5. Points for the discussion
- Nitrofurantoin was the reference in P5 and is in paper 2.
- Fluoroquinolones are more often used for upper or complicated UTI, so confounding by indication is the main threat; lower-UTI-only and uncomplicated-only analyses address it.
- Resistance is higher in lower-SES groups (P13, P14), so a TMP-SMX disadvantage may be larger there.

## 6. Limitations from prior work carried to EXPECTED-LIMITATIONS
Short windows (P5, P6) are the gap, not a shared limit. Shared: no susceptibility data; dispensing vs orders; outside care.
