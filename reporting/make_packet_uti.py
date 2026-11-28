"""Build the STUDY-LIFECYCLE final deliverable set for the UTI study (U01) from the masked complete tables file.

    python reporting/make_packet_uti.py <COMPLETE_TABLES.txt> <out_dir>

Writes (out_dir):
  01_variable_definitions.pdf        cohort, exposure, outcome and covariate definitions; control and lab code rules
  02_demographics_socioeconomic.pdf  Table 1 by index antibiotic group and by first antibiotic class (masked)
  03_cohort_flow.pdf/.png            incident-UTI cohort construction, plus the Q-B and Q-C cohort steps
  04_analysis_diagram.pdf/.png       each question -> its analyses -> sensitivity analyses and controls
  05_results_by_question.pdf         every U01 table, grouped by question, each with its Method and footnote
  06_notebook_UTI_study.ipynb        RUN_IN_WORKBENCH + F00-F03 + U01, outputs cleared
  07_IRB_record.md
  08_figure_pack/                    every figure (PNG + PDF) and CAPTIONS.md
Every number comes from the masked tables: nothing is recomputed, and figures show percentages and ratios only (the
flow figure shows the masked flow counts).
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from reportlab.lib.units import inch  # noqa: E402
from reportlab.platypus import CondPageBreak, PageBreak, Paragraph, Spacer  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "pipeline"))
import make_packet as MP  # noqa: E402
import tables as T  # noqa: E402

STUDY = "UTI, recurrence and antibiotics in All of Us (CDR v9 C2025Q4R6)"
MP.STUDY = STUDY
p, styled_table, doc, H1, H2, SMALL, TINY, BODY = MP.p, MP.styled_table, MP.doc, MP.H1, MP.H2, MP.SMALL, MP.TINY, MP.BODY
INK, MUTED, ACCENT, ACCENT2 = MP.INK, MP.MUTED, MP.ACCENT, MP.ACCENT2
GREY = "#9ca3af"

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
    ("Q-A. Who gets which antibiotic and a urine culture (main paper)",
     ["guide_all", "abx_all", "guide_uncomp", "abx_uncomp", "guide_uncomp65", "guide_men", "culture",
      "culture_uncomp", "pr_nonfirst", "or_nonfirst", "or_nonfirst_nosite", "pr_fq_uncomp", "or_fq_uncomp",
      "pr_fq_all", "or_fq_all", "pr_culture", "or_culture", "or_culture_nosite", "or_fq_hisp", "beers"]),
    ("Q-A. Change over time and the FDA 2016 fluoroquinolone communication",
     ["trend_all", "trend_uncomp", "its", "its_placebo"]),
    ("Q-B. Which first antibiotic leads to less failure and recurrence",
     ["cer_arms", "cer_rates", "cer_fail30", "cer_cif", "cer_hr", "cer_balance", "cer_controls", "cer_uncomp",
      "cer_hr_strata"]),
    ("Who has a recurrence", ["recur_strata", "recur_predictors"]),
    ("Q-C. Prophylaxis agents and breakthrough UTI", ["proph_who", "culture_recurrent", "proph_rates", "proph_hr",
                                                      "proph_balance"]),
    ("Appendix: Q-D recurrent UTI and kidney function (paper 2, parked)",
     ["kid_groups", "kid_rates", "kid_hr", "kid_hr_tested", "kid_controls", "kid_other_labs", "kid_balance",
      "kid_slope"]),
    ("Disclosure check", ["disclosure_check"]),
]

NICE = {"n": "n", "HR": "HR", "OR": "OR", "PR": "PR", "lo": "95% CI low", "hi": "95% CI high", "p": "p",
        "PR_lo": "95% CI low", "PR_hi": "95% CI high", "adj_pct": "adjusted %"}


def fmt(v, col):
    s = str(v).strip()
    if s in ("", "nan"):
        return ""
    if s == "None":
        return "None" if col == "level" else ""
    if col in ("variable", "stratifier"):
        return VARNAME.get(s, s)
    if s == "<=20" or not re.fullmatch(r"-?[\d,]*\.?\d+(e-?\d+)?", s):
        return s
    x = float(s.replace(",", ""))
    if col.startswith("pct") or col.endswith("_pct") or col in ("adj_pct", "CIF_pct") or "pct_" in col:
        return f"{x:.1f}"
    if col == "p":
        return "<0.001" if x < 0.001 else f"{x:.3f}"
    if re.search(r"(^|_)(HR|OR|PR|lo|hi)($|_)", col) or col.startswith(("OR_", "smd", "max_abs")):
        return f"{x:.2f}"
    if col.startswith(("n", "events", "excluded")) or col == "n":
        return f"{int(round(x)):,}"
    if "rate" in col or "person_years" in col:
        return f"{x:,.1f}"
    return f"{x:.3g}" if abs(x) < 1000 else f"{x:,.0f}"


def label(col):
    if col in NICE:
        return NICE[col]
    c = col.replace("pct_", "% ").replace("n_", "n ").replace("_", " ")
    return c


def table_flowables(tab, max_cols=13):
    df = tab["df"].copy()
    cols = list(df.columns)
    if len(cols) > max_cols:                      # very wide tables: drop the count columns, keep n and percentages
        keep = [c for c in cols if not c.startswith("n_")]
        if len(keep) >= 3:
            cols = keep
    df = df[cols]
    width = 10.0 * inch
    first = [c for c in cols if c in ("stratifier", "variable", "outcome", "analysis", "population", "check",
                                      "control", "comparison", "lab", "group", "arm", "agent", "step", "result")]
    w_lab = 1.9 * inch if first else 0
    rest = len(cols) - len(first)
    widths = [w_lab if c in first else (width - w_lab * len(first)) / max(rest, 1) for c in cols]
    small = TINY if len(cols) > 9 else SMALL
    rows = [[p(label(c), small) for c in cols]]
    for _, r in df.iterrows():
        rows.append([p(fmt(r[c], c), small) for c in cols])
    out = [styled_table(rows, widths, font=6.5 if len(cols) > 9 else 7)]
    if len(cols) < len(tab["df"].columns):
        out.append(p("Count columns are in the tables file; this page shows n and row percentages.", TINY))
    return out


def tab_block(tid, tab):
    head = [Paragraph(f"U01.{tid}: {tab['title']}", MP.SS["Heading3"])]
    if tab.get("method"):
        head.append(p("Method: " + tab["method"], SMALL))
    body = table_flowables(tab)
    foot = []
    note = re.sub(r"code [0-9a-f]{12} \| ", "", tab.get("note", ""))
    if note:
        foot.append(p("Note: " + note, TINY))
    return [CondPageBreak(2.2 * inch)] + head + body + foot + [Spacer(1, 8)]


# ------------------------------------------------------------------------------------------------- 01
def variable_definitions(out, code_hash):
    s = [Paragraph("Variable definitions", H1), p(STUDY, BODY), p(f"Code {code_hash}.", SMALL), Spacer(1, 6),
         p("Definitions follow docs/UTI-STUDY-DEFINITIONS-2026-11-28.md and pipeline/uti_study.py, which are "
           "authoritative. Every estimate is exploratory (no prespecified protocol for this redesign yet).", SMALL)]
    rows = [["Variable", "Role", "Definition", "Source (OMOP)"]]
    rows += [[p(a), p(b), p(c), p(d)] for a, b, c, d in VARIABLES]
    s.append(styled_table(rows, [1.4 * inch, 1.0 * inch, 3.6 * inch, 1.5 * inch]))
    doc(out / "01_variable_definitions.pdf", s)


# ------------------------------------------------------------------------------------------------- 02
def demographics(out, tabs, code_hash):
    s = [Paragraph("Demographics and socioeconomic characteristics", H1), p(STUDY, BODY),
         p("Masked: counts 1-20 shown as <=20, with complementary cells hidden (also shown as <=20).", SMALL)]
    for tid in ("table1", "cer_table1"):
        t = tabs.get(f"U01.{tid}")
        if t:
            s += tab_block(tid, t)
    doc(out / "02_demographics_socioeconomic.pdf", s, land=True)


# ------------------------------------------------------------------------------------------------- 03
def flow_figure(tabs, path_base):
    parts = [("Incident UTI cohort", "U01.flow"), ("Q-B: first antibiotic class (new users)", "U01.cer_flow"),
             ("Q-C: prophylaxis", "U01.proph_flow")]
    parts = [(a, tabs[b]["df"]) for a, b in parts if b in tabs]
    nrow = sum(len(d) for _, d in parts) + len(parts)
    fig, ax = plt.subplots(figsize=(9.5, 0.55 * nrow + 0.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, nrow); ax.axis("off")
    y = nrow - 0.5
    for name, d in parts:
        ax.text(0.2, y, name, fontsize=9, weight="bold", color=INK, va="center")
        y -= 1
        for i, r in d.reset_index(drop=True).iterrows():
            st, nn, ex = str(r["step"]), str(r["n"]), str(r.get("excluded", "") or "")
            last = i == len(d) - 1
            ax.add_patch(plt.Rectangle((0.2, y - 0.3), 6.4, 0.6, fc="#dbeafe" if last else "#eef2ff", ec=ACCENT,
                                       lw=0.8))
            ax.text(0.32, y, "\n".join(__import__("textwrap").wrap(st[0].upper() + st[1:], 88)), va="center", fontsize=6.6, color=INK, linespacing=1.1)
            ax.text(6.5, y, f"n = {fmt(nn, 'n')}" if nn else "n hidden", va="center", ha="right", fontsize=7.2,
                    weight="bold", color=INK)
            if ex and ex != "nan":
                ax.text(6.8, y, f"excluded {fmt(ex, 'n')}", va="center", fontsize=7, color=MUTED)
            if not last:
                ax.annotate("", xy=(3.2, y - 0.32), xytext=(3.2, y - 0.68),
                            arrowprops=dict(arrowstyle="<-", color=MUTED, lw=0.7))
            y -= 1
    ax.set_title("Cohort construction (masked counts)", fontsize=10, color=INK, loc="left")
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
    n = sum(len(a) for _, _, a in AMAP) + len(AMAP)
    fig, ax = plt.subplots(figsize=(12, 0.36 * n + 1.2))
    ax.axis("off"); ax.set_xlim(0, 12); ax.set_ylim(-0.5, n + 0.5)
    y = n
    for q, qlab, items in AMAP:
        y0 = y
        for text, tid, sens in items:
            x = 3.9 if sens else 3.2
            ax.text(x, y, text, fontsize=7, va="center", color=ACCENT2 if sens else ACCENT)
            ax.text(11.9, y, tid, fontsize=6.5, va="center", ha="right", color=MUTED)
            ax.plot([3.0, x - 0.08], [y, y], color="#cbd5e1", lw=0.6)
            y -= 1
        ax.plot([3.0, 3.0], [y + 1, y0], color="#94a3b8", lw=0.8)
        ax.text(0.1, (y0 + y + 1) / 2, f"{q}\n{qlab}", fontsize=7.5, va="center", color=INK, weight="bold",
                linespacing=1.25)
        y -= 1
    ax.set_title("Analysis map: each question, its main analyses (blue) and sensitivity analyses and controls "
                 "(green), and the U01 table", fontsize=9, loc="left", color=INK)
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
           "hisp_group": "Hispanic origin"}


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
    fig_concordance(tabs, figdir, captions)
    fig_trend(tabs, figdir, captions)
    t = tabs.get("U01.pr_nonfirst")
    if t:
        forest(model_rows(t["df"], "PR", "PR_lo", "PR_hi", ["variable"], ["level"]),
               "Non-first-line antibiotic, uncomplicated cystitis", "Adjusted prevalence ratio (95% CI)",
               "fig5_forest_nonfirstline", figdir, captions,
               "Adjusted prevalence ratios of a non-first-line antibiotic (fluoroquinolone or beta-lactam) in "
               "uncomplicated cystitis, women 18-64. Modified Poisson, mutually adjusted, with EHR site. Reference "
               "levels omitted.")
    t = tabs.get("U01.cer_hr")
    if t:
        d = t["df"]
        d = d.loc[d["outcome"].str.contains("12 months")]
        forest(model_rows(d, "HR", "lo", "hi", ["outcome", "method"], ["comparison"]),
               "First antibiotic class vs nitrofurantoin/fosfomycin", "Hazard ratio (95% CI)", "fig6_forest_qb",
               figdir, captions, "Q-B hazard ratios vs nitrofurantoin/fosfomycin: IPTW Cox with site strata and "
               "robust SE, doubly robust, and lower-UTI-only versions.")
    t = tabs.get("U01.recur_predictors")
    if t:
        forest(model_rows(t["df"], "HR", "lo", "hi", ["variable"], ["level"]), "Recurrence within 12 months",
               "Adjusted hazard ratio (95% CI)", "fig7_forest_recurrence", figdir, captions,
               "Mutually adjusted hazard ratios for recurrence within 12 months of the index UTI (Cox, site "
               "strata, robust SE). Each group header names its reference level.")
    t = tabs.get("U01.proph_hr")
    if t:
        forest(model_rows(t["df"], "HR", "lo", "hi", ["analysis"], ["comparison"]), "Prophylaxis vs nitrofurantoin",
               "Hazard ratio (95% CI)", "fig8_forest_prophylaxis", figdir, captions,
               "Q-C breakthrough UTI hazard ratios vs nitrofurantoin prophylaxis (IPTW Cox), with doubly robust, "
               "restricted and control-outcome rows.")


# ------------------------------------------------------------------------------------------------- 05
def results(out, tabs, code_hash):
    s = [Paragraph("Results by question", H1), p(STUDY, BODY),
         p(f"Code {code_hash}. Every estimate is exploratory. Masked: counts 1-20 shown as <=20, complementary "
           "cells hidden; an HR, OR, PR, risk or CIF is shown only when each compared group has >= 21 events.",
           SMALL)]
    for sec, tids in SECTIONS:
        have = [t for t in tids if f"U01.{t}" in tabs]
        if not have:
            continue
        s += [PageBreak(), Paragraph(sec, H2)]
        for t in have:
            s += tab_block(t, tabs[f"U01.{t}"])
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
        "# IRB record: UTI, recurrence and antibiotics (RUTI-RCC workspace)\n\n"
        "| Field | Value |\n|---|---|\n"
        "| IRB of record | All of Us Research Program central IRB covers Researcher Workbench use; local "
        "determination: to be confirmed by Jonathan |\n"
        "| Local IRB number | PENDING |\n| Determination / approval date | PENDING |\n"
        "| Data tier | Controlled Tier, CDR v9 C2025Q4R6 |\n| DUCC | Signed by every workspace member |\n\n"
        "The IRB bundle stays local (STUDY-LIFECYCLE stage 5). No participant data in this packet.\n")


def main(all_tables, out_dir):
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
                            "Q-B and Q-C: persons remaining after each step and persons excluded (masked)."),
                           ("04_analysis_diagram", "fig2_analysis_map", "Analysis map: each question, its main "
                            "analyses, its sensitivity analyses and controls, and the U01 table that holds it.")):
        for ext in ("png", "pdf"):
            (figdir / f"{name}.{ext}").write_bytes((out / f"{src}.{ext}").read_bytes())
        captions.append((name, cap))
    figures(tabs, figdir, captions)
    results(out, tabs, code_hash)
    notebook(out)
    irb(out)
    (figdir / "CAPTIONS.md").write_text("# Figure pack: names and captions\n\n"
                                        + "\n".join(f"- **{a}**: {b}" for a, b in captions) + "\n")
    print("packet written to", out, "| U01 tables:", len(tabs), "| figures:", len(captions))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
