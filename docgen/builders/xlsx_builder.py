"""Build an Excel report from a spec dict (see SPEC.md).

Uses openpyxl. Total rows are written as live SUM() formulas (not hardcoded), so
the workbook stays dynamic; run a recalc pass to populate cached values.
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

from ..theme import resolve

_THIN = Side(style="thin", color="D0D5DD")
_BORDER = Border(left=_THIN, right=_THIN, top=_THIN, bottom=_THIN)


def _isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def build_report(spec: dict, out_path: str) -> str:
    theme = resolve(spec.get("theme"))
    wb = Workbook()
    sheets = spec.get("sheets") or [{"name": "Report", "tables": spec.get("tables", [])}]

    for idx, sh in enumerate(sheets):
        ws = wb.active if idx == 0 else wb.create_sheet()
        ws.title = (sh.get("name") or "Sheet")[:31]
        ws.sheet_view.showGridLines = False
        row = 1
        frozen = False

        if idx == 0 and spec.get("title"):
            c = ws.cell(row=row, column=1, value=spec["title"])
            c.font = Font(name="Arial", size=16, bold=True, color=theme["text"])
            row += 2

        for k_i, k in enumerate(sh.get("kpis", [])):
            col = 1 + k_i * 2
            lc = ws.cell(row=row, column=col, value=k.get("label", ""))
            lc.font = Font(name="Arial", size=9, bold=True, color=theme["muted"])
            vc = ws.cell(row=row + 1, column=col, value=k.get("value"))
            vc.font = Font(name="Arial", size=18, bold=True, color=theme["primary"])
            if _isnum(k.get("value")):
                vc.number_format = "#,##0.00"
        if sh.get("kpis"):
            row += 3

        for tbl in sh.get("tables", []):
            cols = tbl.get("columns", [])
            if not cols:
                continue
            if tbl.get("title"):
                tc = ws.cell(row=row, column=1, value=tbl["title"])
                tc.font = Font(name="Arial", size=12, bold=True, color=theme["text"])
                row += 1

            hdr_row = row
            for j, col in enumerate(cols, start=1):
                cell = ws.cell(row=row, column=j, value=col)
                cell.font = Font(name="Arial", size=10, bold=True, color=theme["on_primary"])
                cell.fill = PatternFill("solid", fgColor=theme["primary"])
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = _BORDER
            row += 1

            data_start = row
            for rdata in tbl.get("rows", []):
                for j, val in enumerate(rdata[: len(cols)], start=1):
                    cell = ws.cell(row=row, column=j, value=val)
                    cell.font = Font(name="Arial", size=10)
                    cell.border = _BORDER
                    if _isnum(val):
                        cell.number_format = "#,##0.00"
                        cell.alignment = Alignment(horizontal="right")
                row += 1
            data_end = row - 1

            if tbl.get("total_row") and data_end >= data_start:
                lc = ws.cell(row=row, column=1, value="Total")
                lc.font = Font(name="Arial", size=10, bold=True)
                lc.fill = PatternFill("solid", fgColor=theme["header_tint"])
                lc.border = _BORDER
                for j in range(2, len(cols) + 1):
                    L = get_column_letter(j)
                    cell = ws.cell(row=row, column=j, value=f"=SUM({L}{data_start}:{L}{data_end})")
                    cell.font = Font(name="Arial", size=10, bold=True)
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                    cell.fill = PatternFill("solid", fgColor=theme["header_tint"])
                    cell.border = _BORDER
                row += 1

            if tbl.get("chart") and data_end >= data_start and len(cols) >= 2:
                chart = BarChart()
                chart.title = tbl.get("title", "Chart")
                chart.height, chart.width = 7, 14
                data = Reference(ws, min_col=2, max_col=len(cols), min_row=hdr_row, max_row=data_end)
                cats = Reference(ws, min_col=1, min_row=data_start, max_row=data_end)
                chart.add_data(data, titles_from_data=True)
                chart.set_categories(cats)
                ws.add_chart(chart, f"{get_column_letter(len(cols) + 2)}{hdr_row}")

            if not frozen:
                ws.freeze_panes = ws.cell(row=data_start, column=1)
                frozen = True
            row += 2

        for col_cells in ws.columns:
            width = 12
            letter = get_column_letter(col_cells[0].column)
            for cell in col_cells:
                if cell.value is not None:
                    width = max(width, min(42, len(str(cell.value)) + 2))
            ws.column_dimensions[letter].width = width

    wb.save(out_path)
    return out_path
