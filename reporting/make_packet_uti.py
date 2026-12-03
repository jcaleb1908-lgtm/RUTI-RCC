"""Build the STUDY-LIFECYCLE final deliverable set for the UTI study (U01) from the masked complete tables file.

    python reporting/make_packet_uti.py <COMPLETE_TABLES.txt> <out_dir> [all|1|2]

The optional third argument builds one paper's packet: 1 = UTI-ABX (who gets which antibiotic, Q-A),
2 = UTI-CER (first antibiotic vs recurrence Q-B, prophylaxis Q-C, who has a recurrence). Default: all questions.

Writes (out_dir):
  01_variable_definitions.pdf        every variable, every covariate, every model, and the full code lists
  02_demographics_socioeconomic.pdf  Table 1 one variable at a time, each with what it shows and whether it is expected
  03_cohort_flow.pdf/.png            cohort construction with the reason for each exclusion (incident UTI, Q-B, Q-C, Q-D)
  04_analysis_diagram.pdf/.png       each question -> its analyses (and why each was done) -> sensitivity and controls
  05_results_by_question.pdf         a 2-page summary first, then each question: what was asked and found, and every
                                     U01 table with a plain title, what it shows, and its method at the bottom
  06_notebook_UTI_study.ipynb        RUN_IN_WORKBENCH + F00-F03 + U01, outputs cleared
  07_IRB_record.md
  08_figure_pack/                    every figure (PNG + PDF) and CAPTIONS.md
Every number comes from the masked tables: nothing is recomputed, and figures show percentages and ratios only (the
flow figure shows the masked flow counts).
"""
import re
import sys
import textwrap
from pathlib import Path

import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from reportlab.lib.units import inch  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import CondPageBreak, KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle  # noqa: E402
from reportlab.lib import colors  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "pipeline"))
import make_packet as MP  # noqa: E402
import tables as T  # noqa: E402
import uti_narrative as N  # noqa: E402
import _config as K  # noqa: E402
import uti_study as U  # noqa: E402

STUDY = "UTI, recurrence and antibiotics in All of Us (CDR v9 C2025Q4R6)"
MP.STUDY = STUDY
PAPER = "all"
PAPER_STUDY = {"1": "UTI-ABX paper 1: who gets which antibiotic for a UTI in All of Us (CDR v9 C2025Q4R6)",
               "2": "UTI-CER paper 2: which first antibiotic leads to less UTI recurrence in All of Us (CDR v9 C2025Q4R6)"}
PAPER_Q = {"all": {"Q-A", "Q-B", "Q-C", "Recur.", "Q-D"}, "1": {"Q-A"}, "2": {"Q-B", "Q-C", "Recur."}}
LEAD_Q = {"qa": "Q-A", "qa_time": "Q-A", "qb": "Q-B", "recur": "Recur.", "qc": "Q-C", "qd": "Q-D"}


def keep(q):
    """True when question q (Q-A, Q-B, Q-C, Recur., Q-D) belongs to the paper being built."""
    return q in PAPER_Q[PAPER]


def keep_text(t):
    """For text rows tagged with a question (e.g. 'Outcome (Q-B)'): keep untagged rows and rows of this paper."""
    tags = re.findall(r"Q-[A-D]", t) + (["Recur."] if "predictors" in t else [])
    return not tags or any(keep(x) for x in tags)
p, styled_table, doc, H1, H2, SMALL, TINY, BODY = MP.p, MP.styled_table, MP.doc, MP.H1, MP.H2, MP.SMALL, MP.TINY, MP.BODY
INK, MUTED, ACCENT, ACCENT2 = MP.INK, MP.MUTED, MP.ACCENT, MP.ACCENT2
GREY = "#9ca3af"
HL = "#b45309"            # highlight colour for key numbers
H3 = MP.SS["Heading3"]
BODY9 = ParagraphStyle("body9", parent=BODY, fontSize=9, leading=11.5)
LEAD = ParagraphStyle("lead", parent=BODY, fontSize=9, leading=11.5, textColor=INK, backColor="#f1f5f9",
                      borderPadding=5, spaceBefore=4, spaceAfter=8)
FIND = ParagraphStyle("find", parent=BODY, fontSize=8.5, leading=10.5, spaceAfter=3)


def rich(text, style=SMALL):
    """Escape, then {{x}} -> bold highlighted, [b]x[/b] -> bold."""
    t = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace("{{", f'<font color="{HL}"><b>').replace("}}", "</b></font>")
    t = t.replace("[b]", "<b>").replace("[/b]", "</b>")
    return Paragraph(t, style)

VARIABLES = [
    ("UTI episode", "Building block", "31-day fixed window started by a UTI code (cystitis, pyelonephritis, unspecified "
     "UTI); qualifying when a urinary-active antibiotic starts within +/-3 d or a urine culture is within +/-7 d of "
     "the code", "condition_occurrence, observation; drug_exposure; measurement / procedure (culture)"),
    ("Index UTI (E1)", "Time zero", "First qualifying episode per person with no coded UTI episode in the 365 d "
     "before it, dated 2008-01-01 to 2023-12-31", "derived"),
    ("Eligibility", "Cohort", "Age >= 18 at E1; first EHR activity >= 365 d before E1 with an EHR visit and EHR "
     "condition and drug data in that year; no ESRD, dialysis or kidney transplant before E1; sex recorded as female "
     "or male; an antibiotic course started within +/-3 d of E1 (treated)", "person, visit_occurrence, EHR src_id"),
    ("Index antibiotic", "Exposure (Q-A)", "Course(s) started within +/-3 d of E1: nitrofurantoin, fosfomycin, "
     "TMP-SMX, fluoroquinolone, penicillin, cephalosporin, carbapenem or aztreonam, other class; two or more classes "
     "are their own group", "drug_exposure (RxNorm ingredients, systemic routes)"),
    ("Guideline group", "Outcome (Q-A)", "First-line = nitrofurantoin, fosfomycin or TMP-SMX (IDSA/ESCMID, Gupta et "
     "al. Clin Infect Dis 2011, doi:10.1093/cid/ciq257); fluoroquinolone; beta-lactam; other or several", "derived"),
    ("Uncomplicated cystitis", "Population (Q-A)", "Women 18-64, lower-tract episode, outpatient or ED, no UTI-in-"
     "pregnancy code within 30 d, no catheter, neurogenic bladder, congenital urologic anomaly, kidney transplant, "
     "stones or immunosuppression before E1. Women 65+ otherwise uncomplicated are shown separately", "derived"),
    ("Urine culture", "Outcome (Q-A)", "Culture procedure or culture lab within +/-7 d of the index episode",
     "measurement (LOINC, SNOMED), procedure_occurrence"),
    ("FDA safety communication", "Interruption (Q-A)", "2016-05-12 (fluoroquinolones not for uncomplicated UTI when "
     "other options exist); placebo date 2012-05-12", "-"),
    ("Q-B arms", "Exposure (Q-B)", "First antibiotic class for the index UTI, one class only, new users (no course of "
     "any class in the 90 d before): nitrofurantoin/fosfomycin (reference), TMP-SMX, fluoroquinolone, beta-lactam",
     "derived"),
    ("Treatment failure", "Outcome (Q-B)", "A new urinary-indicated antibiotic course or an upper-UTI code on days "
     "4-30", "derived"),
    ("Recurrence", "Outcome (Q-B, predictors)", "Next qualifying UTI episode within 12 months (primary) or over all "
     "follow-up; pyelonephritis within 12 months", "derived"),
    ("Prophylaxis period", "Exposure (Q-C)", "First prophylaxis period after E1 (RUTI-RCC P6.5 rules): "
     "nitrofurantoin (reference), trimethoprim +/- SMX, cephalexin, methenamine", "drug_exposure"),
    ("Breakthrough UTI", "Outcome (Q-C)", "Qualifying UTI episode > 7 d after the prophylaxis start, on treatment "
     "and 12 months intention to treat", "derived"),
    ("Recurrent UTI (Q-D, paper 2)", "Exposure", ">= 2 episodes in 180 d or >= 3 in 365 d in the first year; "
     "landmark at E1 + 365 d; comparator single UTI", "derived"),
    ("Kidney outcomes (Q-D)", "Outcome", "eGFR < 60 on 2 tests >= 90 d apart or CKD code (baseline eGFR >= 60, no "
     "CKD); >= 40% eGFR decline on 2 tests >= 90 d apart; 5-year eGFR slope; eGFR by CKD-EPI 2021",
     "measurement (creatinine LOINC 2160-0, 38483-4)"),
    ("Control outcomes", "Controls", "C. difficile (ICD-10 A04.7x, ICD-9 008.45) and tendon injury (M66.2-M66.9, "
     "M76.6x; 727.6x, 726.71) as positive controls; cataract as negative control. Codes resolved in the CDR and kept "
     "only when the concept name matches", "condition_occurrence, observation"),
    ("Follow-up end", "Design", "Death, last EHR activity, ESRD or 2025-01-01", "death, visit_occurrence"),
    ("Sex, age group", "Stratifier, covariate", "Sex at birth (survey; EHR when missing); age 18-44 / 45-64 / 65+ "
     "(birth year only in v9)", "survey, person"),
    ("Race and ethnicity; Hispanic origin", "Stratifier, covariate", "Basics survey; Hispanic of any race first; "
     "groups with >= 500 people shown on their own; Hispanic origin among Hispanic participants", "survey"),
    ("Income, education, insurance", "Stratifier, covariate", "Basics survey at enrollment; skip / prefer not / "
     "don't know = Not answered", "survey"),
    ("Clinical covariates", "Covariates", "Diabetes, hypertension, CKD, eGFR category, BMI category, stones, "
     "immunosuppression, penicillin allergy, resistant organism, smoking, prior UTI episodes, prior antibiotic "
     "courses, visits in the prior year, care setting, lower or upper UTI", "condition, drug, measurement, survey"),
    ("EHR site", "Stratum / fixed effect", "src_id of the last EHR visit before E1; small sites pooled in the Q-A "
     "models", "visit_occurrence_ext"),
]

