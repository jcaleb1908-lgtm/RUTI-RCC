"""One PDF per paper, in reading order: summary, background, methods, results, limitations, records.

    python reporting/make_complete_pdf.py <packet_dir> <1|2> <out.pdf>

Run make_packet_uti.py and make_paper_docs.py on <packet_dir> first. Adds no numbers.

The study documents in docs/UTI-ABX/ stay as they are (they are the signed record). This script cuts each document
into its "## " sections and places every section under the chapter it belongs to, so that sections from different
documents on the same topic (for example the literature review, the concept's novelty paragraph and the feasibility
check's literature scan) are read together, once. It checks that every section of every document is placed exactly
once, so nothing is dropped and nothing is printed twice, and the last chapter maps every section to its chapter.
"""
import html
import re
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_paper_docs as PD  # noqa: E402

DOCS = HERE.parent / "docs" / "UTI-ABX"
SS = getSampleStyleSheet()
TITLE = {"1": "Paper 1 (UTI-ABX): Who gets which antibiotic for a UTI in All of Us",
         "2": "Paper 2 (UTI-CER): Which first antibiotic leads to less UTI recurrence, and which prophylaxis works "
              "best"}
FEAS = "FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md"
SHARED = ["DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md", "IRB-AND-PUBLICATION-RECORD-UTI-ABX-2026-11-29.md",
          "RUN-LOG-UTI-ABX-2026-11-29.md"]

# The earlier web scan (feasibility check) against the paper table of each paper's literature review.
SCAN_MAP = {"1": {"Butler": "P5", "Jones": "not in the table (preprint; P6 is Jones N et al. 2025, possibly the "
                  "published version, not checked)", "Abdul-Mutakabbir": "P7", "Valentine-King": "P8",
                  "Tran": "P9", "Brant": "P10", "Chan": "P14", "Harding": "P18"},
            "2": {"Butler": "P5", "Jones": "not in the table (preprint; P6 is Jones N et al. 2025, possibly the "
                  "published version, not checked)", "Abdul-Mutakabbir": "P7 (paper 1 table)",
                  "Valentine-King": "P8 (paper 1 table)", "Tran": "P9 (paper 1 table)",
                  "Brant": "P10 (paper 1 table)", "Chan": "P14", "Harding": "P18"}}


# ---------------------------------------------------------------------------------------------------- documents
def split_md(name):
    """{key: markdown}; 'intro' is everything before the first '## ' heading (title, source note)."""
    t = (DOCS / name).read_text()
    if t.startswith("---"):
        t = t.split("---", 2)[2]
    out, key, buf = {}, "intro", []
    for line in t.splitlines():
        if line.startswith("## "):
            out[key] = "\n".join(buf).strip()
            key, buf = line[3:].strip(), [line]
        else:
            buf.append(line)
    out[key] = "\n".join(buf).strip()
    return {k: v for k, v in out.items() if v}


def md_html(text):
    return subprocess.run(["pandoc", "-f", "gfm", "-t", "html", "--shift-heading-level-by=1"], input=text,
                          capture_output=True, text=True, check=True).stdout


def short(name):
    return re.sub(r"-20\d\d-\d\d-\d\d.*$", "", name).replace("_", " ")


class Used:
    """Records which section of which document went to which chapter."""
    def __init__(self):
        self.where = {}   # (doc, key) -> chapter label

    def take(self, doc, sel, chapter):
        secs = split_md(doc)
        keys = (list(secs) if sel == "*" else [k for k in secs if k != "intro"] if sel == "*rest"
                else [k for k in secs if k == sel or k.startswith(sel)])
        if not keys:
            raise SystemExit(f"no section '{sel}' in {doc}")
        for k in keys:
            if (doc, k) in self.where:
                raise SystemExit(f"section placed twice: {doc} / {k}")
            self.where[(doc, k)] = chapter
        return [(k, secs[k]) for k in keys]

    def check(self, docs):
        missing = [(d, k) for d in docs for k in split_md(d) if (d, k) not in self.where]
        if missing:
            raise SystemExit("sections not placed: " + "; ".join(f"{d} / {k}" for d, k in missing))


