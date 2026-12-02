import sys
sys.path.insert(0, "/tmp/claude-0/irb")
from mk import blank_from, build, table
from form import TITLE

HEAD = """
^ Prospective Research Proposal
^ Antibiotic Selection, Guideline Concordance, and Recurrence After Incident Urinary Tract Infection
^ A Secondary Analysis of the All of Us Research Program Researcher Workbench
"""

KEY = [
    ["Full Title", TITLE],
    ["Short Title", "AOU UTI Antibiotic Study"],
    ["Institution", "San Juan Bautista School of Medicine"],
    ["Principal Investigator", "Yaritza Inostroza-Nieves, PhD, Department of Biochemistry and Pharmacology"],
    ["Co-Investigators", "Valeria Román; Jonathan Barreto; [[additional co-investigators, or delete]]"],
    ["Planned Manuscripts", "Manuscript 1 (Aim 1): who receives which antibiotic for UTI, compared with guidelines. Manuscript 2 (Aims 2 and 3): first antibiotic and prophylaxis versus failure and recurrence; who has a recurrence"],
    ["Target Journals", "[[To be selected; candidates: Open Forum Infectious Diseases; Antimicrobial Stewardship & Healthcare Epidemiology]]"],
    ["Design", "Retrospective cohort secondary analysis, de-identified EHR and survey data"],
    ["Data Source", "All of Us Research Program Researcher Workbench (Controlled Tier, CDR v9 C2025Q4R6)"],
    ["Population", "Adults (≥18 years) treated with an antibiotic for a first qualifying UTI, 2008–2023"],
    ["Exposures", "Aim 1: sex, race and ethnicity, Hispanic origin, age, income, education, insurance. Aim 2: first antibiotic class; prophylactic agent"],
    ["Primary Outcomes", "Aim 1: non-first-line antibiotic for uncomplicated cystitis. Aim 2: recurrent UTI within 12 months"],
]