SECTIONS = [
    ("Q-A. Who gets which antibiotic and a urine culture (main paper)", "qa",
     ["guide_uncomp", "abx_uncomp", "guide_all", "abx_all", "guide_uncomp65", "guide_men", "pr_nonfirst",
      "or_nonfirst", "or_nonfirst_nosite", "pr_fq_uncomp", "or_fq_uncomp", "pr_fq_all", "or_fq_all", "or_fq_hisp",
      "culture", "culture_uncomp", "pr_culture", "or_culture", "or_culture_nosite", "beers"]),
    ("Q-A. Change over time and the FDA 2016 fluoroquinolone communication", "qa_time",
     ["trend_uncomp", "trend_all", "its", "its_placebo"]),
    ("Q-B. Which first antibiotic leads to less failure and recurrence", "qb",
     ["cer_arms", "cer_rates", "cer_fail30", "cer_cif", "cer_hr", "cer_balance", "cer_controls", "cer_uncomp",
      "cer_hr_strata"]),
    ("Who has a recurrence", "recur", ["recur_strata", "recur_predictors"]),
    ("Q-C. Prophylaxis agents and breakthrough UTI", "qc", ["proph_who", "culture_recurrent", "proph_rates",
                                                           "proph_hr", "proph_balance"]),
    ("Appendix: Q-D recurrent UTI and kidney function (paper 2, parked)", "qd",
     ["kid_groups", "kid_rates", "kid_hr", "kid_hr_tested", "kid_controls", "kid_other_labs", "kid_balance",
      "kid_slope"]),
    ("Disclosure check", None, ["disclosure_check"]),
]

NICE = {"n": "n", "p": "p", "adj_pct": "Adjusted %", "pct_weighted_risk": "Weighted risk %", "CIF_pct": "12-month CIF %",
        "n_denominator": "Denominator", "events_fail30": "Failures by day 30", "events_recur12": "Recurrences (12 m)",
        "person_years_recur12": "Person-years (12 m)", "events_pyelo12": "Pyelonephritis (12 m)",
        "rate_recur12_per_100py": "Recurrence per 100 PY", "events_ontx": "Events on treatment",
        "person_years_ontx": "Person-years on treatment", "events_itt12": "Events, 12 m ITT",
        "person_years_itt12": "Person-years, 12 m ITT", "rate_ontx_per_100py": "Rate on treatment per 100 PY",
        "rate_itt12_per_100py": "Rate, 12 m ITT per 100 PY", "events": "Events", "person_years": "Person-years",
        "rate_per_1000py": "Rate per 1,000 PY", "design_terms": "Terms", "max_abs_smd_unweighted": "Max SMD before",
        "max_abs_smd_weighted": "Max SMD after", "terms_abs_smd_over_0.1_weighted": "Terms > 0.1 after",
        "worst_term_weighted": "Worst term after", "n_cohort": "Cohort", "n_with_test_2y_before": "Tested 2 y before",
        "n_with_test_after": "Tested after", "pct_before": "% before", "pct_after": "% after",
        "n_with_slope": "n with a slope", "slope_p25_p50_p75": "Slope p25 / median / p75",
        "pct_fq_before": "% fluoroquinolone before", "pct_fq_after": "% fluoroquinolone after",
        "index_year_p25_p50_p75": "Index year p25 / median / p75",
        "follow_up_years_p25_p50_p75": "Follow-up years p25 / median / p75",
        "share_index_before_enrollment": "Share of index UTIs before enrollment", "cells": "Cells",
        "stratifier": "Group", "variable": "Variable", "level": "Level", "outcome": "Outcome", "analysis": "Analysis",
        "population": "Population", "check": "Check", "control": "Control", "comparison": "Comparison", "lab": "Lab",
        "group": "Group", "arm": "Arm", "agent": "Agent", "step": "Step", "result": "Result", "method": "Method"}

CAT = {"first_line": "First-line", "fluoroquinolone": "Fluoroquinolone", "beta_lactam": "Beta-lactam",
       "other_or_several": "Other or several", "nitrofurantoin": "Nitrofurantoin", "fosfomycin": "Fosfomycin",
       "tmp_smx": "TMP-SMX", "penicillin": "Penicillin", "cephalosporin": "Cephalosporin",
       "carbapenem_or_aztreonam": "Carbapenem or aztreonam", "other_class": "Other class",
       "two_or_more_classes": "Two or more classes", "culture": "Culture done", "recurrence": "Recurrence",
       "none": "None", "trimethoprim": "Trimethoprim", "cephalexin": "Cephalexin", "methenamine": "Methenamine",
       "nitrofurantoin_fosfomycin": "Nitrofurantoin or fosfomycin", "single_uti": "Single UTI",
       "recurrent_uti": "Recurrent UTI", "flagged": "Flagged"}

ESTS = [("PR", "PR_lo", "PR_hi", "PR (95% CI)"), ("OR", "lo", "hi", "OR (95% CI)"), ("HR", "lo", "hi", "HR (95% CI)"),
        ("OR_per_year_before", "OR_per_year_before_lo", "OR_per_year_before_hi", "Trend before: OR per year (95% CI)"),
        ("OR_level_change", "OR_level_change_lo", "OR_level_change_hi", "Level change at the date: OR (95% CI)"),
        ("OR_slope_change_per_year", "OR_slope_change_per_year_lo", "OR_slope_change_per_year_hi",
         "Slope change: OR per year (95% CI)")]
LABCOLS = ["stratifier", "variable", "population", "outcome", "control", "analysis", "method", "check", "comparison",
           "lab", "group", "arm", "agent", "step", "result", "level"]