def scan_table(md, paper):
    """Adds the 'In the paper table' column to the feasibility check's literature scan."""
    rows, out = md.splitlines(), []
    for line in rows:
        if line.startswith("| Paper |"):
            line += " In the literature review paper table |"
        elif line.startswith("| ---"):
            line += " --- |"
        elif line.startswith("| ") and "|" in line[2:]:
            first = line[2:].split()[0]
            line += f" {SCAN_MAP[paper].get(first, '—')} |"
        out.append(line)
    return "\n".join(out)


# Each document opens with a note about the document itself (lifecycle stage, "no counts in this file", where
# other files are). In this formal PDF those notes are not printed; where a note also says something about the
# content (how citations were checked, which policy applies, what a column means), that part is printed as text.
NOTE_TEXT = {
    "DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md":
        "Rules come from the All of Us Data User Code of Conduct (DUCC), the Data and Statistics Dissemination Policy "
        "(DSDP) and the Workbench 2.0 guide (section 7). The policy threshold (no count 1–20, shown or derivable) is "
        "to be rechecked on the program's policy page before submission; date of check: ____.",
    "EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md":
        "Analysis IDs refer to the analysis map (chapter 3.3). These limitations come from the literature, the known "
        "All of Us limitations (AL1–AL12) and the RUTI-RCC study.",
    "EXPECTED-LIMITATIONS-UTI-CER-2026-11-29.md":
        "The \"what v4 shows\" column uses the masked U01 v4 output. Analysis IDs refer to the analysis map "
        "(chapter 3.3).",
    "LIT-REVIEW-UTI-ABX-2026-11-29.md":
        "Citation rule: each PMID and DOI below was read from the PubMed record (NCBI E-utilities esummary/efetch) on "
        "2026-11-29. Anything not found there is marked `UNCONFIRMED (looked: <where>, <date>)`. Results quoted are "
        "as the abstract reports them; full texts were not read, so methods detail beyond the abstract is a lead for "
        "the next pass.",
    "LIT-REVIEW-UTI-CER-2026-11-29.md":
        "The search log and the full paper table (P1–P20) are in the paper 1 literature review; every PMID and DOI "
        "there was read from PubMed on 2026-11-29. This section draws out what bears on paper 2. Results are as the "
        "abstracts report them; full texts not read.",
    "MEASURES-UTI-ABX-2026-11-29.md":
        "The full variable table (32 variables) follows the one-line definitions below. Code sets are resolved by "
        "name in the CDR; nothing is typed as a concept ID.",
    "MEASURES-UTI-CER-2026-11-29.md":
        "Cohort, UTI episode, course, covariate and survey definitions are those of paper 1 (one-line definitions "
        "above); this table lists only what paper 2 adds. Code: `pipeline/uti_study.py`.",
    "RESULTS-SUMMARY-UTI-CER-2026-11-29.md":
        "Source: the masked U01 v4 output (code `269ef38612d7`, CDR C2025Q4R6). Only estimates and masked aggregates "
        "already in that file appear here; no count of 1–20 is shown. Table names are given so each number can be "
        "traced.",
}


