"""Plain-language text for the UTI study packet (make_packet_uti.py): the front summary, the lead of each question,
one finding sentence per table, a note under each Table 1 variable, the reason for each cohort exclusion, the reason
for each analysis, and the model definitions.

Every number here was read from the masked U01 v4 tables (workbench_outputs/2026-11-28_U01v4_complete_output.txt).
No number is derived from a hidden cell. If the tables are rerun, check these sentences against the new file.
{{...}} marks a key number; the builder shows it bold and coloured.
"""

# ------------------------------------------------------------------------------------------------ front summary
# (question, what was done, what was found, what it means)
SUMMARY = [
    ("Q-A. Who gets a guideline first-line antibiotic for a UTI?",
     "Share of treated index UTIs given nitrofurantoin, fosfomycin or TMP-SMX (IDSA 2010 first-line), overall and by "
     "sex, race and ethnicity, Hispanic origin, age, income, education and insurance; then mutually adjusted "
     "prevalence ratios (modified Poisson, with EHR site).",
     "Only {{52.0%}} of uncomplicated cystitis (women 18-64, n = 17,646) got a first-line drug; {{20.1%}} got a "
     "fluoroquinolone and {{15.3%}} a beta-lactam. Across all 38,772 treated adults, {{39.0%}} got first-line; men "
     "{{19.2%}}. After adjustment, non-first-line use was higher with {{Medicaid (PR 1.10, 1.03-1.19)}} and "
     "{{Medicare (PR 1.07, 1.00-1.14)}} than private insurance, and at age 45-64 (PR 1.16, 1.12-1.21). The crude "
     "Hispanic gap (49.0% vs 54.4% first-line) {{disappears with site in the model (PR 0.95, 0.88-1.04)}}; without "
     "site the Hispanic OR is 1.11 (1.01-1.23).",
     "Half of the simplest UTIs are not treated as the guideline says. The gap follows insurance and age, not race or "
     "ethnicity: the ethnic difference is explained by where people get care. This is the main paper."),
    ("Q-A. Is a urine culture ordered?",
     "Share with a urine culture within 7 days of the index UTI, and adjusted prevalence ratios.",
     "A culture was recorded for {{13.4%}} of treated UTIs (12.1% in uncomplicated cystitis). Adjusted, culture was "
     "more likely with {{Medicaid (PR 1.14)}} and {{Military or VA insurance (PR 1.25)}}; race and ethnicity "
     "differences seen without site (NH Black OR 0.75, Asian 0.62) shrink with site in the model.",
     "Cultures are rare and depend mostly on the site and the insurance system. Part of this is capture: culture "
     "results done outside the EHR site are missed, so read the level with care."),
    ("Q-A. Did the FDA 2016 fluoroquinolone warning change prescribing?",
     "Interrupted time series (segmented logistic regression) at 2016-05-12, with the pre-existing decline "
     "modelled; placebo date 2012-05-12 as a negative control.",
     "Fluoroquinolone use was already falling (OR 0.91 per year before) and dropped further at the warning: "
     "{{level OR 0.75 (0.65-0.86)}} and slope change 0.87 per year in uncomplicated cystitis; 0.77 (0.70-0.85) in "
     "all treated adults. The placebo date shows {{no change (0.92, 0.76-1.12)}}. Fluoroquinolone share went from "
     "40.5% (2008) to 7.8% (2023), and beta-lactams rose from 6.7% to 33.5%.",
     "The warning worked, but prescribers moved to beta-lactams, which are also not first-line. First-line use did "
     "not take the freed share."),
    ("Q-A. Safety checks (AGS Beers 2023)",
     "Share of fluoroquinolone courses given at 65+, and share with nitrofurantoin prophylaxis.",
     "{{28.4%}} of fluoroquinolone index courses went to people aged 65+; {{6.2%}} of the cohort had a "
     "nitrofurantoin prophylaxis period (Beers: avoid long-term). Nitrofurantoin with eGFR < 30 was rare (<= 20).",
     "Fluoroquinolones in older adults are the main safety signal."),
    ("Q-B. Which first antibiotic leads to less failure and recurrence?",
     "New users of one class (n = 24,302). Inverse probability of treatment weighting (IPTW) balances 23 baseline "
     "covariates; then weighted risk, cumulative incidence and Cox models with site strata. Reference: "
     "nitrofurantoin or fosfomycin.",
     "Failure by day 30 was {{9.4%}} with nitrofurantoin/fosfomycin vs 6.6% TMP-SMX, {{5.1% fluoroquinolone}} and "
     "6.9% beta-lactam. 12-month recurrence was {{10-14% lower}} with the other classes: HR 0.90 (0.81-1.00) "
     "TMP-SMX, 0.91 (0.83-1.01) fluoroquinolone, 0.89 (0.80-0.98) beta-lactam (doubly robust 0.87-0.90; lower UTI "
     "only 0.86-0.89). Over all follow-up there is {{no difference (HR about 0.98)}}. Cataract, the negative "
     "control, is null (HRs 0.84-1.04).",
     "Nitrofurantoin/fosfomycin fail a little more often in the first month and the next UTI comes slightly sooner, "
     "but the long-run recurrence risk is the same. The 12-month benefit is small (10-14%) and is weighed against "
     "fluoroquinolone harm and resistance, which this data cannot measure (tables 1.3, 1.5 and 1.7 say why)."),
    ("Who has a recurrence?",
     "Share with a recurrence within 12 months and a mutually adjusted Cox model (site strata).",
     "{{18.7%}} had a recurrence within 12 months. Risk was higher with {{Medicaid (HR 1.18)}}, Medicare (1.13), "
     "income < 25k (1.11) and income not answered (1.15), and lower in men (0.82) and NH Black adults (0.82). "
     "Hispanic adults had the same risk as NH White (0.97).",
     "Recurrence follows socioeconomic position more than ethnicity, independent of diabetes, stones, CKD and prior "
     "UTIs."),
    ("Q-C. Which prophylaxis agent prevents breakthrough UTI best?",
     "First prophylaxis period after the index UTI (n = 4,014): IPTW Cox, on treatment and 12-month intention to "
     "treat. Reference: nitrofurantoin.",
     "Only {{11.2%}} of adults with recurrent UTI got prophylaxis. Breakthrough UTI was lower on {{trimethoprim "
     "(HR 0.66, 0.51-0.85)}} and {{cephalexin (HR 0.64, 0.48-0.86)}} than on nitrofurantoin; 12-month ITT 0.72 and "
     "0.62. Results hold without periods that start at a UTI code and the cataract control is null. Methenamine "
     "(n = 104) could not be balanced (max SMD 0.35) and is not interpretable.",
     "Nitrofurantoin, the usual choice, had the most breakthrough UTIs; trimethoprim and cephalexin about a third "
     "fewer. Resistance and adverse effects are not in the data (table 3.4 says why)."),
    ("Q-D (paper 2, parked). Is recurrent UTI linked to kidney decline?",
     "Landmark at 1 year after the index UTI (n = 29,116); IPTW Cox, weights include eGFR testing intensity.",
     "Recurrent UTI in the first year ({{13.8%}}) was linked to new eGFR < 60 or CKD ({{HR 1.15, 1.04-1.28}}) and "
     "to a 40% eGFR decline (HR 1.14, 1.02-1.28); 1.20 and 1.17 in well-tested people. The cataract control is "
     "borderline (1.11, 1.00-1.23), and eGFR slopes are the same.",
     "A modest link that may partly reflect more contact with care. Kept for a second paper."),
]

