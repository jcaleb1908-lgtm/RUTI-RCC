"""uti_study.py - UTI, recurrence and antibiotics in All of Us (redesign of 2026-11-28, kidney-cancer outcome dropped).

One cohort and four questions, built from the F02/F03 state that the RUTI-RCC run already saved:
  Q-A  Who gets which antibiotic (and a urine culture) for an incident UTI, and how that compares with the guidelines
       (IDSA/ESCMID 2010 uncomplicated cystitis; FDA 2016 fluoroquinolone safety communication; AGS Beers 2023).
  Q-B  Which first antibiotic class leads to less treatment failure (30 d) and recurrence (12 months), new users,
       active comparator, IPTW Cox (reference nitrofurantoin/fosfomycin).
  Q-C  Prophylaxis agent (nitrofurantoin, trimethoprim, cephalexin, methenamine) and breakthrough UTI; who gets it.
  Q-D  Recurrent vs single UTI in the first year and kidney function afterwards (incident eGFR < 60, 40% decline, slope).
Every result is shown overall, then by sex, race and ethnicity, Hispanic origin, age group, income, education and
insurance. All tables go through aou_core.show (counts 1-20 masked, complementary cells hidden); an estimate (OR, HR,
risk) is shown only when each compared group has >= MIN_EV events (and >= MIN_EV non-events for ORs).
Definitions are in SPEC below and in docs/UTI-STUDY-DEFINITIONS-2026-11-28.md.
"""
import re

import numpy as np
import pandas as pd

import _config as K
import aou_core as C
import analysis as A
import cohort as B
import outcomes as O
import rutirc as R

DAY = R.DAY
SPEC = dict(
    t0_window=("2008-01-01", "2023-12-31"),   # index UTI dates (>= 1 year of possible follow-up before the CDR cutoff)
    age_min=18,
    lookback_days=365,          # >= 1 EHR visit and EHR condition + drug data in the year before the index UTI
    abx_window_days=K.DECISIONS["D8_confirm_abx_days"],   # index antibiotic = course started within +/-3 d of the UTI
    washout_days=90,            # Q-B new users: no antibiotic course of any class in the 90 days before T0
    fail_days=30,               # Q-B treatment failure window (days 4-30 after T0)
    recur_days=365,             # Q-B primary recurrence window
    uncomplicated_age_max=64,   # IDSA 2010 population proxy: non-pregnant women 18-64 without complicating factors
    race_standalone_min=500,    # another race group is shown on its own when it has >= this many people
    egfr_years=5,               # Q-D slope window after T0
    fq_warning_date="2016-05-12",   # FDA Drug Safety Communication on fluoroquinolones
    site_min_n=300,             # Q-A models: EHR sites with fewer people (or < 21 events / non-events) are pooled
    version="UTI-ABX-2026.11.28-v4",
)
MIN_EV = K.ANALYSIS["min_events_per_arm"]
CUTOFF = pd.Timestamp(K.FOLLOWUP_CUTOFF)

CAT_OF_CLASS = {"B": "TMP-SMX", "C": "Fluoroquinolone", "D1": "Penicillin", "D2": "Cephalosporin",
                "D3": "Carbapenem or aztreonam", "E": "Other class", "F": "Other class", "G": "Other class"}
INDEX_CATS = ["Nitrofurantoin", "Fosfomycin", "TMP-SMX", "Fluoroquinolone", "Penicillin", "Cephalosporin",
              "Carbapenem or aztreonam", "Other class", "Two or more classes", "No antibiotic (culture only)"]
GUIDE_CATS = ["First-line", "Fluoroquinolone", "Beta-lactam", "Other or several", "No antibiotic"]
ARM_OF_CLASS = {"A": "A", "B": "B", "C": "C", "D1": "D", "D2": "D", "D3": "D"}
ARM_LABEL = {"A": "Nitrofurantoin/fosfomycin", "B": "TMP-SMX", "C": "Fluoroquinolone", "D": "Beta-lactam"}
ARMS = ["A", "B", "C", "D"]
PROPH_AGENTS = ["nitrofurantoin", "trimethoprim", "cephalexin", "methenamine"]
REFS = {"sex": "Female", "race_group": "Non-Hispanic White", "age_group": "18-44", "income": "100-200k",
        "education": "College graduate", "insurance": "Private", "hisp_origin": "Mexican"}
STRATA = [("Overall", None), ("Sex", "sex"), ("Race and ethnicity", "race_group"),
          ("Hispanic origin (Hispanic participants only)", "hisp_origin"), ("Age group", "age_group"),
          ("Income", "income"), ("Education", "education"), ("Insurance", "insurance")]
LEVEL_ORDER = {"sex": ["Female", "Male", "Missing"],
               "age_group": ["18-44", "45-64", "65+"],
               "income": ["<25k", "25-50k", "50-100k", "100-200k", ">=200k", "Not answered"],
               "education": ["Less than high school", "High school or GED", "Some college", "College graduate",
                             "Advanced degree", "Not answered"],
               "insurance": ["Private", "Medicaid", "Medicare", "Military or VA", "Other", "None", "Not answered"]}
PS_COVS = ["age_t0", "sex", "t0_year", "setting", "ep_type", "race_group", "income", "education", "insurance",
           "smoking", "bmi_cat", "hypertension", "diabetes", "ckd_pre_e1", "egfr_cat", "stones", "immunosuppression",
           "pcn_allergy", "resistant_org", "prior_uti_episodes", "prior_abx_courses", "visits_prior_year",
           "culture_done", "complicated"]
SES_VARS = ["sex", "age_group", "race_group", "income", "education", "insurance"]
# control outcomes extracted in U01 (ICD source codes, name-checked; the run prints every resolved name for review)
CONTROL_CODES = {
    "CDIFF": dict(rx_code=r"^(A04\.7[0-9]?|008\.45)$", rx_name=r"difficile"),
    "TENDON": dict(rx_code=r"^(M66\.[2-9].*|M76\.6.*|727\.6.*|726\.71)$", rx_name=r"tendon|achilles|tendinitis"),
}
OTHER_KIDNEY_LABS = {"cystatin_c": r"cystatin c", "urine_albumin_creatinine": r"albumin/creatinine.*urine|microalbumin/creatinine"}
EVENTS_BY_IDS_SQL = """SELECT person_id, condition_start_date AS date, condition_source_concept_id AS concept_id
FROM `{CDR}.condition_occurrence`
WHERE condition_source_concept_id IN UNNEST(@ids) AND person_id IN UNNEST(@pids)
UNION ALL
SELECT person_id, observation_date AS date, observation_source_concept_id AS concept_id
FROM `{CDR}.observation`
WHERE observation_source_concept_id IN UNNEST(@ids) AND person_id IN UNNEST(@pids)"""
LOINC_BY_NAME_SQL = """SELECT concept_id, concept_code, concept_name FROM `{CDR}.concept`
WHERE vocabulary_id = 'LOINC' AND REGEXP_CONTAINS(LOWER(concept_name), @rx)"""
MEAS_BY_IDS_SQL = """SELECT person_id, measurement_date AS date, measurement_concept_id AS concept_id, value_as_number
FROM `{CDR}.measurement`
WHERE measurement_concept_id IN UNNEST(@ids) AND person_id IN UNNEST(@pids)"""