def formal(doc, key, text):
    """Drops the document's opening note (a '>' block) and prints NOTE_TEXT in its place, if any."""
    if key != "intro" or ">" not in text:
        return text
    lines, out, done = text.splitlines(), [], False
    for line in lines:
        if line.startswith(">"):
            if not done and NOTE_TEXT.get(doc):
                out.append(NOTE_TEXT[doc])
            done = True
            continue
        out.append(line)
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------------- the plan
def plan(paper, pk):
    """[(part, [(chapter number, chapter title, [items])])]. Items: ('md', doc, selector[, note]),
    ('file', doc), ('pdf', path), ('img', path, figure number, caption), ('howto',), ('map',)."""
    sec = dict(l.split("\t") for l in (pk / "05_sections.txt").read_text().splitlines() if l)
    if paper == "1":
        C, L, P, E, M = ("CONCEPT-UTI-ABX-2026-11-29.md", "LIT-REVIEW-UTI-ABX-2026-11-29.md",
                         "PROTOCOL-UTI-ABX-2026-11-29-v1.0.md", "EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md",
                         "MEASURES-UTI-ABX-2026-11-29.md")
        A, D, AM = ("ANALYSIS-MAP-UTI-ABX-2026-11-29.csv", "dag-UTI-ABX.txt", "AMENDMENTS-UTI-ABX-2026-11-29.md")
        program = [("md", C, "8.")]
        variables = [("md", M, "*"), ("pdf", pk / "01a_parameters_and_variables.pdf"),
                     ("file", "VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv"),
                     ("pdf", pk / "01b_covariates_models_code_lists.pdf")]
        res = [("4.3", "Results by question: who gets which antibiotic, a urine culture, and change over time",
                [("pdf", pk / "05_section_qa.pdf"), ("pdf", pk / "05_section_qa_time.pdf")])]
        discussion = []
        rs_cohort = []
    else:
        C, L, P, E, M = ("CONCEPT-UTI-CER-2026-11-29.md", "LIT-REVIEW-UTI-CER-2026-11-29.md",
                         "PROTOCOL-UTI-CER-2026-11-29-v1.0.md", "EXPECTED-LIMITATIONS-UTI-CER-2026-11-29.md",
                         "MEASURES-UTI-CER-2026-11-29.md")
        A, D, AM = ("ANALYSIS-MAP-UTI-CER-2026-11-29.csv", "dag-UTI-CER.txt", "AMENDMENTS-UTI-CER-2026-11-29.md")
        RS = "RESULTS-SUMMARY-UTI-CER-2026-11-29.md"
        program = []
        variables = [("pdf", pk / "01a_parameters_and_variables.pdf"), ("md", M, "*"),
                     ("pdf", pk / "01b_covariates_models_code_lists.pdf")]
        res = [("4.3", "Q-B. Which first antibiotic leads to less failure and recurrence",
                [("md", RS, "2."), ("md", RS, "3."), ("md", RS, "4."), ("md", RS, "5."), ("md", RS, "6."),
                 ("pdf", pk / "05_section_qb.pdf")]),
               ("4.4", "Who has a recurrence", [("md", RS, "8."), ("pdf", pk / "05_section_recur.pdf")]),
               ("4.5", "Q-C. Prophylaxis agents and breakthrough UTI", [("md", RS, "7."),
                                                                         ("pdf", pk / "05_section_qc.pdf")])]
        discussion = [("md", RS, "9.")]
        rs_cohort = [("md", RS, "intro"), ("md", RS, "1.")]
    last = len(res) + 3
    res.append((f"4.{last}", "Disclosure check of every table", [("pdf", pk / "05_section_disclosure.pdf")]))
    return [
        ("Part 1. Summary", [("1.1", "Summary of findings", [("pdf", pk / "05_summary.pdf")])]),
        ("Part 2. Background: the question and why it is worth asking", [
            ("2.1", "The question", [("md", C, "intro"), ("md", C, "1."), ("md", C, "2."), ("md", C, "3.")]),
            ("2.2", "Literature and novelty", [("md", L, "intro"), ("md", L, "1."),
                                               ("md", L, "2."), ("md", L, "3."), ("md", L, "4."), ("md", L, "5."),
                                               ("md", C, "4."), ("md", FEAS, "Literature gap check")]),
            ("2.3", "Feasibility, and where this paper sits in the UTI Research Program", [
                ("md", FEAS, "intro"), ("md", FEAS, "Bottom line"), ("md", FEAS, "What the data already hold"),
                ("md", FEAS, "Rough power"), ("md", FEAS, "Ranked options"), ("md", FEAS, "What each depends on"),
                ("md", FEAS, "Suggested next step")] + program),
        ]),
        ("Part 3. Methods", [
            ("3.1", "Protocol v1.0 (signed by the PI, 2026-12-02)", [("md", P, "*")]),
            ("3.2", "Variables and definitions", variables),
            ("3.3", "Analysis plan in detail: analysis map and DAG", [
                ("img", pk / "04_analysis_diagram.png", 2, "Analysis map: each question of this paper, its main "
                 "analyses (blue) and sensitivity analyses and controls (green), why each was done, and the table "
                 "that holds it."), ("file", A), ("file", D)]),
            ("3.4", "Data source, data handling and disclosure", [
                ("md", C, "6."), ("md", C, "5."), ("img", HERE / "assets" / "fig_code_workflow.png", 1, "How the code runs, from the Workbench cell "
                 "to this file. Participant-level data never leave the Workbench; only the masked tables file "
                 "does."), ("md", SHARED[0], "*")]),
        ]),
        ("Part 4. Results", [
            ("4.1", "Cohort and how to read the tables", rs_cohort + [
                ("img", pk / "03_cohort_flow.png", 3, "Cohort flow: persons left after each step, persons excluded, "
                 "and why each exclusion was made (masked)."), ("howto",)]),
            ("4.2", "Table 1: who is in the cohort (demographic, socioeconomic, clinical)",
             [("pdf", pk / "02_demographics_socioeconomic.pdf")]),
        ] + res),
        ("Part 5. " + ("What the paper states, and its limitations" if discussion else "Limitations"), [
            ("5.1", "Limitations", discussion + [("md", E, "*"), ("md", C, "7."),
                                                 ("md", L, "6.")]),
        ]),
        ("Part 6. Records", [
            ("6.1", "Sign-off, amendments, IRB and publication record, run log", [
                ("md", C, "Sign-off"), ("md", AM, "*"), ("md", SHARED[1], "*"), ("md", SHARED[2], "*")]),
            ("6.2", "Where each part of the study documents is in this file", [("map",)]),
        ]),
    ], [C, L, P, E, M, AM, FEAS] + SHARED + ([RS] if paper == "2" else [])