SUMMARY_FOOT = ("PR = adjusted "
                "prevalence ratio; OR = odds ratio; HR = hazard ratio; IPTW = inverse probability of treatment "
                "weighting; CI = 95% confidence interval. Counts 1-20 are not shown (All of Us policy).")

# ------------------------------------------------------------------------------------------------ question leads
QUESTION_LEAD = {
    "qa": ("What we asked: in adults treated for a first UTI in a year, who receives a guideline first-line drug and "
           "a urine culture, and do sex, race and ethnicity, age or SES change that after adjustment? What we found: "
           "first-line use is 52% in uncomplicated cystitis and 39% overall; insurance (Medicaid, Medicare) and age "
           "explain the gaps, while the race and ethnicity gaps are explained by EHR site."),
    "qa_time": ("What we asked: how did prescribing change from 2008 to 2023, and did the 2016 FDA warning on "
                "fluoroquinolones have an effect beyond the decline already under way? What we found: a clear drop "
                "at the warning, no change at a placebo date, and a shift to beta-lactams rather than to first-line."),
    "qb": ("What we asked: among new users of one class, does the first antibiotic change failure in 30 days and "
           "recurrence in 12 months? What we found: nitrofurantoin/fosfomycin had more failures (9.4%) and slightly "
           "more 12-month recurrence (other classes HR 0.87-0.91), with no difference over the whole follow-up."),
    "recur": ("What we asked: who has a recurrence within 12 months? What we found: 18.7% overall; higher with "
              "Medicaid, Medicare and low income, lower in men and NH Black adults."),
    "qc": ("What we asked: among people on prophylaxis, which agent has the fewest breakthrough UTIs? What we found: "
           "trimethoprim and cephalexin about one third fewer than nitrofurantoin; methenamine not interpretable."),
    "qd": ("Paper 2, parked. What we asked: is recurrent UTI in the first year linked to later kidney decline? What "
           "we found: a modest link (HR about 1.15) that holds in well-tested people."),
}