def slug(s):
    return re.sub(r"[^0-9a-z]+", "_", str(s).lower()).strip("_")


def order_levels(F, var):
    have = [x for x in F[var].dropna().astype(str).unique()]
    pref = LEVEL_ORDER.get(var, [])
    first = [REFS[var]] if var in REFS and REFS[var] in have and var not in LEVEL_ORDER else []
    return [x for x in pref if x in have] + first + sorted(x for x in have if x not in pref and x not in first)


# =============================================================================
# COHORT
# =============================================================================
def _lookback_ok(D, idx, col):
    """>= 1 EHR visit in the lookback year, first EHR activity >= lookback days before, and >= 1 EHR condition and
    >= 1 EHR drug record in the lookback year (month precision)."""
    lb = SPEC["lookback_days"]
    span = D["ehr_span"].set_index("person_id")
    first = R.dmap(idx["person_id"], span["first_ehr"])
    ok = first <= idx[col] - lb * DAY
    vd = D["visits"].loc[D["visits"]["is_ehr"], ["person_id", "visit_start_date"]].rename(columns={"visit_start_date": "date"})
    m = idx[["person_id", col]].reset_index().merge(vd, on="person_id")
    hit = m.loc[(m["date"] < m[col]) & (m["date"] >= m[col] - lb * DAY), "index"].unique()
    ok &= idx.index.isin(hit)
    am = D["activity_months"]
    m = idx[["person_id", col]].reset_index().merge(am, on="person_id")
    m = m.loc[(m["mon"] >= m[col] - (lb + 31) * DAY) & (m["mon"] < m[col])]
    g = m.groupby("index")[["has_cond", "has_drug"]].max()
    da = ((g["has_cond"] > 0) & (g["has_drug"] > 0)).reindex(idx.index).fillna(False).astype(bool)
    return ok & da


def _race_group(F):
    re_ = F["race_eth"].astype(str)
    base = {"Non-Hispanic White", "Non-Hispanic Black", "Hispanic"}
    counts = re_.value_counts()
    alone = [x for x in counts.index if x not in base and x not in ("Not answered", "Not mapped")
             and counts[x] >= SPEC["race_standalone_min"]]
    out = np.where(re_.isin(base | set(alone)), re_, np.where(re_.isin(["Not answered", "Not mapped"]), "Not answered",
                                                               "Other race"))
    return pd.Series(out, index=F.index)


def _hisp_origin(D, F):
    """Hispanic participants only: origin from the Hispanic-specific survey item (multi-select)."""
    sv = D["survey"]
    nm = sv["answer_name"].fillna("").str.lower()
    pats = [("Puerto Rican", "puerto"), ("Mexican", "mexican"), ("Dominican", "dominican"), ("Cuban", "cuban"),
            ("Salvadoran", "salvador"), ("Colombian", "colombia"), ("Spanish", r"specific: spanish"),
            ("Ecuadorian", "ecuador"), ("Honduran", "hondur")]
    rows = []
    for lab, rx in pats:
        rows.append(pd.DataFrame({"person_id": sv.loc[nm.str.contains(rx, regex=True), "person_id"], "o": lab}))
    o = pd.concat(rows).drop_duplicates()
    per = o.groupby("person_id")["o"].agg(lambda s: s.iloc[0] if len(s) == 1 else "More than one origin")
    v = F["person_id"].map(per).fillna("Other or not stated")
    return v.where(F["race_eth"].eq("Hispanic"))


def _index_treatment(D, cand):
    """Per index UTI: antibiotic course(s) started within +/-3 d of the episode start."""
    w = SPEC["abx_window_days"]
    cs = D["courses"]
    m = cand[["person_id", "E1"]].reset_index().merge(cs[["person_id", "abx_class", "c_start", "setting"]], on="person_id")
    m = m.loc[(m["c_start"] >= m["E1"] - w * DAY) & (m["c_start"] <= m["E1"] + w * DAY)].sort_values(["index", "c_start"])
    g = m.groupby("index").agg(n_classes=("abx_class", "nunique"), abx_class=("abx_class", "first"),
                               T0=("c_start", "min"), setting=("setting", "first"))
    out = cand.join(g)
    out["n_classes"] = out["n_classes"].fillna(0).astype(int)
    # nitrofurantoin vs fosfomycin: ingredient of the class-A records in the window
    rec = D["abx_records"]
    ra = rec.loc[rec["abx_class"].eq("A"), ["person_id", "start_date", "ingredient"]]
    ra = ra.assign(fosfo=ra["ingredient"].astype(str).str.contains("fosfomycin", case=False))
    mm = out.loc[out["abx_class"].eq("A") & out["n_classes"].eq(1), ["person_id", "E1"]].reset_index().merge(ra, on="person_id")
    mm = mm.loc[(mm["start_date"] - mm["E1"]).dt.days.abs() <= w]
    fos = mm.groupby("index")["fosfo"].all()
    cat = np.select([out["n_classes"].eq(0), out["n_classes"].ge(2)], ["No antibiotic (culture only)", "Two or more classes"],
                    "")
    cat = pd.Series(cat, index=out.index)
    one = out["n_classes"].eq(1)
    cat.loc[one] = out.loc[one, "abx_class"].map(CAT_OF_CLASS)
    a = one & out["abx_class"].eq("A")
    cat.loc[a] = np.where(out.loc[a].index.to_series().map(fos).fillna(False).astype(bool), "Fosfomycin", "Nitrofurantoin")
    out["index_abx"] = cat
    out["guideline_group"] = out["index_abx"].map({
        "Nitrofurantoin": "First-line", "Fosfomycin": "First-line", "TMP-SMX": "First-line",
        "Fluoroquinolone": "Fluoroquinolone", "Penicillin": "Beta-lactam", "Cephalosporin": "Beta-lactam",
        "Carbapenem or aztreonam": "Beta-lactam", "Other class": "Other or several",
        "Two or more classes": "Other or several", "No antibiotic (culture only)": "No antibiotic"})
    out["arm"] = np.where(one, out["abx_class"].map(ARM_OF_CLASS), None)
    out["treated"] = out["n_classes"].ge(1)
    out["T0"] = out["T0"].fillna(out["E1"])
    out["setting"] = out["setting"].fillna("no antibiotic")
    return out