# ---------------------------------------------------------------------------------------------------- rendering
CSS_EXTRA = """
.banner { color:#6b7280; font-size:8pt; text-transform:uppercase; letter-spacing:.04em; margin-bottom:2px; }
.chap { font-size:17pt; color:#1e3a8a; margin:22px 0 10px; border-bottom:1.5px solid #c7d2fe; padding-bottom:4px; }
.note { background:#fefce8; border-left:3px solid #ca8a04; padding:5px 10px; margin:6px 0 10px; font-size:8.8pt; }
.map td, .map th { font-size:6.8pt; padding:1px 4px; }
.from { color:#6b7280; font-size:7.5pt; margin:14px 0 0; border-top:0.6px solid #e5e7eb; padding-top:3px;
         break-after: avoid; page-break-after: avoid; }
h2, h3 { break-after: avoid; page-break-after: avoid; }
.wide figure img { max-height: 6.6in; }
blockquote { background:none; border:none; margin:6px 0; padding:0; }
figure { margin: 8px 0 14px; } figcaption { font-size:9pt; margin-bottom:6px; }
"""


def html_page(inner):
    return PD.page("part", inner).replace("</style>", CSS_EXTRA + "</style>")


def item_html(it, paper, used, chap_label, howto):
    kind = it[0]
    if kind == "howto":
        return "<h2>How to read the results tables</h2><p>" + html.escape(howto) + "</p>"
    if kind == "img":
        _, path, num, cap = it
        wide = num == 2           # the analysis map is wide: it gets a landscape page
        return (("<div class='wide'>" if wide else "") + f"<figure><figcaption><b>Figure {num}.</b> {html.escape(cap)}</figcaption>"
                f"{PD.img_tag(path)}</figure>" + ("</div>" if wide else ""))
    if kind == "file":
        used.where[(it[1], "(whole file)")] = chap_label
        body = PD.body_of(DOCS / it[1])
        body = re.sub(r"\s*\(STUDY-LIFECYCLE stage 4\)\. Read with pandas\.read_csv\([^)]*\)\.", ".", body)
        nice = {"ANALYSIS-MAP": "Analysis map: every analysis, why it was done and the table that holds it",
                "VARIABLE_DEFINITIONS": "Full specification of each variable",
                "dag": "Directed acyclic graph (DAG), dagitty syntax"}
        for k, v in nice.items():
            if it[1].startswith(k):
                body = re.sub(r"<h1>[^<]*</h1>", f"<h2>{html.escape(v)}</h2>", body, count=1)
        wide = " wide" if it[1].endswith(".csv") else ""
        return f"<div class='part{wide}'>{body}</div>"
    _, doc, sel = it[:3]
    out = []
    for key, text in used.take(doc, sel, chap_label):
        if doc == FEAS and key.startswith("Literature gap check"):
            text = scan_table(text, paper)
        label = "start" if key == "intro" else key
        out.append(md_html(formal(doc, key, text)))
    return "".join(out)


