"""One PDF with every table of the U01 v4 run, for both projects of the UTI Research Program, printed as written.

    python reporting/make_raw_tables_pdf.py workbench_outputs/2026-11-28_U01v4_complete_output.txt <out.pdf>

Input: the masked ALL_TABLES.txt copied out of the Workbench (counts 1-20 already shown as <=20). Every table keeps its
id, title, column names, cell values, Method line and Note line exactly as the file has them: no rounding, relabeling or
recomputation. Wide tables are split into column panels with the label columns repeated. The parser checks, for every
row, that the cells hold exactly the characters of the printed line, and the builder checks that every U01 and F00-F03
table is printed once.

Order: A shared cohort, B Project 01 UTI-ABX, C Project 02 UTI-CER, D the kidney question the same run produced (in
neither project), E the disclosure check, Appendix F00-F03 (the data checks and cohort build whose saved state U01
used). The F04-F10 tables of the earlier kidney cancer analysis are in the same file but in neither project: left out.
"""
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tables as T  # noqa: E402

PAGE = landscape(letter)
M = 0.5 * inch
WIDTH = PAGE[0] - 2 * M
INK, MUTED, RULE, HEAD_BG = "#111827", "#4b5563", "#9ca3af", "#e5e7eb"
SS = getSampleStyleSheet()
TITLE = ParagraphStyle("title", parent=SS["Title"], fontSize=19, leading=22, alignment=0, textColor=INK, spaceAfter=4)
SUB = ParagraphStyle("sub", parent=SS["BodyText"], fontSize=11.5, leading=15, textColor=INK, spaceAfter=10)
BODY = ParagraphStyle("body", parent=SS["BodyText"], fontSize=8.8, leading=11.4, textColor=INK, spaceAfter=4)
H1 = ParagraphStyle("h1", parent=SS["Heading1"], fontSize=15, leading=19, textColor=INK, spaceBefore=0, spaceAfter=6)
H2 = ParagraphStyle("h2", parent=SS["Heading2"], fontSize=11.5, leading=14, textColor=INK, spaceBefore=6, spaceAfter=3)
TID = ParagraphStyle("tid", parent=SS["BodyText"], fontName="Helvetica-Bold", fontSize=9.5, leading=12, textColor=INK,
                     spaceBefore=2, spaceAfter=3)
FOOT = ParagraphStyle("foot", parent=SS["BodyText"], fontSize=6.8, leading=8.4, textColor=MUTED, spaceAfter=1)
PANEL = ParagraphStyle("panel", parent=FOOT, fontName="Helvetica-Oblique", textColor=MUTED, spaceBefore=3, spaceAfter=2)
FS = 6.5                                           # table font size
CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=FS, leading=FS + 1.3, textColor=INK)
HCELL = ParagraphStyle("hcell", parent=CELL, fontName="Helvetica-Bold")
PAD = 5.0                                          # left + right cell padding (pt)
TEXT_MAX = 2.7 * inch                              # longer text cells wrap
HEAD_MAX = 0.8 * inch                              # longer column names wrap after an underscore

RUN = {"code": "269ef38612d7", "commit": "1215aa7", "date": "2026-11-28", "defs": "UTI-ABX-2026.11.28-v4",
       "state_code": "ac8c5cb5ff51", "rcc_code": "487ccb3ee14c"}

