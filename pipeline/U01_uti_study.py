##### BEGIN U01 UTI, recurrence and antibiotics: final cohort and every table in one run #####
# Redesign of 2026-11-28 (PI and group meeting): the kidney-cancer outcome is dropped. Uses the F02/F03 state of the
# run folder (diagnoses, drugs, visits, labs, survey, UTI episodes, antibiotic courses, prophylaxis, eGFR).
# No blinding and no staged gate (PI decision 2026-11-28): every table is built in this one cell. Masking is unchanged:
# aou_core.show hides counts 1-20 and complementary cells; an OR / HR / risk needs >= 21 events per compared group.
import numpy as np
import pandas as pd
import aou_core as C
import _config as K
import outcomes as O
import uti_study as U

C.begin("U01", "UTI, recurrence and antibiotics (final cohort, all tables)")
D = O.load_D()
for n in ("uti_codes", "abx_records"):
    D[n] = C.load_state(n)
S = C.load_state("code_sets", internal=False, required=False)
C.CFG["footnote_extra"] = (C.CFG.get("footnote_extra", "") + " | " if C.CFG.get("footnote_extra") else "") + U.SPEC["version"]
ST = {}
# What each table or model is, what it accounts for, and why it was produced. Printed as a "Method:" line under
# every table (Jonathan, 2026-11-28).
_SES = "sex, age group, race and ethnicity, income, education and insurance"
_PS = ("age, sex, index year, care setting, lower or upper UTI, race and ethnicity, income, education, insurance, "
       "smoking, BMI, hypertension, diabetes, CKD, eGFR, kidney stones, immunosuppression, penicillin allergy, "
       "resistant organism, prior UTI episodes, prior antibiotic courses, visits in the prior year, urine culture "
       "and complicated UTI")
_IPTW = ("Inverse probability of treatment weighting (IPTW): a propensity model predicts each person's first "
         "antibiotic class from the baseline covariates, and each person is weighted by 1 / P(the class they got), "
         "stabilized and truncated at the 1st and 99th percentiles, so the arms look alike at baseline. A Cox model on "
         "the weighted cohort, stratified by EHR site (each site its own baseline hazard) with robust SE, compares the "
         "time to the outcome. Doubly robust rows also put every covariate in the Cox model, so the estimate stays "
         "unbiased if either the weights or the outcome model is right.")