BODY = """
# 1. SPECIFIC AIMS
Urinary tract infection (UTI) is one of the most common bacterial infections in adults and a leading reason for outpatient antibiotic prescribing in the United States. National guidelines recommend nitrofurantoin, fosfomycin or trimethoprim-sulfamethoxazole as first-line treatment for acute uncomplicated cystitis, and reserve fluoroquinolones and beta-lactams for selected situations [1]. In May 2016 the U.S. Food and Drug Administration advised that fluoroquinolones should not be used for uncomplicated UTI when other treatment options are available [2], and the 2023 American Geriatrics Society Beers Criteria identify antibiotic choices to avoid in older adults [3].
Despite these recommendations, prescribing for UTI continues to depart from guidelines. In U.S. commercial claims, fluoroquinolones were the most common treatment for uncomplicated UTI in premenopausal women [4], and responses to the FDA communication have varied between settings [5–7]. Most of this evidence comes from privately insured populations or single health systems that seldom report race and ethnicity, Hispanic origin, income, education, Medicaid or uninsured patients. It also remains uncertain whether the first antibiotic chosen influences treatment failure and the risk of a recurrent UTI in routine care [4, 8].
The All of Us Research Program Researcher Workbench provides an unprecedented opportunity to examine UTI treatment and recurrence within a large, nationally diverse, real-world cohort with linked electronic health record and survey data [9]. Critically, the program's substantial representation of Hispanic (including Puerto Rican), Black and low-income participants, together with self-reported income, education and insurance, makes it an ideal platform for examining demographic and socioeconomic differences in infection care.
This proposal covers one study, conducted in one cohort, that will produce two manuscripts. We propose three specific aims:
**Aim 1 (Manuscript 1)**
Describe which antibiotic adults receive for an incident UTI and how often treatment is concordant with national guidelines, and determine whether non-first-line prescribing (fluoroquinolone or beta-lactam) and urine culture testing differ by sex, race and ethnicity, Hispanic origin, age, household income, education and insurance, using modified Poisson regression with mutual adjustment for these groups, index year, care setting and EHR site. Secondary analyses will evaluate the change in fluoroquinolone use at the May 2016 FDA communication and Beers 2023 criteria in adults aged 65 years or older. We hypothesize that non-first-line prescribing for uncomplicated cystitis will be common and will differ across racial, ethnic and socioeconomic groups after adjustment.
**Aim 2 (Manuscript 2)**
Compare treatment failure by day 30, recurrent UTI within 12 months and pyelonephritis within 12 months between first antibiotic classes (trimethoprim-sulfamethoxazole, fluoroquinolone and beta-lactam versus nitrofurantoin or fosfomycin), and compare breakthrough UTI between prophylactic agents (trimethoprim, cephalexin and methenamine versus nitrofurantoin), using a new-user, active-comparator design with inverse probability of treatment weighting. We hypothesize that differences in recurrence between first-line and non-first-line classes will be small.
**Aim 3 (Manuscript 2)**
Identify demographic, socioeconomic and clinical characteristics associated with recurrent UTI within 12 months of the index infection, using Cox proportional hazards regression. We hypothesize that lower income and public or no insurance will be associated with a higher risk of recurrence.
Completion of these aims will generate actionable evidence for antimicrobial stewardship in UTI care, with particular relevance to the Hispanic population served by San Juan Bautista School of Medicine in Puerto Rico.
# 2. BACKGROUND AND SIGNIFICANCE
## 2.1 Antibiotic Selection for UTI and the Guidelines
The IDSA/ESCMID guideline for acute uncomplicated cystitis in women recommends nitrofurantoin, fosfomycin or trimethoprim-sulfamethoxazole as first-line agents because they are effective and cause less collateral damage than fluoroquinolones and beta-lactams [1]. Fluoroquinolones carry FDA warnings about disabling adverse effects, and in 2016 the FDA advised restricting their use for uncomplicated UTI [2]. In older adults, the Beers Criteria advise against nitrofurantoin when kidney function is markedly reduced and caution about fluoroquinolone adverse effects [3]. Recurrent UTI is addressed by a separate AUA/CUA/SUFU guideline [10], and in a randomized trial methenamine was non-inferior to daily antibiotic prophylaxis for preventing recurrent UTI in women [14].
In practice, guideline concordance is incomplete. In U.S. commercial claims of premenopausal women with uncomplicated UTI, 44% of treated episodes received a fluoroquinolone, 28% trimethoprim-sulfamethoxazole and 24% nitrofurantoin [4]. In hospital-treated UTI, fluoroquinolone use fell from 61.7% to 11.7% between 2008 and 2020 while ceftriaxone use rose [6], and a single-center study found no significant change in outpatient fluoroquinolone prescribing after the 2016 warning [7]. At an academic center, 61.5% of women with recurrent UTI received a first-line agent [11].
## 2.2 Disparities in UTI Care
Social factors are linked to UTI outcomes: Medicaid coverage, interpreter use and neighborhood deprivation were associated with multidrug-resistant UTI in two California health systems [12], and sociodemographic differences in resistance have been reported in outpatient urine cultures [13]. Whether the antibiotic chosen for UTI, and the use of urine culture, differ by race and ethnicity, Hispanic origin and socioeconomic status in the United States has rarely been examined, because the claims databases that dominate this literature seldom capture these characteristics. In a large, 44% Hispanic health system, 19% of women had a later culture-confirmed UTI [8], showing that recurrence is common in Hispanic populations.
The All of Us Research Program, with its deliberate inclusion of underrepresented communities and its linked EHR and survey data, is uniquely positioned to generate estimates by race, ethnicity, Hispanic origin and socioeconomic status with clinical and policy relevance. A PubMed search on November 29, 2026 ("All of Us" with urinary tract infection or cystitis in title or abstract) found no All of Us study of UTI treatment.
## 2.3 Significance for San Juan Bautista School of Medicine and Puerto Rico
Hispanic and Puerto Rican participants are represented in All of Us in numbers that allow results to be reported for these groups. Research conducted at San Juan Bautista School of Medicine that characterizes UTI prescribing and recurrence with granularity by Hispanic origin and socioeconomic status has direct implications for antimicrobial stewardship and primary care programs serving Puerto Rican and broader Hispanic populations.
# 3. INNOVATION
This proposal advances the current state of knowledge in three important ways. First, it addresses the evidence gap regarding UTI prescribing among Hispanic, Puerto Rican, Black, low-income, Medicaid and uninsured patients by leveraging the All of Us cohort's diverse representation and self-reported socioeconomic data, which commercial claims studies lack.
Second, the study combines guideline concordance (Aim 1) and comparative effectiveness of the first antibiotic and of prophylactic agents (Aim 2) in the same cohort, using a new-user, active-comparator design with propensity score weighting and positive and negative control outcomes, so that prescribing patterns and their consequences can be interpreted together.
Third, the use of real-world EHR data from a nationally diverse cohort will provide external validity that single-center and commercially insured studies cannot achieve, and a basis for stewardship recommendations applicable to the full range of patients treated for UTI in the United States.
# 4. RESEARCH DESIGN AND METHODS
## 4.1 Study Design and Data Source
This study will employ a retrospective cohort design using pre-existing, de-identified electronic health record and survey data from the All of Us Research Program Researcher Workbench Controlled Tier dataset (Curated Data Repository v9, C2025Q4R6, data through January 1, 2025). Investigators at San Juan Bautista School of Medicine will conduct all analyses exclusively within the secure Researcher Workbench cloud environment. No participant contact, prospective data collection, or investigator-initiated recruitment will occur.
[[PI TO CONFIRM WORDING: Feasibility and analysis queries were run within the Researcher Workbench in November 2026 under the All of Us Data User Code of Conduct. Only aggregate results with cell sizes of 20 or fewer suppressed left the Workbench, and no results have been presented, published or shared outside the study team.]]
## 4.2 Study Population
The study cohort will include All of Us participants aged 18 years or older with a first qualifying UTI episode between January 1, 2008 and December 31, 2023 and no UTI episode in the prior 365 days. A qualifying episode is a UTI diagnosis code confirmed by a urinary antibiotic within 3 days or a urine culture within 7 days. Participants must have at least one EHR visit and EHR condition and medication data in the year before the index UTI, and an antibiotic course starting within 3 days of the index UTI. Participants with end-stage renal disease, dialysis or kidney transplant before the index UTI, or without sex recorded as female or male, will be excluded. One index UTI is used per participant. Preliminary queries identify approximately 38,772 eligible adults.
The primary Aim 1 population is women aged 18–64 with uncomplicated cystitis (lower-tract episode treated in an outpatient or emergency setting, with no pregnancy-associated UTI, urinary catheter, neurogenic bladder, congenital urologic anomaly, kidney stones or immunosuppression), the group to which the guideline applies directly (approximately 17,646 women). The Aim 2 population is new users treated with a single study class and no antibiotic in the prior 90 days (approximately 24,302), plus participants who start antibiotic prophylaxis after the index UTI (approximately 4,014).
## 4.3 Exposure and Covariate Assessment
For Aim 1, the groups compared are sex, race and ethnicity (non-Hispanic White, non-Hispanic Black, Hispanic, non-Hispanic Asian, more than one race, other, not answered), Hispanic origin among Hispanic participants (including Puerto Rican, Mexican, Dominican and Cuban), age group, household income, education and insurance, taken from the All of Us Basics survey. For Aim 2, the exposure is the class of the first antibiotic course (identified by RxNorm ingredient): nitrofurantoin or fosfomycin (reference), trimethoprim-sulfamethoxazole, fluoroquinolone or beta-lactam; and, for prophylaxis, the prophylactic agent. Covariates are assessed in the year before or at the index UTI: age, sex, index year, care setting, upper or lower UTI, race and ethnicity, income, education, insurance, smoking, body mass index, hypertension, diabetes, chronic kidney disease and eGFR, kidney stones, immunosuppression, penicillin allergy, resistant organism, prior UTI episodes, prior antibiotic courses, healthcare visits, urine culture and EHR site.
## 4.4 Outcome Ascertainment
All outcomes will be identified in the OMOP CDM condition_occurrence, drug_exposure, measurement and procedure_occurrence tables. Aim 1 outcomes are the index antibiotic by drug and guideline group (first-line; fluoroquinolone; beta-lactam; other or several), a non-first-line antibiotic (primary), fluoroquinolone versus first-line, a urine culture within 7 days, and the Beers 2023 checks. Aim 2 outcomes are treatment failure (a new urinary antibiotic course or an upper-tract UTI code on days 4–30), recurrent UTI within 12 months (primary; the next qualifying UTI episode), recurrence over all follow-up, pyelonephritis within 12 months, and breakthrough UTI during prophylaxis. Clostridioides difficile infection and tendon injury serve as positive control outcomes and cataract as a negative control outcome. Aim 3 uses recurrent UTI within 12 months.
## 4.5 Statistical Analysis
For Aim 1, antibiotic and guideline groups will be described overall and by each group. Modified Poisson regression (log link, standard errors clustered by EHR site) will estimate adjusted prevalence ratios and adjusted percentages of non-first-line prescribing and urine culture for each group, mutually adjusted for the group variables, index year, care setting and EHR site, with logistic regression odds ratios as a sensitivity analysis. Segmented regression will estimate the change in fluoroquinolone use at the May 12, 2016 FDA communication, with a placebo date as a negative control.
For Aim 2, a multinomial propensity score model will estimate stabilized inverse probability of treatment weights, truncated at the 1st and 99th percentiles, with covariate balance assessed by standardized mean differences. Weighted Cox proportional hazards models stratified by EHR site with robust standard errors will estimate hazard ratios for recurrence and pyelonephritis, with doubly robust models as a sensitivity analysis; weighted cumulative incidence will treat death as a competing event; weighted logistic regression will estimate odds ratios for 30-day failure. Prophylactic agents will be compared with the same approach.
For Aim 3, Cox proportional hazards regression stratified by EHR site will estimate adjusted hazard ratios for recurrence within 12 months by demographic, socioeconomic and clinical characteristics. All analyses will be performed in Python (version 3.x) within the Researcher Workbench. Estimates will be reported only when each compared group has at least 21 events, and cell sizes of 20 or fewer will be suppressed per All of Us dissemination policy. Subgroup results will be reported as exploratory.
## 4.6 Data Security and Compliance
All investigators at San Juan Bautista School of Medicine will comply with the All of Us Data User Code of Conduct, including prohibitions against re-identification attempts, requirements for responsible data use, and publication safeguards including suppression of small cell sizes (20 or fewer). Access requires completion of the All of Us Responsible Conduct of Research training, Controlled Tier training and institutional verification. A second investigator will review every output for small or derivable cell counts before it leaves the Workbench, and the All of Us Research Program will be notified at least two weeks before any publication or presentation.
# 5. TIMELINE
"""