# Parts, in reading order. Each U01 table appears in exactly one (checked).
PARTS = [
    ("A", "Shared incident-UTI cohort (both projects)",
     "The cohort both projects use: how it was built, who is in it, and its index years and follow-up.",
     [(None, ["flow", "table1", "timing"])]),
    ("B", "Project 01 UTI-ABX: treatment selection",
     "Who gets which antibiotic and a urine culture for an incident UTI, by group, against the guidelines (Q-A).",
     [("B1. Index antibiotic, guideline concordance and urine culture",
       ["abx_all", "guide_all", "abx_uncomp", "guide_uncomp", "guide_uncomp65", "guide_men", "culture",
        "culture_uncomp", "or_nonfirst", "pr_nonfirst", "or_nonfirst_nosite", "or_fq_uncomp", "pr_fq_uncomp",
        "or_fq_all", "pr_fq_all", "or_culture", "pr_culture", "or_culture_nosite", "or_fq_hisp", "beers"]),
      ("B2. Change over time and the FDA 2016 fluoroquinolone safety communication",
       ["trend_all", "trend_uncomp", "its", "its_placebo"])]),
    ("C", "Project 02 UTI-CER: treatment effectiveness",
     "Which first antibiotic leads to less treatment failure and recurrence (Q-B), who has a recurrence, and "
     "prophylaxis agents and breakthrough UTI (Q-C).",
     [("C1. First antibiotic class vs treatment failure and recurrence (Q-B)",
       ["cer_flow", "cer_table1", "cer_arms", "cer_rates", "cer_fail30", "cer_cif", "cer_hr", "cer_balance",
        "cer_controls", "cer_uncomp", "cer_hr_strata"]),
      ("C2. Who has a recurrence", ["recur_strata", "recur_predictors"]),
      ("C3. Prophylaxis agents and breakthrough UTI (Q-C)",
       ["proph_who", "culture_recurrent", "proph_flow", "proph_rates", "proph_hr", "proph_balance"])]),
    ("D", "Recurrent UTI and kidney function (Q-D)",
     "Produced by the same run. The question is parked and is part of neither project.",
     [(None, ["kid_flow", "kid_groups", "kid_rates", "kid_hr", "kid_hr_tested", "kid_controls", "kid_other_labs",
              "kid_balance", "kid_slope"])]),
    ("E", "Cross-table disclosure check",
     "Cells hidden in one table that an earlier table shows, checked across every U01 table above.",
     [(None, ["disclosure_check"])]),
]
APPENDIX = ("Appendix", "Data checks and cohort build shared by both projects (F00-F03)",
            [("F00", "F00. Setup: code sets resolved inside the CDR"), ("F01", "F01. Whole-CDR data inventory"),
             ("F02", "F02. Extraction"), ("F03", "F03. Phenotypes: UTI episodes, antibiotic courses, prophylaxis, "
                                                 "eGFR and kidney cancer codes")])
KEYNAMES = {"step", "stratifier", "variable", "level", "population", "outcome", "control", "analysis", "method", "check",
            "comparison", "lab", "group", "arm", "agent", "result", "set_key", "vocabulary", "vocabulary_id",
            "table", "class", "set", "era", "rule", "source", "pattern", "question", "item"}


# ----------------------------------------------------------------------------------------------- parsing
HEAD = re.compile(r"^--- (([FU]\d\d)\w*\.(\S+)) (.*) ---$")


def blocks(text):
    """Every table block of the file, in file order: id, cell, title, header line, data lines, Method, Note."""
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        body, j = [], i + 1
        while j < len(lines) and not HEAD.match(lines[j]) and not lines[j].startswith(("Method:", "Note:")):
            if lines[j].strip():
                body.append(lines[j])
            j += 1
        method = note = ""
        if j < len(lines) and lines[j].startswith("Method:"):
            method, j = lines[j][7:].strip(), j + 1
        if j < len(lines) and lines[j].startswith("Note:"):
            note, j = lines[j][5:].strip(), j + 1
        out.append({"id": m.group(1), "cell": m.group(2), "short": m.group(3), "title": m.group(4), "body": body,
                    "method": method, "note": note})
        i = j
    return out


def parse(b):
    """Columns and rows (text exactly as printed). Raises if a row's cells do not hold exactly its characters."""
    if not b["body"] or b["body"] == ["(no rows)"]:
        return [], []
    df = T.parse_block(b["body"])
    cols, rows = list(df.columns), df.astype(str).values.tolist()
    squash = lambda s: "".join(str(s).split())  # noqa: E731
    if squash(b["body"][0]) != "".join(squash(c) for c in cols):
        raise ValueError(f"{b['id']}: header not reproduced")
    for line, r in zip(b["body"][1:], rows):
        if squash(line) != "".join(squash(v) for v in r):
            raise ValueError(f"{b['id']}: row not reproduced: {line[:80]}")
    return cols, rows