def fmt(v, col):
    s = str(v).strip()
    if s in ("", "nan"):
        return ""
    if s == "None":
        return "None" if col == "level" else ""
    if col in ("variable", "stratifier"):
        return VARNAME.get(s, s)
    if col == "level":
        return s[:-2] if re.fullmatch(r"(19|20)\d\d\.0", s) else s
    if col == "population":
        for a, b in (("race_group = ", ""), ("insurance = ", "insurance "), ("income = ", "income ")):
            s = s.replace(a, b)
        return s
    if s == "<=20" or not re.fullmatch(r"-?[\d,]*\.?\d+(e-?\d+)?", s):
        return s
    x = float(s.replace(",", ""))
    if col == "share_index_before_enrollment":
        return f"{x * 100:.1f}%"
    if col.startswith("pct") or col.endswith("_pct") or col in ("adj_pct", "CIF_pct") or "pct_" in col:
        return f"{x:.1f}"
    if col == "p":
        return "<0.001" if x < 0.001 else f"{x:.3f}"
    if re.search(r"(^|_)(HR|OR|PR|lo|hi)($|_)", col) or col.startswith(("OR_", "smd", "max_abs")):
        return f"{x:.2f}"
    if col.startswith(("n", "events", "excluded", "design_terms", "terms")) or col == "n":
        return f"{int(round(x)):,}"
    if "rate" in col or "person_years" in col:
        return f"{x:,.1f}"
    return f"{x:.3g}" if abs(x) < 1000 else f"{x:,.0f}"


def label(col):
    return NICE.get(col, col.replace("_", " ").capitalize())


def _ci(e, lo, hi):
    e, lo, hi = (str(x).strip() for x in (e, lo, hi))
    if e in ("", "nan"):
        return ""
    if lo in ("", "nan"):
        return f"{float(e):.2f}"
    return f"{float(e):.2f} ({float(lo):.2f}-{float(hi):.2f})"


def clean(df):
    """Masked table -> display table: label columns first (repeats blanked), estimates merged with their CI,
    reference rows as 1 (ref.), counts merged with their % as n (%), notes folded into the estimate cell."""
    df = df.reset_index(drop=True).copy()
    cols = list(df.columns)
    out = {}
    labs = [c for c in LABCOLS if c in cols]
    for c in labs:
        out[label(c)] = [fmt(v, c) for v in df[c]]
    note = df["note"].astype(str).str.strip().replace("nan", "") if "note" in cols else pd.Series([""] * len(df))
    used = set(labs) | {"note"}
    est_cols = []
    for e, lo, hi, name in ESTS:
        if e not in cols:
            continue
        lo_, hi_ = (lo, hi) if lo in cols else ("", "")
        vals = []
        for i, r in df.iterrows():
            nt = note[i]
            if nt == "reference":
                vals.append("1 (ref.)")
            elif nt.startswith("not shown") and str(r[e]).strip() in ("", "nan"):
                vals.append(nt)
            else:
                vals.append(_ci(r[e], r[lo_] if lo_ else "", r[hi_] if hi_ else ""))
        out[name] = vals
        est_cols.append(name)
        used |= {e, lo_, hi_}
    if est_cols:                                   # a note already shown in an estimate cell is not repeated
        note = note.where(~note.isin(["reference"]) & ~note.str.startswith("not shown"), "")
    pcts = [c for c in cols if c.startswith("pct_") and c not in ("pct_no", "pct_before", "pct_after", "pct_fq_before",
                                                                  "pct_fq_after", "pct_weighted_risk")]
    pair = len(pcts) <= 5
    for c in ["n_denominator", "n", "n_all"]:
        if c in cols:
            out[label(c)] = [fmt(v, c) for v in df[c]]
            used.add(c)
    if "adj_pct" in cols:                          # adjusted % before the ratio, as it is read first
        out = {**{k: v for k, v in out.items() if k not in est_cols}, label("adj_pct"): [fmt(v, "adj_pct") for v in df["adj_pct"]],
               **{k: out[k] for k in est_cols}}
        used.add("adj_pct")
    for c in pcts:
        k = c[4:]
        nc = "n_" + k
        name = CAT.get(k, k.replace("_", " ").capitalize())
        vals = []
        for i, r in df.iterrows():
            nv, pv = str(r.get(nc, "")).strip(), str(r[c]).strip()
            if nv == "<=20":
                vals.append("<=20")
            elif pv in ("", "nan"):
                vals.append(fmt(nv, "n") if nv not in ("", "nan") else "")
            elif pair and nv not in ("", "nan"):
                vals.append(f"{fmt(nv, 'n')} ({float(pv):.1f})")
            else:
                vals.append(f"{float(pv):.1f}")
        out[(name + " n (%)") if pair and nc in cols else (name + " %")] = vals
        used |= {c, nc}
    used |= {"pct_no", "n_no"}
    for c in cols:
        if c in used or (c.startswith("n_") and "pct_" + c[2:] in cols):
            continue
        out[label(c)] = [fmt(v, c) for v in df[c]]
    if note.str.len().gt(0).any():
        out["Note"] = list(note)
    res = pd.DataFrame(out)
    first = label(labs[0]) if labs else None
    if first and len(labs) > 1:                    # blank repeated values of the first label column
        prev = None
        for i in range(len(res)):
            v = res.at[i, first]
            res.at[i, first] = "" if v == prev else v
            prev = v
    return res, first


def table_flowables(tab):
    res, first = clean(tab["df"])
    cols = list(res.columns)
    width = 10.0 * inch
    textual = [c for c in cols if c in ("Group", "Variable", "Outcome", "Analysis", "Population", "Check", "Control",
                                         "Comparison", "Lab", "Arm", "Agent", "Step", "Result", "Method", "Level",
                                         "Note", "Worst term after")]
    small = TINY if len(cols) > 9 else SMALL
    cw = 0.062 if len(cols) > 9 else 0.07            # inches per character
    num_w, txt_w = {}, {}
    for c in cols:
        L = max([max(len(w) for w in str(c).split()) + 1] + [len(str(v)) for v in res[c]])
        if c in textual:
            txt_w[c] = min(L, 22 if c in ("Group", "Level", "Variable") else 45)
        else:
            num_w[c] = max(0.5 * inch, min(1.5 * inch, (L * cw + 0.18) * inch))
    rest = width - sum(num_w.values())
    tt = sum(txt_w.values()) or 1
    if rest < 0.9 * inch * len(txt_w):
        sc = (width - 0.9 * inch * len(txt_w)) / sum(num_w.values())
        num_w = {k: v * sc for k, v in num_w.items()}
        rest = 0.9 * inch * len(txt_w)
    widths = [num_w[c] if c in num_w else rest * txt_w[c] / tt for c in cols]
    if not txt_w:
        widths = [w * width / sum(widths) for w in widths]
    rows = [[p(c, small) for c in cols]]
    for _, r in res.iterrows():
        row = []
        for c in cols:
            v = str(r[c])
            row.append(Paragraph("<b>" + v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") + "</b>",
                                 small) if c == first and v else p(v, small))
        rows.append(row)
    return [styled_table(rows, widths, font=6.5 if len(cols) > 9 else 7)]


def tab_block(tid, tab, num):
    title, finding = N.FINDINGS.get(tid, (tab["title"], ""))
    head = [rich(f"Table {num}. {title}", H3)]
    if finding:
        head.append(rich("[b]What it shows.[/b] " + finding, FIND))
    foot = []
    if tab.get("method"):
        foot.append(p("Method: " + tab["method"], TINY))
    note = re.sub(r"code [0-9a-f]{12} \| UTI-ABX-[^|]*\| ", "", tab.get("note", ""))
    note = re.sub(r"\|? ?Definitions version.*$", "", note).strip(" |")
    if note:
        foot.append(p("Note: " + note, TINY))
    foot.append(p(f"Source: U01.{tid} ({tab['title']}).", TINY))
    return [CondPageBreak(2.0 * inch)] + head + table_flowables(tab) + [Spacer(1, 2)] + foot + [Spacer(1, 10)]