TIMELINE = [
    ["Phase", "Activity", "Timeframe"],
    ["Phase 1", "IRB Exempt Category 4 determination (45 CFR 46.104(d)(4)); confirmation of Researcher Workbench Controlled Tier access for all investigators", "Months 1–2"],
    ["Phase 2", "Verification of cohort definitions and analysis code; second-investigator disclosure review of all aggregate outputs", "Months 2–3"],
    ["Phase 3", "Aim 1 analyses (finalization of the preliminary queries): guideline concordance, adjusted prevalence ratios, FDA 2016 interrupted time series", "Months 3–5"],
    ["Phase 4", "Manuscript 1 preparation; internal review; All of Us notification; journal submission", "Months 5–8"],
    ["Phase 5", "Aim 2 and Aim 3 analyses (finalization of the preliminary queries): comparative effectiveness, prophylaxis and recurrence models", "Months 6–9"],
    ["Phase 6", "Manuscript 2 preparation; internal review; All of Us notification; journal submission", "Months 9–12"],
    ["Phase 7", "Peer review response for both manuscripts", "Months 12–15"],
]

HSP = """
# 6. HUMAN SUBJECTS PROTECTIONS
## 6.1 Research Classification
This study will use pre-existing, de-identified data from the All of Us Research Program. Investigators at San Juan Bautista School of Medicine will have no access to participant identifiers at any stage. The research qualifies as Exempt Category 4 under 45 CFR 46.104(d)(4), as it involves secondary research use of private information that has been de-identified by the All of Us Research Program such that the identity of participants cannot readily be ascertained. A formal written determination has been requested from the institutional IRB under this exemption category. Both planned manuscripts are covered by this single application because they use the same cohort, data source and procedures.
## 6.2 Consent
Individual participant consent is not required. As research qualifying under Exempt Category 4 (45 CFR 46.104(d)(4)), the informed consent requirements of 45 CFR 46.116 do not apply. All of Us participants provided broad informed consent at enrollment authorizing future secondary research use of their de-identified data. No additional consent waiver is needed.
## 6.3 Data Security
All data will remain within the Researcher Workbench. No PHI or PII will be accessed or stored. All data accessed through the All of Us Controlled Tier are de-identified by the program prior to researcher access. Cell-size suppression (20 or fewer) will be applied to all published outputs. All investigators will comply with the All of Us Data User Code of Conduct, including prohibitions against re-identification attempts, requirements for responsible data use, and publication safeguards. Access requires completion of the All of Us Responsible Conduct of Research training and institutional verification through San Juan Bautista School of Medicine.
# 7. BUDGET NARRATIVE
The proposed budget reflects personnel and operational resources required for this secondary data analysis. No data acquisition costs are associated with this study, as the All of Us Researcher Workbench is available at no cost to registered investigators.
"""