EXPLAIN = {
    "flow": "Descriptive. Each step shows who remains after one inclusion or exclusion rule, in order, so a reader "
            "can see how the cohort was built and how many people each rule removed.",
    "table1": "Descriptive. Baseline characteristics by index antibiotic group. No model. It shows who gets which "
              "group before any adjustment, and which variables the models must account for.",
    "timing": "Descriptive. Index years, follow-up time, and the share of index UTIs before All of Us enrollment "
              "(left truncation, limitation L4).",
    "abx_all": "Descriptive row percentages, no adjustment. Index antibiotic by guideline group and by drug within "
               "each group, overall and within each stratifier, to show raw prescribing differences. Masked together "
               "with guide_all, so the two tables hide the same cells.",
    "guide_all": "Descriptive row percentages, no adjustment. Index antibiotic by IDSA/ESCMID 2011 guideline group "
                 "(first-line = nitrofurantoin, TMP-SMX, fosfomycin) in all treated adults. The group columns of "
                 "abx_all.",
    "guide_uncomp": "Descriptive. Guideline concordance where the guideline applies directly: uncomplicated cystitis "
                    "in women 18-64 (IDSA/ESCMID 2011). This is the main outcome of the paper.",
    "abx_uncomp": "Descriptive. The same population as guide_uncomp, by guideline group and by drug, masked together "
                  "with guide_uncomp.",
    "guide_uncomp65": "Descriptive. Women 65+ with otherwise uncomplicated cystitis, where Beers 2023 adds kidney-"
                      "function cautions; shown apart because the guideline fits them less well.",
    "guide_men": "Descriptive. Men: every male UTI counts as complicated in the guideline, so first-line rates are "
                 "expected to be lower and are not a quality measure here.",
    "culture": "Descriptive. Urine culture within 7 days of the index UTI. Guidelines do not require a culture for "
               "uncomplicated cystitis but do for complicated or recurrent UTI.",
    "culture_uncomp": "Descriptive. Urine culture in uncomplicated cystitis, women 18-64.",
    "or_nonfirst": "Logistic regression. Outcome: a non-first-line antibiotic (fluoroquinolone or beta-lactam) in "
                   f"uncomplicated cystitis, women 18-64. Every variable listed is adjusted for the others ({_SES}), "
                   "plus index year, care setting and EHR site as a fixed effect. Site is in the model because "
                   "prescribing habits differ by health system, and who goes to which system differs by ethnicity "
                   "and insurance. Each OR is the gap for that group compared with the reference, among people "
                   "treated in the same site, year and setting.",
    "pr_nonfirst": "The same model as or_nonfirst on the risk scale: modified Poisson regression (log link), SE "
                   "clustered by EHR site. Because a non-first-line drug is common (about 40%), an OR overstates the "
                   "relative difference; the prevalence ratio (PR) and the adjusted % (everyone set to that level, "
                   "other covariates as observed) read directly. These are the numbers to report.",
    "or_nonfirst_nosite": "The same model as or_nonfirst without EHR site. Comparing it with or_nonfirst shows how much "
                          "of each group gap is explained by where people get care (between sites) rather than by how "
                          "they are treated inside a site.",
    "or_fq_uncomp": "Logistic regression: fluoroquinolone vs first-line (beta-lactams left out) in uncomplicated "
                    f"cystitis, women 18-64, adjusted for {_SES}, index year, care setting and EHR site. "
                    "Fluoroquinolones are the drug class the FDA warned against in 2016 for uncomplicated UTI.",
    "pr_fq_uncomp": "The same model as or_fq_uncomp as a modified Poisson regression: prevalence ratios and "
                    "adjusted %.",
    "or_fq_all": "Logistic regression: fluoroquinolone vs first-line in all treated adults, adjusted for "
                 f"{_SES}, index year, setting, lower or upper UTI, complicated UTI, diabetes, CKD and EHR site, "
                 "because fluoroquinolones are appropriate for some complicated and upper UTIs.",
    "pr_fq_all": "The same model as or_fq_all as a modified Poisson regression: prevalence ratios and adjusted %.",
    "or_culture": f"Logistic regression: urine culture within 7 days, adjusted for {_SES}, index year, setting, "
                  "lower or upper UTI, complicated UTI and EHR site. It asks whether some groups are cultured less "
                  "at the same site and for the same kind of UTI.",
    "pr_culture": "The same model as or_culture as a modified Poisson regression: prevalence ratios and adjusted %.",
    "or_culture_nosite": "The same model as or_culture without EHR site, to show how much of each gap is between "
                         "sites.",
    "or_fq_hisp": "Logistic regression among Hispanic participants only: fluoroquinolone vs first-line by Hispanic "
                  "origin (reference Mexican, the largest group), adjusted for sex, age, income, education, "
                  "insurance, setting, UTI type, complicated UTI and EHR site. It tests whether the Hispanic group "
                  "hides different patterns by origin (Puerto Rican, Dominican, ...).",
    "beers": "Descriptive safety checks against the AGS Beers Criteria 2023: nitrofurantoin with low kidney "
             "function, fluoroquinolones in people 65+, and long-term nitrofurantoin prophylaxis.",
    "trend_all": "Descriptive. Antibiotic group by index year, all treated adults, to show the change over "
                 "2008-2023.",
    "trend_uncomp": "Descriptive. Antibiotic group by index year in uncomplicated cystitis, women 18-64.",
    "its": "Interrupted time series: segmented logistic regression of a fluoroquinolone (vs any other antibiotic) on "
           "calendar time, with a jump (level change) and a change in slope at the FDA safety communication "
           "(2016-05-12). The pre-existing trend is modelled, so the level and slope changes measure the change at "
           "the warning beyond the decline already under way. Repeated by race and ethnicity, insurance and income.",
    "its_placebo": "Negative control for its: the same model at a fake date (2012-05-12), using only index UTIs "
                   "before the real warning. A level change near 1 here supports that the drop in its is tied to "
                   "the warning and not to the model shape.",
    "cer_flow": "Descriptive. Q-B cohort: index UTIs treated with one study class, new users (no antibiotic in the "
                "90 days before), alive with follow-up.",
    "cer_table1": "Descriptive. Baseline characteristics by first antibiotic class, before weighting.",
    "cer_arms": "Descriptive. First antibiotic class within each stratifier.",
    "cer_rates": "Descriptive. Events, person-years and crude rates by first class, before weighting.",
    "cer_fail30": "IPTW (weights from the propensity model on " + _PS + "). Weighted risk of treatment failure by "
                  "day 30 (a new urinary antibiotic or an upper-UTI code on days 4-30) and the weighted OR vs "
                  "nitrofurantoin/fosfomycin. It compares how well each class clears the infection.",
    "cer_cif": "IPTW cumulative incidence of recurrence at 12 months (Aalen-Johansen), with death as a competing "
               "risk, so people who die are not counted as if they could still recur.",
    "cer_hr": _IPTW + " Covariates: " + _PS + ". Lower-UTI-only rows remove upper UTIs, which were not balanced "
              "by the weights because nitrofurantoin is not a pyelonephritis drug.",
    "cer_balance": "Diagnostic. Standardized mean difference (SMD) of every propensity-model term between arms, "
                   "before and after weighting. |SMD| <= 0.1 after weighting means the arms are comparable on that "
                   "term. This checks whether the IPTW worked.",
    "cer_controls": "Controls for the Q-B model, with the same IPTW Cox. Positive controls (C. difficile after "
                    "fluoroquinolones and beta-lactams, tendon injury after fluoroquinolones) should show a raised "
                    "HR if the data and model can detect a real drug effect. Negative control (cataract) should give "
                    "HR about 1; a different result would point to residual confounding or differences in care "
                    "contact.",
    "cer_uncomp": "The Q-B analyses (IPTW risk and Cox) restricted to uncomplicated cystitis in women 18-64, the "
                  "group the guideline addresses, where confounding by severity is smallest.",
    "cer_hr_strata": "IPTW Cox for 12-month recurrence within each stratum, with weights refitted inside the "
                     "stratum. It asks whether the best first antibiotic differs by sex, ethnicity, age or SES.",
    "recur_strata": "Descriptive. Share with a recurrence within 12 months of the index UTI, by stratifier.",
    "recur_predictors": "Cox regression of time to recurrence within 12 months, stratified by EHR site with "
                        f"robust SE. Every variable listed ({_SES}) is adjusted for the others and for index year, "
                        "diabetes, stones, CKD, immunosuppression, complicated UTI and prior UTI episodes. It shows "
                        "who is at higher risk of a recurrence, independent of the clinical risk factors.",
    "proph_who": "Descriptive. Among adults with recurrent UTI in the first year, who received prophylaxis within "
                 "2 years and which agent.",
    "culture_recurrent": "Descriptive. Urine culture at the index UTI among adults who went on to have recurrent "
                         "UTI (guidelines recommend a culture in recurrent UTI).",
    "proph_flow": "Descriptive. Q-C cohort: first prophylaxis period after recurrent UTI.",
    "proph_rates": "Descriptive. Breakthrough UTIs and crude rates by prophylaxis agent, on treatment and over 12 "
                   "months from the start (intention to treat).",
    "proph_hr": _IPTW.replace("first antibiotic class", "prophylaxis agent") + " Reference: nitrofurantoin. Rows "
                "without periods that start at a UTI code remove courses that may be treatment rather than "
                "prophylaxis. Cataract (negative) and C. difficile (positive) are the control outcomes.",
    "proph_balance": "Diagnostic. SMD balance of the Q-C weights (see cer_balance).",
    "kid_flow": "Descriptive. Q-D cohort (paper 2, parked).",
    "kid_groups": "Descriptive. Recurrent vs single UTI in the first year by stratifier.",
    "kid_rates": "Descriptive. Kidney outcomes, person-years and crude rates by first-year UTI group.",
    "kid_hr": "Landmark analysis at index + 365 d: " + _IPTW.replace("first antibiotic class", "UTI group "
              "(recurrent vs single)") + " The weights include the number of eGFR tests before the landmark, so "
              "people tested more often are compared with people tested as often.",
    "kid_hr_tested": "Detection check: the kid_hr models in people with >= 4 eGFR tests before the landmark. If the "
                     "HR holds where everyone is well tested, more testing alone does not explain it.",
    "kid_controls": "Controls for Q-D. Negative control outcome (cataract) should give HR about 1. Positive control "
                    "exposure (diabetes -> eGFR < 60 or CKD) should give a clearly raised HR, showing the kidney "
                    "outcome definition works.",
    "kid_other_labs": "Descriptive. How many people have cystatin C or urine albumin/creatinine tests, to decide "
                      "whether these markers can be used as outcomes.",
    "kid_balance": "Diagnostic. SMD balance of the Q-D weights (see cer_balance).",
    "kid_slope": "Descriptive. Each person's eGFR slope over 5 years after the landmark (ml/min/1.73 m2 per year, "
                 "linear fit, people with enough tests).",
}
C.STATE["explain"] = EXPLAIN