# ----------------------------------------------------------------------------------------------- tables
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def sw(s, bold=False):
    return stringWidth(str(s), "Helvetica-Bold" if bold else "Helvetica", FS)


def wrap_name(name, target):
    """Column name in lines no wider than target, broken only after an underscore (characters unchanged)."""
    parts = re.findall(r"[^_]*_|[^_]+$", name) or [name]
    lines, cur = [], ""
    for p in parts:
        if cur and sw(cur + p, True) > target:
            lines.append(cur)
            cur = p
        else:
            cur += p
    lines.append(cur)
    return lines


def numeric(v):
    v = str(v).strip()
    return v == "" or v == "<=20" or bool(re.fullmatch(r"-?[\d,]*\.?\d+(e[-+]?\d+)?%?", v)) or v in ("nan", "None")


def layout(cols, rows):
    """Width of each column, the column-name lines, alignment, and which leading columns repeat in every panel."""
    info = []
    for k, c in enumerate(cols):
        vals = [r[k] for r in rows]
        vw = max([sw(v) for v in vals] + [0])
        wrap = vw > TEXT_MAX
        vw = min(vw, TEXT_MAX)
        target = max(vw, min(sw(c, True), HEAD_MAX))
        names = wrap_name(c, target)
        w = max([vw] + [sw(n, True) for n in names]) + PAD + 1
        num = all(numeric(v) for v in vals)
        info.append({"w": w, "names": names, "num": num, "wrap": wrap})
    key = 0
    for k, c in enumerate(cols[:3]):
        if (c in KEYNAMES or not info[k]["num"]) and sum(x["w"] for x in info[:k + 1]) <= 0.45 * WIDTH:
            key = k + 1
        else:
            break
    if key == len(cols):
        key = 0
    return info, key


def panels(cols, info, key):
    """Column index groups that fit the page width; the first `key` columns repeat in each group."""
    if sum(x["w"] for x in info) <= WIDTH:
        return [list(range(len(cols)))]
    base = list(range(key))
    bw = sum(info[k]["w"] for k in base)
    out, cur, cw = [], [], bw
    for k in range(key, len(cols)):
        if cur and cw + info[k]["w"] > WIDTH:
            out.append(base + cur)
            cur, cw = [], bw
        cur.append(k)
        cw += info[k]["w"]
    if cur:
        out.append(base + cur)
    return out


def table_flow(cols, rows, info, idx):
    data = [[Paragraph("<br/>".join(esc(n) for n in info[k]["names"]), HCELL) for k in idx]]
    for r in rows:
        data.append([Paragraph(esc(r[k]), CELL) if info[k]["wrap"] else str(r[k]) for k in idx])
    widths = [info[k]["w"] for k in idx]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", FS), ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor(INK)),
          ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(HEAD_BG)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("VALIGN", (0, 0), (-1, 0), "BOTTOM"), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor(RULE)),
          ("LINEBELOW", (0, -1), (-1, -1), 0.4, colors.HexColor(RULE)),
          ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
          ("LEFTPADDING", (0, 0), (-1, -1), PAD / 2), ("RIGHTPADDING", (0, 0), (-1, -1), PAD / 2)]
    for j, k in enumerate(idx):
        if info[k]["num"]:
            st.append(("ALIGN", (j, 1), (j, -1), "RIGHT"))
    for i in range(2, len(data), 2):
        st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f6f7f9")))
    t.setStyle(TableStyle(st))
    return t


class Mark(Flowable):
    """Zero-size flowable that records a contents entry and a PDF bookmark where it lands."""

    def __init__(self, level, text, key, olevel=None):
        super().__init__()
        self.level, self.text, self.key = level, text, key
        self.olevel = level if olevel is None else olevel     # outline level (a table right under a part is 1)

    def wrap(self, *a):
        return 0, 0

    def draw(self):
        pass


