"""Reviewer notebook: the complete code of the U01 v4 run, runnable in an All of Us workspace, with a table-by-table
comparison against the published (masked) tables.

    python reporting/make_review_notebook.py workbench_outputs/2026-11-28_U01v4_complete_output.txt <out.ipynb>

The notebook writes every pipeline file of this code version (one %%writefile cell per file), checks each file's
SHA-256 and the code fingerprint that every table footer prints (269ef38612d7), runs F00-F03 and U01 with the same
runner as the published run (STAGE "uti_full", nothing deleted), saves the masked tables file, and compares it with
the published U01 and F00-F03 tables, which it carries as text. The builder refuses to run if pipeline/ is no longer
the version that produced the published tables.
"""
import hashlib
import re
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "pipeline"
CODE = "269ef38612d7"
COMMIT = "1215aa7"
STATE_CODE = "ac8c5cb5ff51"
HOME_DIR = "UTI_review"                       # code folder: ~/UTI_review/pipeline
OUT_NAME = "REVIEW_TABLES_U01v4.txt"           # the masked tables file the reviewer copies out
PDF_NAME = "UTI-PROGRAM-Complete-tables-U01v4-run.pdf"

RUN_FILES = [  # (file, role), in the order a reader meets them
    ("aou_core.py", "Shared library: BigQuery access, run folder and saved state, masking of every table (counts 1-20 "
                    "shown as <=20, complementary cells hidden), table printing."),
    ("_config.py", "Single source of truth for definitions: code sets (ICD-9-CM, ICD-10-CM, CPT, RxNorm, LOINC, "
                   "SNOMED), windows, survey items and settings."),
    ("rutirc.py", "Code-list resolution, SQL and phenotype algorithms: UTI episodes, antibiotic courses, prophylaxis, "
                  "eGFR, kidney outcomes."),
    ("analysis.py", "Estimation tools: weighted Cox with robust SE, IPTW, balance, Aalen-Johansen, multiple "
                    "imputation."),
    ("cohort.py", "Cohort-builder helpers that uti_study.py uses."),
    ("outcomes.py", "Shared outcome-model helpers that uti_study.py and U01 use."),
    ("uti_study.py", "UTI study definitions and models: incident-UTI cohort, guideline groups, prevalence ratios, "
                     "Q-B, Q-C, recurrence and Q-D."),
    ("F00_setup.py", "Cell F00: resolves every code set inside the CDR and prints the name checks."),
    ("F01_inventory.py", "Cell F01: whole-CDR data checks (birth dates, EHR sites, drug records, survey items)."),
    ("F02_extract.py", "Cell F02: extracts diagnoses, procedures, drugs, visits, labs, person, death and survey data "
                       "for candidate persons and saves them inside the run folder."),
    ("F03_phenotypes.py", "Cell F03: builds UTI episodes, antibiotic courses, prophylaxis periods, eGFR and kidney "
                          "outcomes and saves them inside the run folder."),
    ("U01_uti_study.py", "Cell U01: builds the incident-UTI cohort and writes every table of both projects."),
    ("RUN_IN_WORKBENCH.py", "Runner: settings, code fingerprint, and the cells in order."),
]
NOT_RUN = ["F04_cohorts.py", "F05_main.py", "F06_timevarying.py", "F07_missing.py", "F08_modification.py",
           "F09_sensitivity.py", "F10_results.py"]


def fingerprint():
    names = sorted(x.name for x in P.glob("*.py") if not x.name.startswith("test_"))
    return hashlib.sha256(b"".join((P / f).read_bytes() for f in names)).hexdigest()[:12], names


def md(text):
    return nbf.v4.new_markdown_cell(text.strip("\n"))


def code(text, hidden=False):
    c = nbf.v4.new_code_cell(text)
    if hidden:
        c.metadata["jupyter"] = {"source_hidden": True}
    return c


def published_tables(src):
    """The U01 and F00-F03 table blocks of the published file, verbatim, in file order."""
    text = Path(src).read_text()
    parts = re.split(r"(?m)^(?=--- )", text)
    keep = [b for b in parts if re.match(r"--- (U01|F0[0-3])\.", b)]
    n_u = sum(b.startswith("--- U01.") for b in keep)
    n_f = len(keep) - n_u
    if n_u != 56 or n_f != 31:
        raise SystemExit(f"unexpected table counts in {src}: U01 {n_u}, F00-F03 {n_f}")
    if any(f"code {CODE}" not in b for b in keep if b.startswith("--- U01.")):
        raise SystemExit("a U01 table is not from code " + CODE)
    return "".join(b if b.endswith("\n") else b + "\n" for b in keep), n_u, n_f