def build_base(D, S=None):
    """Incident UTI cohort: first qualifying UTI episode per person with no UTI episode in the prior 365 days,
    2008-2023, age >= 18, observed in the year before, no ESRD / dialysis / kidney transplant before."""
    E = D["episodes"]
    cand = R.index_candidates(E)
    flow = [("persons with a qualifying UTI episode and no UTI episode in the 365 d before it", cand["person_id"].nunique())]
    keep = pd.Series(True, index=cand.index)

    def step(label, ok):
        nonlocal keep
        keep &= ok.reindex(cand.index).fillna(False).astype(bool)
        flow.append((label, cand.loc[keep, "person_id"].nunique()))
    lo, hi = (pd.Timestamp(x) for x in SPEC["t0_window"])
    step(f"index UTI between {SPEC['t0_window'][0]} and {SPEC['t0_window'][1]}", cand["E1"].between(lo, hi))
    bd = R.birth_dates(D["persons"])
    age = C.completed_age(R.dmap(cand["person_id"], bd), cand["E1"])
    cand["age_t0"] = age.values.astype(float)
    step(f"age >= {SPEC['age_min']} at the index UTI", pd.Series(cand["age_t0"].values >= SPEC["age_min"], index=cand.index))
    step("observed in the year before (EHR visit, condition and drug data)", _lookback_ok(D, cand, "E1"))
    esrd = D["esrd"].rename(columns={"esrd_date": "date"})
    step("no ESRD, dialysis or kidney transplant before the index UTI", ~B._first_before(esrd, cand, "E1"))
    F = cand.loc[keep].sort_values(["person_id", "E1"]).groupby("person_id").head(1).copy()
    F = _index_treatment(D, F)
    F["ref"] = F["E1"]
    F = B.add_covariates(D, F.reset_index(drop=True), "UTI")
    # sex must be recorded: the stratifier has two levels, so no complementary cell can be recovered from a tiny group
    F = F.loc[F["sex"].isin(["Female", "Male"])].reset_index(drop=True)
    flow.append(("sex recorded as female or male", len(F)))
    # the study is about antibiotic treatment: index UTIs confirmed by a culture alone, with no antibiotic, are left out
    F = F.loc[F["treated"]].reset_index(drop=True)
    flow.append((f"an antibiotic course started within +/-{SPEC['abx_window_days']} d of the index UTI (treated)", len(F)))
    F["culture_done"] = F["confirmed_culture"].astype(bool)
    F["race_group"] = _race_group(F)
    F["hisp_origin"] = _hisp_origin(D, F)
    F["age_group"] = pd.cut(F["age_t0"], [0, 45, 65, 200], right=False, labels=["18-44", "45-64", "65+"]).astype(str)
    # complicating factors (IDSA 2010 'uncomplicated' = non-pregnant women without urologic abnormality or
    # immunocompromise); measured before or at the index UTI
    dx = D["dx"]
    rep = R.repeat_codes_apart(dx.loc[dx["set_key"].eq("CATHETER_REPEAT")], 90).rename("date").reset_index()
    F["catheter"] = B._first_before(dx, F, "T0", ["CATHETER_ANY"], strict=False) | B._first_before(rep, F, "T0", strict=False)
    F["neuro_bladder"] = B._first_before(dx, F, "T0", ["NEUROGENIC_BLADDER"], strict=False)
    F["congenital_uro"] = B._first_before(dx, F, "T0", ["CONGENITAL_URO"], strict=False)
    F["kidney_tx"] = B._first_before(dx, F, "T0", ["KIDNEY_TRANSPLANT_STATUS"], strict=False)
    F["pregnancy_code"] = _pregnancy_near(D, F, S)
    fac = F[["catheter", "neuro_bladder", "congenital_uro", "kidney_tx", "pregnancy_code", "stones", "immunosuppression"]]
    F["complicated"] = fac.any(axis=1) | F["sex"].ne("Female") | F["ep_type"].eq("upper") | F["setting"].eq("inpatient")
    F["uncomplicated_cystitis"] = (F["sex"].eq("Female") & F["age_t0"].between(18, SPEC["uncomplicated_age_max"])
                                   & F["ep_type"].eq("lower") & F["setting"].isin(["outpatient", "emergency"])
                                   & ~fac.any(axis=1))
    F["uncomplicated_women_65plus"] = (F["sex"].eq("Female") & F["age_t0"].gt(SPEC["uncomplicated_age_max"])
                                       & F["ep_type"].eq("lower") & F["setting"].isin(["outpatient", "emergency"])
                                       & ~fac.any(axis=1))
    # follow-up end (death, last EHR activity, ESRD, CDR cutoff)
    span = D["ehr_span"].set_index("person_id")
    F["death_date"] = R.dmap(F["person_id"], D["death"].set_index("person_id")["death_date"])
    F["last_ehr"] = R.dmap(F["person_id"], span["last_ehr"])
    F["esrd_date"] = R.dmap(F["person_id"], D["esrd"].set_index("person_id")["esrd_date"])
    F["fu_end"] = R.row_min([F["death_date"], F["last_ehr"], F["esrd_date"], pd.Series(CUTOFF, index=F.index)])
    enroll = R.dmap(F["person_id"], D["enroll"].set_index("person_id")["enroll_date"])
    F["years_t0_to_enrollment"] = (enroll - F["E1"]).dt.days / 365.25
    nxt = _next_episode(D, F)
    F["next_ep"] = nxt
    return F, flow


def _pregnancy_near(D, F, S):
    """UTI-in-pregnancy codes (ICD-10 O23.*, O86.2*) within 30 d of the index UTI (needs code_sets with concept_code)."""
    if S is None or "concept_code" not in S.columns:
        return pd.Series(False, index=F.index)
    oc = S.loc[S["concept_code"].astype(str).str.upper().str.startswith("O"), "concept_id"].astype(int).unique()
    ev = D["dx"].loc[D["dx"]["source_concept_id"].isin(oc), ["person_id", "date"]]
    m = F[["person_id", "E1"]].reset_index().merge(ev, on="person_id")
    hit = m.loc[(m["date"] - m["E1"]).dt.days.abs() <= 30, "index"].unique()
    return pd.Series(F.index.isin(hit), index=F.index)


def _next_episode(D, F, after_col="E1"):
    E = D["episodes"].loc[D["episodes"]["qualifying"], ["person_id", "ep_start", "ep_type"]]
    m = F[["person_id", after_col]].reset_index().merge(E, on="person_id")
    m = m.loc[m["ep_start"] > m[after_col]]
    return R.dmap(F.index.to_series(), m.groupby("index")["ep_start"].min())


# =============================================================================
# TABLE HELPERS
# =============================================================================
def strata_rows(F, fn, strata=STRATA):
    rows = []
    for sname, var in strata:
        if var is None:
            rows.append(dict(stratifier=sname, level="All", **fn(F)))
            continue
        for lev in order_levels(F, var):
            rows.append(dict(stratifier=sname, level=lev, **fn(F.loc[F[var].astype(str).eq(lev)])))
    return pd.DataFrame(rows)


# Cross-table subtraction guard. Every count cell shown by crosstab() or nested_show() is kept as the set of person
# ids it counts. A new cell whose persons are a subset or superset of a cell already shown, differing by 1..20 persons,
# is hidden (with its complementary cells), because subtracting the two would give a count 1..20 (e.g. Salvadoran
# first-line in all adults minus in uncomplicated cystitis). nest_reset() starts a new set for each run of U01.
NEST = {}
NEST_WARN = []


def nest_reset():
    NEST.clear()
    NEST_WARN.clear()


def _nest_conflict(ids, pool=None):
    pool = NEST if pool is None else pool
    s, hm = len(ids), C.hide_max()
    if s == 0:
        return False
    for s2 in range(max(1, s - hm), s + hm + 1):
        if s2 == s:
            continue
        for other in pool.get(s2, ()):
            small, big = (ids, other) if s < s2 else (other, ids)
            if np.isin(small, big, assume_unique=True).all():
                return True
    return False