def table_story(b, cols, rows, olevel=2):
    head = [Mark(2, f"{b['id']}  {b['title']}", "t_" + re.sub(r"\W", "_", b["id"]), olevel),
            Paragraph(f"{esc(b['id'])}&nbsp;&nbsp;&nbsp;{esc(b['title'])}", TID)]
    foot = []
    if b["method"]:
        foot.append(Paragraph("Method: " + esc(b["method"]), FOOT))
    if b["note"]:
        foot.append(Paragraph("Note: " + esc(b["note"]), FOOT))
    if not cols:
        return [CondPageBreak(1.2 * inch)] + head + [Paragraph("(no rows)", CELL)] + foot + [Spacer(1, 12)]
    info, key = layout(cols, rows)
    groups = panels(cols, info, key)
    out = []
    for g, idx in enumerate(groups):
        part = [CondPageBreak(1.3 * inch)] if g else []        # a panel label never ends a page alone
        if len(groups) > 1:
            own = idx if g == 0 else [k for k in idx if k >= key]
            rep = (f" ({', '.join(cols[:key])} repeated)" if key and g else "")
            part.append(Paragraph(f"Columns {own[0] + 1}-{own[-1] + 1} of {len(cols)}{esc(rep)}", PANEL))
        part.append(table_flow(cols, rows, info, idx))
        out += part + [Spacer(1, 4)]
    first = out[:2] if len(groups) > 1 else out[:1]       # first panel: label (if split) and table
    rest = out[len(first):]
    tall = (len(rows) + 2) * (FS + 3.7) > 5.0 * inch          # a long panel splits across pages under its title
    lead = head + first[:-1] if tall else head + first
    if tall:
        rest = [first[-1]] + rest
    return [CondPageBreak(1.6 * inch), KeepTogether(lead)] + rest + foot + [Spacer(1, 12)]


# ----------------------------------------------------------------------------------------------- document
TOTAL = {"pages": None}     # set after a first build, so the footer can read "Page X of N"


def footer(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor(MUTED))
    c.drawString(M, 0.3 * inch, f"UTI Research Program | complete tables of the U01 v4 run (code {RUN['code']}) | "
                                "All of Us CDR v9 C2025Q4R6 | masked as exported")
    n = TOTAL["pages"]
    c.drawRightString(PAGE[0] - M, 0.3 * inch, f"Page {doc.page} of {n}" if n else f"Page {doc.page}")
    c.restoreState()


class Doc(BaseDocTemplate):
    def __init__(self, path, **kw):
        super().__init__(str(path), pagesize=PAGE, leftMargin=M, rightMargin=M, topMargin=M, bottomMargin=0.55 * inch,
                         **kw)
        f = Frame(M, 0.55 * inch, WIDTH, PAGE[1] - M - 0.55 * inch, id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("p", [f], onPage=footer)])

    def afterFlowable(self, fl):
        if isinstance(fl, Mark):
            self.canv.bookmarkPage(fl.key)
            self.canv.addOutlineEntry(fl.text if fl.level < 2 else fl.text.split("  ")[0], fl.key,
                                      level=fl.olevel, closed=fl.olevel > 0)
            self.notify("TOCEntry", (fl.level, fl.text, self.page, fl.key))