# ------------------------------------------------------------------------------------------------ table findings
# tid -> (plain title, what it shows)
FINDINGS = {
    "guide_all": ("Guideline group of the index antibiotic, all treated adults",
                  "39.0% got first-line overall, 43.3% of women and 19.2% of men; private insurance 48.8% vs "
                  "Medicaid 34.1% and Medicare 33.6%."),
    "abx_all": ("Index antibiotic by drug, all treated adults",
                "Nitrofurantoin is the most used drug; fluoroquinolones and beta-lactams each take about a fifth."),
    "guide_uncomp": ("Guideline group in uncomplicated cystitis (women 18-64)",
                     "52.0% first-line; 58.1% with private insurance vs 45.7% Medicaid; 54.4% NH White vs 49.0% "
                     "Hispanic and 48.0% NH Black. Hispanic women got more beta-lactams (23.3%)."),
    "abx_uncomp": ("Index antibiotic by drug in uncomplicated cystitis",
                   "The same pattern by drug: first-line is mostly nitrofurantoin."),
    "guide_uncomp65": ("Guideline group in women 65+ who are otherwise uncomplicated",
                       "43.2% first-line, lower than at 18-64; beta-lactams 22.2%."),
    "guide_men": ("Guideline group in men",
                  "19.2% first-line; men get more fluoroquinolones (26.7%) and other or several drugs, as expected "
                  "since a UTI in a man is treated as complicated."),
    "culture": ("Urine culture within 7 days, all treated adults",
                "13.4% overall; 17.9% in men, 15.1% at 65+, 35.1% with Military or VA insurance, 9.9% Medicaid."),
    "culture_uncomp": ("Urine culture in uncomplicated cystitis",
                       "12.1%, in line with the guideline (culture not required for simple cystitis)."),
    "pr_nonfirst": ("Adjusted prevalence ratios of a non-first-line drug, uncomplicated cystitis (main model)",
                    "Higher at 45-64 (1.16), with Medicaid (1.10) and Medicare (1.07); lower at income >= 200k "
                    "(0.87). No race or ethnicity group differs from NH White."),
    "or_nonfirst": ("The same model as odds ratios",
                    "Same direction as the PRs; ORs look larger because the outcome is common."),
    "or_nonfirst_nosite": ("The same model without EHR site",
                           "Without site, Hispanic OR is 1.11 (1.01-1.23); with site it is 0.92. The Hispanic gap is "
                           "between sites, not within them."),
    "pr_fq_uncomp": ("Adjusted PRs of a fluoroquinolone (vs first-line), uncomplicated cystitis",
                     "Higher at 45-64 (1.33), lower at income >= 200k (0.86); no ethnic or insurance difference."),
    "or_fq_uncomp": ("The same model as odds ratios", "Same direction as the PRs."),
    "pr_fq_all": ("Adjusted PRs of a fluoroquinolone, all treated adults",
                  "Men 1.50, age 65+ 1.41 and Military or VA 1.11: fluoroquinolones go to men and older adults."),
    "or_fq_all": ("The same model as odds ratios", "Same direction as the PRs."),
    "pr_culture": ("Adjusted PRs of a urine culture, all treated adults",
                   "Medicaid 1.14 and Military or VA 1.25; no race, age or sex difference once site is in the model."),
    "or_culture": ("The same model as odds ratios", "Same direction as the PRs."),
    "or_culture_nosite": ("Urine culture model without EHR site",
                          "Without site, Hispanic (0.86), NH Black (0.75) and Asian (0.62) adults look less often "
                          "cultured; this is mostly where they get care."),
    "or_fq_hisp": ("Fluoroquinolone by Hispanic origin (Hispanic participants only)",
                   "Dominican adults had fewer fluoroquinolones than Mexican (OR 0.66, 0.46-0.93); Puerto Rican "
                   "0.95 (no difference)."),
    "beers": ("Safety checks against the AGS Beers Criteria 2023",
              "28.4% of fluoroquinolone index courses went to people 65+; 6.2% of the cohort had nitrofurantoin "
              "prophylaxis."),
    "trend_all": ("Guideline group by year, all treated adults",
                  "Fluoroquinolones fell from 40.5% (2008) to 7.8% (2023); beta-lactams rose from 6.7% to 33.5%."),
    "trend_uncomp": ("Guideline group by year, uncomplicated cystitis",
                     "The same shift: fluoroquinolone share fell, beta-lactams replaced it."),
    "its": ("Interrupted time series at the FDA 2016 communication",
            "Level OR 0.75 (0.65-0.86) in uncomplicated cystitis and 0.77 (0.70-0.85) overall, beyond the earlier "
            "decline. The jump is clear in NH White women, private insurance and incomes 25-50k and 100-200k; it is "
            "not clear in NH Black women (1.00), Medicaid (0.85) or income < 25k (0.95), where CIs include 1."),
    "its_placebo": ("Negative control: the same model at a placebo date (2012)",
                    "No change at the placebo date (0.91 and 0.92, both CIs include 1): the 2016 drop is not an "
                    "artefact of the model."),
    "cer_arms": ("First antibiotic class by stratifier (Q-B cohort)",
                 "Men rarely get nitrofurantoin/fosfomycin (9.0%); Hispanic and Medicaid patients get more "
                 "beta-lactams (34.9% and 34.3%)."),
    "cer_rates": ("Events by first antibiotic class (unweighted)",
                  "Raw 12-month recurrence rates are similar, 18.3-19.9 per 100 person-years."),
    "cer_fail30": ("Treatment failure by day 30 (IPTW)",
                   "9.4% with nitrofurantoin/fosfomycin; OR 0.69 TMP-SMX, 0.52 fluoroquinolone, 0.72 beta-lactam. "
                   "Failure is any new urinary antibiotic or upper-UTI code on days 4-30, so a planned second "
                   "prescription after a short first-line course (single-dose fosfomycin, 5-day nitrofurantoin) "
                   "also counts; course length is not recorded (days supply mostly missing)."),
    "cer_cif": ("12-month cumulative incidence of recurrence (IPTW, death competing)",
                "18.7% nitrofurantoin/fosfomycin vs 16.7-17.4% with the other classes."),
    "cer_hr": ("Hazard ratios vs nitrofurantoin/fosfomycin (IPTW Cox)",
               "12-month recurrence 10-14% lower with each other class, in every method; no difference over all "
               "follow-up; pyelonephritis not different. The lower-UTI-only rows are the main estimate: "
               "nitrofurantoin is not a pyelonephritis drug, so upper UTIs cannot be balanced between arms "
               "(table 1.6)."),
    "cer_balance": ("Covariate balance after weighting",
                    "Balance is good in lower UTI (max SMD <= 0.06). With upper UTI included one term stays above "
                    "0.1 (upper UTI), so the lower-UTI-only rows are the cleanest."),
    "cer_controls": ("Control outcomes",
                     "Cataract (negative control) is null (0.84-1.04), so the arms had similar contact with care. "
                     "The positive controls could not show a known drug harm: C. difficile had < 21 events in an "
                     "arm, and tendon injury with fluoroquinolones was 0.61 (0.34-1.08), not the raised risk "
                     "expected. The recurrence HRs are therefore stated as associations between the first drug "
                     "and recurrence, not as proof that the drug caused the difference."),
    "cer_uncomp": ("Q-B in uncomplicated cystitis only",
                   "Failure ORs 0.71, 0.46 and 0.67; recurrence HR 0.82 for beta-lactams (0.71-0.96), the others "
                   "near 0.90 with CIs including 1."),
    "cer_hr_strata": ("Q-B within each stratum (weights refitted)",
                      "Most strata point the same way as the overall result, with wide CIs. A few are clearly below 1: "
                      "TMP-SMX with Medicaid (0.74) and income < 25k (0.74), fluoroquinolone in NH Black adults "
                      "(0.70). 87 of 126 HRs are shown; the rest have < 21 events in an arm. Descriptive: with 126 "
                      "stratum estimates and no interaction test, a few CIs excluding 1 are expected by chance."),
    "recur_strata": ("Recurrence within 12 months by stratifier",
                     "18.7% overall; 16.5% private vs 19.8% Medicaid and 20.0% Medicare; 16.1% NH Black."),
    "recur_predictors": ("Who has a recurrence: adjusted hazard ratios",
                         "Medicaid 1.18, Medicare 1.13, income < 25k 1.11; men 0.82 and NH Black 0.82; Hispanic "
                         "0.97."),
    "proph_who": ("Who gets prophylaxis within 2 years of recurrent UTI",
                  "88.8% got none; nitrofurantoin 4.3% and trimethoprim 4.0%; men more often trimethoprim (6.8%)."),
    "culture_recurrent": ("Urine culture in people with recurrent UTI",
                          "15.1%, only a little higher than at a first UTI, although guidelines advise a culture "
                          "for recurrence."),
    "proph_rates": ("Breakthrough UTI by prophylaxis agent (unweighted)",
                    "On treatment: 98.6 per 100 person-years with nitrofurantoin vs 56.9 with trimethoprim."),
    "proph_hr": ("Breakthrough UTI hazard ratios vs nitrofurantoin (IPTW Cox)",
                 "Trimethoprim 0.66 and cephalexin 0.64 on treatment; similar in every sensitivity row. Methenamine "
                 "is not interpreted: only 104 people and the weights could not balance it (max SMD 0.35, "
                 "table 3.5). Nitrofurantoin periods more often start at a UTI code (29%), which may be "
                 "repeated treatment; the result holds without those periods."),
    "proph_balance": ("Covariate balance after weighting (Q-C)",
                      "Good for trimethoprim and cephalexin (max SMD 0.03); poor for methenamine (0.35, 16 terms "
                      "over 0.1)."),
    "kid_groups": ("Recurrent vs single UTI in the first year, by stratifier (Q-D)",
                   "13.8% recurrent; 15.4% with Medicaid vs 11.4% private."),
    "kid_rates": ("Kidney outcomes by group (unweighted)",
                  "eGFR < 60 or CKD: 30.0 vs 23.3 per 1,000 person-years."),
    "kid_hr": ("Kidney outcome hazard ratios, recurrent vs single UTI",
               "eGFR < 60 or CKD HR 1.15 (1.04-1.28); 40% decline 1.14 (1.02-1.28)."),
    "kid_hr_tested": ("Detection check: people tested often", "HR 1.20 and 1.17: the link holds when testing is "
                      "frequent in both groups."),
    "kid_controls": ("Controls (Q-D)", "Cataract HR 1.11 (1.00-1.23), borderline: some of the link may be more "
                     "contact with care. Diabetes (positive control) 1.53, as expected."),
    "kid_other_labs": ("Other kidney markers", "Urine albumin/creatinine was measured in 13.1% before and 21.3% "
                       "after the landmark; cystatin C is almost never measured."),
    "kid_balance": ("Covariate balance (Q-D)", "Good: max SMD 0.04 after weighting."),
    "kid_slope": ("eGFR slope over 5 years", "Median -0.8 vs -0.9 ml/min/1.73 m2 per year: no difference."),
    "disclosure_check": ("Disclosure check across tables", "No hidden cell can be recovered from another table."),
}

