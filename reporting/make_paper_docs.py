"""Add the study documents and the workflow PDF to a paper packet built by make_packet_uti.py.

    python reporting/make_paper_docs.py <packet_dir> <1|2>

Writes (packet_dir):
  09_study_documents/NN_<name>.pdf     every STUDY-LIFECYCLE document of the paper (docs/UTI-ABX/), one PDF each
  09_study_documents_all.pdf           the same documents in one PDF, in lifecycle order
  10_workflow_and_analysis_map.pdf     code workflow, cohort flow and analysis map (3 pages)
Needs pandoc and node with Playwright (HTML is printed to PDF in Chromium). No counts are added: the documents hold
no participant data and the figures come from the masked packet.
"""
import base64
import csv
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs" / "UTI-ABX"
SHARED_HEAD = ["FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md"]
SHARED_TAIL = ["DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md", "IRB-AND-PUBLICATION-RECORD-UTI-ABX-2026-11-29.md",
               "RUN-LOG-UTI-ABX-2026-11-29.md"]
PAPER_DOCS = {
    "1": ["CONCEPT-UTI-ABX-2026-11-29.md", "LIT-REVIEW-UTI-ABX-2026-11-29.md",
          "EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md", "PROTOCOL-UTI-ABX-2026-11-29-v0.1.md",
          "MEASURES-UTI-ABX-2026-11-29.md", "VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv",
          "ANALYSIS-MAP-UTI-ABX-2026-11-29.csv", "dag-UTI-ABX.txt", "AMENDMENTS-UTI-ABX-2026-11-29.md"],
    "2": ["CONCEPT-UTI-CER-2026-11-29.md", "LIT-REVIEW-UTI-CER-2026-11-29.md",
          "EXPECTED-LIMITATIONS-UTI-CER-2026-11-29.md", "PROTOCOL-UTI-CER-2026-11-29-v0.1.md",
          "MEASURES-UTI-CER-2026-11-29.md", "ANALYSIS-MAP-UTI-CER-2026-11-29.csv", "dag-UTI-CER.txt",
          "AMENDMENTS-UTI-CER-2026-11-29.md", "RESULTS-SUMMARY-UTI-CER-2026-11-29.md"],
}
TITLE = {"1": "UTI-ABX paper 1: who gets which antibiotic for a UTI in All of Us",
         "2": "UTI-CER paper 2: which first antibiotic leads to less UTI recurrence in All of Us"}
CSS = """
@page { size: Letter; margin: 0.6in 0.55in; }
body { font-family: 'Noto Sans', 'DejaVu Sans', Arial, sans-serif; font-size: 9.5pt; color: #111827; line-height: 1.38; }
h1 { font-size: 15pt; color: #1e3a8a; margin: 0 0 6px; } h2 { font-size: 12pt; color: #1e3a8a; margin: 14px 0 4px; }
h3 { font-size: 10.5pt; margin: 10px 0 3px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 7.6pt; page-break-inside: auto; }
th, td { border: 0.6px solid #cbd5e1; padding: 3px 4px; vertical-align: top; text-align: left; }
th { background: #eef2ff; } tr { page-break-inside: avoid; }
code { font-size: 8pt; background: #f1f5f9; padding: 0 2px; word-break: break-all; }
pre { font-size: 7.6pt; background: #f8fafc; border: 0.6px solid #e2e8f0; padding: 6px; white-space: pre-wrap; }
blockquote { margin: 6px 0; padding: 4px 10px; background: #f1f5f9; border-left: 3px solid #94a3b8; }
@page wide { size: Letter landscape; margin: 0.5in; }
.wide { page: wide; }
.doc { page-break-after: always; } .doc:last-child { page-break-after: auto; }
.src { color: #6b7280; font-size: 7.5pt; margin-bottom: 8px; }
.foot { color: #6b7280; font-size: 7.5pt; margin-top: 10px; }
img { max-width: 100%; max-height: 8.9in; }
"""


