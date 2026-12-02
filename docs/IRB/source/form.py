import sys
sys.path.insert(0, "/tmp/claude-0/irb")
from mk import blank_from, build

TITLE = ("Antibiotic Selection, Guideline Concordance, and Recurrence After Incident Urinary Tract "
         "Infection: A Secondary Analysis of the All of Us Research Program Researcher Workbench")

FORM = f"""
^ SAN JUAN BAUTISTA SCHOOL OF MEDICINE
^ INSTITUTIONAL REVIEW BOARD (IRB)
^ APPLICATION TO CONDUCT RESEARCH INVOLVING HUMAN SUBJECTS
**Form:** SJBSM-IRB-01
**Effective:** January 2026
# 4. STUDY IDENTIFICATION
**Check one:**
☒ New Study
☐ Resubmission / Modification
☐ Continuing Review
**Study Title:** {TITLE}
**Short Title:** AOU UTI Antibiotic Study
# 5. STUDY DURATION
**Proposed Start Date:** 12 / 14 / 2026
**Proposed End Date:** 12 / 31 / 2027
# 6. INVESTIGATOR INFORMATION
**Principal Investigator (PI) / Faculty Advisor**
**Name:** Dr. Yaritza Inostroza-Nieves, PhD
**Department:** Biochemistry and Pharmacology
**Phone:** 787-743-3038 x. 242
**Email (institutional):** yinostroza@sanjuanbautista.edu
**Co-Investigators / Key Personnel**
1. Valeria Román, MS3
2. Jonathan Barreto, MS3
# 7. MULTI-SITE / EXTERNAL INSTITUTIONS
☒ No
☐ Yes → Identify institution(s): N/A
# 8. RESEARCH LOCATION(S)
This is a retrospective analysis of de-identified data from the All of Us Research Program database. All research activities will be conducted virtually through the All of Us Researcher Workbench, a secure cloud-based platform. No physical research sites are involved. Data analysis will be performed by investigators using personal computers with secure access to the Workbench.
# 9. PARTICIPANT POPULATION
**Total number of participants:** 38,772 adults (records of participants treated for an incident urinary tract infection)
**Age Range:** 18 years and older (no upper age limit)
**Check all that apply:**
☒ Adults (≥18 years)
☐ Children (<18 years)
☐ Pregnant persons
☐ Prisoners
☐ Students
☐ Employees
☒ Patients (retrospective medical records)
☐ Other vulnerable populations
# 10. STUDY ACTIVITIES (CHECK ALL THAT APPLY)
☐ Surveys / Questionnaires
☐ Interviews / Focus Groups
☐ Behavioral Observation
☒ Use of existing records/data
☐ Biospecimen collection
☐ Genetic analysis
☐ Audio / Video recording
☐ Deception
☐ Waiver or alteration of consent
☐ Investigational drug or device
☐ Clinical intervention
☐ Secondary research use of identifiable data
☐ Other (describe): N/A
# 11. FUNDING AND CONFLICTS OF INTEREST
**Is the study funded?** ☒ No ☐ Yes
**Does funding require IRB approval?** ☐ Yes ☐ No ☒ N/A
**Any financial interests related to this research?** ☒ No ☐ Yes
# 12. REQUESTED REVIEW CATEGORY
☒ Exempt (45 CFR 46.104 – Category 4)
☐ Expedited
☐ Full Board Review
**Rationale for Exemption:** This research involves secondary analysis of existing, de-identified data obtained through the All of Us Research Program Controlled Tier Dataset v9 (C2025Q4R6). The data cannot be linked back to individual participants. This qualifies for exemption under 45 CFR 46.104(d)(4): secondary research for which consent is not required. All participants provided broad consent to the All of Us Research Program for secondary research use of their de-identified data.

# 13. RESEARCH DESCRIPTION
**Background and Rationale:**
Urinary tract infection (UTI) is one of the most common bacterial infections in adults and one of the most frequent reasons for outpatient antibiotic prescribing in the United States. National guidelines (IDSA/ESCMID 2010 update) recommend nitrofurantoin, fosfomycin or trimethoprim-sulfamethoxazole as first-line treatment for uncomplicated cystitis and reserve fluoroquinolones and beta-lactams for selected cases. In 2016 the U.S. Food and Drug Administration (FDA) advised against fluoroquinolones for uncomplicated UTI when other options exist, and the 2023 American Geriatrics Society Beers Criteria list antibiotic choices to avoid in older adults.
Despite these recommendations, prior U.S. studies show that a large share of UTIs are still treated with non-first-line antibiotics. Most of this evidence comes from commercially insured claims data or single health systems, which seldom include race and ethnicity, Hispanic origin, income, education, Medicaid or uninsured patients. It is also uncertain whether the first antibiotic chosen affects the chance of treatment failure and of a recurrent UTI. This study will leverage the All of Us Research Program, a large and diverse U.S. cohort with substantial representation of Hispanic, Puerto Rican and Black participants, to describe who receives which antibiotic for a UTI and whether the first antibiotic is associated with recurrence.
**Objectives / Research Questions:**
**Primary Objective (Aim 1):** To describe which antibiotic adults receive for an incident UTI, and how often treatment is concordant with national guidelines, and to determine whether non-first-line prescribing and urine culture testing differ by sex, race and ethnicity, Hispanic origin (including Puerto Rican), age, household income, education and insurance.
**Secondary Objective (Aim 2):** To compare 30-day treatment failure, 12-month recurrence and pyelonephritis between first antibiotic classes (trimethoprim-sulfamethoxazole, fluoroquinolone and beta-lactam versus nitrofurantoin or fosfomycin), and breakthrough UTI between prophylactic antibiotic agents.
**Secondary Objective (Aim 3):** To identify demographic, socioeconomic and clinical characteristics associated with UTI recurrence within 12 months.
**Research Questions:** Do antibiotic selection and guideline concordance for UTI differ across demographic and socioeconomic groups? Is the first antibiotic class associated with treatment failure and recurrence?
**Study Design and Procedures:**
This is a retrospective cohort study using the All of Us Research Program Controlled Tier Dataset v9 (C2025Q4R6, data through January 1, 2025), which contains de-identified electronic health record (EHR) and survey data from participants enrolled across the United States. Aim 1 is a cross-sectional description at the time of the index UTI. Aims 2 and 3 follow participants for up to 12 months after the index UTI.
**Inclusion Criteria:**
- Adults aged 18 years or older at the index UTI
- First qualifying UTI episode (UTI diagnosis code confirmed by an antibiotic within 3 days or a urine culture within 7 days), with no UTI episode in the prior 365 days
- Index UTI between January 1, 2008 and December 31, 2023
- At least one EHR visit and EHR condition and medication data in the year before the index UTI
- An antibiotic course started within 3 days of the index UTI
**Exclusion Criteria:**
- End-stage renal disease, dialysis or kidney transplant before the index UTI
- Sex not recorded as female or male
- For the primary guideline analysis (uncomplicated cystitis, women 18–64): pregnancy-associated UTI, urinary catheter, neurogenic bladder, congenital urologic anomaly, kidney stones or immunosuppression
- For Aim 2: any antibiotic course in the 90 days before the index treatment
**Expected Final Cohort Size:** Approximately 38,772 adults (17,646 women with uncomplicated cystitis for the primary Aim 1 analysis; 24,302 new antibiotic users for Aim 2; 4,014 participants with prophylaxis), based on preliminary data queries.
**Data Collection Methods:**
All data will be extracted from the All of Us OMOP (Observational Medical Outcomes Partnership) standardized database tables:
- condition_occurrence: UTI episodes, complicating conditions and outcomes (ICD-9-CM, ICD-10-CM and SNOMED standard concept codes)
- drug_exposure: antibiotic courses identified by RxNorm ingredient
- measurement and procedure_occurrence: urine culture (LOINC, CPT and SNOMED codes) and serum creatinine for kidney function
- visit_occurrence: care setting (outpatient, emergency department, inpatient)
- person: Demographics (age, sex, race, ethnicity)
- survey (The Basics): Hispanic origin, household income, education and insurance
**Exposure / Grouping Variables:** Aim 1: sex, race and ethnicity, Hispanic origin, age group, income, education, insurance. Aim 2: first antibiotic class (nitrofurantoin or fosfomycin; trimethoprim-sulfamethoxazole; fluoroquinolone; beta-lactam) and prophylactic agent.
**Primary Outcome:** Aim 1: a non-first-line antibiotic (fluoroquinolone or beta-lactam) for uncomplicated cystitis. Aim 2: recurrent UTI within 12 months.
**Secondary Outcomes:** Urine culture within 7 days; fluoroquinolone use before and after the May 2016 FDA safety communication; Beers 2023 criteria; treatment failure by day 30; pyelonephritis within 12 months; breakthrough UTI during prophylaxis.
**Covariates:** Age, sex, race and ethnicity, income, education, insurance, index year, care setting, EHR site, body mass index, smoking, hypertension, diabetes, chronic kidney disease, kidney stones, immunosuppression, penicillin allergy, prior UTI episodes and prior antibiotic courses.
**Data Analysis Plan:**
Statistical analyses will be performed using Python (pandas, NumPy, SciPy and statsmodels libraries) within the secure All of Us Researcher Workbench environment.
**Descriptive Analyses:**
- Frequencies and percentages of each antibiotic and guideline group, overall and by each demographic and socioeconomic group
- Chi-square tests for categorical comparisons
**Multivariable Analysis:**
- Aim 1: modified Poisson regression will estimate adjusted prevalence ratios (aPRs) with 95% confidence intervals for non-first-line prescribing and urine culture, mutually adjusted for the group variables, index year, care setting and EHR site; logistic regression odds ratios as a sensitivity analysis; interrupted time series at the May 2016 FDA communication
- Aim 2: new-user, active-comparator cohort; inverse probability of treatment weighting (IPTW) Cox proportional hazards models for recurrence and pyelonephritis, cumulative incidence with death as a competing event, and weighted logistic regression for 30-day failure
- Aim 3: Cox proportional hazards regression for recurrence within 12 months by demographic, socioeconomic and clinical characteristics
**Statistical Significance:** 95% confidence intervals; p < 0.05 (two-tailed). All secondary and subgroup results will be reported as exploratory.
**Sample Size Justification:** Based on preliminary queries, the primary Aim 1 cohort of 17,646 women with uncomplicated cystitis (approximately 48% with a non-first-line or other antibiotic) and the Aim 2 cohort of 24,302 new users (more than 4,800 per treatment group) provide adequate precision to estimate prevalence ratios and hazard ratios for the main groups. Estimates will be reported only when each compared group has at least 21 events and 21 non-events; smaller groups will be reported descriptively.
**Dissemination of Results:**
Results will be disseminated through:
- Peer-reviewed publications in infectious disease, pharmacoepidemiology or health equity journals
- Presentation at scientific conferences (e.g., IDWeek, Society of General Internal Medicine)
- Sharing with antimicrobial stewardship and public health stakeholders
All disseminated results will:
- Use aggregate data only (no individual-level information)
- Suppress cell sizes of 20 or fewer per All of Us policies
- Acknowledge the All of Us Research Program as the data source
- Include the required disclaimer: 'The All of Us Research Program is supported by the National Institutes of Health'
- Be preceded by notification to the All of Us Research Program at least two weeks before any publication, abstract, poster or presentation, as required by program policy
# 14. RECRUITMENT METHODS
Not applicable. This study uses existing data from participants already enrolled in the All of Us Research Program. No recruitment activities will be conducted by this research team.
Participants were originally recruited by the All of Us Research Program through various channels including healthcare provider organizations, direct volunteer engagement, and community partners. All original recruitment materials and informed consent processes were reviewed and approved by the All of Us Institutional Review Board (IRB).
All participants provided broad consent for their de-identified data to be used for health research, including studies of infections and medication use.
# 15. INFORMED CONSENT PROCESS
☐ Written consent
☐ Electronic consent
☐ Oral consent
☒ Waiver or alteration requested (45 CFR 46.116)
**Justification for Waiver:**
A waiver of informed consent is appropriate under 45 CFR 46.116(f) because:
(1) Minimal Risk: The research involves no more than minimal risk to subjects. This is a secondary analysis of de-identified data with no direct interaction with participants. There are no physical, psychological, social, legal, or economic risks beyond those inherent in routine healthcare data collection.
(2) Practicability: The research could not practicably be carried out without the requested waiver. The dataset includes data from approximately 38,772 participants. Obtaining individual consent for this specific secondary analysis from each participant is not feasible, and many participants may no longer be easily reachable.
(3) No Adverse Effects on Rights and Welfare: The waiver will not adversely affect the rights and welfare of subjects. All participants provided broad consent to the All of Us Research Program, which explicitly allows secondary research use of their de-identified data for health-related studies. The original consent form informed participants that their data would be used for 'many different health studies over time' and that they would not be contacted about specific research projects.
(4) Appropriate Protections: Whenever appropriate, participants were provided with additional pertinent information after participation. In this case, participants enrolled in All of Us receive regular updates about research being conducted using the program's data through newsletters and the All of Us website.
# 16. CHILD ASSENT (IF APPLICABLE)
Not applicable. No participants younger than 18 years are included.
# 17. RISKS AND BENEFITS
**RISKS:**
**Physical Risks:** None. This is a retrospective data analysis with no direct participant contact, no clinical interventions, and no biospecimen collection.
**Psychological Risks:** Minimal. The data are de-identified, and participants will not be contacted or informed of individual results. There is no risk of psychological distress from participation.
**Privacy/Confidentiality Risks:** Minimal. The All of Us Research Program has implemented rigorous de-identification procedures:
- Direct identifiers (names, addresses, contact information, medical record numbers) are removed
- Rare demographic combinations are suppressed or generalized
- Geographic information is generalized (no full ZIP codes or street addresses)
- Participants are assigned random research IDs
The risk of re-identification is extremely low and is comparable to risks inherent in routine medical record keeping.
**Social, Legal, and Economic Risks:** None anticipated. No sensitive individual information will be disclosed. All analyses are conducted on de-identified data, and results will only be reported in aggregate form.
**RISK MINIMIZATION STRATEGIES:**
- All analyses will be conducted within the secure All of Us Researcher Workbench, which implements:
  - Strict access controls with two-factor authentication
  - Comprehensive activity logging and monitoring
  - Prevention of data downloads to local devices
  - FISMA-compliant cloud infrastructure
- No attempt will be made to re-identify any participant
- All investigators have completed required training:
  - Human Subjects Protection (CITI or equivalent)
  - Responsible Conduct of Research
  - Conflict of Interest
  - All of Us-specific data security training (including the Controlled Tier training)
- All investigators have signed the All of Us Data User Code of Conduct
- Only aggregate results will be reported in publications; no individual-level data will be published
- Cell sizes of 20 or fewer will be suppressed in any published tables per All of Us data use policies, including counts that could be derived by subtraction across tables
- Research outputs will be reviewed by a second investigator before export from the Workbench to ensure no individual-level data are inadvertently disclosed
**BENEFITS:**
**Direct Benefits to Participants:** None. Participants will not receive individual results from this analysis. This is consistent with the All of Us program model, where individual research results are generally not returned to participants unless findings meet specific criteria for clinical validity and actionability.
**Societal Benefits:** This research has the potential to provide important benefits to society:
1. Antimicrobial stewardship: Identifying where UTI prescribing departs from guidelines can direct stewardship programs to the settings and populations where improvement is most needed.
2. Reduction of avoidable harm: Fluoroquinolones carry FDA safety warnings, and unnecessary broad-spectrum use contributes to antimicrobial resistance. Findings may support safer first-choice prescribing.
3. Evidence on treatment choice: Comparing failure and recurrence between first antibiotic classes and prophylactic agents in a diverse real-world cohort complements clinical trials that seldom include minority and low-income patients.
4. Health equity insights: The All of Us cohort includes substantial representation of communities underrepresented in research (Hispanic/Latino, Puerto Rican, Black and low-income participants). Findings may illuminate disparities in infection care and inform culturally tailored interventions.
5. Relevance to Puerto Rico: Results reported for Hispanic and Puerto Rican participants have direct implications for the population served by San Juan Bautista School of Medicine.
# 18. PRIVACY, CONFIDENTIALITY, AND DATA SECURITY
**Identifiability of Data:**
All data accessed through the All of Us Research Program Controlled Tier have been de-identified prior to investigator access. The Controlled Tier dataset has undergone comprehensive de-identification:
- Removal of direct identifiers (names, addresses, telephone numbers, email addresses, medical record numbers and other direct identifiers)
- Additional suppression or generalization of rare demographic combinations to prevent potential re-identification through quasi-identifiers
- Generalization of geographic information (no full ZIP codes, street addresses or exact locations)
- Assignment of random research participant IDs that cannot be linked back to participants by researchers
The data are made available under the All of Us Data Use and Registration Agreement and Data User Code of Conduct. Investigators receive NO direct identifiers and have no ability to link data to specific individuals.
**Coding / De-identification Procedures:**
De-identification is performed by the All of Us Research Program Data and Research Center prior to data release to researchers. This process is managed by the program and is NOT performed by individual investigators.
Investigators receive only de-identified data with randomly assigned participant IDs. No coding key or linkage file exists that would allow investigators to re-identify participants. No re-identification efforts will be undertaken under any circumstances, in accordance with the All of Us Data User Code of Conduct.
**Data Storage:**
**Physical Storage:** Not applicable. All data remain within the cloud-based All of Us Researcher Workbench. No physical media or local storage is used.
**Electronic Storage:** All data are stored on secure servers maintained by the All of Us Research Program in a FISMA-compliant environment. Specific security measures include:
- Encrypted data storage (at rest and in transit)
- Cloud infrastructure meeting federal security standards (FISMA Moderate)
- Regular security audits and penetration testing
- Isolated research workspaces (data are not shared across different research projects)
- Comprehensive activity logging
Investigators access data through the Researcher Workbench using two-factor authentication. No downloads of individual-level data to local devices are permitted. All code and analysis outputs are stored within the Workbench environment. Analysis code (without data) is kept in a private GitHub repository controlled by the study team.
**Access Controls:**
Access to the All of Us Researcher Workbench requires:
1. Registration with verified institutional affiliation
2. Completion of required training modules:
  - Human Subjects Protection (CITI or equivalent)
  - Responsible Conduct of Research
  - All of Us-specific data security and ethics training, including Controlled Tier training
3. Institutional verification and approval from authorized institutional official (Data Use and Registration Agreement signed by San Juan Bautista School of Medicine)
4. Signed Data User Code of Conduct (legally binding agreement)
5. Two-factor authentication for each login session
6. IRB determination for the specific research project
Only the named investigators listed in this application will have access to the research workspace. Each investigator must independently complete all training requirements and authentication procedures.
All activities within the Workbench are logged and monitored by the All of Us program. Violations of data use policies result in immediate access revocation and potential institutional sanctions.
**Data Retention and Destruction Timeline:**
Analysis code and aggregate results will be retained indefinitely within the All of Us Researcher Workbench for reproducibility purposes, consistent with:
- All of Us Research Program policies
- NIH data sharing requirements
- Open science and research transparency standards
Important: No individual-level data will be exported from the Workbench. Upon completion of the study or termination of access, the research workspace may be archived but remains within the All of Us secure environment. Investigators do not maintain copies of individual-level data outside the Workbench at any time.
The underlying participant data remain the property of the All of Us Research Program and are permanently retained by the program for future research use. Individual participants can withdraw their data from future research at any time by contacting the All of Us program directly.
# 19. DATA MANAGEMENT AND DISPOSITION
**Data Storage and Access:**
All data will remain within the All of Us Researcher Workbench throughout the study and will not be downloaded to local computers. The Workbench provides:
- Jupyter notebooks for Python-based analysis
- R/RStudio environment for statistical computing
- Secure file storage for analysis scripts and intermediate outputs
**What Will Be Exported:**
Only aggregate summary statistics and statistical models may be exported from the Workbench, and only after review to ensure they contain no individual-level information. Examples of exportable content:
- Summary tables (with cell sizes ≥21; counts of 1–20 suppressed)
- Statistical model coefficients, confidence intervals and p-values
- Figures and visualizations of aggregate trends
- Analysis code (scripts that do not contain embedded data)
**Data Sharing:**
Data sharing will follow All of Us policies and NIH requirements:
- Individual-level data: CANNOT be shared. Access to All of Us data requires independent researcher registration and approval.
- Analysis code: May be shared publicly via GitHub or other repositories to promote reproducibility, but only in a form that does not allow re-creation of individual-level data (i.e., no embedded datasets).
- Aggregate results: Will be published in peer-reviewed journals and presentations, with cell sizes of 20 or fewer suppressed.
- Summary statistics: May be included in supplementary materials for publications.
**Biospecimens:**
Not applicable. No biospecimens are involved in this study. This is a secondary analysis of electronic health record data and survey responses only.
**Long-Term Data Disposition:**
The de-identified dataset accessed for this study is already permanently retained by the All of Us Research Program for future research use. This is part of the program's mission to create a lasting resource for precision medicine research.
Upon project completion, the research workspace will be retained in the All of Us Researcher Workbench in accordance with program policies to:
- Allow for verification and replication of results
- Enable potential future secondary analyses or follow-up studies
- Support research transparency and open science principles
# 20. UNUSUAL OR ETHICALLY SENSITIVE ASPECTS
No unusual or ethically sensitive aspects are anticipated in this study. The research examines common medical conditions (urinary tract infection) and routine antibiotic prescribing using standard epidemiological methods on de-identified data.
**Considerations:**
1. Health disparities: The study involves racially and ethnically diverse populations deliberately overrepresented in the All of Us cohort, including Hispanic and Puerto Rican participants. We will report findings stratified by race/ethnicity and socioeconomic status and will discuss health equity implications of our results. We acknowledge that observed disparities often reflect systemic inequities in access to care and social determinants of health rather than biological differences. Results will be framed to avoid stigmatization of any racial, ethnic or socioeconomic group.
2. Pregnancy and older adults: The records may include UTIs that occurred during pregnancy or in adults aged 65 or older. Pregnancy-associated UTIs are excluded from the primary guideline analysis, and no intervention or contact with any individual occurs.
3. Prescriber practice: Findings that prescribing differs from guidelines describe patterns in health systems, not the conduct of identifiable clinicians or sites. No site or clinician will be named.
4. Use of data without direct individual consent for this specific study: While participants provided broad consent to All of Us for their data to be used in health research, they did not provide specific consent for this particular study. This is addressed through the exemption request and is consistent with the Common Rule's provisions for secondary research use of de-identified data.
# 21. INVESTIGATOR ASSURANCE
**I certify that:**
- The information provided in this application is accurate and complete to the best of my knowledge.
- I will comply with all IRB requirements, federal regulations (45 CFR 46), and institutional policies governing human subjects' research.
- I will not initiate research activities prior to receiving written IRB approval from San Juan Bautista School of Medicine.
- I will promptly report to the IRB any unanticipated problems, protocol deviations, or proposed modifications to the research.
- I will ensure that all study personnel have completed required training in human subjects' protection prior to accessing study data.
- I will conduct the research in accordance with the approved protocol and ethical principles outlined in the Belmont Report (Respect for Persons, Beneficence, Justice).
- I will adhere to all data use agreements with the All of Us Research Program, including:
  - Not attempting to re-identify participants under any circumstances
  - Not sharing individual-level data outside the secure Workbench environment
  - Suppressing small cell sizes (20 or fewer) in all publications
  - Acknowledging the All of Us Research Program in all dissemination activities
- I understand that violation of these assurances may result in suspension or termination of research activities, revocation of All of Us data access, and potential legal consequences.
**Principal Investigator / Faculty Advisor**
**Signature:** ___________________________
**Printed Name:** Dr. Yaritza Inostroza-Nieves, PhD
**Date:** ___________________________
# 22. FACULTY ADVISOR / DEPARTMENT ASSURANCES
**I verify that:**
- This research project is appropriate for the student investigators named in this application.
- Adequate resources and supervision will be provided throughout the duration of the study.
- All student investigators have the necessary training and competence to perform their assigned research tasks.
- I will oversee compliance with the approved protocol and all applicable regulations.
**Faculty Advisor**
**Signature:** ___________________________
**Printed Name:** Dr. Yaritza Inostroza-Nieves, PhD
**Date:** ___________________________
**Department Chair / Dean Signature:** ___________________________
**Printed Name:** ___________________________
**Date:** ___________________________
# FOR IRB USE ONLY
**Review Type:** ☐ Exempt ☐ Expedited ☐ Full Board
**Determination:** ☐ Approved ☐ Modifications Required ☐ Disapproved
**IRB Protocol Number:** ___________________________
**IRB Chair Signature:** ___________________________
**Date:** ___________________________
**Comments / Conditions of Approval:**
___________________________________________________________________________
___________________________________________________________________________
___________________________________________________________________________
"""

if __name__ == "__main__":
    d = blank_from("/tmp/claude-0/irb/ex.docx")
    build(d, FORM)
    d.save(sys.argv[1])