# ------------------------------------------------------------------------------------------------ Table 1 notes
# variable -> (what it shows, expected?) for U01.table1 (index guideline group); column % of each group
DEMO_GROUPS = [
    ("Demographic", ["age_group", "sex", "race_group"]),
    ("Socioeconomic", ["income", "education", "insurance"]),
    ("Clinical", ["ep_type", "setting", "complicated", "uncomplicated_cystitis", "culture_done", "diabetes",
                  "ckd_pre_e1", "egfr_cat", "stones", "immunosuppression", "pcn_allergy", "bmi_cat"]),
    ("Calendar", ["coding_era"]),
]

DEMO_NAME = {"age_group": "Age group", "sex": "Sex", "race_group": "Race and ethnicity", "income": "Household income",
             "education": "Education", "insurance": "Insurance", "ep_type": "UTI type (lower or upper)",
             "setting": "Care setting of the index UTI", "complicated": "Complicated UTI",
             "uncomplicated_cystitis": "Uncomplicated cystitis (women 18-64)", "culture_done": "Urine culture done",
             "diabetes": "Diabetes", "ckd_pre_e1": "Chronic kidney disease", "egfr_cat": "eGFR (ml/min/1.73 m2)",
             "stones": "Kidney stones", "immunosuppression": "Immunosuppression", "pcn_allergy": "Penicillin allergy",
             "bmi_cat": "Body mass index", "coding_era": "Coding era (index date)"}