def _shown_before(ids):
    return any(np.array_equal(ids, o) for o in NEST.get(len(ids), ()))


def nested_show(tid, title, T, cells, **kw):
    """C.show with the cross-table guard. cells: {(row index, count column): person ids}."""
    T = T.reset_index(drop=True)
    cells = {k: np.unique(np.asarray(v)) for k, v in cells.items()}
    # cells in row order: a cell conflicts with a cell shown in an earlier table or earlier in this table (nested
    # cells inside one table, e.g. women and uncomplicated cystitis in Table 1). A cell whose exact persons are already
    # shown is never forced (hiding it protects nothing) and is protected from complementary hiding.
    force, protect, local = [], [], {}
    for k, ids in cells.items():
        if not len(ids):
            continue
        if _shown_before(ids):
            protect.append(k)
        elif _nest_conflict(ids) or _nest_conflict(ids, local):
            force.append(k)
        else:
            local.setdefault(len(ids), []).append(ids)
    sv = C.show(tid, title, T, force=force, protect=protect, **kw)
    if sv is not None:
        for (i, c), ids in cells.items():
            if not len(ids):
                continue
            if str(sv.at[i, c]) != "<=20":
                NEST.setdefault(len(ids), []).append(ids)
            elif any(np.array_equal(ids, o) for o in NEST.get(len(ids), ())):
                # hidden here but the same persons are shown in an earlier table: the complementary cells of this
                # row could be recovered. Listed in U01.disclosure_check for review before the file is shared.
                NEST_WARN.append(f"{tid}: row {i}, {c}")
    return sv


def crosstab(tid, title, F, col, cats, note=None, strata=STRATA):
    """Counts and row percentages of an exhaustive category column, by every stratifier."""
    ncols = [f"n_{slug(c)}" for c in cats]
    pid = F["person_id"].to_numpy()
    cells, rows = {}, []
    for sname, var in strata:
        levs = [("All", np.ones(len(F), bool))] if var is None else \
            [(lev, F[var].astype(str).eq(lev).to_numpy()) for lev in order_levels(F, var)]
        for lev, m in levs:
            i = len(rows)
            r = {"stratifier": sname, "level": lev, "n": int(m.sum())}
            cells[(i, "n")] = pid[m]
            for c, nc in zip(cats, ncols):
                mc = m & F[col].eq(c).to_numpy()
                r[nc] = int(mc.sum())
                cells[(i, nc)] = pid[mc]
            for nc in ncols:
                r["pct_" + nc[2:]] = 100.0 * r[nc] / r["n"] if r["n"] else np.nan
            rows.append(r)
    T = pd.DataFrame(rows)
    return nested_show(tid, title, T, cells, counts=["n"] + ncols, partitions=[tuple(["n"] + ncols)],
                       group_cols=["stratifier"], deps={"pct_" + nc[2:]: [nc, "n"] for nc in ncols}, note=note,
                       max_rows=120)


GUIDE_MEMBERS = {"First-line": ["Nitrofurantoin", "Fosfomycin", "TMP-SMX"], "Fluoroquinolone": ["Fluoroquinolone"],
                 "Beta-lactam": ["Penicillin", "Cephalosporin", "Carbapenem or aztreonam"],
                 "Other or several": ["Other class", "Two or more classes"]}


def crosstab_drug_and_group(tid_drug, title_drug, tid_group, title_group, F, note=None, strata=STRATA):
    """Index antibiotic by drug AND by guideline group, suppressed together. Each group total is the sum of its
    drugs, so masking the two tables separately let a hidden drug cell be recovered (U01 v3: group total minus the
    shown drugs gave a fosfomycin count 1..20). One table holds n, every group total and every drug, with the
    partitions n = sum of groups and group = sum of its drugs; the group table is a column slice of the same masked
    result, so both tables hide the same cells."""
    pid = F["person_id"].to_numpy()
    cols, parts = [], [["n"]]
    for g, mem in GUIDE_MEMBERS.items():
        gc = f"n_{slug(g)}"
        cols.append((gc, F["guideline_group"].eq(g).to_numpy()))
        parts[0].append(gc)
        if len(mem) > 1:
            mc = [f"n_{slug(m)}" for m in mem]
            cols += [(c, F["index_abx"].eq(m).to_numpy()) for c, m in zip(mc, mem)]
            parts.append([gc] + mc)
    names = [c for c, _ in cols]
    cells, rows = {}, []
    for sname, var in strata:
        levs = [("All", np.ones(len(F), bool))] if var is None else \
            [(lev, F[var].astype(str).eq(lev).to_numpy()) for lev in order_levels(F, var)]
        for lev, m in levs:
            i = len(rows)
            r = {"stratifier": sname, "level": lev, "n": int(m.sum())}
            cells[(i, "n")] = pid[m]
            for c, mc in cols:
                r[c] = int((m & mc).sum())
                cells[(i, c)] = pid[m & mc]
            for c in names:
                r["pct_" + c[2:]] = 100.0 * r[c] / r["n"] if r["n"] else np.nan
            rows.append(r)
    T = pd.DataFrame(rows)
    sv = nested_show(tid_drug, title_drug, T, cells, counts=["n"] + names, partitions=[tuple(p) for p in parts],
                     group_cols=["stratifier"], deps={"pct_" + c[2:]: [c, "n"] for c in names}, note=note,
                     max_rows=120)
    if sv is not None:
        gcols = parts[0][1:]
        keep = ["stratifier", "level", "n"] + gcols + ["pct_" + c[2:] for c in gcols]
        C.show(tid_group, title_group, sv[keep], counts=[], note=note, max_rows=120)
    return sv


def binary_table(tid, title, F, flag, note=None, strata=STRATA, label="yes"):
    G = F.assign(_b=np.where(F[flag].astype(bool), label, "no"))
    return crosstab(tid, title, G, "_b", [label, "no"], note=note, strata=strata)


def site_group(d, y, min_n=None):
    """EHR site as a model term: sites with < min_n people, or < MIN_EV events or non-events, are pooled into
    'pooled small sites' (so no site term diverges and no small site is identifiable)."""
    min_n = SPEC["site_min_n"] if min_n is None else min_n
    s = d["site"].astype(str)
    g = pd.DataFrame({"s": s, "y": d[y].astype(int)}).groupby("s")["y"].agg(["size", "sum"])
    ok = g.index[(g["size"] >= min_n) & (g["sum"] >= MIN_EV) & (g["size"] - g["sum"] >= MIN_EV)]
    out = s.where(s.isin(ok), "pooled small sites")
    p = out.eq("pooled small sites")
    if p.any() and (d.loc[p, y].astype(int).sum() < MIN_EV or (1 - d.loc[p, y].astype(int)).sum() < MIN_EV):
        big = out.loc[~p].value_counts().index[0] if (~p).any() else "pooled small sites"
        out = out.where(~p, big)       # pooled group too thin on its own: fold it into the largest site
    return out