def body_of(path):
    """One document as an HTML fragment (YAML front matter dropped)."""
    p = Path(path)
    if p.suffix == ".md":
        t = p.read_text()
        if t.startswith("---"):
            t = t.split("---", 2)[2]
        return subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=t, capture_output=True, text=True,
                              check=True).stdout
    if p.suffix == ".csv":
        lines = p.read_text().splitlines()
        notes = [l.lstrip("# ") for l in lines if l.startswith("#")]
        rows = list(csv.reader([l for l in lines if not l.startswith("#")]))
        h = f"<h1>{html.escape(p.stem)}</h1>" + "".join(f"<p>{html.escape(n)}</p>" for n in notes)
        h += "<table><tr>" + "".join(f"<th>{html.escape(c)}</th>" for c in rows[0]) + "</tr>"
        h += "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
        return h + "</table>"
    return f"<h1>{html.escape(p.name)}</h1><pre>{html.escape(p.read_text())}</pre>"


def page(title, inner):
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{inner}</body></html>")


def to_pdf(jobs):
    """jobs: [(html_path, pdf_path)]; printed in one Chromium session (Playwright for node)."""
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          "for (const [h,o] of " + json.dumps(jobs) + "){await p.goto('file://'+h);"
          "await p.pdf({path:o,format:'Letter',printBackground:true,preferCSSPageSize:true});}await b.close();})();")
    subprocess.run(["node", "-e", js], check=True)


def img_tag(path):
    return f"<img src='data:image/png;base64,{base64.b64encode(Path(path).read_bytes()).decode()}'>"


def main(packet, paper):
    out = Path(packet)
    files = SHARED_HEAD + PAPER_DOCS[paper] + SHARED_TAIL
    ddir = out / "09_study_documents"
    ddir.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    jobs, parts = [], []
    for i, f in enumerate(files, 1):
        frag = body_of(DOCS / f) + f"<div class='foot'>Source: RUTI-RCC docs/UTI-ABX/{f}</div>"
        cls = "doc wide" if f.endswith(".csv") else "doc"
        frag = f"<div class='{cls}'>{frag}</div>"
        parts.append(frag)
        h = tmp / f"{i:02d}.html"
        h.write_text(page(f, frag))
        jobs.append((str(h), str(ddir / f"{i:02d}_{Path(f).stem}.pdf")))
    toc = "<div class='doc'><h1>" + html.escape(TITLE[paper]) + ": study documents</h1><p>All of Us Controlled Tier, " \
          "CDR v9 C2025Q4R6. STUDY-LIFECYCLE documents in order. No participant data; masked aggregates only. Every " \
          "estimate is exploratory (DEV0).</p><ol>" + "".join(f"<li>{html.escape(f)}</li>" for f in files) + "</ol></div>"
    h = tmp / "all.html"
    h.write_text(page(TITLE[paper], toc + "".join(parts)))
    jobs.append((str(h), str(out / "09_study_documents_all.pdf")))
    wf = [("1. Code workflow", "How the code runs, from the Workbench cell to the packet. Participant-level data never "
           "leave the Workbench; only the masked tables file does.", HERE / "assets" / "fig_code_workflow.png"),
          ("2. Cohort flow", "Persons left after each step, persons excluded, and why each exclusion was made.",
           out / "03_cohort_flow.png"),
          ("3. Analysis map", "Each question of this paper, its main analyses (blue) and sensitivity analyses and "
           "controls (green), why each was done, and the table that holds it.", out / "04_analysis_diagram.png")]
    inner = "".join(f"<div class='doc'>{'<h1>' + html.escape(TITLE[paper]) + ': workflow, cohort flow and analysis map</h1><p class=src>All of Us Controlled Tier, CDR v9 C2025Q4R6. Masked aggregates only (counts 1-20 not shown). All estimates are exploratory.</p>' if k == 0 else ''}"
                    f"<h2>{a}</h2><p>{b}</p>{img_tag(c)}</div>" for k, (a, b, c) in enumerate(wf))
    h = tmp / "wf.html"
    h.write_text(page("workflow", inner))
    jobs.append((str(h), str(out / "10_workflow_and_analysis_map.pdf")))
    to_pdf(jobs)
    print("study documents:", len(files), "| written to", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