T1_VARS = ["age_group", "sex", "race_group", "income", "education", "insurance", "ep_type", "setting", "culture_done",
           "complicated", "uncomplicated_cystitis", "diabetes", "ckd_pre_e1", "egfr_cat", "stones", "immunosuppression",
           "pcn_allergy", "bmi_cat", "coding_era"]


def table1(tid, title, F, by, levels, labels=None):
    rows, cells = [], {}
    pid = F["person_id"].to_numpy()
    for v in T1_VARS:
        if v not in F:
            continue
        s = F[v].map({True: "Yes", False: "No"}) if F[v].dtype == bool else F[v].astype(str)
        for lev in U.order_levels(F.assign(**{v: s}), v):
            m = s.eq(lev).to_numpy()
            i = len(rows)
            r = {"variable": v, "level": lev, "n_all": int(m.sum())}
            cells[(i, "n_all")] = pid[m]
            for g in levels:
                nc = f"n_{U.slug(labels.get(g, g) if labels else g)}"
                mg = m & F[by].eq(g).to_numpy()
                r[nc] = int(mg.sum())
                cells[(i, nc)] = pid[mg]
            rows.append(r)
    T = pd.DataFrame(rows)
    cnt = [c for c in T.columns if c.startswith("n_")]
    T = pd.concat([T, pd.DataFrame([{"variable": "age (p25 / p50 / p75)", "level": C.pctl(F["age_t0"])}])],
                  ignore_index=True)
    return U.nested_show(tid, title, T, cells, counts=cnt, partitions=[tuple(cnt)], group_cols=["variable"],
                         max_rows=200)


# =============================================================================
def p_cohort():
    """Incident UTI cohort, flow, Table 1 by index antibiotic group."""
    U.nest_reset()
    F, flow = U.build_base(D, S)
    ST["F"] = F
    C.save_state(F, "uti_cohort")
    C.show("flow", "Incident UTI cohort flow (masked)", C.flow_mask(flow), counts=["n", "excluded"])
    table1("table1", "Table 1: incident UTI cohort by index antibiotic group (guideline groups)", F, "guideline_group",
           U.GUIDE_CATS[:-1])
    fu = pd.DataFrame([{"index_year_p25_p50_p75": C.pctl(F["E1"].dt.year),
                        "follow_up_years_p25_p50_p75": C.pctl((F["fu_end"] - F["E1"]).dt.days / 365.25),
                        "share_index_before_enrollment": float((F["years_t0_to_enrollment"] > 0).mean())}])
    C.show("timing", "Index year and follow-up (all persons)", fu, counts=[])
    # control outcomes (C. difficile, tendon) and other kidney labs (cystatin C, urine albumin/creatinine)
    ctrl, _ = U.extract_controls(F["person_id"].unique())
    dx = D["dx"]
    ctrl["CATARACT"] = dx.loc[dx["set_key"].eq("NCO_CATARACT"), ["person_id", "date"]]
    ST["ctrl"] = ctrl
    ST["labs"] = U.extract_kidney_labs(F["person_id"].unique())
C.part("1 incident UTI cohort", p_cohort)