# ------------------------------------------------------------------------------------------------- 01
CODE_SETS = [("UTI_LOWER", "UTI episode: lower (cystitis)"), ("UTI_UPPER", "UTI episode: upper (pyelonephritis)"),
             ("UTI_UNSPEC", "UTI episode: site not specified (counted as lower)"),
             ("ESRD_DX", "Exclusion: ESRD, dialysis or transplant before the index"),
             ("KIDNEY_TRANSPLANT_STATUS", "Complicating factor: kidney transplant"),
             ("CATHETER_ANY", "Complicating factor: urinary catheter"),
             ("CATHETER_REPEAT", "Complicating factor: catheter codes repeated >= 90 d apart"),
             ("NEUROGENIC_BLADDER", "Complicating factor: neurogenic bladder"),
             ("CONGENITAL_URO", "Complicating factor: congenital urologic anomaly"),
             ("STONES", "Covariate and complicating factor: kidney stones"),
             ("HIV", "Covariate: immunosuppression"), ("IMMUNO_DX", "Covariate: immunosuppression"),
             ("DIABETES", "Covariate: diabetes"), ("HYPERTENSION", "Covariate: hypertension"),
             ("CKD", "Covariate (before index) and Q-D outcome (after)"), ("SMOKING_DX", "Covariate: smoking"),
             ("PCN_ALLERGY", "Covariate: penicillin allergy"), ("RESISTANT_ORG", "Covariate: resistant organism"),
             ("LONGTERM_ABX", "Prophylaxis rule (c): long-term antibiotic use"),
             ("NCO_CATARACT", "Negative control outcome (Q-B, Q-C, Q-D)")]


def _codes(v):
    return ", ".join(v) if v else "-"


def variable_definitions(out, code_hash):
    """01_variable_definitions.pdf (A-G), plus 01a (A-B: parameters and variables) and 01b (C-G: covariates,
    models, code lists) for the one-file PDF, which puts the measures document's variable table between them."""
    ab, cg = _defs_story(code_hash)
    doc(out / "01_variable_definitions.pdf", ab + [PageBreak()] + cg)
    doc(out / "01a_parameters_and_variables.pdf", _defs_story(code_hash)[0])
    doc(out / "01b_covariates_models_code_lists.pdf", _defs_story(code_hash)[1])


def _defs_story(code_hash):
    S = U.SPEC
    s = [Paragraph("Variables, models and code lists", H1), p(STUDY, BODY), p(f"Code {code_hash}.", SMALL),
         p("Authoritative sources: docs/UTI-STUDY-DEFINITIONS-2026-11-28.md, pipeline/uti_study.py (study rules) and "
           "pipeline/_config.py (code sets). The code lists below are printed from _config.py, so they are the lists "
           "the run used.", SMALL),
         Spacer(1, 6), Paragraph("A. Study parameters", H2)]
    rows = [["Parameter", "Value"]] + [[p(a), p(b)] for a, b in [
        ("Index UTI window", f"{S['t0_window'][0]} to {S['t0_window'][1]}"),
        ("Minimum age", ">= 18 at the index UTI"), ("Clean window before the index", "365 d with no qualifying UTI episode"),
        ("Observation before the index", "365 d: an EHR visit, EHR condition and EHR drug data in that year"),
        ("Treated", "an antibiotic course started within +/-3 d of the index UTI"),
        ("UTI episode", "31-day fixed window; qualifying when a urinary-active antibiotic starts within +/-3 d or a "
         "urine culture is within +/-7 d of the code"),
        ("Antibiotic course", "records of one class (systemic routes) merged when <= 7 d apart; one course per "
         "inpatient stay"),
        ("Q-B new user", "no antibiotic course of any class in the 90 d before"),
        ("Treatment failure window", "days 4-30"), ("Recurrence window", "365 d (primary) and all follow-up"),
        ("Uncomplicated cystitis", "women 18-64, lower UTI, outpatient or ED, no complicating factor"),
        ("Race group shown on its own", f">= {S['race_standalone_min']} people"),
        ("EHR site pooling (Q-A models)", f"sites < {S['site_min_n']} people pooled"),
        ("Follow-up end", "death, last EHR activity, ESRD or 2025-01-01"),
        ("Masking", "counts 1-20 shown as <= 20; an estimate only when each compared group has >= 21 events"),
        ("Version", S.get("version", "UTI-ABX-2026.11.28-v4"))]]
    s.append(styled_table(rows, [2.3 * inch, 5.2 * inch]))
    s += [Spacer(1, 8), Paragraph("B. Cohort, exposure and outcome variables", H2)]
    rows = [["Variable", "Role", "Definition", "Source (OMOP)"]]
    rows += [[p(a), p(b), p(c), p(d)] for a, b, c, d in VARIABLES if keep_text(a + " " + b)]
    s.append(styled_table(rows, [1.4 * inch, 1.0 * inch, 3.6 * inch, 1.5 * inch]))
    ab, s = s, []
    s += [Paragraph("C. Covariates (propensity score and adjustment)", H2),
          p("The Q-B propensity model uses all of these; Q-C leaves out setting, UTI type, culture and complicated "
            "(they describe the index UTI, not the prophylaxis start); Q-D adds the number of eGFR tests in the 2 "
            "years before the landmark. Q-A models use sex, age group, race and ethnicity, income, education, "
            "insurance, index year, care setting and EHR site. All are measured before the index date.", SMALL)]
    rows = [["Name in tables", "Definition"]] + [[p(a), p(b)] for a, b in N.PS_COVARIATES]
    s.append(styled_table(rows, [1.4 * inch, 6.1 * inch]))
    s += [Spacer(1, 8), Paragraph("D. Models", H2)]
    rows = [["Model", "What it is and how it was fitted", "Tables"]] + [[p(a), p(b), p(c)] for a, b, c in N.MODELS
                                                                        if keep_text(a + " " + b)]
    s.append(styled_table(rows, [1.4 * inch, 4.7 * inch, 1.4 * inch]))
    s += [PageBreak(), Paragraph("E. Diagnosis code lists (ICD-10-CM and ICD-9-CM)", H2),
          p("Each code is looked up in the CDR and mapped to its standard concepts; '*' = the code and all codes "
            "below it. The name check column is the text a resolved concept name must contain.", SMALL)]
    rows = [["Set", "Used for", "ICD-10-CM", "ICD-9-CM", "Name check"]]
    for k, use in CODE_SETS:
        v = K.DX[k]
        i9 = _codes(v.get("icd9", [])) + (f" (not {', '.join(v['icd9_exclude'])})" if v.get("icd9_exclude") else "")
        rows.append([p(k, TINY), p(use, TINY), p(_codes(v.get("icd10", [])), TINY), p(i9, TINY), p(v.get("rx", "").replace("|", " | "), TINY)])
    rows.append([p("Pregnancy", TINY), p("Complicating factor within 30 d of the index", TINY), p("O23.*, O86.2*", TINY),
                 p("-", TINY), p("-", TINY)])
    ctl = {"CDIFF": ("A04.7*", "008.45"), "TENDON": ("M66.2*-M66.9*, M76.6*", "727.6*, 726.71")}
    for k, v in U.CONTROL_CODES.items():
        a, b = ctl.get(k, (v["rx_code"], ""))
        rows.append([p(k, TINY), p("Positive control outcome (Q-B, Q-C)", TINY), p(a, TINY), p(b, TINY),
                     p(v["rx_name"].replace("|", " | "), TINY)])
    s.append(styled_table(rows, [1.3 * inch, 1.6 * inch, 2.1 * inch, 1.5 * inch, 1.0 * inch]))
    s += [Spacer(1, 8), Paragraph("F. Procedure, laboratory and drug code lists", H2)]
    rows = [["Set", "Used for", "Codes"]]
    for k, use in (("URINE_CULTURE", "Urine culture (procedure)"), ("STONE_PX", "Kidney stones (procedure)"),
                   ("DIALYSIS_PX", "ESRD exclusion"), ("TRANSPLANT_PX", "ESRD exclusion")):
        v = K.PX[k]
        rows.append([p(k, TINY), p(use, TINY), p("CPT " + _codes(v.get("cpt")) + "; ICD-10-PCS " + _codes(v.get("pcs"))
                                                 + "; ICD-9 proc " + _codes(v.get("icd9p")), TINY)])
    for k, use in (("URINE_CULTURE_LAB", "Urine culture (lab)"), ("CREATININE", "eGFR (CKD-EPI 2021)"),
                   ("HBA1C", "Diabetes (>= 6.5%)"), ("BMI", "BMI category")):
        v = K.LABS[k]
        rows.append([p(k, TINY), p(use, TINY), p("LOINC " + _codes(v.get("loinc")) + (
            "; SNOMED " + _codes(v.get("snomed")) if v.get("snomed") else ""), TINY)])
    for k, v in U.OTHER_KIDNEY_LABS.items():
        rows.append([p(k, TINY), p("Q-D other kidney markers", TINY), p("by name: " + v, TINY)])
    for k, v in K.ATC_GROUPS.items():
        rows.append([p(k, TINY), p("Covariate drugs", TINY), p("ATC " + _codes(v["atc"]), TINY)])
    s.append(styled_table(rows, [1.5 * inch, 1.6 * inch, 4.4 * inch]))
    s += [Spacer(1, 8), Paragraph("G. Antibiotic classes (RxNorm ingredients, systemic routes)", H2)]
    names = {"A": "Nitrofurantoin or fosfomycin (first-line)", "B": "TMP-SMX (first-line)", "C": "Fluoroquinolone",
             "D1": "Penicillin (beta-lactam)", "D2": "Cephalosporin (beta-lactam)",
             "D3": "Carbapenem or aztreonam (beta-lactam)", "E": "Tetracycline (other class)",
             "F": "Macrolide (other class)", "G": "Other class"}
    rows = [["Class", "Group in the tables", "Ingredients"]]
    rows += [[p(k, TINY), p(names.get(k, k), TINY), p(", ".join(v), TINY)] for k, v in K.ABX_CLASSES.items()]
    rows.append([p("Prophylaxis", TINY), p("Q-C agents", TINY), p(", ".join(K.PROPHYLAXIS_AGENTS) + " (TMP-SMX counted "
                 "under trimethoprim). Rules: (a) >= 90 d continuous coverage with gaps <= 14 d; (b) >= 3 starts in "
                 "120 d with no UTI code within +/-3 d; (c) a long-term antibiotic code with a prescription within "
                 "90 d.", TINY)])
    s.append(styled_table(rows, [0.9 * inch, 2.0 * inch, 4.6 * inch]))
    return ab, s