def build(src, out):
    fp, names = fingerprint()
    if fp != CODE:
        raise SystemExit(f"pipeline/ fingerprint is {fp}, not {CODE}: the code changed since the published run")
    listed = [f for f, _ in RUN_FILES] + NOT_RUN
    if sorted(listed) != names:
        raise SystemExit(f"file list mismatch: {sorted(set(names) ^ set(listed))}")
    ref, n_u, n_f = published_tables(src)
    exp = {}
    for f in names:
        b = (P / f).read_bytes()
        exp[f] = (hashlib.sha256(b).hexdigest(), len(b) - len(b.rstrip(b"\n")))

    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    C = nb.cells
    C.append(md(f"""
# UTI Research Program: the code that produces every table of both projects

**Project 01 UTI-ABX** (treatment selection) and **Project 02 UTI-CER** (treatment effectiveness) use one cohort and
one run. This notebook holds the complete code of the version that produced the published tables (code fingerprint
**{CODE}**, RUTI-RCC repository commit {COMMIT}, run of 2026-11-28) and runs it in an All of Us Researcher Workbench
workspace. One run builds the incident-UTI cohort from the All of Us Controlled Tier CDR v9 C2025Q4R6 and writes every
table of both projects ({n_u} U01 tables), after the code-set, data-check, extraction and phenotype cells F00-F03
({n_f} tables). The published tables are printed in *{PDF_NAME}*; section 6 compares the new tables with them, table
by table.

**What you need**
- A Researcher Workbench 2.0 workspace with Controlled Tier access and the CDR v9 C2025Q4R6 data collection added.
- A JupyterLab app with Python 3 (pandas, numpy, statsmodels, pyarrow, google-cloud-bigquery and db-dtypes are
  installed in the Workbench image). Raise the app's autostop before the run: the extraction (F02) and phenotype (F03)
  cells take the longest. F02 scans about 76 GiB in BigQuery (about USD 0.50 on demand).
- A workspace bucket for the run folder (recommended: files on the app disk are lost when the app is deleted).

**Data rules (All of Us Data User Code of Conduct and Data and Statistics Dissemination Policy)**
- Participant-level data never leave the Workbench. Only the masked tables file `~/{OUT_NAME}` (section 5) may be
  copied out, after a second person has checked it.
- Every table is masked as it is written: counts 1-20 are shown as `<=20`, and complementary cells are hidden.
- Each run also writes an unmasked copy, `internal_unmasked/ALL_TABLES_UNMASKED_WORKBENCH_ONLY.txt`, in the run
  folder, for review inside the Workbench only. Never download or share it, and never download the `state/` folder.
- Do not use AI tools inside the workspace.

**Sections**
1. Settings
2. The code: one cell per file; each cell writes its file to `~/{HOME_DIR}/pipeline/`
3. Check the code against the published version
4. Run F00-F03 and U01
5. Check and save the output
6. Compare with the published tables
7. What to send back

Run the cells in order, top to bottom.
"""))
    C.append(md("""
## 1. Settings

The values below are those of the RUTI-RCC workspace. In another workspace, open a terminal (File > New > Terminal) and
run `wb resource list`. Set `CDR` to the BigQuery `project.dataset` of the CDR v9 C2025Q4R6 data collection (the
terminal command `wb resolve` with that resource's ID prints it), and `BUCKET` to a bucket resource ID of that
workspace, or to `""` to keep the run folder on the app disk.
"""))
    C.append(code(f"""from pathlib import Path

CDR = "wb-silky-artichoke-2408.C2025Q4R6"   # BigQuery project.dataset of the CDR v9 C2025Q4R6 data collection
BUCKET = "ruti_runs"                         # workspace bucket resource ID for the run folder ("" = app disk)

CODE_DIR = Path.home() / "{HOME_DIR}"        # the code is written to CODE_DIR / "pipeline"
CODE = CODE_DIR / "pipeline"
CODE.mkdir(parents=True, exist_ok=True)
print("Code folder:", CODE)"""))
    rows = "\n".join(f"| `{f}` | {r} |" for f, r in RUN_FILES)
    C.append(md(f"""
## 2. The code

Each cell below writes one file of this code version to `~/{HOME_DIR}/pipeline/`. Section 3 checks every file against
the published version.

| File | What it does |
|---|---|
{rows}
| `F04_cohorts.py` to `F10_results.py` | The earlier kidney cancer analysis of the same code version (section 2c). Not run here; written only so that the code fingerprint matches the published tables. |

### 2a. Library and definitions
"""))
    for f, _ in RUN_FILES:
        if f == "F00_setup.py":
            C.append(md("### 2b. The cells this run executes, in order"))
        if f == "RUN_IN_WORKBENCH.py":
            C.append(md("### 2c. The runner"))
        C.append(code(f"%%writefile ~/{HOME_DIR}/pipeline/{f}\n" + (P / f).read_text()))
    C.append(md("""
### 2d. Files of the same code version that this run does not execute

These cells belong to the earlier kidney cancer analysis (F04-F10). The runner never executes them here. They are
written only because the code fingerprint covers every file of the version. Their code is hidden; click the cell to
show it.
"""))
    for f in NOT_RUN:
        C.append(code(f"%%writefile ~/{HOME_DIR}/pipeline/{f}\n" + (P / f).read_text(), hidden=True))
    files = "\n".join(f'    "{f}": ("{h}", {n}),' for f, (h, n) in exp.items())
    C.append(md(f"""
## 3. Check the code against the published version

Every file is compared with the version that produced the published tables (SHA-256 of its bytes), and the code
fingerprint is computed the way the runner computes it for every table footer. The cell must print **{CODE}**.
Jupyter can add or drop the last line break of a cell when it writes a file; the cell restores each file's original
ending before the check.
"""))
    C.append(code(f'''import hashlib

FILES = {{  # file: (SHA-256 of the published version, number of line breaks at its end)
{files}
}}
problems = []
for name, (sha, breaks) in FILES.items():
    f = CODE / name
    if not f.exists():
        problems.append(f"{{name}}: missing (run its cell in section 2)")
        continue
    raw = f.read_bytes()
    fixed = raw.rstrip(b"\\n") + b"\\n" * breaks
    if fixed != raw:
        f.write_bytes(fixed)
    if hashlib.sha256(fixed).hexdigest() != sha:
        problems.append(f"{{name}}: differs from the published version (run its cell in section 2 again)")
problems += [f"{{x.name}}: not part of this code version (move it out of {{CODE}})"
             for x in sorted(CODE.glob("*.py")) if x.name not in FILES]
names = sorted(x.name for x in CODE.glob("*.py") if not x.name.startswith("test_"))
fingerprint = hashlib.sha256(b"".join((CODE / f).read_bytes() for f in names)).hexdigest()[:12]
for p in problems:
    print("PROBLEM:", p)
print("Code fingerprint:", fingerprint, "| published: {CODE}")
assert not problems and fingerprint == "{CODE}", "The code is not the published version. Fix the problems above."
print("All", len(FILES), "files match the published version.")'''))
    C.append(md(f"""
## 4. Run F00-F03 and U01

This cell runs the same runner as the published run (`RUN_IN_WORKBENCH.py`), with these settings: the code folder
above, `CDR` and `BUCKET` from section 1, `STAGE = "uti_full"` (F00, F01, F02, F03 and then U01, in a new run folder)
and `CLEAN_OUTPUTS = False` (nothing earlier is deleted). Every table is masked when it is printed and written to
`runs/<run folder>/tables/ALL_TABLES.txt`.

The published U01 tables came from U01 run on the state that F02 and F03 had saved the same day (code {STATE_CODE}).
The files F00-F03 and `rutirc.py` are the same in both versions, and the library changes between them concern only
run cleanup, table printing and masking options, so this run rebuilds the same state.

If a cell line prints `PART FAILED`, keep the lines around it. If the kernel stops part way, set `RESUME_FROM` to the
cell to start again from (`"F01_inventory"`, `"F02_extract"`, `"F03_phenotypes"` or `"U01_uti_study"`) and run this
cell again: it continues in the same run folder.
"""))
    C.append(code(f'''import db_dtypes  # noqa: F401  (registers the BigQuery date type used in the saved state)

RESUME_FROM = None   # after a kernel restart: "F01_inventory", "F02_extract", "F03_phenotypes" or "U01_uti_study"

src = (CODE / "RUN_IN_WORKBENCH.py").read_text()
settings = [('REPO = Path.home() / "repos" / "RUTI-RCC"', 'REPO = Path.home() / "{HOME_DIR}"'),
            ('CDR = ""', f"CDR = {{CDR!r}}"),
            ('BUCKET = ""', f"BUCKET = {{BUCKET!r}}"),
            ('STAGE = "uti"', 'STAGE = "uti_full"'),
            ("CLEAN_OUTPUTS = True", "CLEAN_OUTPUTS = False"),
            ('"resume_from": None', f'"resume_from": {{RESUME_FROM!r}}')]
for old, new in settings:
    assert src.count(old) == 1, f"runner setting not found: {{old}}"
    src = src.replace(old, new)
exec(compile(src, "RUN_IN_WORKBENCH", "exec"))'''))
    C.append(md(f"""
## 5. Check and save the output

Counts the tables of the run (published: {n_u} U01 and {n_f} F00-F03 tables), lists any part that failed, and saves the
masked tables file `~/{OUT_NAME}` in the home folder.
"""))
    C.append(code(f'''import re
from collections import Counter

import aou_core as C

run = C._run()
txt = (run / "tables" / "ALL_TABLES.txt").read_text()
out = Path.home() / "{OUT_NAME}"
out.write_text(txt)
cells = Counter(m.group(1) for m in re.finditer(r"(?m)^--- ([FU]\\d\\d)\\w*\\.\\S+ ", txt))
print("Run folder:", run)
print("Tables by cell:", dict(sorted(cells.items())))
print("U01 tables:", cells.get("U01", 0), "(published: {n_u}) | F00-F03 tables:",
      sum(cells.get(c, 0) for c in ("F00", "F01", "F02", "F03")), "(published: {n_f})")
print("Table footers with code {CODE}:", txt.count("code {CODE}"))
print("Failed parts:", "; ".join(C.STATE.get("failed") or []) or "none")
print("Saved:", out)'''))
    C.append(md(f"""
## 6. Compare with the published tables

The first cell writes the published masked tables ({n_u} U01 tables of the U01 v4 run and the {n_f} F00-F03 tables of
the cohort build, exactly as copied out of the Workbench) to `~/{HOME_DIR}/published_tables_U01v4.txt`. Its text is
hidden; click the cell to show it. The second cell compares each published table with the same table of this run:
title, column names, every cell and the Method line. The Note line is not compared, because it carries the code
fingerprint and the definitions version (the published F00-F03 tables were printed by code {STATE_CODE}).

Each table is reported as *identical*, *same values* (only the column spacing differs), *differs* (the first differing
lines are printed), or *missing* from this run.
"""))
    C.append(code(f"%%writefile ~/{HOME_DIR}/published_tables_U01v4.txt\n" + ref, hidden=True))
    C.append(code('''def table_blocks(text):
    """{table id: [title, lines]}: each table's title, then its column, cell and Method lines (Note lines left out).
    A table printed twice (a resumed cell) keeps its last copy."""
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^--- (\\S+) (.*) ---$", line)
        if m:
            cur = m.group(1)
            out[cur] = [m.group(2), []]
        elif cur and line.startswith("Note:"):
            cur = None
        elif cur and line.strip():
            out[cur][1].append(line.rstrip())
    return out


published = table_blocks((CODE_DIR / "published_tables_U01v4.txt").read_text())
new = table_blocks(txt)
result = {}
for tid, (title, lines) in published.items():
    if tid not in new:
        result[tid] = "missing"
    elif new[tid][0] == title and new[tid][1] == lines:
        result[tid] = "identical"
    elif new[tid][0] == title and [l.split() for l in new[tid][1]] == [l.split() for l in lines]:
        result[tid] = "same values"
    else:
        result[tid] = "differs"
        print(f"--- {tid} differs:")
        a, b = [title] + lines, [new[tid][0]] + new[tid][1]
        shown = 0
        for i in range(max(len(a), len(b))):
            x, y = (a[i] if i < len(a) else "(no line)"), (b[i] if i < len(b) else "(no line)")
            if x.split() != y.split():
                print("  published:", x[:160])
                print("  this run: ", y[:160])
                shown += 1
                if shown == 3:
                    break
print()
print("Published tables compared:", len(published), "|", dict(Counter(result.values())))
for group in ("U01", "F0"):
    sub = {k: v for k, v in result.items() if k.startswith(group)}
    print(f"  {'U01' if group == 'U01' else 'F00-F03'}:", dict(Counter(sub.values())))'''))
    C.append(md(f"""
## 7. What to send back

- Copy out only `~/{OUT_NAME}` (file browser: right-click > Download), after a second person has checked it under the
  All of Us Data and Statistics Dissemination Policy.
- Send the printed output of sections 3, 5 and 6 with it (the code fingerprint, the table counts and the comparison).
- Never download the run folder's `internal_unmasked/` or `state/` folders: they hold unmasked counts and
  participant-level data.
"""))
    nbf.validate(nb)
    nbf.write(nb, str(out))
    print(f"written {out}: {len(nb.cells)} cells; code {fp}; published tables U01 {n_u}, F00-F03 {n_f}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