def p_who():
    """Q-A: who gets which antibiotic and a urine culture, overall and by every stratifier; guideline comparison."""
    F = ST["F"]
    note_fl = "First-line = nitrofurantoin, fosfomycin or TMP-SMX (IDSA/ESCMID 2011)."
    U.crosstab_drug_and_group("abx_all", "Index antibiotic for an incident UTI, all treated adults (row %)",
                              "guide_all", "Index antibiotic by guideline group, all treated adults (row %)", F,
                              note=note_fl)
    T = F.loc[F["treated"]]
    unc = T.loc[T["uncomplicated_cystitis"]]
    U.crosstab_drug_and_group(
        "abx_uncomp", "Index antibiotic: uncomplicated cystitis, women 18-64, treated (row %)",
        "guide_uncomp", "Guideline concordance: uncomplicated cystitis, women 18-64, treated (row %)", unc,
        note="Uncomplicated = lower UTI, outpatient or ED, no pregnancy UTI code, catheter, neurogenic bladder, "
             "congenital anomaly, kidney transplant, stones or immunosuppression. Concordant = First-line. " + note_fl)
    U.crosstab("guide_uncomp65", "Index antibiotic group: otherwise uncomplicated cystitis, women 65+, treated (row %)",
               T.loc[T["uncomplicated_women_65plus"]], "guideline_group", U.GUIDE_CATS[:-1])
    U.crosstab("guide_men", "Index antibiotic group: men, treated (row %)", T.loc[T["sex"].eq("Male")], "guideline_group",
               U.GUIDE_CATS[:-1], strata=[s for s in U.STRATA if s[1] != "sex"])
    U.binary_table("culture", "Urine culture within 7 days of the index UTI, all adults (row %)", F, "culture_done",
                   label="culture")
    U.binary_table("culture_uncomp", "Urine culture within 7 days: uncomplicated cystitis, women 18-64 (row %)",
                   F.loc[F["uncomplicated_cystitis"]], "culture_done", label="culture")
    # adjusted ORs
    fl = unc.loc[unc["guideline_group"].isin(["First-line", "Fluoroquinolone", "Beta-lactam"])].copy()
    fl["non_first_line"] = ~fl["guideline_group"].eq("First-line")
    fl["fq"] = fl["guideline_group"].eq("Fluoroquinolone")
    for tid, title, d, y, extra in (
            ("or_nonfirst", "Adjusted OR of a non-first-line antibiotic (fluoroquinolone or beta-lactam): uncomplicated "
             "cystitis, women 18-64", fl, "non_first_line", ["setting", "site"]),
            ("or_fq_uncomp", "Adjusted OR of a fluoroquinolone vs first-line: uncomplicated cystitis, women 18-64",
             fl.loc[fl["guideline_group"].ne("Beta-lactam")], "fq", ["setting", "site"]),
            ("or_fq_all", "Adjusted OR of a fluoroquinolone vs first-line: all treated adults",
             T.loc[T["guideline_group"].isin(["First-line", "Fluoroquinolone"])].assign(
                 fq=lambda x: x["guideline_group"].eq("Fluoroquinolone")), "fq",
             ["setting", "ep_type", "complicated", "diabetes", "ckd_pre_e1", "site"]),
            ("or_culture", "Adjusted OR of a urine culture within 7 days: all adults", F, "culture_done",
             ["setting", "ep_type", "complicated", "site"])):
        R_ = U.or_rows(d, y, extra)
        C.show(tid, title, R_, counts=[], note="Mutually adjusted for sex, age group, race and ethnicity, income, "
               f"education, insurance, index year and {', '.join(extra)} (EHR site as a fixed effect; sites with < "
               f"{U.SPEC['site_min_n']} people or < 21 events or non-events pooled). Model status: {R_.attrs.get('status')}.")
        P_ = U.pr_rows(d, y, extra)
        C.show("pr" + tid[2:], title.replace("Adjusted OR", "Adjusted prevalence ratio (PR) and adjusted %"), P_,
               counts=[], note="Modified Poisson (log link), SE clustered by EHR site, same covariates as U01." + tid
               + "; adj_pct = adjusted percentage with everyone set to that level (marginal standardization).")
        if tid in ("or_nonfirst", "or_culture"):      # the same model without site: how much of each gap is between sites
            R0 = U.or_rows(d, y, [c for c in extra if c != "site"])
            C.show(tid + "_nosite", title + " (without the site term)", R0, counts=[],
                   note=f"Same model as U01.{tid} without EHR site. Model status: {R0.attrs.get('status')}.")
    H = F.loc[F["hisp_origin"].notna() & F["treated"] & F["guideline_group"].isin(["First-line", "Fluoroquinolone"])]
    if len(H):
        R_ = U.or_rows(H.assign(fq=H["guideline_group"].eq("Fluoroquinolone")), "fq",
                       ["setting", "ep_type", "complicated", "site"],
                       title_vars=["hisp_origin", "sex", "age_group", "income", "education", "insurance"])
        C.show("or_fq_hisp", "Adjusted OR of a fluoroquinolone vs first-line by Hispanic origin (Hispanic participants)",
               R_, counts=[], note="Reference Mexican (largest group). Also adjusted for EHR site (pooled small sites).")
    # Beers 2023 checks
    rows = []
    nit = T.loc[T["index_abx"].eq("Nitrofurantoin")]
    rows.append({"check": "nitrofurantoin for the index UTI with eGFR < 30 in the prior year (Beers: avoid if CrCl < 30)",
                 "n_denominator": int(nit["egfr"].notna().sum()), "n_flagged": int((nit["egfr"] < 30).sum())})
    fq = T.loc[T["guideline_group"].eq("Fluoroquinolone")]
    rows.append({"check": "fluoroquinolone index courses given to people aged 65+",
                 "n_denominator": len(fq), "n_flagged": int(fq["age_t0"].ge(65).sum())})
    pr = D["prophylaxis"]
    lng = pr.loc[pr["agent"].eq("nitrofurantoin") & pr["person_id"].isin(F["person_id"])]
    rows.append({"check": "people with a nitrofurantoin prophylaxis period (Beers: avoid for long-term suppression)",
                 "n_denominator": int(F["person_id"].nunique()), "n_flagged": int(lng["person_id"].nunique())})
    B_ = pd.DataFrame(rows)
    B_["pct_flagged"] = 100 * B_["n_flagged"] / B_["n_denominator"].replace(0, np.nan)
    C.show("beers", "Prescribing safety checks against the 2023 AGS Beers Criteria", B_,
           counts=["n_denominator", "n_flagged"], partitions=[], pct={"pct_flagged": "n_flagged"})
C.part("2 Q-A who gets which antibiotic", p_who)


def p_trend():
    """Q-A: yearly antibiotic mix and the fluoroquinolone interrupted time series around the FDA 2016 communication."""
    F = ST["F"]
    T = F.loc[F["treated"]].assign(year=lambda x: x["E1"].dt.year.astype(str))   # year of the index UTI (2008-2023)
    for tid, title, d in (("trend_all", "Index antibiotic group by year, all treated adults (row %)", T),
                          ("trend_uncomp", "Index antibiotic group by year: uncomplicated cystitis, women 18-64 (row %)",
                           T.loc[T["uncomplicated_cystitis"]])):
        U.crosstab(tid, title, d, "guideline_group", U.GUIDE_CATS[:-1], strata=[("Year", "year")])
    rows = [("All treated adults", pd.Series(True, index=F.index)),
            ("Uncomplicated cystitis, women 18-64", F["uncomplicated_cystitis"])]
    for var in ("race_group", "insurance", "income"):
        for lev in U.order_levels(F, var):
            rows.append((f"Uncomplicated cystitis, {var} = {lev}", F["uncomplicated_cystitis"] & F[var].astype(str).eq(lev)))
    C.show("its", "Fluoroquinolone share before and after the FDA safety communication (2016-05-12): segmented "
           "logistic regression", U.its(F, rows), counts=[],
           note="OR_level_change = immediate change at the communication; OR_slope_change_per_year = change in the yearly "
                "trend after it; robust SE. Positive control: the FDA communication is expected to lower the share.")
    C.show("its_placebo", "Negative control for U01.its: the same model at a placebo date (2012-05-12), index UTIs "
           "before the real communication", U.its(F, rows[:2], cut="2012-05-12", end=U.SPEC["fq_warning_date"]), counts=[],
           note="No real event happened on the placebo date, so OR_level_change should be close to 1. A clear drop here "
                "would mean the main result reflects the general trend, not the communication.")
C.part("3 Q-A trends and FDA 2016", p_trend)