def or_rows(F, y, covs_extra=(), title_vars=SES_VARS):
    """Mutually adjusted logistic model: y ~ sex + age group + race/ethnicity + income + education + insurance +
    year + covs_extra. One row per non-reference level; OR blanked when the level has < MIN_EV events or non-events."""
    d = F.copy()
    d["_y"] = d[y].astype(int)
    if "site" in covs_extra:
        d["site_grp"] = site_group(d, "_y")
        covs_extra = [c if c != "site" else "site_grp" for c in covs_extra]
    covs = [v for v in title_vars if d[v].nunique() > 1] + ["t0_year"] + [c for c in covs_extra if d[c].nunique() > 1]
    refs = {v: REFS[v] for v in covs if v in REFS and REFS[v] in set(d[v].astype(str))}
    for v in covs:
        if v in REFS:
            d[v] = d[v].astype(str)
    r = C.fit_logit(d, "_y", covs[0], covs[1:], cat_ref=refs)
    sh = r["coefs"].set_index("term")
    rows = []
    for v in [x for x in title_vars if x in covs]:
        for lev in order_levels(d, v):
            s = d.loc[d[v].eq(lev)]
            ev, ne = int(s["_y"].sum()), int((1 - s["_y"]).sum())
            row = {"variable": v, "level": lev}
            if lev == refs.get(v):
                row.update(OR=1.0, lo=np.nan, hi=np.nan, p=np.nan, note="reference")
            elif ev < MIN_EV or ne < MIN_EV or f"{v}[{lev}]" not in sh.index:
                row.update(OR=np.nan, lo=np.nan, hi=np.nan, p=np.nan, note=f"not shown (< {MIN_EV} events or non-events)")
            else:
                t = sh.loc[f"{v}[{lev}]"]
                if bool(t["divergent"]) or not np.isfinite(t["hi"]):
                    row.update(OR=np.nan, lo=np.nan, hi=np.nan, p=np.nan, note="not estimable")
                else:
                    row.update(OR=t["OR"], lo=t["lo"], hi=t["hi"], p=t["p"], note="")
            rows.append(row)
    out = pd.DataFrame(rows)
    out.attrs["status"] = r["status"]
    return out


def pr_rows(F, y, covs_extra=(), title_vars=SES_VARS):
    """Same model as or_rows on the risk scale: modified Poisson (log link) with SE clustered by EHR site, giving
    adjusted prevalence ratios, and adjusted percentages by level (marginal standardization: everyone set to that
    level, other covariates as observed). For outcomes as common as first-line treatment, PRs and adjusted
    percentages read more directly than ORs."""
    import statsmodels.api as sm
    d = F.copy()
    d["_y"] = d[y].astype(int)
    if "site" in covs_extra:
        d["site_grp"] = site_group(d, "_y")
        covs_extra = [c if c != "site" else "site_grp" for c in covs_extra]
    covs = [v for v in title_vars if d[v].nunique() > 1] + ["t0_year"] + [c for c in covs_extra if d[c].nunique() > 1]
    refs = {v: REFS[v] for v in covs if v in REFS and REFS[v] in set(d[v].astype(str))}
    for v in covs:
        if v in REFS:
            d[v] = d[v].astype(str)
    d["t0_year"] = pd.to_numeric(d["t0_year"], errors="coerce") - 2016     # centred, so the intercept stays small
    X, _ = C.design(d, covs, cat_ref=refs)
    X, _ = A.drop_constant(X)
    X, _ = A.drop_collinear(X)
    ok = X.notna().all(axis=1)
    Xc = sm.add_constant(X.loc[ok].astype(float), has_constant="add")
    yy = d.loc[ok, "_y"].astype(float)
    grp = pd.factorize(d.loc[ok, "site"].astype(str))[0]
    try:
        r = sm.GLM(yy, Xc, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds={"groups": grp})
        b, se = r.params, r.bse
        good = np.isfinite(b).all() and np.isfinite(se).all() and np.abs(b.drop("const")).max() <= C.DIVERGENT_LOG
    except Exception as ex:
        print("modified Poisson failed:", type(ex).__name__, ex)
        good = False
    rows = []
    for v in [x for x in title_vars if x in covs]:
        dums = [c for c in Xc.columns if c.startswith(f"{v}[")]
        for lev in order_levels(d, v):
            s_ = d.loc[ok & d[v].eq(lev)]
            ev, ne = int(s_["_y"].sum()), int((1 - s_["_y"]).sum())
            row = {"variable": v, "level": lev}
            if ev < MIN_EV or ne < MIN_EV or not good:
                row["note"] = "not shown (< 21 events or non-events)" if good else "not estimable"
                rows.append(row)
                continue
            Xs = Xc.copy()
            Xs[dums] = 0.0
            if f"{v}[{lev}]" in Xs.columns:
                Xs[f"{v}[{lev}]"] = 1.0
            row["adj_pct"] = 100 * float(np.clip(np.exp(Xs.values @ b.values), 0, 1).mean())
            if lev == refs.get(v):
                row.update(PR=1.0, note="reference")
            elif f"{v}[{lev}]" in b.index:
                bb, ss = b[f"{v}[{lev}]"], se[f"{v}[{lev}]"]
                row.update(PR=float(np.exp(bb)), PR_lo=float(np.exp(bb - 1.96 * ss)), PR_hi=float(np.exp(bb + 1.96 * ss)),
                           p=float(2 * (1 - _ncdf(abs(bb / ss)))), note="")
            rows.append(row)
    return pd.DataFrame(rows)


# =============================================================================
# Q-A trends and interrupted time series
# =============================================================================
def its(F, label_rows, cut=None, end=None):
    """Segmented logistic regression of fluoroquinolone (vs any other antibiotic) on time, with a level and slope
    change at the FDA safety communication (or at `cut`, using index UTIs before `end`: the placebo-date negative
    control). Rows: (label, mask)."""
    import statsmodels.api as sm
    cut = pd.Timestamp(cut or SPEC["fq_warning_date"])
    rows = []
    for lab, msk in label_rows:
        d = F.loc[msk & F["treated"]]
        if end is not None:
            d = d.loc[d["T0"] < pd.Timestamp(end)]
        y = d["guideline_group"].eq("Fluoroquinolone").astype(float)
        t = (d["T0"] - cut).dt.days / 365.25
        post = (d["T0"] >= cut).astype(float)
        X = pd.DataFrame({"years": t, "post": post, "years_after": t.clip(lower=0) * post})
        pre_ev, post_ev = int(y[post == 0].sum()), int(y[post == 1].sum())
        row = {"population": lab}
        if min(pre_ev, post_ev, int((1 - y[post == 0]).sum()), int((1 - y[post == 1]).sum())) < MIN_EV:
            row.update(note=f"not shown (< {MIN_EV} fluoroquinolone or other courses before or after)")
            rows.append(row)
            continue
        r = sm.GLM(y.values, sm.add_constant(X.values), family=sm.families.Binomial()).fit(cov_type="HC0")
        b, se = r.params, r.bse
        if not (np.isfinite(b).all() and np.isfinite(se).all()) or np.abs(b).max() > C.DIVERGENT_LOG:
            row.update(note="not estimable (model diverged)")
            rows.append(row)
            continue
        for k, nm in ((1, "OR_per_year_before"), (2, "OR_level_change"), (3, "OR_slope_change_per_year")):
            row[nm] = float(np.exp(b[k]))
            row[nm + "_lo"] = float(np.exp(b[k] - 1.96 * se[k]))
            row[nm + "_hi"] = float(np.exp(b[k] + 1.96 * se[k]))
        row["pct_fq_before"] = 100 * float(y[post == 0].mean())
        row["pct_fq_after"] = 100 * float(y[post == 1].mean())
        rows.append(row)
    return pd.DataFrame(rows)