DEMO_NOTES = {
    "age_group": ("People 65+ are 22.5% of the first-line group but 34.0% of the beta-lactam group; 18-44 are 37.4% "
                  "of first-line and 25.8% of fluoroquinolone.",
                  "Expected. Older adults have more complicated UTIs, more kidney disease (which limits "
                  "nitrofurantoin) and more emergency visits, where beta-lactams are common."),
    "sex": ("Men are 8.8% of the first-line group but 22-27% of the other groups.",
            "Expected. A UTI in a man counts as complicated, and nitrofurantoin and fosfomycin do not reach the "
            "prostate, so guidelines suggest other drugs."),
    "race_group": ("Hispanic adults are 23.7% of the beta-lactam group but 13.6% of the fluoroquinolone group; NH "
                   "White adults are 64.6% of the fluoroquinolone group.",
                   "Partly expected. The adjusted models show this follows the EHR site (where people get care), "
                   "not ethnicity itself."),
    "income": ("Income < 25k is 22.2% of first-line vs 28.8% of beta-lactam; 100-200k is 16.4% vs 10.3%.",
               "Expected. Lower income goes with Medicaid, emergency care and more comorbidity, all linked to "
               "non-first-line drugs."),
    "education": ("Less than high school is 7.7% of first-line vs 11.2-11.5% of beta-lactam and other.",
                  "Expected, for the same reasons as income; education has no effect once insurance and income are "
                  "adjusted."),
    "insurance": ("Medicaid is 32.0% of the beta-lactam group vs 22.4% of first-line; private insurance is 34.8% "
                  "of first-line vs 20.8% of beta-lactam; Medicare is 32.4% of fluoroquinolone.",
                  "Expected in part. Medicaid patients are more often seen in emergency and hospital settings; "
                  "Medicare follows age. Insurance stays significant after adjustment."),
    "ep_type": ("Upper UTI (pyelonephritis) is 1.7% of first-line but 18.3% of other or several.",
                "Expected. Nitrofurantoin and fosfomycin are not used for pyelonephritis."),
    "setting": ("Inpatient UTIs are 1.5% of first-line vs 18.4% of other; emergency visits are 19.5% of beta-lactam.",
                "Expected. Hospitals and emergency departments use intravenous or broad drugs such as ceftriaxone."),
    "complicated": ("Complicated UTI is 24.8% of first-line vs 61.2% of other or several.",
                    "Expected. Complicated UTIs are outside the first-line recommendation."),
    "uncomplicated_cystitis": ("60.8% of the first-line group are uncomplicated cystitis vs 30.0% of other.",
                               "Expected. This is the population the guideline targets."),
    "culture_done": ("A culture was done in 12.3-14.3% of every group.",
                     "Not fully expected: guidelines advise a culture for complicated UTI, yet the share is the same "
                     "in every group. Some cultures done outside the EHR site are not captured."),
    "diabetes": ("Diabetes is 27.2% of first-line vs 40.1% of other or several.",
                 "Expected. Diabetes makes a UTI complicated and goes with kidney disease."),
    "ckd_pre_e1": ("CKD is 10.5% of first-line vs 22.8% of beta-lactam.",
                   "Expected. Nitrofurantoin is avoided when kidney function is low."),
    "egfr_cat": ("eGFR < 30 is 0.2% of first-line vs 2.1% of other; eGFR is missing for 26.9-39.6%.",
                 "Expected. Low eGFR steers prescribers away from nitrofurantoin. Missing eGFR is common in young "
                 "outpatients, who also get first-line most."),
    "stones": ("Stones are 7.8% of first-line vs 11.6-13.2% of the others.",
               "Expected. Stones make a UTI complicated."),
    "immunosuppression": ("Immunosuppression is 6.4% of first-line vs 13.3% of other.",
                          "Expected. Immunosuppressed patients get broader treatment."),
    "pcn_allergy": ("Penicillin allergy is 2.0-3.8% in every group.",
                    "Expected to be small. It is slightly higher in other or several, where alternatives are used."),
    "bmi_cat": ("BMI is missing for 32.2% of the fluoroquinolone group vs 19.9% of beta-lactam; the BMI levels are "
                "similar across groups.",
                "Expected. The fluoroquinolone group is weighted to the ICD-9 years, when fewer BMIs were recorded."),
    "coding_era": ("53.0% of fluoroquinolone index UTIs are in the ICD-9 era (before October 2015) vs 16.2% of "
                   "beta-lactam.",
                   "Expected. Fluoroquinolone use fell sharply after 2016 (see the time series)."),
}