def p_cer():
    """Q-B: which first antibiotic leads to less treatment failure and recurrence (IPTW, new users)."""
    G, flow = U.build_cer(D, ST["F"])
    ST["G"] = G
    C.show("cer_flow", "Q-B cohort flow (masked)", C.flow_mask(flow), counts=["n", "excluded"])
    lab = U.ARM_LABEL
    table1("cer_table1", "Q-B Table 1 by first antibiotic class", G, "arm", U.ARMS, lab)
    U.crosstab("cer_arms", "Q-B first antibiotic class by stratifier (row %)", G.assign(arm_l=G["arm"].map(lab)), "arm_l",
               [lab[a] for a in U.ARMS])
    rows = []
    for a in U.ARMS:
        s = G.loc[G["arm"].eq(a)]
        rows.append({"arm": lab[a], "n": len(s), "events_fail30": int(s["fail30"].sum()),
                     "events_recur12": int(s["ev_recur"].sum()), "person_years_recur12": float(s["t_recur"].sum()),
                     "events_pyelo12": int(s["ev_pyelo"].sum())})
    R_ = pd.DataFrame(rows)
    R_["rate_recur12_per_100py"] = 100 * R_["events_recur12"] / R_["person_years_recur12"]
    C.show("cer_rates", "Q-B events by first antibiotic class (the only table with event counts by arm)", R_,
           counts=["n", "events_fail30", "events_recur12", "events_pyelo12"], partitions=[], group_cols=[],
           deps={"rate_recur12_per_100py": ["events_recur12"]})
    covs = U.PS_COVS
    C.show("cer_fail30", "Q-B treatment failure by day 30: IPTW risk and OR vs nitrofurantoin/fosfomycin",
           pd.DataFrame(U.iptw_risk(G, "fail30", covs)), counts=[],
           note="Failure = a new urinary-indicated antibiotic course or an upper-UTI code on days 4-30.")
    C.show("cer_cif", "Q-B 12-month cumulative incidence of recurrence (IPTW, death competing)",
           pd.DataFrame(U.weighted_cif(G, "t_recur", "ev_recur", "death_recur", covs)), counts=[])
    out = []
    for nm, t, e in (("Recurrence within 12 months (primary)", "t_recur", "ev_recur"),
                     ("Recurrence over all follow-up", "t_recur_all", "ev_recur_all"),
                     ("Pyelonephritis within 12 months", "t_pyelo", "ev_pyelo")):
        for dr, meth in ((False, "IPTW"), (True, "IPTW + covariates (doubly robust)")):
            for r in U.iptw_cox(G, t, e, covs, dr=dr):
                out.append({"outcome": nm, "method": meth, **r})
    # lower UTI only: v2 weights left upper UTI imbalanced (|SMD| 0.14-0.16; nitrofurantoin is not a pyelonephritis
    # drug, so few upper UTIs are in that arm)
    Gl = G.loc[G["ep_type"].astype(str).eq("lower")]
    cl = [c for c in covs if c != "ep_type"]
    for nm, t, e in (("Recurrence within 12 months (primary)", "t_recur", "ev_recur"),
                     ("Pyelonephritis within 12 months", "t_pyelo", "ev_pyelo")):
        for dr, meth in ((False, "IPTW, lower UTI only"), (True, "IPTW + covariates (doubly robust), lower UTI only")):
            for r in U.iptw_cox(Gl, t, e, cl, dr=dr):
                out.append({"outcome": nm, "method": meth, **r})
    C.show("cer_hr", "Q-B hazard ratios vs nitrofurantoin/fosfomycin (IPTW Cox, site strata, robust SE)",
           pd.DataFrame(out), counts=[])
    C.show("cer_balance", "Q-B covariate balance of the IPTW (standardized mean differences)",
           pd.DataFrame(U.balance_rows(G, covs, U.ARMS, lab)
                        + [{**r, "comparison": r["comparison"] + " (lower UTI only)"}
                           for r in U.balance_rows(Gl, cl, U.ARMS, lab) if "comparison" in r and " vs " in str(r["comparison"])]),
           counts=[],
           note="Target: |SMD| <= 0.1 after weighting for every design term.")
    out = []
    for key, nm, days, role in (("CDIFF", "C. difficile infection within 90 days", 90, "positive control"),
                                ("CDIFF", "C. difficile infection within 12 months", 365, "positive control"),
                                ("TENDON", "tendon rupture or tendinitis within 90 days", 90, "positive control"),
                                ("TENDON", "tendon rupture or tendinitis within 12 months", 365, "positive control"),
                                ("CATARACT", "cataract diagnosis within 12 months", 365, "negative control")):
        t, e, prior = U.event_after(ST["ctrl"][key], G, "T0", days, prior_days=None if key == "CATARACT" else 90)
        s_ = G.assign(t_c=t, ev_c=e).loc[~prior]
        for r in U.iptw_cox(s_, "t_c", "ev_c", covs):
            out.append({"control": role, "outcome": nm, **r})
    C.show("cer_controls", "Q-B control outcomes vs nitrofurantoin/fosfomycin (IPTW Cox)", pd.DataFrame(out), counts=[],
           note="Positive controls: fluoroquinolones and beta-lactams are expected to raise C. difficile, and "
                "fluoroquinolones tendon injury, relative to nitrofurantoin. Negative control: no class should change "
                "cataract diagnosis; an HR away from 1 points to residual confounding or differences in care contact. "
                "People with the event before (C. difficile or tendon: 90 d; cataract: ever) are left out.")
    Gu = G.loc[G["uncomplicated_cystitis"]]
    cu = [c for c in covs if c not in ("sex", "setting", "ep_type", "complicated")]
    out = []
    for r in U.iptw_risk(Gu, "fail30", cu):
        out.append({"outcome": "Treatment failure by day 30 (weighted risk % and OR)", **r})
    for nm, t, e in (("Recurrence within 12 months", "t_recur", "ev_recur"),
                     ("Pyelonephritis within 12 months", "t_pyelo", "ev_pyelo")):
        for r in U.iptw_cox(Gu, t, e, cu):
            out.append({"outcome": nm, **r})
    C.show("cer_uncomp", "Q-B in uncomplicated cystitis, women 18-64: failure, recurrence and pyelonephritis vs "
           "nitrofurantoin/fosfomycin (IPTW)", pd.DataFrame(out), counts=[],
           note="Weights refitted in this population; an estimate is shown only when each compared arm has >= 21 events.")
    out = []
    for sname, var in U.STRATA[1:]:
        for lev in U.order_levels(G, var):
            s = G.loc[G[var].astype(str).eq(lev)]
            for r in U.iptw_cox(s, "t_recur", "ev_recur", [c for c in covs if c != var]):
                out.append({"stratifier": sname, "level": lev, **r})
    C.show("cer_hr_strata", "Q-B 12-month recurrence HRs vs nitrofurantoin/fosfomycin within each stratum (IPTW Cox)",
           pd.DataFrame(out), counts=[], max_rows=300,
           note="Weights refitted within each stratum; an HR is shown only when both arms have >= 21 events.")