# =============================================================================
# Q-B comparative effectiveness
# =============================================================================
def build_cer(D, F):
    G = F.loc[F["arm"].isin(ARMS)].copy()
    flow = [("index UTI treated with one study class (nitrofurantoin/fosfomycin, TMP-SMX, fluoroquinolone, beta-lactam)",
             len(G))]
    cs = D["courses"]
    m = G[["person_id", "T0"]].reset_index().merge(cs[["person_id", "c_start"]], on="person_id")
    wash = m.loc[(m["c_start"] < m["T0"]) & (m["c_start"] >= m["T0"] - SPEC["washout_days"] * DAY), "index"].unique()
    G = G.loc[~G.index.isin(wash) & (G["fu_end"] > G["T0"])]
    flow.append((f"no antibiotic course of any class in the {SPEC['washout_days']} d before (new user), alive with EHR "
                 "activity after the antibiotic start", len(G)))
    # 30-day treatment failure: a new urinary-indicated course, or an upper-UTI code, on days 4-30
    lo, hi = 3, SPEC["fail_days"]
    cu = cs.loc[cs["urinary"], ["person_id", "c_start"]].rename(columns={"c_start": "date"})
    up = D["uti_codes"].loc[D["uti_codes"]["upper"], ["person_id", "date"]]
    ev = pd.concat([cu, up])
    m = G[["person_id", "T0"]].reset_index().merge(ev, on="person_id")
    dd = (m["date"] - m["T0"]).dt.days
    G["fail30"] = G.index.isin(m.loc[(dd > lo) & (dd <= hi), "index"].unique())
    up_ep = D["episodes"].loc[D["episodes"]["qualifying"] & D["episodes"]["ep_type"].eq("upper"), ["person_id", "ep_start"]]
    m = G[["person_id", "E1"]].reset_index().merge(up_ep, on="person_id")
    first_up = m.loc[m["ep_start"] > m["E1"]].groupby("index")["ep_start"].min()
    G["next_upper"] = R.dmap(G.index.to_series(), first_up)
    for nm, col, cap in (("recur", "next_ep", SPEC["recur_days"]), ("recur_all", "next_ep", None),
                         ("pyelo", "next_upper", SPEC["recur_days"])):
        end = G["fu_end"] if cap is None else R.row_min([G["fu_end"], G["T0"] + cap * DAY])
        e = G[col].notna() & (G[col] <= end)
        stop = G[col].where(e, end)
        G[f"t_{nm}"] = ((stop - G["T0"]).dt.days.clip(lower=1)) / 365.25
        G[f"ev_{nm}"] = e.astype(int)
        G[f"death_{nm}"] = (~e & G["death_date"].notna() & (G["death_date"] <= end)).astype(int)
    return G, flow


def iptw_cox(G, time, event, covs, levels=ARMS, labels=None, dr=False):
    """IPTW (stabilized, truncated) Cox with site strata, robust SE. Returns rows per comparator vs levels[0].
    dr=True: doubly robust version, the weighted Cox also adjusted for every propensity-score covariate, so any
    imbalance the weights leave is adjusted in the outcome model too."""
    ARM_LABEL = labels or globals()["ARM_LABEL"]
    lv = [x for x in levels if (G["arm"] == x).any()]
    evs = {a: int(G.loc[G["arm"].eq(a), event].sum()) for a in lv}
    rows = []
    if len(lv) < 2 or evs.get(lv[0], 0) < MIN_EV:
        return [{"comparison": f"{ARM_LABEL[a]} vs {ARM_LABEL[levels[0]]}", "note": f"not shown (< {MIN_EV} events)"}
                for a in levels[1:]]
    cv = [c for c in covs if c in G and G[c].astype(str).nunique() > 1]
    sw, info = O.person_weights(G, "arm", lv, cv)
    X = O.expo_matrix(G, "arm", lv)
    parts = [X]
    if dr:
        Xc = info["X"].copy()
        Xc.index = G.index
        Xc, _ = A.drop_constant(Xc)
        Xc, _ = A.drop_collinear(pd.concat([X, Xc], axis=1))
        parts = [Xc]
    fit = O.cox_fit(G, parts, w=sw.values, strata=K.ANALYSIS["site_stratum"], time=time, event=event)
    for _ in range(2):           # doubly robust: a diverged nuisance column (sparse covariate level) is dropped, refit
        bad = [n for n in (fit.get("divergent") or []) if not n.startswith("arm[")]
        if not dr or not bad or len(bad) != len(fit.get("divergent") or []):
            break
        parts = [parts[0].drop(columns=bad)]
        fit = O.cox_fit(G, parts, w=sw.values, strata=K.ANALYSIS["site_stratum"], time=time, event=event)
    names = list(pd.concat(parts, axis=1).columns)
    for a in levels[1:]:
        lab = f"{ARM_LABEL[a]} vs {ARM_LABEL[levels[0]]}"
        if a not in lv or evs[a] < MIN_EV:
            rows.append({"comparison": lab, "note": f"not shown (< {MIN_EV} events in an arm)"})
            continue
        if f"arm[{a}]" not in names:
            rows.append({"comparison": lab, "note": "not estimable"})
            continue
        j = names.index(f"arm[{a}]")
        b, se = fit["beta"][j], fit["se"][j]
        if fit.get("divergent") or not (np.isfinite(b) and np.isfinite(se)):
            rows.append({"comparison": lab, "note": "not estimable"})
            continue
        rows.append({"comparison": lab, "HR": float(np.exp(b)), "lo": float(np.exp(b - 1.96 * se)),
                     "hi": float(np.exp(b + 1.96 * se)), "p": float(2 * (1 - _ncdf(abs(b / se)))), "note": ""})
    return rows


def balance_rows(G, covs, levels, labels):
    """Covariate balance of the IPTW used in iptw_cox: max |SMD| before and after weighting, number of design
    terms with |SMD| > 0.1 after weighting, and the weight distribution (p1 / p50 / p99). No counts."""
    lv = [x for x in levels if (G["arm"] == x).any()]
    if len(lv) < 2:
        return []
    cv = [c for c in covs if c in G and G[c].astype(str).nunique() > 1]
    sw, info = O.person_weights(G, "arm", lv, cv)
    X = info["X"]
    a = G["arm"].values
    rows = []
    for lev in lv[1:]:
        b = A.balance(X, a, lev, lv[0], sw.values)
        rows.append({"comparison": f"{labels[lev]} vs {labels[lv[0]]}", "design_terms": len(b),
                     "max_abs_smd_unweighted": float(b["smd_unweighted"].abs().max()),
                     "max_abs_smd_weighted": float(b["smd_weighted"].abs().max()),
                     "terms_abs_smd_over_0.1_weighted": int((b["smd_weighted"].abs() > 0.1).sum()),
                     "worst_term_weighted": str(b.loc[b["smd_weighted"].abs().idxmax(), "term"])})
    rows.append({"comparison": "stabilized weights p1 / p50 / p99", "worst_term_weighted": C.pctl(sw, (1, 50, 99))})
    return rows


