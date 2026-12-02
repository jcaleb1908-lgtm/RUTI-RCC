"""Combine one paper's packet into a single PDF with a contents page and bookmarks.

    python reporting/make_complete_pdf.py <packet_dir> <1|2> <out.pdf>

Order: contents, 05 results (summary + every table), 10 workflow / cohort flow / analysis map, 02 Table 1,
the paper's figures (one page each, with caption), 01 definitions, 09 study documents.
Run make_packet_uti.py and make_paper_docs.py on <packet_dir> first. Adds no numbers.
"""
import re
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

TITLE = {"1": "Paper 1 (UTI-ABX): Who gets which antibiotic for a UTI in All of Us",
         "2": "Paper 2 (UTI-CER): Which first antibiotic leads to less UTI recurrence, and which prophylaxis works "
              "best"}
FIGS = {"1": ["fig3_concordance_uncomplicated", "fig4_trend_uncomplicated", "fig5_forest_nonfirstline"],
        "2": ["fig6_forest_qb", "fig7_forest_recurrence", "fig8_forest_prophylaxis"]}
SS = getSampleStyleSheet()


def captions(pack):
    out = {}
    for line in (pack / "08_figure_pack" / "CAPTIONS.md").read_text().splitlines():
        m = re.match(r"- \*\*(\w+)\*\*: (.*)", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def figure_page(png, cap, path):
    doc = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    img = Image(str(png))
    w = 7.3 * inch
    h = img.imageHeight * w / img.imageWidth
    if h > 8.3 * inch:
        h = 8.3 * inch
        w = img.imageWidth * h / img.imageHeight
    img.drawWidth, img.drawHeight = w, h
    doc.build([Paragraph("<b>Figure.</b> " + cap, SS["BodyText"]), Spacer(1, 8), img])


def contents_page(paper, rows, path):
    doc = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                            topMargin=0.7 * inch, bottomMargin=0.7 * inch)
    body = SS["BodyText"]
    t = Table([["Section", "Page"]] + [[Paragraph(a, body), str(b)] for a, b in rows],
              colWidths=[6.0 * inch, 0.8 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2ff")),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    doc.build([Paragraph(TITLE[paper], SS["Title"]),
               Paragraph("UTI Research Program, shared data source U01 v4. All of Us Controlled Tier, CDR v9 "
                         "C2025Q4R6 (data through 2025-01-01). Final version: protocol v1.0 signed by the PI "
                         "(Dra. Yaritza Inostroza-Nieves) on 2026-12-02. Everything produced for this paper in one file. "
                         "Masked aggregates only: counts 1-20 are not shown (All of Us policy). Where a value is "
                         "limited, the description above its table says why. The Workbench notebook (code) is in "
                         "GitHub.", body),
               Spacer(1, 10), Paragraph("Contents (also in the PDF bookmarks)", SS["Heading3"]), t])


def main(pack, paper, out):
    pack, tmp = Path(pack), Path(tempfile.mkdtemp())
    cap = captions(pack)
    parts = [("Summary of findings and every results table", pack / "05_results_by_question.pdf"),
             ("How the code runs, cohort flow and analysis map", pack / "10_workflow_and_analysis_map.pdf"),
             ("Table 1: who is in the cohort (demographic, socioeconomic, clinical)",
              pack / "02_demographics_socioeconomic.pdf")]
    for f in FIGS[paper]:
        fp = tmp / f"{f}.pdf"
        figure_page(pack / "08_figure_pack" / f"{f}.png", cap[f], fp)
        parts.append(("Figure: " + cap[f].split(". ")[0], fp))
    parts += [("Definitions: every variable, model and code list", pack / "01_variable_definitions.pdf"),
              ("Study documents: concept, literature review, limitations, protocol, measures, analysis map, DAG, "
               "amendments, data plan, IRB record, run log", pack / "09_study_documents_all.pdf")]
    readers = [(a, PdfReader(str(b))) for a, b in parts]
    rows, page = [], 2
    for a, r in readers:
        rows.append((a, page))
        page += len(r.pages)
    cp = tmp / "contents.pdf"
    contents_page(paper, rows, cp)
    w = PdfWriter()
    w.append(str(cp))
    for (a, r), (_, start) in zip(readers, rows):
        w.append(r)
        w.add_outline_item(a[:90], start - 1)
    w.add_metadata({"/Title": TITLE[paper]})
    with open(out, "wb") as fh:
        w.write(fh)
    print(out, "pages:", page - 1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