C.part("4 Q-B first antibiotic and recurrence", p_cer)


def p_predictors():
    """Who has a recurrence: mutually adjusted Cox for recurrence within 12 months of the index UTI (all adults)."""
    F = ST["F"].copy()
    end = pd.concat([F["fu_end"], F["E1"] + U.SPEC["recur_days"] * U.DAY], axis=1).min(axis=1)
    e = F["next_ep"].notna() & (F["next_ep"] <= end)
    F["t"] = ((F["next_ep"].where(e, end) - F["E1"]).dt.days.clip(lower=1)) / 365.25
    F["ev"] = e.astype(int)
    U.binary_table("recur_strata", "Recurrence within 12 months of the index UTI, all adults (row %)",
                   F.assign(r=F["ev"].astype(bool)), "r", label="recurrence")
    covs = [v for v in U.SES_VARS if F[v].nunique() > 1] + ["t0_year", "diabetes", "stones", "ckd_pre_e1",
                                                             "immunosuppression", "complicated", "prior_uti_episodes"]
    for v in U.SES_VARS:
        F[v] = F[v].astype(str)
    refs = {v: U.REFS[v] for v in U.SES_VARS if U.REFS[v] in set(F[v])}
    covs = [c for c in covs if F[c].astype(str).nunique() > 1]       # a constant column makes the robust SE singular
    for c in ("diabetes", "stones", "ckd_pre_e1", "immunosuppression", "complicated"):
        if c in F:
            F[c] = F[c].astype(float)
    F["prior_uti_episodes"] = np.log1p(pd.to_numeric(F["prior_uti_episodes"], errors="coerce").fillna(0))

    def fit(cv):
        """Same Cox estimator as Q-B (pipeline/analysis.py; EHR-site strata, robust SE). v2 used statsmodels PHReg
        here, which did not converge on the real cohort (every term 'not estimable')."""
        try:
            X, names = C.design(F, cv, cat_ref=refs)
            X, _ = U.A.drop_constant(X)
            X, _ = U.A.drop_collinear(X)
            f = U.O.cox_fit(F, [X], strata=K.ANALYSIS["site_stratum"], time="t", event="ev")
            b, se = np.asarray(f["beta"], float), np.asarray(f["se"], float)
            bad = [n for i, n in enumerate(X.columns) if not (np.isfinite(b[i]) and np.isfinite(se[i]))
                   or abs(b[i]) > C.DIVERGENT_LOG]
            sheet = pd.DataFrame({"term": list(X.columns), "HR": np.exp(b), "lo": np.exp(b - 1.96 * se),
                                  "hi": np.exp(b + 1.96 * se),
                                  "p": [2 * (1 - U._ncdf(abs(z))) if np.isfinite(z) else np.nan for z in b / se],
                                  "divergent": [n in bad for n in X.columns]})
            return {"coefs": sheet, "divergent_terms": bad,
                    "status": "not_estimable:divergent_coefficient" if bad else "estimated"}
        except Exception as ex:
            print("recurrence model failed:", type(ex).__name__, ex)
            return None
    r = fit(covs)
    for _ in range(3):                  # drop diverged non-SES terms (e.g. a covariate with no variation), then refit
        if r is None or r["status"] == "estimated":
            break
        bad = r["divergent_terms"]
        print("recurrence model: divergent terms", bad)
        keep = [c for c in covs if c in U.SES_VARS or not any(t == c or t.startswith(f"{c}[") for t in bad)]
        if keep == covs:
            break
        covs = keep
        r = fit(covs)
    if r is None:
        C.show("recur_predictors", "Adjusted HRs for recurrence within 12 months, all adults (Cox)",
               pd.DataFrame([{"note": "model not estimable"}]), counts=[])
        return
    sh = r["coefs"].set_index("term")
    rows = []
    for v in U.SES_VARS:
        for lev in U.order_levels(F, v):
            ev = int(F.loc[F[v].eq(lev), "ev"].sum())
            row = {"variable": v, "level": lev}
            if lev == refs.get(v):
                row.update(HR=1.0, note="reference")
            elif ev < U.MIN_EV or f"{v}[{lev}]" not in sh.index:
                row["note"] = f"not shown (< {U.MIN_EV} events)"
            else:
                t = sh.loc[f"{v}[{lev}]"]
                if bool(t["divergent"]) or not np.isfinite(t["hi"]):
                    row["note"] = "not estimable"
                else:
                    row.update(HR=t["HR"], lo=t["lo"], hi=t["hi"], p=t["p"])
            rows.append(row)
    C.show("recur_predictors", "Adjusted HRs for recurrence within 12 months, all adults (Cox)", pd.DataFrame(rows),
           counts=[], note=f"Covariates: {', '.join(covs)} (prior UTI episodes as log(1 + n)); EHR-site strata, robust SE. "
                     f"Status: {r['status']}.")
C.part("5 who has a recurrence", p_predictors)