# shorter notes for U01.cer_table1 (Q-B arms)
CER_NOTES = {
    "age_group": "65+ are 21.7% of nitrofurantoin/fosfomycin vs 33.1% of beta-lactam. Expected: kidney function and "
                 "complicated UTI. The weights balance age.",
    "sex": "Men are 4.4% of nitrofurantoin/fosfomycin vs 21.7% of fluoroquinolone. Expected: prostate penetration.",
    "race_group": "Hispanic adults are 25.4% of beta-lactam vs 13.6% of fluoroquinolone. Expected from Q-A: site "
                  "practice. Some cells are hidden (<= 20).",
    "income": "Income < 25k is 29.0% of beta-lactam vs 20.6% of nitrofurantoin/fosfomycin. Expected.",
    "education": "Less than high school is 12.0% of beta-lactam vs 7.3-8.1% of the others. Expected.",
    "insurance": "Medicaid is 32.7% of beta-lactam; private is 38.6% of nitrofurantoin/fosfomycin. Expected.",
    "ep_type": "Upper UTI is 0.8% of nitrofurantoin/fosfomycin vs 13.2% of beta-lactam. Expected; this is why the "
               "lower-UTI-only analysis exists.",
    "setting": "Emergency visits are 21.3% of beta-lactam vs 6.9-8.2% of the others. Expected.",
    "complicated": "Complicated UTI is 19.7% of nitrofurantoin/fosfomycin vs 50.3% of beta-lactam. Expected.",
    "uncomplicated_cystitis": "64.3% of nitrofurantoin/fosfomycin vs 35.0% of beta-lactam. Expected.",
    "culture_done": "12.5-14.6% in every arm. Same as Q-A.",
    "diabetes": "25.6% of nitrofurantoin/fosfomycin vs 36.8% of beta-lactam. Expected.",
    "ckd_pre_e1": "9.4% of nitrofurantoin/fosfomycin vs 20.8% of beta-lactam. Expected (renal dosing).",
    "egfr_cat": "Low eGFR concentrates in beta-lactam; several cells are hidden (<= 20) to protect small counts.",
    "stones": "6.9-7.5% in nitrofurantoin/fosfomycin and TMP-SMX vs 10.8-11.5% in the others. Expected.",
    "immunosuppression": "8.6% of beta-lactam vs 5.2-5.9% of the others. Expected.",
    "pcn_allergy": "1.1-2.4% in every arm. Small.",
    "bmi_cat": "Missing BMI is 33.8% of fluoroquinolone vs 19.1% of nitrofurantoin/fosfomycin (ICD-9 era).",
    "coding_era": "55.0% of fluoroquinolone index UTIs are in the ICD-9 era vs 16.4% of beta-lactam. Expected; "
                  "index year is in the weights.",
}

# ------------------------------------------------------------------------------------------------ flow reasons
FLOW_REASONS = {
    "U01.flow": [
        "Start: a first UTI in a year, so every person enters at a comparable first episode and true incidence is "
        "measured.",
        "Drug data in the EHR are sparse before 2008; ending in 2023 leaves at least one year of follow-up before "
        "the data cutoff (2025-01-01).",
        "The guidelines studied are for adults; children are treated differently.",
        "Without care in the prior year we cannot measure covariates or know the UTI is really the first one. This "
        "is the largest exclusion.",
        "ESRD, dialysis and transplant change drug choice and dosing, and would distort the kidney outcomes (Q-D).",
        "Guideline groups are defined by sex; other entries are too few to show (masking).",
        "The study is about the antibiotic chosen, so an untreated UTI has no exposure to study.",
    ],
    "U01.cer_flow": [
        "Q-B compares single strategies; mixed or other classes have no clear comparison.",
        "New users only: a recent antibiotic would carry over and bias the comparison. Follow-up after the start is "
        "needed to observe an outcome.",
    ],
    "U01.proph_flow": [
        "Q-C studies people on prophylaxis (P6.5 rules: 90 days of coverage, repeated starts, or a long-term "
        "antibiotic code).",
        "Follow-up after the start is needed to observe a breakthrough UTI.",
    ],
    "U01.kid_flow": [
        "Q-D compares recurrent with single UTI; the in-between group (2 episodes not meeting the rule) is left out.",
        "Landmark at 1 year: exposure is fixed before follow-up starts (no immortal time). People who died, left "
        "care or reached ESRD in that year cannot be followed for new kidney decline.",
        "A baseline eGFR is needed to define new kidney decline.",
    ],
}