def _ncdf(z):
    from math import erf, sqrt
    return 0.5 * (1 + erf(z / sqrt(2)))


def iptw_risk(G, flag, covs, levels=ARMS, labels=None):
    """IPTW risk of a binary outcome per arm, and the weighted OR vs levels[0] (robust SE)."""
    ARM_LABEL = labels or globals()["ARM_LABEL"]
    import statsmodels.api as sm
    lv = [x for x in levels if (G["arm"] == x).any()]
    cv = [c for c in covs if c in G and G[c].astype(str).nunique() > 1]
    sw, _ = O.person_weights(G, "arm", lv, cv)
    y = G[flag].astype(float)
    X = O.expo_matrix(G, "arm", lv)
    r = sm.GLM(y.values, sm.add_constant(X.values), family=sm.families.Binomial(), var_weights=sw.values).fit(cov_type="HC0")
    rows = []
    for i, a in enumerate(lv):
        s = G["arm"].eq(a)
        ev, ne = int(y[s].sum()), int((1 - y[s]).sum())
        row = {"arm": ARM_LABEL[a]}
        if ev < MIN_EV or ne < MIN_EV:
            row["note"] = f"not shown (< {MIN_EV} events or non-events)"
        else:
            row["pct_weighted_risk"] = 100 * float(np.average(y[s], weights=sw[s]))
            if i > 0:
                b, se = r.params[i], r.bse[i]
                row.update(OR=float(np.exp(b)), lo=float(np.exp(b - 1.96 * se)), hi=float(np.exp(b + 1.96 * se)))
            else:
                row["note"] = "reference"
        rows.append(row)
    return rows


def weighted_cif(G, time, event, death, covs, at=(SPEC["recur_days"] - 1) / 365.25, levels=ARMS, labels=None):
    ARM_LABEL = labels or globals()["ARM_LABEL"]
    lv = [x for x in levels if (G["arm"] == x).any()]
    cv = [c for c in covs if c in G and G[c].astype(str).nunique() > 1]
    sw, _ = O.person_weights(G, "arm", lv, cv)
    rows = []
    for a in lv:
        s = G["arm"].eq(a)
        cause = np.where(G.loc[s, event].eq(1), 1, np.where(G.loc[s, death].eq(1), 2, 0))
        aj = A.aalen_johansen(G.loc[s, time].values, cause, sw[s].values, at=(at,))
        row = {"arm": ARM_LABEL[a]}
        if len(aj) and float(aj["events_by"].iloc[0]) >= MIN_EV and float(aj["n_at_risk"].iloc[0]) >= MIN_EV:
            row["CIF_pct"] = 100 * float(aj["cif"].iloc[0])
        else:
            row["note"] = f"not shown (< {MIN_EV} events or at risk)"
        rows.append(row)
    return rows


# =============================================================================
# CONTROL OUTCOMES AND OTHER KIDNEY LABS (extracted in U01)
# =============================================================================
def extract_controls(pids):
    """Control-outcome events (C. difficile, tendon rupture or tendinitis) for these persons, by ICD source code with a
    name check. Returns ({set: events DataFrame(person_id, date)}, resolved-concept table for the review print)."""
    rx = "|".join(f"({v['rx_code']})" for v in CONTROL_CODES.values())
    con = C.q(R.CONCEPT_BY_CODE_SQL, [C.A("vocabs", "STRING", ["ICD10CM", "ICD9CM"]), C.S("rx", "STRING", rx)],
              "control codes")
    out, keep = {}, []
    for k, v in CONTROL_CODES.items():
        c = con.loc[con["concept_code"].astype(str).str.match(v["rx_code"])]
        ok = c["concept_name"].astype(str).str.lower().str.contains(v["rx_name"])
        print(f"{k}: {int(ok.sum())} codes kept, {int((~ok).sum())} dropped by the name check")
        for _, r in c.iterrows():
            print(f"   {'keep' if r['concept_name'] and re.search(v['rx_name'], str(r['concept_name']).lower()) else 'DROP'} "
                  f"{r['vocabulary_id']} {r['concept_code']} {r['concept_name']}")
        keep.append(c.loc[ok].assign(set_key=k))
    K_ = pd.concat(keep) if keep else pd.DataFrame(columns=["concept_id", "set_key"])
    ev = pd.DataFrame(columns=["person_id", "date", "concept_id"])
    if len(K_) and len(pids):
        ev = C.q(EVENTS_BY_IDS_SQL, [C.A("ids", "INT64", K_["concept_id"].astype(int).unique().tolist()),
                                     C.A("pids", "INT64", [int(x) for x in pids])], "control events",
                 max_gib=K.RUN["max_gib"])
    ev["date"] = pd.to_datetime(ev["date"])
    ev = ev.merge(K_[["concept_id", "set_key"]], on="concept_id")
    for k in CONTROL_CODES:
        out[k] = ev.loc[ev["set_key"].eq(k), ["person_id", "date"]]
    return out, K_


def extract_kidney_labs(pids):
    """Cystatin C and urine albumin/creatinine measurements (LOINC, by name) for these persons: availability check."""
    out = {}
    for k, rx in OTHER_KIDNEY_LABS.items():
        con = C.q(LOINC_BY_NAME_SQL, [C.S("rx", "STRING", rx)], f"LOINC {k}")
        print(f"{k}: {len(con)} LOINC concepts by name:", "; ".join(con["concept_name"].astype(str).head(12)))
        m = pd.DataFrame(columns=["person_id", "date", "concept_id", "value_as_number"])
        if len(con) and len(pids):
            m = C.q(MEAS_BY_IDS_SQL, [C.A("ids", "INT64", con["concept_id"].astype(int).tolist()),
                                      C.A("pids", "INT64", [int(x) for x in pids])], f"measurements {k}",
                    max_gib=K.RUN["max_gib"])
        m["date"] = pd.to_datetime(m["date"])
        out[k] = m
    return out


def event_after(ev, G, t0col, days=None, prior_days=None):
    """First control event in (T0, T0 + days] (days None = to fu_end), censored at fu_end. prior = an event in the
    prior_days before T0 (None = any time before): those people are left out of that control analysis."""
    m = G[["person_id", t0col]].reset_index().merge(ev, on="person_id")
    dd = (m["date"] - m[t0col]).dt.days
    first = m.loc[dd > 0].groupby("index")["date"].min()
    pr = m.loc[(dd <= 0) & ((dd > -prior_days) if prior_days else True), "index"].unique()
    t_ev = R.dmap(G.index.to_series(), first)
    end = G["fu_end"] if days is None else R.row_min([G["fu_end"], G[t0col] + days * DAY])
    e = t_ev.notna() & (t_ev <= end)
    stop = t_ev.where(e, end)
    t = ((stop - G[t0col]).dt.days.clip(lower=1)) / 365.25
    return t, e.astype(int), pd.Series(G.index.isin(pr), index=G.index)