def front(n_u01, n_f, n_rcc, counts):
    s = [Paragraph("UTI Research Program", TITLE),
         Paragraph("Complete tables of the U01 v4 run: Project 01 UTI-ABX (treatment selection) and Project 02 "
                   "UTI-CER (treatment effectiveness)", SUB),
         Paragraph(f"All of Us Research Program, Controlled Tier, CDR v9 C2025Q4R6 (Researcher Workbench 2.0). "
                   f"Run of {RUN['date']}, code fingerprint {RUN['code']} (RUTI-RCC repository, commit "
                   f"{RUN['commit']}), definitions version {RUN['defs']}. Source: "
                   f"workbench_outputs/2026-11-28_U01v4_complete_output.txt, the masked ALL_TABLES.txt copied out of "
                   f"the Workbench.", BODY),
         Spacer(1, 6), Paragraph("What this document holds", H2)]
    rows = [["Part", "Tables", "Content"]]
    for code, name, desc, _ in PARTS:
        rows.append([code, str(counts[code]), Paragraph(f"<b>{esc(name)}.</b> {esc(desc)}", BODY)])
    rows.append(["Appendix", str(n_f), Paragraph(f"<b>{esc(APPENDIX[1])}.</b> The code-set resolution, data "
                                                 "inventory, extraction and phenotype tables of the cohort build "
                                                 "whose saved state the U01 v4 run used.", BODY)])
    rows.append(["All", str(n_u01 + n_f), Paragraph(f"{n_u01} U01 tables and {n_f} F00-F03 tables.", BODY)])
    t = Table(rows, colWidths=[0.8 * inch, 0.7 * inch, WIDTH - 1.5 * inch], hAlign="LEFT")
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 9), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(HEAD_BG)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor(RULE)),
                           ("ALIGN", (1, 1), (1, -1), "RIGHT"),
                           ("FONT", (0, -1), (1, -1), "Helvetica-Bold", 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    s += [t, Spacer(1, 2),
          Paragraph("How the run produced these tables", H2),
          Paragraph(f"One run of the cell U01_uti_study (code {RUN['code']}) built the incident-UTI cohort and wrote "
                    f"all {n_u01} U01 tables, for both projects, from the extracted data and phenotypes that F02 and "
                    f"F03 saved inside the Workbench (code {RUN['state_code']}, the same day). Between the two code "
                    f"versions the files F00-F03 and rutirc.py did not change; the shared library (aou_core.py, "
                    f"_config.py) gained only run cleanup, table printing and masking options, so running F00-F03 "
                    f"with code {RUN['code']} builds the same state. The F00-F03 tables of that build are in the "
                    f"Appendix. The same output file also holds {n_rcc} tables (F04-F10) of the earlier kidney cancer "
                    f"analysis (code {RUN['rcc_code']}); they belong to neither project and are not printed here.",
                    BODY),
          Paragraph("How the tables are printed", H2),
          Paragraph("Each table is printed exactly as the Workbench wrote it: the same table id, title, column names "
                    "and cell values, with no rounding, relabeling or recomputation. A table wider than the page is "
                    "split into column panels, and its label columns are repeated in each panel. Under each table, "
                    "the Method line (what the table or model is, what it accounts for, and why it was produced) and "
                    "the Note line (code fingerprint, definitions version, CDR and masking rule) are printed as "
                    "written.", BODY),
          Paragraph("Masking", H2),
          Paragraph("Counts from 1 to 20 are shown as &lt;=20, and cells that would let a hidden count be recovered "
                    "from the cells around it are hidden as well (All of Us Data and Statistics Dissemination Policy). "
                    "A cell shown as &lt;=20 can therefore stand for a larger count that is hidden as a complementary "
                    "cell. An estimate is shown only when each compared group has at least 21 events; otherwise its "
                    "cells are blank. Part E checks hidden cells against every earlier table. An unmasked copy of the "
                    "tables exists only inside the Workbench and is not part of this document.", BODY),
          Paragraph("Reproducing the tables", H2),
          Paragraph("The companion notebook UTI-PROGRAM-Reviewer-notebook-U01v4.ipynb holds the complete code of "
                    f"this version (fingerprint {RUN['code']}), runs F00-F03 and U01 in an All of Us workspace, and "
                    "compares the new tables with the ones printed here, table by table.", BODY)]
    return s


def build(src, out):
    text = Path(src).read_text()
    bl = blocks(text)
    ids = [b["id"] for b in bl]
    u01 = {b["short"]: b for b in bl if b["cell"] == "U01"}
    fb = [b for b in bl if b["cell"] in ("F00", "F01", "F02", "F03")]
    rcc = [b for b in bl if b["cell"] not in ("U01", "F00", "F01", "F02", "F03")]
    if len(u01) != sum(1 for b in bl if b["cell"] == "U01"):
        raise SystemExit("a U01 table id appears twice")
    if len({b["id"] for b in fb}) != len(fb):
        raise SystemExit("an F00-F03 table id appears twice")
    placed = [t for _, _, _, subs in PARTS for _, ts in subs for t in ts]
    if sorted(placed) != sorted(u01) or len(placed) != len(set(placed)):
        raise SystemExit(f"U01 tables not placed exactly once: missing {sorted(set(u01) - set(placed))}, "
                         f"unknown {sorted(set(placed) - set(u01))}")
    for b in bl:
        if b["cell"] == "U01" and RUN["code"] not in b["note"]:
            raise SystemExit(f"{b['id']}: not from code {RUN['code']}")
    parsed = {b["id"]: parse(b) for b in list(u01.values()) + fb}
    counts = {code: sum(len(ts) for _, ts in subs) for code, _, _, subs in PARTS}

    toc = TableOfContents(dotsMinLevel=0)
    toc.levelStyles = [ParagraphStyle("t0", fontName="Helvetica-Bold", fontSize=9.5, leading=12, leftIndent=0,
                                      firstLineIndent=0, spaceBefore=5, textColor=colors.HexColor(INK)),
                       ParagraphStyle("t1", fontName="Helvetica", fontSize=8.5, leading=10.5, leftIndent=14,
                                      firstLineIndent=0, spaceBefore=2, textColor=colors.HexColor(INK)),
                       ParagraphStyle("t2", fontName="Helvetica", fontSize=7.5, leading=9, leftIndent=28,
                                      firstLineIndent=0, textColor=colors.HexColor(MUTED))]
    story = front(len(u01), len(fb), len(rcc), counts)
    story += [PageBreak(), Paragraph("Contents", H1), toc, PageBreak()]
    first = True
    for code, name, desc, subs in PARTS:
        if not first:
            story.append(PageBreak())
        first = False
        story += [Mark(0, f"Part {code}. {name}", f"part_{code}"), Paragraph(f"Part {code}. {esc(name)}", H1),
                  Paragraph(esc(desc), BODY), Spacer(1, 4)]
        for sub, ts in subs:
            if sub:
                story += [CondPageBreak(2.2 * inch), Mark(1, sub, "s_" + re.sub(r"\W", "_", sub[:3])),
                          Paragraph(esc(sub), H2)]
            for t in ts:
                b = u01[t]
                story += table_story(b, *parsed[b["id"]], olevel=2 if sub else 1)
    story += [PageBreak(), Mark(0, f"{APPENDIX[0]}. {APPENDIX[1]}", "appendix"),
              Paragraph(f"{APPENDIX[0]}. {esc(APPENDIX[1])}", H1),
              Paragraph(f"Printed in file order. Code {RUN['state_code']}, {RUN['date']}; the U01 v4 run used the "
                        "state these cells saved. The F00 tables count codes and concepts, not participants; the "
                        "counts of persons and records in F01-F03 are masked like every other table.", BODY),
              Spacer(1, 4)]
    for cell, sub in APPENDIX[2]:
        story += [CondPageBreak(2.2 * inch), Mark(1, sub, "s_" + cell), Paragraph(esc(sub), H2)]
        for b in [x for x in fb if x["cell"] == cell]:
            story += table_story(b, *parsed[b["id"]])
    import copy
    TOTAL["pages"] = None
    for _ in range(2):                   # first build counts the pages, the second prints "Page X of N"
        doc = Doc(out, title="UTI Research Program: complete tables of the U01 v4 run", author="RUTI-RCC workspace",
                  subject="All of Us CDR v9 C2025Q4R6, masked as exported")
        doc.multiBuild(copy.deepcopy(story))
        TOTAL["pages"] = doc.page
    print(f"written {out}: {len(u01)} U01 + {len(fb)} F00-F03 tables; {len(rcc)} F04-F10 tables left out; "
          f"{len(ids)} tables in the file")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
