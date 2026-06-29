"""Build a themed PowerPoint deck from a spec dict (see SPEC.md).

Pure python-pptx. Each slide declares a `layout`: title | section | bullets |
table | text | closing. The theme's primary color drives title bars and accents.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from ..theme import resolve


def _c(h):
    return RGBColor.from_string(h)


def build_presentation(spec: dict, out_path: str) -> str:
    theme = resolve(spec.get("theme"))
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    SW, SH = prs.slide_width, prs.slide_height

    def bg(slide, hexc):
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = _c(hexc)

    def rect(slide, x, y, w, h, hexc):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
        shp.fill.solid()
        shp.fill.fore_color.rgb = _c(hexc)
        shp.line.fill.background()
        shp.shadow.inherit = False
        return shp

    def textbox(slide, x, y, w, h, text, size, color, bold=False,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
        tb = slide.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        p = tf.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.name = "Arial"
        run.font.color.rgb = _c(color)
        return tb

    def content_header(slide, title):
        rect(slide, 0, 0, SW, Inches(1.1), theme["primary"])
        textbox(slide, Inches(0.6), Inches(0.18), SW - Inches(1.2), Inches(0.8),
                title, 26, theme["on_primary"], bold=True, anchor=MSO_ANCHOR.MIDDLE)

    for s in spec.get("slides", []):
        layout = s.get("layout", "bullets")
        slide = prs.slides.add_slide(blank)
        bg(slide, theme["bg"])

        if layout in ("title", "closing"):
            rect(slide, 0, Inches(2.4), SW, Inches(2.7), theme["primary"])
            textbox(slide, Inches(0.8), Inches(2.55), SW - Inches(1.6), Inches(1.6),
                    s.get("title", ""), 40, theme["on_primary"], bold=True,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            if s.get("subtitle"):
                textbox(slide, Inches(0.8), Inches(4.15), SW - Inches(1.6), Inches(0.8),
                        s["subtitle"], 18, theme["on_primary"], align=PP_ALIGN.CENTER)

        elif layout == "section":
            rect(slide, 0, 0, Inches(0.35), SH, theme["primary"])
            textbox(slide, Inches(0.9), Inches(3.0), SW - Inches(1.8), Inches(1.5),
                    s.get("title", ""), 34, theme["primary"], bold=True, anchor=MSO_ANCHOR.MIDDLE)

        elif layout == "table":
            content_header(slide, s.get("title", ""))
            cols, rows = s.get("columns", []), s.get("rows", [])
            if cols:
                nr, nc = len(rows) + 1, len(cols)
                gt = slide.shapes.add_table(nr, nc, Inches(0.7), Inches(1.5),
                                            SW - Inches(1.4), Inches(0.4) * nr).table
                for j, col in enumerate(cols):
                    cell = gt.cell(0, j)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = _c(theme["primary"])
                    cell.text = str(col)
                    rn = cell.text_frame.paragraphs[0].runs[0]
                    rn.font.size, rn.font.bold = Pt(12), True
                    rn.font.color.rgb = _c(theme["on_primary"])
                    rn.font.name = "Arial"
                for ri, rdata in enumerate(rows, start=1):
                    for j, val in enumerate(rdata[:nc]):
                        cell = gt.cell(ri, j)
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = _c("FFFFFF")
                        cell.text = "" if val is None else str(val)
                        para = cell.text_frame.paragraphs[0]
                        if para.runs:
                            para.runs[0].font.size = Pt(11)
                            para.runs[0].font.name = "Arial"
                            para.runs[0].font.color.rgb = _c(theme["text"])

        elif layout == "text":
            content_header(slide, s.get("title", ""))
            textbox(slide, Inches(0.7), Inches(1.5), SW - Inches(1.4), SH - Inches(2.0),
                    s.get("body", ""), 16, theme["text"])

        else:  # bullets
            content_header(slide, s.get("title", ""))
            tb = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), SW - Inches(1.4), SH - Inches(2.0))
            tf = tb.text_frame
            tf.word_wrap = True
            first = True
            for b in s.get("bullets", []):
                p = tf.paragraphs[0] if first else tf.add_paragraph()
                first = False
                run = p.add_run()
                run.text = "•  " + str(b)
                run.font.size = Pt(18)
                run.font.name = "Arial"
                run.font.color.rgb = _c(theme["text"])
                p.space_after = Pt(10)

    prs.save(out_path)
    return out_path