# ------------------------------------------------------------------------------------------------ analysis reasons
# keyed by the analysis text in make_packet_uti.AMAP
AMAP_WHY = {
    "Row % by stratifier: drug, guideline group, culture":
        "Shows the real prescribing picture by group, before any model.",
    "Adjusted PR and % (modified Poisson), OR (logistic), with EHR site":
        "Separates each factor from the others; PR chosen because the outcome is common (an OR would exaggerate).",
    "Same models without site: between-site share of each gap":
        "Tells whether a group gap comes from where people get care or from treatment inside a site.",
    "Hispanic origin model (Hispanic participants)":
        "Hispanic adults are not one group; Puerto Rican and other origins may differ.",
    "Beers 2023 safety checks":
        "Checks prescribing that the AGS Beers Criteria say to avoid in older adults.",
    "Interrupted time series at the FDA 2016 communication":
        "A natural experiment: models the decline already under way, so the jump at the warning is its effect.",
    "Negative control: placebo date 2012":
        "If the model found a jump at a date with no event, the 2016 result would not be trusted.",
    "IPTW risk of failure by day 30; IPTW 12-month CIF":
        "Weighting makes the arms comparable at baseline; risks are easy to read as percentages.",
    "IPTW Cox (site strata) and doubly robust: recurrence, pyelonephritis":
        "Main comparison over time; doubly robust stays valid if either the weights or the outcome model is right.",
    "Lower UTI only (balance)":
        "Upper UTI could not be balanced (nitrofurantoin is not used for it), so it is removed.",
    "Uncomplicated cystitis only":
        "The guideline population, where all four classes are reasonable choices.",
    "Within each stratum, weights refitted":
        "Asks whether the best drug differs by sex, ethnicity, age or SES.",
    "Positive (C. difficile, tendon) and negative (cataract) controls":
        "Known drug harms should appear and an unrelated outcome should not; checks for residual confounding.",
    "Covariate balance (SMD)":
        "Confirms the weights worked: SMD < 0.1 means groups are alike.",
    "Row % with a recurrence by stratifier":
        "Shows the crude recurrence picture by group.",
    "Mutually adjusted Cox, site strata":
        "Separates social factors from clinical risk factors for recurrence.",
    "Who gets prophylaxis after recurrent UTI":
        "Shows how often a recommended option is used, and for whom.",
    "IPTW Cox on treatment and 12-month ITT, doubly robust":
        "On treatment measures the drug effect; intention to treat avoids bias from stopping.",
    "Periods not starting at a UTI code; cataract and C. difficile controls":
        "Removes periods that may be repeated treatment rather than prevention; controls check confounding.",
    "Landmark IPTW Cox and doubly robust: eGFR < 60 or CKD; 40% decline":
        "Exposure fixed at 1 year so follow-up starts after it (no immortal time); weights include testing.",
    "Detection check: well-tested people":
        "If more testing explained the link, it would vanish among people tested often.",
    "Negative control outcome (cataract), positive control exposure (diabetes)":
        "Cataract should not follow UTIs; diabetes should predict kidney decline.",
    "eGFR slope; other kidney markers":
        "A second, continuous kidney outcome; shows which markers are available.",
}

