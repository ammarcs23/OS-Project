from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment,
                              Border, Side, GradientFill)
from openpyxl.utils import get_column_letter
from tkinter import filedialog


def export_to_excel(result_data, avg_wt, avg_tat, algo_name):
    """
    result_data : list of dicts with keys:
                  pid, arrival, burst, priority, quantum,
                  completion, turnaround, waiting, response
    avg_wt      : float
    avg_tat     : float
    algo_name   : str
    """
    file_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel files", "*.xlsx")],
        title="Save Simulation Results"
    )
    if not file_path:
        return False

    wb = Workbook()
    ws = wb.active
    ws.title = "Simulation Results"

    # ── Styles ──────────────────────────────────────────────────────────────
    dark_fill   = PatternFill("solid", fgColor="0D1117")
    header_fill = PatternFill("solid", fgColor="1F2D40")
    odd_fill    = PatternFill("solid", fgColor="1C2333")
    even_fill   = PatternFill("solid", fgColor="1A2030")
    best_fill   = PatternFill("solid", fgColor="0D2A1A")
    worst_fill  = PatternFill("solid", fgColor="2A0D0D")
    meta_fill   = PatternFill("solid", fgColor="161B22")

    accent_font  = Font(name="Consolas", color="58A6FF", bold=True, size=11)
    header_font  = Font(name="Consolas", color="58A6FF", bold=True, size=10)
    body_font    = Font(name="Consolas", color="E6EDF3", size=10)
    muted_font   = Font(name="Consolas", color="8B949E", size=10)
    green_font   = Font(name="Consolas", color="3FB950", bold=True, size=10)
    red_font     = Font(name="Consolas", color="F85149", bold=True, size=10)
    title_font   = Font(name="Consolas", color="E6EDF3", bold=True, size=14)

    thin_side  = Side(style="thin",   color="2D3748")
    thick_side = Side(style="medium", color="30363D")

    cell_border = Border(
        left=thin_side, right=thin_side,
        top=thin_side,  bottom=thin_side
    )
    outer_border = Border(
        left=thick_side, right=thick_side,
        top=thick_side,  bottom=thick_side
    )

    center = Alignment(horizontal="center", vertical="center")
    left   = Alignment(horizontal="left",   vertical="center")

    # ── Column widths ────────────────────────────────────────────────────────
    col_defs = [
        ("PID",          10),
        ("Arrival Time", 14),
        ("Burst Time",   13),
        ("Priority",     11),
        ("Quantum",      10),
        ("Completion",   13),
        ("Turnaround",   13),
        ("Waiting",      11),
        ("Response",     11),
    ]
    for ci, (_, width) in enumerate(col_defs, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = width

    # ── Title row ────────────────────────────────────────────────────────────
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A1:I1")
    title_cell = ws["A1"]
    title_cell.value        = f"Process Scheduling Simulator  —  {algo_name}"
    title_cell.font         = title_font
    title_cell.fill         = header_fill
    title_cell.alignment    = center
    title_cell.border       = outer_border

    # ── Header row ───────────────────────────────────────────────────────────
    ws.row_dimensions[2].height = 22
    for ci, (label, _) in enumerate(col_defs, start=1):
        c = ws.cell(row=2, column=ci, value=label)
        c.font      = header_font
        c.fill      = header_fill
        c.alignment = center
        c.border    = cell_border

    # ── Data rows ────────────────────────────────────────────────────────────
    if not result_data:
        wb.save(file_path)
        return True

    wait_times = [r["waiting"] for r in result_data]
    min_wt = min(wait_times)
    max_wt = max(wait_times)

    for ri, row in enumerate(result_data):
        excel_row = ri + 3
        ws.row_dimensions[excel_row].height = 20

        is_best  = (row["waiting"] == min_wt)
        is_worst = (row["waiting"] == max_wt and len(result_data) > 1)

        if is_best:
            row_fill = best_fill
            row_font = green_font
        elif is_worst:
            row_fill = worst_fill
            row_font = red_font
        elif ri % 2 == 0:
            row_fill = odd_fill
            row_font = body_font
        else:
            row_fill = even_fill
            row_font = body_font

        values = [
            row["pid"],
            row["arrival"],
            row["burst"],
            row["priority"],
            row["quantum"],
            row["completion"],
            row["turnaround"],
            row["waiting"],
            row["response"],
        ]

        for ci, val in enumerate(values, start=1):
            c = ws.cell(row=excel_row, column=ci, value=val)
            c.font      = row_font
            c.fill      = row_fill
            c.alignment = center
            c.border    = cell_border

    # ── Summary rows ─────────────────────────────────────────────────────────
    last_data_row = len(result_data) + 3
    gap_row       = last_data_row
    summary_row1  = gap_row + 1
    summary_row2  = gap_row + 2

    # gap
    ws.row_dimensions[gap_row].height = 8
    for ci in range(1, 10):
        ws.cell(row=gap_row, column=ci).fill = dark_fill

    for excel_row, label, value in [
        (summary_row1, "Average Waiting Time",    round(avg_wt,  2)),
        (summary_row2, "Average Turnaround Time", round(avg_tat, 2)),
    ]:
        ws.row_dimensions[excel_row].height = 20
        ws.merge_cells(f"A{excel_row}:G{excel_row}")
        lc = ws.cell(row=excel_row, column=1, value=label)
        lc.font      = muted_font
        lc.fill      = meta_fill
        lc.alignment = left
        lc.border    = cell_border

        vc = ws.cell(row=excel_row, column=8, value=value)
        vc.font      = accent_font
        vc.fill      = meta_fill
        vc.alignment = center
        vc.border    = cell_border

        # fill column 9 too
        xc = ws.cell(row=excel_row, column=9)
        xc.fill   = meta_fill
        xc.border = cell_border

    # ── Freeze top rows ───────────────────────────────────────────────────────
    ws.freeze_panes = "A3"

    wb.save(file_path)
    return True
