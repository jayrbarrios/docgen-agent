"""Build a proposal-style Word document from a spec dict (see SPEC.md).

Pure python-docx, so it runs anywhere — no Office, no GPU.
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from ..theme import resolve


def _rgb(h):
    return RGBColor.from_string(h)


def _shade(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _add_table(doc, columns, rows, theme):
    t = doc.add_table(rows=1, cols=len(columns))
    t.style = "Table Grid"
    for i, col in enumerate(columns):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(col))
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = _rgb(theme["on_primary"])
        _shade(cell, theme["primary"])
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row[: len(columns)]):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run("" if val is None else str(val))
            run.font.size = Pt(10)


def build_proposal(spec: dict, out_path: str) -> str:
    theme = resolve(spec.get("theme"))
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)

    # Title
    p = doc.add_paragraph()
    r = p.add_run(spec.get("title", "Untitled Proposal"))
    r.bold = True
    r.font.size = Pt(26)
    r.font.color.rgb = _rgb(theme["text"])

    if spec.get("subtitle"):
        sp = doc.add_paragraph()
        sr = sp.add_run(spec["subtitle"])
        sr.bold = True
        sr.font.size = Pt(14)
        sr.font.color.rgb = _rgb(theme["primary"])

    for m in spec.get("meta", []):
        mp = doc.add_paragraph()
        a = mp.add_run(f'{m.get("label", "")}: ')
        a.bold = True
        a.font.size = Pt(10)
        a.font.color.rgb = _rgb(theme["muted"])
        b = mp.add_run(str(m.get("value", "")))
        b.font.size = Pt(10)
        b.font.color.rgb = _rgb(theme["muted"])

    doc.add_paragraph()

    for sec in spec.get("sections", []):
        h = doc.add_paragraph()
        hr = h.add_run(sec.get("heading", ""))
        hr.bold = True
        hr.font.size = Pt(15)
        hr.font.color.rgb = _rgb(theme["primary"])
        h.space_before = Pt(8)

        body = sec.get("body") or ""
        for para in body.split("\n\n"):
            if para.strip():
                doc.add_paragraph(para.strip())

        for bullet in sec.get("bullets", []):
            doc.add_paragraph(str(bullet), style="List Bullet")

        tbl = sec.get("table")
        if tbl and tbl.get("columns"):
            _add_table(doc, tbl["columns"], tbl.get("rows", []), theme)
            doc.add_paragraph()

    doc.save(out_path)
    return out_path