# ------------------------------------------------------------------------------------------------ model definitions
MODELS = [
    ("Row percentage", "Descriptive. Share of people in a group with each outcome. Counts 1-20 hidden.",
     "abx_*, guide_*, culture*, recur_strata, proph_who, kid_groups"),
    ("Modified Poisson regression", "Generalized linear model with a log link and a robust (sandwich) SE clustered by "
     "EHR site. Gives a prevalence ratio (PR): how many times more common the outcome is in a group than in the "
     "reference, holding the other variables fixed. The adjusted % sets everyone to one level and averages the "
     "predictions (marginal standardization). Covariates: sex, age group, race and ethnicity, income, education, "
     "insurance, index year, care setting, EHR site (sites < 300 people pooled).", "pr_*"),
    ("Logistic regression", "The same covariates; gives odds ratios (OR). Shown for comparison; with a common "
     "outcome the OR is further from 1 than the PR.", "or_*"),
    ("Model without site", "The same model without EHR site. If a gap shrinks when site is added, the gap is between "
     "sites (where people get care).", "or_*_nosite"),
    ("Interrupted time series", "Segmented logistic regression on calendar time: a slope before, a jump (level change) "
     "at the event date and a change in slope after it. Robust SE. Placebo date 2012-05-12 as a negative control.",
     "its, its_placebo"),
    ("Propensity score", "A multinomial (Q-B, Q-C) or binary (Q-D) logistic model of the exposure on the baseline "
     "covariates (PS covariates below), linear terms, log(1 + n) for counts.", "cer_*, proph_*, kid_*"),
    ("IPTW", "Each person weighted by 1 / P(the exposure they got), stabilized by the marginal share and truncated "
     "at the 1st and 99th percentiles. The weighted arms look alike at baseline (an emulated trial).",
     "cer_*, proph_*, kid_*"),
    ("Standardized mean difference (SMD)", "Difference in a covariate between arms divided by the pooled SD; "
     "< 0.1 after weighting = balanced.", "*_balance"),
    ("Weighted risk and OR", "Weighted share with the outcome by day 30 and the weighted logistic OR.",
     "cer_fail30, cer_uncomp"),
    ("Aalen-Johansen cumulative incidence", "Weighted cumulative incidence of recurrence at 12 months, with death "
     "as a competing event.", "cer_cif"),
    ("IPTW Cox regression", "Cox proportional hazards model on the weighted cohort, stratified by EHR site (each "
     "site its own baseline hazard), robust SE. Gives a hazard ratio (HR) vs the reference arm.",
     "cer_hr, proph_hr, kid_hr"),
    ("Doubly robust Cox", "IPTW Cox that also includes every PS covariate; valid if either the weights or the outcome "
     "model is right.", "cer_hr, proph_hr, kid_hr"),
    ("Recurrence Cox", "Unweighted Cox of time to recurrence within 12 months with sex, age group, race and "
     "ethnicity, income, education and insurance together, adjusted for index year, diabetes, stones, CKD, "
     "immunosuppression, complicated UTI and log(1 + prior UTI episodes); site strata, robust SE.",
     "recur_predictors"),
    ("Landmark analysis", "Exposure (recurrent vs single UTI) fixed in the first year; follow-up starts at index "
     "+ 365 d, so nobody is counted at risk before the exposure is known.", "kid_*"),
    ("eGFR slope", "Per-person linear regression of eGFR on time over 5 years after the landmark, for people with "
     ">= 2 values; median and quartiles by group.", "kid_slope"),
    ("Masking rule", "Counts 1-20 shown as <= 20 and complementary cells hidden; an estimate is shown only when each "
     "compared group has >= 21 events; a cross-table check makes sure a hidden cell cannot be recovered from "
     "another table.", "all"),
]

PS_COVARIATES = [
    ("age_t0", "Age at the index UTI (years; birth year only in v9, so +/- 1 year)"),
    ("sex", "Sex at birth from the Basics survey; EHR gender if missing"),
    ("t0_year", "Calendar year of the index UTI"),
    ("setting", "Care setting of the index episode: outpatient, emergency, inpatient (visit type)"),
    ("ep_type", "Lower (cystitis or unspecified) or upper (pyelonephritis) UTI"),
    ("race_group", "Basics survey race and ethnicity: Hispanic of any race first, then NH White, NH Black, NH Asian, "
     "More than one, Other race, Not answered (groups < 500 merged into Other race)"),
    ("income", "Annual household income: < 25k, 25-50k, 50-100k, 100-200k, >= 200k, Not answered"),
    ("education", "Highest grade: less than high school, high school or GED, some college, college graduate, "
     "advanced degree, Not answered"),
    ("insurance", "Insurance type by precedence: Private, Medicaid, Medicare, Military or VA, Other, None, Not "
     "answered"),
    ("smoking", "Ever: an EHR smoking code before the index or survey 'smoked 100 cigarettes' = yes"),
    ("bmi_cat", "Closest BMI in the 3 years before (LOINC 39156-5, 12-90): < 25, 25-29.9, 30-34.9, >= 35, Missing"),
    ("hypertension", "Hypertension code before, or >= 2 antihypertensive (ATC C02-C09) records in the 3 years before"),
    ("diabetes", "Diabetes code, a glucose-lowering drug (ATC A10) or HbA1c >= 6.5% before"),
    ("ckd_pre_e1", "CKD code, or eGFR < 60 on 2 tests >= 90 d apart, before the index"),
    ("egfr_cat", "Latest eGFR in the year before (CKD-EPI 2021, creatinine): >= 90, 60-89, 30-59, < 30, Missing"),
    ("stones", "Kidney stone code or stone procedure before"),
    ("immunosuppression", "HIV or immunodeficiency code, or >= 90 days of systemic steroid (H02AB) or "
     "immunosuppressant (L04) in the year before"),
    ("pcn_allergy", "Penicillin allergy status code (Z88.0)"),
    ("resistant_org", "Resistant organism code (Z16.*, V09.*)"),
    ("prior_uti_episodes", "Qualifying UTI episodes in the 3 years before (as log(1 + n))"),
    ("prior_abx_courses", "Antibiotic courses in the 3 years before (as log(1 + n))"),
    ("visits_prior_year", "EHR visits in the year before (as log(1 + n))"),
    ("culture_done", "Urine culture within +/- 7 d of the index"),
    ("complicated", "Any complicating factor: male, upper UTI, inpatient, pregnancy code, catheter, neurogenic "
     "bladder, congenital anomaly, kidney transplant, stones, immunosuppression"),
]