def p_proph():
    """Q-C: prophylaxis agent and breakthrough UTI; who gets prophylaxis after recurrent UTI."""
    F = ST["F"]
    W = U.R.recurrence_in_window(D["episodes"], F[["person_id", "E1"]].copy())
    rec = F.join(W[["q1_group"]]).loc[lambda x: x["q1_group"].eq("recurrent")]
    pr = D["prophylaxis"].merge(rec[["person_id", "E1"]], on="person_id")
    pr = pr.loc[(pr["p_start"] > pr["E1"]) & (pr["p_start"] <= pr["E1"] + 730 * U.DAY)].sort_values(["person_id", "p_start"])
    first = pr.groupby("person_id")["agent"].first()
    rec = rec.assign(proph=rec["person_id"].map(first).fillna("none"))
    U.crosstab("proph_who", "Prophylaxis within 2 years among adults with recurrent UTI in the first year (row %)", rec,
               "proph", ["none"] + U.PROPH_AGENTS,
               note="Recurrent = >= 2 episodes within 180 days or >= 3 within 365 days of the index UTI (AUA definition).")
    U.binary_table("culture_recurrent", "Urine culture at the index UTI among adults with recurrent UTI (row %)", rec,
                   "culture_done", label="culture")
    P, flow = U.build_proph(D, F)
    C.show("proph_flow", "Q-C prophylaxis cohort flow (masked)", C.flow_mask(flow), counts=["n", "excluded"])
    lab = {a: a for a in U.PROPH_AGENTS}
    P = P.loc[P["arm"].isin(U.PROPH_AGENTS)]
    rows = []
    for a in U.PROPH_AGENTS:
        s = P.loc[P["arm"].eq(a)]
        rows.append({"agent": a, "n": len(s), "events_ontx": int(s["ev_ontx"].sum()),
                     "person_years_ontx": float(s["t_ontx"].sum()), "events_itt12": int(s["ev_itt12"].sum()),
                     "person_years_itt12": float(s["t_itt12"].sum())})
    R_ = pd.DataFrame(rows)
    R_["rate_ontx_per_100py"] = 100 * R_["events_ontx"] / R_["person_years_ontx"]
    R_["rate_itt12_per_100py"] = 100 * R_["events_itt12"] / R_["person_years_itt12"]
    C.show("proph_rates", "Q-C breakthrough UTI by prophylaxis agent", R_,
           counts=["n", "events_ontx", "events_itt12"], partitions=[], group_cols=[],
           deps={"rate_ontx_per_100py": ["events_ontx"], "rate_itt12_per_100py": ["events_itt12"]},
           note="On treatment = during the prophylaxis period; ITT = 12 months from its start. Breakthrough = a qualifying "
                "UTI episode starting > 7 days after the prophylaxis start.")
    covs = [c for c in U.PS_COVS if c not in ("setting", "ep_type", "culture_done", "complicated")]
    out = []
    for nm, t, e in (("On treatment", "t_ontx", "ev_ontx"), ("12 months, intention to treat", "t_itt12", "ev_itt12")):
        for r in U.iptw_cox(P, t, e, covs, levels=U.PROPH_AGENTS, labels=lab):
            out.append({"analysis": nm, **r})
        for r in U.iptw_cox(P, t, e, covs, levels=U.PROPH_AGENTS, labels=lab, dr=True):
            out.append({"analysis": nm + ", IPTW + covariates (doubly robust)", **r})
    for key, nm, role in (("CATARACT", "Negative control: cataract diagnosis within 12 months", "negative control"),
                          ("CDIFF", "Positive control: C. difficile within 12 months", "positive control")):
        t_, e_, prior = U.event_after(ST["ctrl"][key], P, "T0", 365, prior_days=None if key == "CATARACT" else 90)
        s_ = P.assign(t_c=t_, ev_c=e_).loc[~prior]
        for r in U.iptw_cox(s_, "t_c", "ev_c", covs, levels=U.PROPH_AGENTS, labels=lab):
            out.append({"analysis": nm, **r})
    Ps = P.loc[~P["starts_at_uti"]]
    for nm, t, e in (("On treatment, periods not starting at a UTI code (+/- 7 d)", "t_ontx", "ev_ontx"),
                     ("12 months ITT, periods not starting at a UTI code (+/- 7 d)", "t_itt12", "ev_itt12")):
        for r in U.iptw_cox(Ps, t, e, covs, levels=U.PROPH_AGENTS, labels=lab):
            out.append({"analysis": nm, **r})
    C.show("proph_hr", "Q-C breakthrough UTI HRs vs nitrofurantoin prophylaxis (IPTW Cox)", pd.DataFrame(out), counts=[],
           note="The last rows leave out prophylaxis periods that start within 7 days of a UTI code, which may be repeated "
                "treatment rather than prophylaxis. Share of periods left out by agent: "
                + ", ".join(f"{a} {100 * P.loc[P['arm'].eq(a), 'starts_at_uti'].mean():.0f}%" for a in U.PROPH_AGENTS
                            if P["arm"].eq(a).sum() >= 100) + ".")
    C.show("proph_balance", "Q-C covariate balance of the IPTW (standardized mean differences)",
           pd.DataFrame(U.balance_rows(P, covs, U.PROPH_AGENTS, lab)), counts=[])
C.part("6 Q-C prophylaxis", p_proph)


