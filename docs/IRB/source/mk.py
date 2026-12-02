"""Helpers: build a DOCX that reuses the approved example's styles and page setup.
Markup per line: '# ' Heading 1, '## ' Heading 2, '^ ' centered bold title,
'**x**' bold, '[[x]]' yellow-highlighted placeholder, '- ' bullet (• prefix as in the example),
'  - ' sub-bullet ('-' prefix, indented), '' blank paragraph."""
import re, copy, docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX

TOKEN = re.compile(r"(\*\*.+?\*\*|\[\[.+?\]\])")


def blank_from(example):
    d = docx.Document(example)
    body = d.element.body
    for el in list(body):
        if el.tag.endswith("sectPr"):
            continue
        body.remove(el)
    return d


def runs(p, text, bold=None, size=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("[["):
            r = p.add_run("[" + part[2:-2] + "]"); r.bold = True
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else:
            r = p.add_run(part)
            if bold: r.bold = True
        if size: r.font.size = Pt(size)
    return p


def build(d, text, sizes=(14, 13, 12)):
    title_i = 0
    for line in text.strip("\n").split("\n"):
        if line.startswith("# "):
            d.add_paragraph(line[2:], style="Heading 1")
        elif line.startswith("## "):
            d.add_paragraph(line[3:], style="Heading 2")
        elif line.startswith("^ "):
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            runs(p, line[2:], bold=True, size=sizes[min(title_i, len(sizes) - 1)]); title_i += 1
        elif line.startswith("  - "):
            p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.5)
            runs(p, "- " + line[4:])
        elif line.startswith("- "):
            p = d.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25)
            runs(p, "• " + line[2:])
        elif line == "":
            d.add_paragraph()
        else:
            runs(d.add_paragraph(), line)
    return d


def table(d, rows, widths=None, header=True):
    t = d.add_table(rows=0, cols=len(rows[0]))
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)
    for i, row in enumerate(rows):
        cells = t.add_row().cells
        for j, val in enumerate(row):
            p = cells[j].paragraphs[0]
            runs(p, val, bold=(header and i == 0) or (not header and j == 0))
            for r in p.runs: r.font.size = Pt(10)
            if widths: cells[j].width = Inches(widths[j])
    if widths:
        t.autofit = False
        for j, w in enumerate(widths):
            t.columns[j].width = Inches(w)
    d.add_paragraph()
    return t