# =============================================================================
# Q-C prophylaxis
# =============================================================================
def build_proph(D, F):
    """First prophylaxis period per person in the incident-UTI cohort, starting after the index UTI."""
    P = D["prophylaxis"].copy()
    P["p_start"], P["p_end"] = pd.to_datetime(P["p_start"]), pd.to_datetime(P["p_end"])
    P = P.merge(F[["person_id", "E1", "fu_end", "death_date"]], on="person_id")
    P = P.loc[(P["p_start"] > P["E1"]) & (P["p_start"] <= pd.Timestamp(SPEC["t0_window"][1]))]
    P = P.sort_values(["person_id", "p_start", "rule"]).groupby("person_id").head(1).reset_index(drop=True)
    flow = [("persons in the incident-UTI cohort with a prophylaxis period after the index UTI", len(P))]
    P = P.loc[P["fu_end"] > P["p_start"]]
    flow.append(("alive with EHR activity after the prophylaxis start", len(P)))
    P["T0"] = P["p_start"]
    P["ref"] = P["p_start"]
    bd = R.birth_dates(D["persons"])
    P["age_t0"] = C.completed_age(R.dmap(P["person_id"], bd), P["T0"]).values.astype(float)
    P = B.add_covariates(D, P, "UTI")
    P["race_group"] = _race_group(P)
    P["hisp_origin"] = _hisp_origin(D, P)
    P["age_group"] = pd.cut(P["age_t0"], [0, 45, 65, 200], right=False, labels=["18-44", "45-64", "65+"]).astype(str)
    P["arm"] = P["agent"]
    uc = D["uti_codes"][["person_id", "date"]].merge(P[["person_id", "p_start"]].reset_index(), on="person_id")
    P["starts_at_uti"] = P.index.isin(uc.loc[(uc["date"] - uc["p_start"]).dt.days.abs() <= 7, "index"].unique())
    nx = _next_episode(D, P.assign(after=P["p_start"] + 7 * DAY), "after")
    for nm, end in (("ontx", R.row_min([P["fu_end"], P["p_end"]])),
                    ("itt12", R.row_min([P["fu_end"], P["p_start"] + 365 * DAY]))):
        e = nx.notna() & (nx <= end)
        stop = nx.where(e, end)
        P[f"t_{nm}"] = ((stop - P["T0"]).dt.days.clip(lower=1)) / 365.25
        P[f"ev_{nm}"] = e.astype(int)
    return P, flow


# =============================================================================
# Q-D kidney function
# =============================================================================
def build_kidney(D, F):
    idx = F[["person_id", "E1"]].copy()
    W = R.recurrence_in_window(D["episodes"], idx)
    K_ = F.join(W[["n_episodes_window", "q1_group"]])
    K_ = K_.loc[K_["q1_group"].isin(["recurrent", "single"])].copy()
    flow = [("incident-UTI cohort, recurrent or single UTI in the first year (intermediate left out)", len(K_))]
    K_["T0"] = K_["E1"] + 365 * DAY
    K_ = K_.loc[(K_["fu_end"] > K_["T0"]) & ~(K_["esrd_date"] <= K_["T0"])]
    flow.append(("alive with EHR activity and no ESRD at 1 year (landmark)", len(K_)))
    eg = D["egfr"]
    m = K_[["person_id", "T0"]].reset_index().merge(eg, on="person_id")
    base = m.loc[(m["date"] < m["T0"]) & (m["date"] >= m["T0"] - 730 * DAY)].sort_values(["index", "date"])
    b = base.groupby("index")["egfr"].last()
    K_["egfr_base"] = K_.index.to_series().map(b)
    nt = base.groupby("index").size()
    K_["n_egfr_tests_base"] = pd.cut(K_.index.to_series().map(nt).fillna(0), [0, 1, 2, 4, 7, 1e6], right=False,
                                     labels=["0", "1", "2-3", "4-6", "7+"]).astype(str)
    K_ = K_.loc[K_["egfr_base"].notna()]
    flow.append(("an eGFR in the 2 years before the landmark", len(K_)))
    K_["egfr_base_cat"] = pd.cut(K_["egfr_base"], [0, 30, 60, 90, 1e4], right=False,
                                 labels=["<30", "30-59", "60-89", ">=90"]).astype(str)
    K_["arm"] = np.where(K_["q1_group"].eq("recurrent"), "R", "S")
    after = m.loc[m["date"] >= m["T0"]].merge(K_[["egfr_base"]], left_on="index", right_index=True)
    # incident eGFR < 60 on 2 tests >= 90 d apart, or a CKD code, among people with baseline eGFR >= 60 and no CKD
    lt60 = after.assign(flag=after["egfr"] < 60)
    d60 = R.two_tests_apart(lt60.rename(columns={"flag": "f"})[["index", "date", "f"]].rename(columns={"index": "person_id"}), "f")
    dx = D["dx"]
    ck = dx.loc[dx["set_key"].eq("CKD"), ["person_id", "date"]].merge(K_[["person_id", "T0"]].reset_index(), on="person_id")
    ckd_dx = ck.loc[ck["date"] >= ck["T0"]].groupby("index")["date"].min()
    t_ckd = R.row_min([R.dmap(K_.index.to_series(), d60), R.dmap(K_.index.to_series(), ckd_dx)])
    dec = after.assign(f=after["egfr"] <= 0.6 * after["egfr_base"])
    d40 = R.two_tests_apart(dec[["index", "date", "f"]].rename(columns={"index": "person_id"}), "f")
    t_dec = R.dmap(K_.index.to_series(), d40)
    for nm, t in (("ckd", t_ckd), ("decline40", t_dec)):
        e = t.notna() & (t <= K_["fu_end"])
        stop = t.where(e, K_["fu_end"])
        K_[f"t_{nm}"] = ((stop - K_["T0"]).dt.days.clip(lower=1)) / 365.25
        K_[f"ev_{nm}"] = e.astype(int)
    K_["at_risk_ckd"] = K_["egfr_base"].ge(60) & ~K_["ckd_pre_e1"].astype(bool) & ~B._first_before(
        dx, K_, "T0", ["CKD"])
    # slope (ml/min/1.73 m2 per year) over [T0, T0 + egfr_years], >= 2 tests spanning >= 1 year
    w = after.loc[after["date"] <= after["T0"] + SPEC["egfr_years"] * 365 * DAY].copy()
    w["yr"] = (w["date"] - w["T0"]).dt.days / 365.25

    def slope(g):
        if len(g) < 2 or g["yr"].max() - g["yr"].min() < 1:
            return np.nan
        return float(np.polyfit(g["yr"], g["egfr"], 1)[0])
    sl = {i: slope(g) for i, g in w.groupby("index")[["yr", "egfr"]]} if len(w) else {}
    K_["egfr_slope"] = K_.index.to_series().map(pd.Series(sl, dtype=float))
    return K_, flow