BUDGET = [
    ["Budget Category", "Justification"],
    ["Investigator effort (% FTE)", "Study design, statistical analysis oversight, interpretation, manuscript preparation, and faculty mentorship."],
    ["Biostatistician / Analyst effort", "Development of cohort query and analytical code; execution of regression, propensity score weighting and survival analyses within the Researcher Workbench."],
    ["Research coordinator effort", "IRB/regulatory submissions, project coordination, literature management, and manuscript support."],
    ["Researcher Workbench compute costs", "Cloud computing costs for EHR cohort queries and analysis within the All of Us platform."],
    ["Publication fees", "Open-access article processing charges for two peer-reviewed journal articles."],
    ["Indirect costs", "Calculated at the federally negotiated indirect cost rate for San Juan Bautista School of Medicine."],
]

REFS = """
# 8. REFERENCES
1. Gupta K, et al. International clinical practice guidelines for the treatment of acute uncomplicated cystitis and pyelonephritis in women: a 2010 update by the Infectious Diseases Society of America and the European Society for Microbiology and Infectious Diseases. Clin Infect Dis. 2011;52:e103–e120. PMID 21292654.
2. U.S. Food and Drug Administration. FDA Drug Safety Communication: FDA advises restricting fluoroquinolone antibiotic use for certain uncomplicated infections. May 12, 2016.
3. 2023 American Geriatrics Society Beers Criteria Update Expert Panel. American Geriatrics Society 2023 updated AGS Beers Criteria for potentially inappropriate medication use in older adults. J Am Geriatr Soc. 2023;71:2052–2081. PMID 37139824.
4. Butler AM, et al. Risk of antibiotic treatment failure in premenopausal women with uncomplicated urinary tract infection. Pharmacoepidemiol Drug Saf. 2021;30:1360–1370. PMID 33783918.
5. Tran PT, et al. JAMA Intern Med. 2021;181:808–816. doi:10.1001/jamainternmed.2021.1154. PMID 33871571.
6. Brant A, et al. J Gen Intern Med. 2024;39:1414–1422. doi:10.1007/s11606-023-08559-9. PMID 38148474.
7. Bratsman A, et al. Pharmacoepidemiol Drug Saf. 2020;29:701–707. doi:10.1002/pds.5018. PMID 32390266.
8. Ku JH, et al. J Infect Dis. 2024;230:e1344–e1354. doi:10.1093/infdis/jiae233. PMID 38743691.
9. All of Us Research Program Investigators. The 'All of Us' Research Program. N Engl J Med. 2019;381(7):668–676.
10. Anger J, et al. Recurrent uncomplicated urinary tract infections in women: AUA/CUA/SUFU guideline. J Urol. 2019;202:282–289. PMID 31042112.
11. Valentine-King MA, et al. Antimicrob Steward Healthc Epidemiol. 2022;2:e8. doi:10.1017/ash.2021.224. PMID 36310787.
12. Casey JA, et al. Open Forum Infect Dis. 2021;8:ofab276. doi:10.1093/ofid/ofab276. PMID 34189179.
13. Chan CW, et al. Int J Equity Health. 2024;23:219. doi:10.1186/s12939-024-02308-y. PMID 39444033.
14. Harding C, et al. Alternative to prophylactic antibiotics for the treatment of recurrent urinary tract infections in women: multicentre, open label, randomised, non-inferiority trial. BMJ. 2022;376:e068229. PMID 35264408.
"""

if __name__ == "__main__":
    d = blank_from("/tmp/claude-0/irb/ex.docx")
    build(d, HEAD, sizes=(12, 16, 11))
    table(d, KEY, widths=(1.6, 4.9), header=False)
    build(d, BODY)
    table(d, TIMELINE, widths=(0.9, 4.4, 1.2))
    build(d, HSP)
    table(d, BUDGET, widths=(2.0, 4.5))
    build(d, REFS)
    p = d.add_paragraph()
    from mk import runs
    runs(p, "San Juan Bautista School of Medicine — All of Us Research Program Secondary Analysis", size=9)
    d.save(sys.argv[1])