def contents_pdf(paper, rows, path):
    doc = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.7 * inch)
    body = SS["BodyText"]
    data, st = [["Section", "Page"]], [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2ff")),
                                       ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                                       ("VALIGN", (0, 0), (-1, -1), "TOP")]
    for kind, label, pg in rows:
        if kind == "part":
            st.append(("BACKGROUND", (0, len(data)), (-1, len(data)), colors.HexColor("#f8fafc")))
            data.append([Paragraph(f"<b>{html.escape(label)}</b>", body), str(pg)])
        else:
            data.append([Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;" + html.escape(label), body), str(pg)])
    t = Table(data, colWidths=[6.0 * inch, 0.8 * inch], repeatRows=1)
    t.setStyle(TableStyle(st))
    doc.build([Paragraph(TITLE[paper], SS["Title"]),
               Paragraph("UTI Research Program, shared data source U01 v4. All of Us Controlled Tier, CDR v9 "
                         "C2025Q4R6 (data through 2025-01-01). Final version: protocol v1.0 signed by the PI "
                         "(Dra. Yaritza Inostroza-Nieves) on 2026-12-02. Everything produced for this paper in one "
                         "file, in reading order: summary, background, methods, results, limitations and records. "
                         "Each study document is placed by topic; the last chapter shows where each of its parts is. "
                         "Masked aggregates only: counts 1-20 are not shown (All of Us policy). Where a value is "
                         "limited, the description above its table says why. The Workbench notebook (code) is in "
                         "GitHub. Page numbers are at the bottom right of every page.", body),
               Spacer(1, 10), Paragraph("Contents (also in the PDF bookmarks)", SS["Heading3"]), t])


def stamp(page, text_top, n, total):
    w, h = float(page.mediabox.width), float(page.mediabox.height)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h))
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#6b7280"))
    if text_top:
        c.drawRightString(w - 0.5 * inch, h - 0.3 * inch, text_top)
    c.setFillColor(colors.white)
    c.rect(w - 1.6 * inch, 0.18 * inch, 1.1 * inch, 0.2 * inch, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#374151"))
    c.drawRightString(w - 0.5 * inch, 0.3 * inch, f"Page {n} of {total}")
    c.save()
    page.merge_page(PdfReader(BytesIO(buf.getvalue())).pages[0])


def map_html(used):
    rows = "".join(f"<tr><td>{html.escape(short(d))}</td><td>{html.escape('start' if k == 'intro' else k)}</td>"
                   f"<td>{html.escape(ch)}</td></tr>" for (d, k), ch in used.where.items())
    return ("<p>Every section of every study document used for this paper, and the chapter of this file that holds "
            "it. The documents themselves are unchanged in GitHub (docs/UTI-ABX/). Each section is printed once.</p>"
            "<table class='map'><tr><th>Document</th><th>Section</th><th>Chapter in this file</th></tr>" + rows
            + "</table>")


LIG = {"\ufb01": "fi", "\ufb02": "fl", "\ufb00": "ff", "\ufb03": "ffi", "\ufb04": "ffl"}


def norm(s):
    for a, b in LIG.items():
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main(pack, paper, out):
    pk, tmp = Path(pack), Path(tempfile.mkdtemp())
    parts, docs = plan(paper, pk)
    howto = (pk / "05_how_to_read.txt").read_text()
    used = Used()
    # 1. Segments in reading order. A packet PDF is its own segment; HTML chapters of the same part flow on in one
    #    segment (no new page for each chapter). Each part starts on a new page.
    segs, jobs, cur = [], [], None

    def close():
        nonlocal cur
        if cur and cur["html"]:
            hp, pp = tmp / f"s{len(jobs):03d}.html", tmp / f"s{len(jobs):03d}.pdf"
            hp.write_text(html_page("".join(cur["html"])))
            jobs.append((str(hp), str(pp)))
            cur["path"] = pp
            segs.append(cur)
        cur = None

    for part, chs in parts:
        close()
        for num, title, items in chs:
            label, head = f"{num} {title}", True
            land = all(it[0] in ("img", "file") for it in items)   # figures and wide tables: one landscape run
            if land:
                if cur is None:
                    cur = {"path": None, "html": [], "chapters": []}
                cur["html"].append("<div class='wide'>")
            for it in items:
                if it[0] == "pdf":
                    close()
                    segs.append({"path": it[1], "html": None, "chapters": [(part, label)] if head else []})
                    head = False
                    continue
                if cur is None:
                    cur = {"path": None, "html": [], "chapters": []}
                if head:
                    cur["html"].append(f"<h1 class='chap'>{html.escape(label)}</h1>")
                    cur["chapters"].append((part, label))
                    head = False
                cur["html"].append(map_html(used) if it[0] == "map" else item_html(it, paper, used, label, howto))
            if land:
                cur["html"].append("</div>")
    close()
    used.check(docs)
    placed = {Path(s["path"]).name for s in segs}
    sec = [l.split("\t")[0] for l in (pk / "05_sections.txt").read_text().splitlines() if l]
    lost = [k for k in sec if f"05_section_{k}.pdf" not in placed]
    if lost:
        raise SystemExit("results sections not placed: " + ", ".join(lost))
    PD.to_pdf(jobs)
    # 2. Where each chapter starts inside its segment (HTML chapters are found by their heading text).
    offs = []                       # per segment: [(part, label, page offset)]
    for s in segs:
        r = PdfReader(str(s["path"]))
        s["n"] = len(r.pages)
        found, k = [], 0
        texts = [norm(pg.extract_text() or "") for pg in r.pages] if s["html"] else []
        for part, label in s["chapters"]:
            if s["html"]:
                key = norm(label)[:40]
                while k < len(texts) and key not in texts[k]:
                    k += 1
                if k == len(texts):
                    raise SystemExit(f"chapter heading not found in its pages: {label}")
            found.append((part, label, k))
        offs.append(found)
    # 3. Contents (its length shifts every page number, so it is built twice), bookmarks, stamps.
    cp = tmp / "contents.pdf"
    ncont = 1
    for _ in range(2):
        page, rows, seen, starts = ncont + 1, [], set(), []
        for s, found in zip(segs, offs):
            for part, label, k in found:
                if part not in seen:
                    rows.append(("part", part, page + k))
                    seen.add(part)
                rows.append(("chap", label, page + k))
                starts.append((part, label, page + k))
            page += s["n"]
        contents_pdf(paper, rows, cp)
        ncont = len(PdfReader(str(cp)).pages)
    total = page - 1
    w = PdfWriter()
    w.append(str(cp))
    for s in segs:
        w.append(PdfReader(str(s["path"])))
    part_marks = {}
    for part, label, pg in starts:
        if part not in part_marks:
            part_marks[part] = w.add_outline_item(part, pg - 1)
        w.add_outline_item(label[:90], pg - 1, parent=part_marks[part])
    for i, pg in enumerate(w.pages):
        cur_ch = [f"{a.split('.')[0]} | {b}" for a, b, st in starts if st <= i + 1]
        stamp(pg, cur_ch[-1][:110] if cur_ch else "", i + 1, total)
    w.add_metadata({"/Title": TITLE[paper]})
    with open(out, "wb") as fh:
        w.write(fh)
    print(out, "pages:", total, "| chapters:", len(starts), "| document sections placed:", len(used.where))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