# ------------------------------------------------------------------------------------------------- 02
LEVEL_ORDER = {"egfr_cat": [">=90", "60-89", "30-59", "<30", "Missing"],
               "bmi_cat": ["<25", "25-29.9", "30-34.9", ">=35", "Missing"],
               "setting": ["outpatient", "emergency", "inpatient"]}


def _col_table(df, var, groups):
    d = df.loc[df["variable"].eq(var)]
    if var in LEVEL_ORDER:
        o = {v: i for i, v in enumerate(LEVEL_ORDER[var])}
        d = d.assign(_o=d["level"].map(o).fillna(99)).sort_values("_o")
    tot = {c: T.num(df.loc[df["variable"].eq("sex"), c]).sum() for c, _ in groups}
    rows = [["Level"] + [f"{nm}\n(n = {int(tot[c]):,})" for c, nm in groups]]
    for _, r in d.iterrows():
        lv = str(r["level"])
        row = [lv[0].upper() + lv[1:] if lv[:1].islower() else lv]
        for c, _ in groups:
            v = str(r[c]).strip()
            if v in ("<=20", "", "nan"):
                row.append(v if v == "<=20" else "")
            else:
                x = T.num([v])[0]
                row.append(f"{int(x):,} ({x / tot[c] * 100:.1f}%)")
        rows.append(row)
    w = [1.6 * inch] + [5.9 * inch / len(groups)] * len(groups)
    return styled_table([[p(x) for x in r] for r in rows], w, font=7.5)


def demographics(out, tabs, code_hash):
    s = [Paragraph("Demographic, socioeconomic and clinical characteristics", H1), p(STUDY, BODY),
         rich("Each table shows one variable: the number of people and the [b]column %[/b] (share of each antibiotic "
              "group with that level). Under each table: what the difference is, and whether it is expected. "
              "Masked: counts 1-20 shown as <=20 (and cells next to them hidden, also <=20), with no %.", SMALL)]
    plan = [("table1", "Part 1. All treated adults by index antibiotic group (Q-A)",
             [("n_all", "All"), ("n_first_line", "First-line"), ("n_fluoroquinolone", "Fluoroquinolone"),
              ("n_beta_lactam", "Beta-lactam"), ("n_other_or_several", "Other or several")], True),
            ("cer_table1", "Part 2. Q-B new users by first antibiotic class",
             [("n_all", "All"), ("n_nitrofurantoin_fosfomycin", "Nitrofurantoin or fosfomycin"),
              ("n_tmp_smx", "TMP-SMX"), ("n_fluoroquinolone", "Fluoroquinolone"), ("n_beta_lactam", "Beta-lactam")],
             False)]
    plan = [x for x in plan if keep("Q-A" if x[0] == "table1" else "Q-B")]
    for tid, head, groups, full in plan:
        t = tabs.get(f"U01.{tid}")
        if not t:
            continue
        df = t["df"]
        s += [PageBreak() if not full and PAPER == "all" else Spacer(1, 6),
              Paragraph(head if PAPER == "all" else head.split(". ", 1)[1], H2)]
        if full:
            s.append(rich("First-line = nitrofurantoin, fosfomycin or TMP-SMX (IDSA 2010). Fluoroquinolone and "
                          "beta-lactam are the main alternatives; other or several = another class or two classes "
                          "at once.", SMALL))
        else:
            s.append(rich("These differences are what the propensity weights remove before the arms are compared "
                          "(balance: results Table cer_balance).", SMALL))
        k = 0
        for gname, vars_ in N.DEMO_GROUPS:
            ghead = [Paragraph(f"{gname}", MP.SS["Heading3"])]
            for var in vars_:
                if not df["variable"].eq(var).any():
                    continue
                k += 1
                blk = [rich(f"[b]{'2.' if full else '2.B.'}{k} {N.DEMO_NAME.get(var, var)}[/b]", BODY9),
                       _col_table(df, var, groups)]
                if var == "age_group":
                    a = df.loc[df["variable"].str.startswith("age (")]
                    if len(a):
                        blk.append(p(f"Age, p25 / median / p75: {a['level'].iloc[0]} years (all).", TINY))
                if full and var in N.DEMO_NOTES:
                    what, exp = N.DEMO_NOTES[var]
                    blk += [rich("[b]What it shows.[/b] " + what, FIND), rich("[b]Expected?[/b] " + exp, FIND)]
                elif var in N.CER_NOTES:
                    blk.append(rich("[b]What it shows.[/b] " + N.CER_NOTES[var], FIND))
                s.append(KeepTogether(ghead + blk + [Spacer(1, 8)]))
                ghead = []
    doc(out / "02_demographics_socioeconomic.pdf", s)