def p_kidney():
    """Q-D: recurrent vs single UTI in the first year and kidney function afterwards."""
    Kd, flow = U.build_kidney(D, ST["F"])
    C.show("kid_flow", "Q-D kidney cohort flow (masked)", C.flow_mask(flow), counts=["n", "excluded"])
    lab = {"S": "Single UTI", "R": "Recurrent UTI"}
    U.crosstab("kid_groups", "Q-D recurrent vs single UTI in the first year by stratifier (row %)",
               Kd.assign(g=Kd["arm"].map(lab)), "g", ["Single UTI", "Recurrent UTI"])
    covs = ["age_t0", "sex", "t0_year", "race_group", "income", "education", "insurance", "smoking", "bmi_cat",
            "hypertension", "diabetes", "egfr_base_cat", "stones", "immunosuppression", "prior_uti_episodes",
            "prior_abx_courses", "visits_prior_year", "n_egfr_tests_base"]
    rows, out = [], []
    for nm, t, e, msk in (("eGFR < 60 (2 tests >= 90 d) or CKD code; baseline eGFR >= 60, no CKD", "t_ckd", "ev_ckd",
                           Kd["at_risk_ckd"]),
                          ("eGFR decline >= 40% from baseline (2 tests >= 90 d)", "t_decline40", "ev_decline40",
                           pd.Series(True, index=Kd.index))):
        s = Kd.loc[msk]
        for a in ("S", "R"):
            z = s.loc[s["arm"].eq(a)]
            rows.append({"outcome": nm, "group": lab[a], "n": len(z), "events": int(z[e].sum()),
                         "person_years": float(z[t].sum())})
        for r in U.iptw_cox(s, t, e, covs, levels=["S", "R"], labels=lab):
            out.append({"outcome": nm, "method": "IPTW", **r})
        for r in U.iptw_cox(s, t, e, covs, levels=["S", "R"], labels=lab, dr=True):
            out.append({"outcome": nm, "method": "IPTW + covariates (doubly robust)", **r})
    R_ = pd.DataFrame(rows)
    R_["rate_per_1000py"] = 1000 * R_["events"] / R_["person_years"]
    C.show("kid_rates", "Q-D kidney outcomes by first-year UTI group", R_, counts=["n", "events"], partitions=[],
           group_cols=[], deps={"rate_per_1000py": ["events"]})
    C.show("kid_hr", "Q-D HRs, recurrent vs single UTI (IPTW Cox, site strata)", pd.DataFrame(out), counts=[],
           note="Weights include the number of eGFR tests in the 2 years before the landmark (testing intensity).")
    out = []
    for nm, t, e, msk in (("eGFR < 60 or CKD code", "t_ckd", "ev_ckd", Kd["at_risk_ckd"]),
                          ("eGFR decline >= 40%", "t_decline40", "ev_decline40", pd.Series(True, index=Kd.index))):
        s = Kd.loc[msk & Kd["n_egfr_tests_base"].isin(["4-6", "7+"])]
        for r in U.iptw_cox(s, t, e, covs, levels=["S", "R"], labels=lab):
            out.append({"outcome": nm + ", people with >= 4 eGFR tests in the 2 years before (well tested)", **r})
    C.show("kid_hr_tested", "Q-D detection check: HRs among people tested often before the landmark", pd.DataFrame(out),
           counts=[], note="If recurrent UTI only raises detection, the HR should move towards 1 among people already "
                           "tested often.")
    out = []
    t_, e_, prior = U.event_after(ST["ctrl"]["CATARACT"], Kd, "T0", None, prior_days=None)
    s_ = Kd.assign(t_c=t_, ev_c=e_).loc[~prior]
    for r in U.iptw_cox(s_, "t_c", "ev_c", covs, levels=["S", "R"], labels=lab):
        out.append({"control": "negative control outcome", "analysis": "cataract diagnosis after the landmark", **r})
    dm = Kd.loc[Kd["at_risk_ckd"]].assign(arm=lambda x: np.where(x["diabetes"].astype(bool), "DM", "noDM"))
    dl = {"noDM": "No diabetes", "DM": "Diabetes"}
    for r in U.iptw_cox(dm, "t_ckd", "ev_ckd", [c for c in covs if c != "diabetes"], levels=["noDM", "DM"], labels=dl):
        out.append({"control": "positive control exposure", "analysis": "diabetes at baseline and eGFR < 60 or CKD code", **r})
    C.show("kid_controls", "Q-D controls (IPTW Cox, site strata)", pd.DataFrame(out), counts=[],
           note="Negative control: recurrent UTI should not cause cataract; an HR above 1 means more care contact or "
                "confounding, which would also inflate the kidney HRs. Positive control: diabetes is a known cause of CKD, "
                "so its HR should be clearly above 1 if the kidney outcome works.")
    labs = ST["labs"]
    rows = []
    for k, m in labs.items():
        mm = m.merge(Kd[["person_id", "T0"]], on="person_id")
        before = mm.loc[(mm["date"] < mm["T0"]) & (mm["date"] >= mm["T0"] - 730 * U.DAY), "person_id"].nunique()
        after = mm.loc[mm["date"] >= mm["T0"], "person_id"].nunique()
        rows.append({"lab": k, "n_cohort": len(Kd), "n_with_test_2y_before": int(before), "n_with_test_after": int(after)})
    L_ = pd.DataFrame(rows)
    L_["pct_before"] = 100 * L_["n_with_test_2y_before"] / L_["n_cohort"]
    L_["pct_after"] = 100 * L_["n_with_test_after"] / L_["n_cohort"]
    C.show("kid_other_labs", "Q-D other kidney markers: who has a cystatin C or urine albumin/creatinine test", L_,
           counts=["n_cohort", "n_with_test_2y_before", "n_with_test_after"], partitions=[], group_cols=[],
           deps={"pct_before": ["n_with_test_2y_before"], "pct_after": ["n_with_test_after"]},
           note="Creatinine-based eGFR (CKD-EPI 2021) is the main measure. A marker tested in most of the cohort could "
                "add a cystatin C eGFR or an albuminuria outcome in the second paper.")
    C.show("kid_balance", "Q-D covariate balance of the IPTW (standardized mean differences)",
           pd.DataFrame(U.balance_rows(Kd.loc[Kd["at_risk_ckd"]], covs, ["S", "R"], lab)), counts=[])
    sl = []
    for a in ("S", "R"):
        z = Kd.loc[Kd["arm"].eq(a), "egfr_slope"].dropna()
        sl.append({"group": lab[a], "n_with_slope": len(z), "slope_p25_p50_p75": C.pctl(z)})
    import statsmodels.api as sm
    d = Kd.loc[Kd["egfr_slope"].notna()]
    note = ""
    if d["arm"].nunique() == 2 and d["arm"].value_counts().min() >= U.MIN_EV:
        sw, _ = O.person_weights(d, "arm", ["S", "R"], covs)
        r = sm.WLS(d["egfr_slope"].values, sm.add_constant(d["arm"].eq("R").astype(float).values), weights=sw.values
                   ).fit(cov_type="HC0")
        b, se = r.params[1], r.bse[1]
        note = f"IPTW mean slope difference, recurrent minus single: {b:.2f} ({b - 1.96 * se:.2f} to {b + 1.96 * se:.2f}) ml/min/1.73 m2 per year"
    C.show("kid_slope", "Q-D eGFR slope over 5 years after the landmark (ml/min/1.73 m2 per year)", pd.DataFrame(sl),
           counts=["n_with_slope"], partitions=[], group_cols=[], note=note or "difference not shown (< 21 per group)")
C.part("7 Q-D kidney function", p_kidney)
def p_disclosure():
    """Cross-table check: cells hidden in one table whose exact persons are shown in an earlier table."""
    w = list(U.NEST_WARN)
    C.show("disclosure_check", "Cross-table disclosure check (cells hidden here but shown in an earlier table)",
           pd.DataFrame([{"result": "none found" if not w else f"{len(w)} cell(s) to review",
                          "cells": "; ".join(w[:40])}]), counts=[])
EXPLAIN["disclosure_check"] = ("Automatic check. Each shown count is compared with every count shown earlier in this "
                               "run; a cell hidden here but shown elsewhere is listed so it can be reviewed before "
                               "the file is shared.")
C.part("8 disclosure check", p_disclosure)

C.end()
##### END U01 #####