# ------------------------------------------------------------------------------------------------- 03
def flow_figure(tabs, path_base):
    parts = [("Incident UTI cohort (Q-A, recurrence)", "U01.flow"), ("Q-B: first antibiotic class (new users)", "U01.cer_flow"),
             ("Q-C: prophylaxis", "U01.proph_flow"), ("Q-D: recurrent UTI and kidney function (parked)", "U01.kid_flow")]
    qof = {"U01.flow": "any", "U01.cer_flow": "Q-B", "U01.proph_flow": "Q-C", "U01.kid_flow": "Q-D"}
    parts = [(a, b) for a, b in parts if qof[b] == "any" or keep(qof[b])]
    parts = [(a, tabs[b]["df"], N.FLOW_REASONS.get(b, [])) for a, b in parts if b in tabs]
    nrow = sum(len(d) for _, d, _ in parts) + len(parts)
    fig, ax = plt.subplots(figsize=(13, 0.62 * nrow + 0.9))
    ax.set_xlim(0, 13); ax.set_ylim(0, nrow); ax.axis("off")
    ax.text(7.55, nrow - 0.15, "Why this step", fontsize=8, weight="bold", color=INK, va="center")
    y = nrow - 0.6
    for name, d, why in parts:
        ax.text(0.1, y, name, fontsize=9, weight="bold", color=INK, va="center")
        y -= 1
        for i, r in d.reset_index(drop=True).iterrows():
            st, nn, ex = str(r["step"]), str(r["n"]), str(r.get("excluded", "") or "")
            last = i == len(d) - 1
            ax.add_patch(plt.Rectangle((0.1, y - 0.34), 5.6, 0.68, fc="#dbeafe" if last else "#eef2ff", ec=ACCENT,
                                       lw=0.8))
            ax.text(0.2, y, "\n".join(textwrap.wrap(st[0].upper() + st[1:], 72)), va="center", fontsize=6.6,
                    color=INK, linespacing=1.1)
            ax.text(5.62, y, f"n = {fmt(nn, 'n')}" if nn else "n hidden", va="center", ha="right", fontsize=7.2,
                    weight="bold", color=INK)
            if ex and ex != "nan":
                ax.text(5.85, y, f"excluded\n{fmt(ex, 'n')}", va="center", fontsize=6.8, color="#b91c1c",
                        linespacing=1.05)
            if i < len(why):
                ax.text(7.55, y, "\n".join(textwrap.wrap(why[i], 92)), va="center", fontsize=6.5, color=MUTED,
                        linespacing=1.1)
            if not last:
                ax.annotate("", xy=(2.9, y - 0.36), xytext=(2.9, y - 0.64),
                            arrowprops=dict(arrowstyle="<-", color=MUTED, lw=0.7))
            y -= 1
    ax.set_title("Cohort construction: persons left after each step, persons excluded, and why (masked counts)",
                 fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{path_base}.{ext}", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- 04
AMAP = [
    ("Q-A", "Who gets which antibiotic\nand a urine culture", [
        ("Row % by stratifier: drug, guideline group, culture", "abx_all, guide_*, culture*", False),
        ("Adjusted PR and % (modified Poisson), OR (logistic), with EHR site", "pr_*, or_*", False),
        ("Same models without site: between-site share of each gap", "or_*_nosite", True),
        ("Hispanic origin model (Hispanic participants)", "or_fq_hisp", True),
        ("Beers 2023 safety checks", "beers", True),
        ("Interrupted time series at the FDA 2016 communication", "its", False),
        ("Negative control: placebo date 2012", "its_placebo", True)]),
    ("Q-B", "Which first antibiotic\nleads to less failure\nand recurrence", [
        ("IPTW risk of failure by day 30; IPTW 12-month CIF", "cer_fail30, cer_cif", False),
        ("IPTW Cox (site strata) and doubly robust: recurrence, pyelonephritis", "cer_hr", False),
        ("Lower UTI only (balance)", "cer_hr", True),
        ("Uncomplicated cystitis only", "cer_uncomp", True),
        ("Within each stratum, weights refitted", "cer_hr_strata", True),
        ("Positive (C. difficile, tendon) and negative (cataract) controls", "cer_controls", True),
        ("Covariate balance (SMD)", "cer_balance", True)]),
    ("Recur.", "Who has a\nrecurrence", [
        ("Row % with a recurrence by stratifier", "recur_strata", False),
        ("Mutually adjusted Cox, site strata", "recur_predictors", False)]),
    ("Q-C", "Prophylaxis agents\nand breakthrough UTI", [
        ("Who gets prophylaxis after recurrent UTI", "proph_who", False),
        ("IPTW Cox on treatment and 12-month ITT, doubly robust", "proph_hr", False),
        ("Periods not starting at a UTI code; cataract and C. difficile controls", "proph_hr", True),
        ("Covariate balance (SMD)", "proph_balance", True)]),
    ("Q-D", "Recurrent UTI and kidney\nfunction (paper 2, parked)", [
        ("Landmark IPTW Cox and doubly robust: eGFR < 60 or CKD; 40% decline", "kid_hr", False),
        ("Detection check: well-tested people", "kid_hr_tested", True),
        ("Negative control outcome (cataract), positive control exposure (diabetes)", "kid_controls", True),
        ("eGFR slope; other kidney markers", "kid_slope, kid_other_labs", True)]),
]


def analysis_diagram(path_base):
    amap = [x for x in AMAP if keep(x[0])]
    n = sum(len(a) for _, _, a in amap)
    fig, ax = plt.subplots(figsize=(13, 0.42 * n + 0.5 * len(amap) + 0.9))
    H = n * 1.0 + len(amap) * 0.7
    ax.axis("off"); ax.set_xlim(0, 13); ax.set_ylim(-0.3, H + 0.3)
    y = H
    for q, qlab, items in amap:
        y0 = y
        for text, tid, sens in items:
            x = 3.1 if sens else 2.6
            ax.text(x, y, text, fontsize=7.4, va="center", color=ACCENT2 if sens else ACCENT, weight="bold")
            ax.text(12.9, y, tid, fontsize=6.5, va="center", ha="right", color=MUTED)
            why = N.AMAP_WHY.get(text, "")
            if why:
                ax.text(x + 0.05, y - 0.36, "Why: " + why, fontsize=6.4, va="center", color="#475569", style="italic")
            ax.plot([2.4, x - 0.08], [y, y], color="#cbd5e1", lw=0.6)
            y -= 1
        ax.plot([2.4, 2.4], [y + 1, y0], color="#94a3b8", lw=0.8)
        ax.text(0.05, (y0 + y + 1) / 2, f"{q}\n{qlab}", fontsize=7.8, va="center", color=INK, weight="bold",
                linespacing=1.25)
        y -= 0.7
    ax.set_title("Analysis map: each question, its main analyses (blue) and sensitivity analyses and controls "
                 "(green), why each was done, and the U01 table", fontsize=9.5, loc="left", color=INK)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{path_base}.{ext}", dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- 08
def save(fig, figdir, name, captions, caption):
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(figdir / f"{name}.{ext}", dpi=200)
    plt.close(fig)
    captions.append((name, caption))


def fig_concordance(tabs, figdir, captions):
    t = tabs.get("U01.guide_uncomp")
    if not t:
        return
    d = t["df"]
    d = d.loc[~d["stratifier"].isin(["Sex", "Hispanic origin (Hispanic participants only)"])].reset_index(drop=True)
    cats = [("pct_first_line", "First-line", ACCENT), ("pct_fluoroquinolone", "Fluoroquinolone", "#D55E00"),
            ("pct_beta_lactam", "Beta-lactam", "#009E73"), ("pct_other_or_several", "Other or several", GREY)]
    lab = [f"{a}: {b}" if a != "Overall" else "Overall" for a, b in zip(d["stratifier"], d["level"])]
    fig, ax = plt.subplots(figsize=(8, 0.26 * len(d) + 1.2))
    left = np.zeros(len(d))
    for c, nm, col in cats:
        v = T.num(d[c]).fillna(0).values
        ax.barh(range(len(d)), v, left=left, color=col, label=nm, height=0.75)
        left += v
    ax.set_yticks(range(len(d))); ax.set_yticklabels(lab, fontsize=6.5); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.set_xlabel("% of treated index UTIs", fontsize=8)
    ax.legend(fontsize=7, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    save(fig, figdir, "fig3_concordance_uncomplicated", captions,
         "Index antibiotic group in uncomplicated cystitis (women 18-64, treated), overall and by stratifier. "
         "First-line = nitrofurantoin, fosfomycin or TMP-SMX. Row percentages; a hidden cell is drawn as 0 and "
         "the row then sums to less than 100%.")


def fig_trend(tabs, figdir, captions):
    t = tabs.get("U01.trend_uncomp")
    if not t:
        return
    d = t["df"]
    yr = T.num(d["level"])
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    for c, nm, col, mk, ls in (("pct_first_line", "First-line", ACCENT, "o", "-"),
                               ("pct_fluoroquinolone", "Fluoroquinolone", "#D55E00", "s", "--"),
                               ("pct_beta_lactam", "Beta-lactam", "#009E73", "^", ":")):
        ax.plot(yr, T.num(d[c]), marker=mk, ms=3.5, lw=1.4, ls=ls, color=col, label=nm)
    ax.axvline(2016.36, color=MUTED, ls="--", lw=0.8)
    ax.text(2016.2, ax.get_ylim()[1] * 0.99, "FDA 2016-05-12 ", fontsize=7, color=MUTED, va="top", ha="right")
    ax.set_xlabel("Year of the index UTI", fontsize=8); ax.set_ylabel("% of treated index UTIs", fontsize=8)
    ax.legend(fontsize=7, frameon=False); ax.tick_params(labelsize=7)
    save(fig, figdir, "fig4_trend_uncomplicated", captions,
         "Index antibiotic group by year in uncomplicated cystitis (women 18-64, treated), 2008-2023. Dashed line: "
         "FDA fluoroquinolone safety communication. Masked years have no point.")


def forest(rows, title, xlabel, path_name, figdir, captions, caption, ref=1.0):
    """rows: (group, label, est, lo, hi). Groups get a bold header row; the estimate and CI are printed at right."""
    import textwrap
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
    rows = [r for r in rows if np.isfinite(r[2])]
    if not rows:
        return
    lines, g0 = [], object()
    for g, lab, e, lo, hi in rows:
        if g != g0:
            lines.append(("h", g, None, None, None)); g0 = g
        lines.append(("r", lab, e, lo, hi))
    fig = plt.figure(figsize=(8.6, 0.24 * len(lines) + 1.3))
    ax = fig.add_axes([0.40, 0.9 / (0.24 * len(lines) + 1.3), 0.36, 1 - 1.35 / (0.24 * len(lines) + 1.3)])
    los = [r[3] for r in lines if r[0] == "r" and np.isfinite(r[3])]
    his = [r[4] for r in lines if r[0] == "r" and np.isfinite(r[4])]
    xmin, xmax = min(los + [ref]) / 1.15, max(his + [ref]) * 1.15
    for i, (k, lab, e, lo, hi) in enumerate(lines):
        if k == "h":
            ax.text(-0.02, i, "\n".join(textwrap.wrap(str(lab), 60)), transform=ax.get_yaxis_transform(),
                    ha="right", va="center", fontsize=7, weight="bold", color=INK)
            continue
        ax.text(-0.02, i, str(lab)[:70], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=6.6, color=INK)
        if np.isfinite(lo) and np.isfinite(hi):
            ax.plot([lo, hi], [i, i], color=ACCENT, lw=1.1)
        ax.plot(e, i, "s", color=ACCENT, ms=4)
        ci = f"{e:.2f} ({lo:.2f}-{hi:.2f})" if np.isfinite(lo) else f"{e:.2f}"
        ax.text(1.03, i, ci, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=6.6, color=INK)
    ax.axvline(ref, color=MUTED, lw=0.8, ls="--")
    ax.set_ylim(len(lines) - 0.5, -0.8); ax.set_yticks([])
    ax.set_xscale("log"); ax.set_xlim(xmin, xmax)
    cand = [0.1, 0.2, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4, 5, 10]
    tk = [t for t in cand if xmin <= t <= xmax]
    if len(tk) > 6:
        tk = [t for t in tk if t in (0.1, 0.25, 0.5, 1, 2, 4, 10, 0.75, 1.5) ] or tk
    ax.xaxis.set_major_locator(FixedLocator(tk)); ax.xaxis.set_major_formatter(FixedFormatter([f"{t:g}" for t in tk]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlabel(xlabel, fontsize=8); ax.tick_params(axis="x", labelsize=7)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.text(1.03, -0.8, "Estimate (95% CI)", transform=ax.get_yaxis_transform(), ha="left", va="center",
            fontsize=6.8, weight="bold", color=INK)
    fig.suptitle(title, fontsize=9.5, x=0.02, ha="left", color=INK)
    for ext in ("png", "pdf"):
        fig.savefig(figdir / f"{path_name}.{ext}", dpi=200)
    plt.close(fig)
    captions.append((path_name, caption))


VARNAME = {"sex": "Sex", "age_group": "Age group", "race_group": "Race and ethnicity", "income": "Income",
           "education": "Education", "insurance": "Insurance", "ep_type": "UTI type", "setting": "Setting",
           "hisp_group": "Hispanic origin", "hisp_origin": "Hispanic origin"}


def model_rows(df, est, lo, hi, groupcols, labcols):
    """Rows for forest(); a group's reference level (note == 'reference') is named in its header."""
    refs = {}
    for _, r in df.iterrows():
        if str(r.get("note", "")).strip() == "reference":
            refs[tuple(str(r[c]) for c in groupcols)] = " / ".join(str(r[c]) for c in labcols)
    out = []
    for _, r in df.iterrows():
        if str(r.get("note", "")).strip() == "reference":
            continue
        e, a, b = (T.num([r.get(est)])[0], T.num([r.get(lo)])[0], T.num([r.get(hi)])[0])
        key = tuple(str(r[c]) for c in groupcols)
        g = ": ".join(VARNAME.get(k, k) for k in key) + (f" (ref. {refs[key]})" if key in refs else "")
        out.append((g, " / ".join(str(r[c]) for c in labcols), e, a, b))
    return out


def figures(tabs, figdir, captions):
    if keep("Q-A"):
        fig_concordance(tabs, figdir, captions)
        fig_trend(tabs, figdir, captions)
    t = tabs.get("U01.pr_nonfirst") if keep("Q-A") else None
    if t:
        forest(model_rows(t["df"], "PR", "PR_lo", "PR_hi", ["variable"], ["level"]),
               "Non-first-line antibiotic, uncomplicated cystitis", "Adjusted prevalence ratio (95% CI)",
               "fig5_forest_nonfirstline", figdir, captions,
               "Adjusted prevalence ratios of a non-first-line antibiotic (fluoroquinolone or beta-lactam) in "
               "uncomplicated cystitis, women 18-64. Modified Poisson, mutually adjusted, with EHR site. Reference "
               "levels omitted.")
    t = tabs.get("U01.cer_hr") if keep("Q-B") else None
    if t:
        d = t["df"]
        d = d.loc[d["outcome"].str.contains("12 months")]
        forest(model_rows(d, "HR", "lo", "hi", ["outcome", "method"], ["comparison"]),
               "First antibiotic class vs nitrofurantoin/fosfomycin", "Hazard ratio (95% CI)", "fig6_forest_qb",
               figdir, captions, "Q-B hazard ratios vs nitrofurantoin/fosfomycin: IPTW Cox with site strata and "
               "robust SE, doubly robust, and lower-UTI-only versions.")
    t = tabs.get("U01.recur_predictors") if keep("Recur.") else None
    if t:
        forest(model_rows(t["df"], "HR", "lo", "hi", ["variable"], ["level"]), "Recurrence within 12 months",
               "Adjusted hazard ratio (95% CI)", "fig7_forest_recurrence", figdir, captions,
               "Mutually adjusted hazard ratios for recurrence within 12 months of the index UTI (Cox, site "
               "strata, robust SE). Each group header names its reference level.")
    t = tabs.get("U01.proph_hr") if keep("Q-C") else None
    if t:
        forest(model_rows(t["df"], "HR", "lo", "hi", ["analysis"], ["comparison"]), "Prophylaxis vs nitrofurantoin",
               "Hazard ratio (95% CI)", "fig8_forest_prophylaxis", figdir, captions,
               "Q-C breakthrough UTI hazard ratios vs nitrofurantoin prophylaxis (IPTW Cox), with doubly robust, "
               "restricted and control-outcome rows.")


# ------------------------------------------------------------------------------------------------- 05
def _summary_q(q):
    return "Recur." if q.startswith("Who has") else q[:3]


def summary_story():
    intro = ("Adults in All of Us treated for a first UTI in a year, 2008-2023: [b]38,772 people[/b], median "
             "follow-up 6.6 years. ")
    if PAPER == "2":
        intro += ("Paper 2 compares first antibiotics in [b]24,302 new users[/b] of one class and prophylaxis agents "
                  "in [b]4,014 people[/b]. ")
    s = [Paragraph("Summary of findings", H1),
         rich(intro + "For each question: what was done, what was found (key numbers in {{colour}}), and what it "
              "means. The tables behind each line follow, by question.", BODY9),
         Spacer(1, 4)]
    summ = [r for r in N.SUMMARY if keep(_summary_q(r[0]))]
    rows = [[p("Question", SMALL), p("What was done", SMALL), p("What we found", SMALL), p("What it means", SMALL)]]
    for q, how, found, means in summ:
        rows.append([rich(f"[b]{q}[/b]", SMALL), rich(how, TINY), rich(found, SMALL), rich(means, SMALL)])
    t = Table(rows, colWidths=[1.55 * inch, 2.1 * inch, 4.15 * inch, 2.2 * inch], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2ff")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for r in range(1, len(rows)):
        if summ[r - 1][0].startswith("Q-A" if PAPER != "2" else "Q-B"):
            st.append(("BACKGROUND", (0, r), (0, r), colors.HexColor("#fff7ed")))
    t.setStyle(TableStyle(st))
    s += [t, Spacer(1, 4), p(N.SUMMARY_FOOT, TINY)]
    return s


# Figures shown inside their question's results section (the cohort flow and analysis map are methods figures).
SECTION_FIGS = {"qa": ["fig3_concordance_uncomplicated", "fig5_forest_nonfirstline"], "qa_time": ["fig4_trend_uncomplicated"],
                "qb": ["fig6_forest_qb"], "recur": ["fig7_forest_recurrence"], "qc": ["fig8_forest_prophylaxis"]}
FIG_START = 4   # figures 1-3 are the code workflow, analysis map and cohort flow (methods and cohort chapters)


def figure_flowables(png, num, caption):
    from reportlab.platypus import Image
    img = Image(str(png))
    w = 9.6 * inch
    h = img.imageHeight * w / img.imageWidth
    if h > 6.2 * inch:
        h = 6.2 * inch
        w = img.imageWidth * h / img.imageHeight
    img.drawWidth, img.drawHeight = w, h
    return [CondPageBreak(h + 0.9 * inch), rich(f"[b]Figure {num}.[/b] " + caption, FIND), Spacer(1, 4), img,
            Spacer(1, 12)]


def how_to_read(code_hash):
    return (f"Code {code_hash}. Each table has a number, a plain title and one "
            "sentence on what it shows; the method and the U01 table name are at the bottom. Estimates are given as "
            "the ratio and its 95% confidence interval, e.g. 1.10 (1.03-1.19); 1 (ref.) marks the reference level. "
            "'n (%)' cells give the number and the row percentage. Masked: counts 1-20 are shown as <=20, cells next "
            "to them are hidden, and a ratio, risk or CIF is shown only when each compared group has >= 21 events.")


def results(out, tabs, code_hash, captions=None):
    """05_results_by_question.pdf (whole), plus the pieces the one-file PDF orders: 05_summary.pdf,
    05_section_<key>.pdf (each question's tables, then its figures), 05_sections.txt and 05_how_to_read.txt."""
    cap = dict(captions or [])
    figdir = out / "08_figure_pack"
    doc(out / "05_summary.pdf", summary_story(), land=True)
    (out / "05_how_to_read.txt").write_text(how_to_read(code_hash))
    s = summary_story() + [PageBreak(), Paragraph("How to read the tables", H2), p(how_to_read(code_hash), BODY9)]
    qn, fn, order = 0, FIG_START, []
    for sec, lead, tids in SECTIONS:
        if lead and not keep(LEAD_Q[lead]):
            continue
        have = [t for t in tids if f"U01.{t}" in tabs]
        if not have:
            continue
        qn += 1
        figs = [f for f in SECTION_FIGS.get(lead, []) if f in cap and (figdir / f"{f}.png").exists()]

        def part(qn=qn, sec=sec, lead=lead, have=have, figs=figs, fn=fn):   # fresh flowables for each document
            out_ = [Paragraph(f"{qn}. {sec}", H2)]
            if lead:
                out_.append(rich(N.QUESTION_LEAD[lead], LEAD))
            for i, t in enumerate(have, 1):
                out_ += tab_block(t, tabs[f"U01.{t}"], f"{qn}.{i}")
            for k, f in enumerate(figs):
                out_ += figure_flowables(figdir / f"{f}.png", fn + k, cap[f])
            return out_
        key = lead or "disclosure"
        doc(out / f"05_section_{key}.pdf", part(), land=True)
        order.append(f"{key}\t{qn}. {sec}")
        s += [PageBreak() if qn > 1 else Spacer(1, 10)] + part()
        fn += len(figs)
    (out / "05_sections.txt").write_text("\n".join(order) + "\n")
    doc(out / "05_results_by_question.pdf", s, land=True)


def notebook(out):
    import nbformat as nbf
    nb = nbf.v4.new_notebook()
    nb.cells.append(nbf.v4.new_markdown_cell(f"# {STUDY}\nStaged pipeline, outputs cleared. Run "
                                             "`RUN_IN_WORKBENCH.py` as one cell (STAGE 'uti'), or each stage in order. "
                                             "Participant-level data never leave the Workbench."))
    nb.cells.append(nbf.v4.new_code_cell((ROOT / "pipeline" / "RUN_IN_WORKBENCH.py").read_text()))
    for f in ["F00_setup", "F01_inventory", "F02_extract", "F03_phenotypes", "U01_uti_study"]:
        nb.cells.append(nbf.v4.new_markdown_cell(f"## {f}"))
        nb.cells.append(nbf.v4.new_code_cell((ROOT / "pipeline" / f"{f}.py").read_text()))
    nbf.write(nb, str(out / "06_notebook_UTI_study.ipynb"))


def irb(out):
    (out / "07_IRB_record.md").write_text(
        f"# IRB record: {STUDY} (RUTI-RCC workspace)\n\n"
        "| Field | Value |\n|---|---|\n"
        "| IRB of record | All of Us Research Program central IRB covers Researcher Workbench use; local "
        "determination: to be confirmed by Jonathan |\n"
        "| Local IRB number | PENDING |\n| Determination / approval date | PENDING |\n"
        "| Data tier | Controlled Tier, CDR v9 C2025Q4R6 |\n| DUCC | Signed by every workspace member |\n\n"
        "The IRB bundle stays local (STUDY-LIFECYCLE stage 5). No participant data in this packet.\n")


def main(all_tables, out_dir, paper="all"):
    global PAPER, STUDY
    PAPER = str(paper)
    STUDY = PAPER_STUDY.get(PAPER, STUDY)
    MP.STUDY = STUDY
    MP.PAGE_NUMBERS = False
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    figdir = out / "08_figure_pack"; figdir.mkdir(exist_ok=True)
    txt = Path(all_tables).read_text()
    u = txt.rfind("\n--- U01.flow ")
    tmp = out / ".u01_tables.txt"
    tmp.write_text(txt[u:] if u >= 0 else txt)
    tabs = T.read_all(tmp)
    tmp.unlink()
    code_hash = ", ".join(sorted(set(re.findall(r"code ([0-9a-f]{12}) \| UTI-ABX", txt[u:] if u >= 0 else txt))))
    captions = []
    variable_definitions(out, code_hash)
    demographics(out, tabs, code_hash)
    flow_figure(tabs, out / "03_cohort_flow")
    analysis_diagram(out / "04_analysis_diagram")
    for src, name, cap in (("03_cohort_flow", "fig1_cohort_flow", "Cohort construction for the incident-UTI cohort, "
                            "Q-B and Q-C (as they apply to this packet): persons remaining after each step and persons excluded (masked)."),
                           ("04_analysis_diagram", "fig2_analysis_map", "Analysis map: each question, its main "
                            "analyses, its sensitivity analyses and controls, and the U01 table that holds it.")):
        for ext in ("png", "pdf"):
            (figdir / f"{name}.{ext}").write_bytes((out / f"{src}.{ext}").read_bytes())
        captions.append((name, cap))
    figures(tabs, figdir, captions)
    results(out, tabs, code_hash, captions)
    notebook(out)
    irb(out)
    (figdir / "CAPTIONS.md").write_text("# Figure pack: names and captions\n\n"
                                        + "\n".join(f"- **{a}**: {b}" for a, b in captions) + "\n")
    print("packet written to", out, "| U01 tables:", len(tabs), "| figures:", len(captions))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "all")
