from openpyxl import Workbook
from tkinter import filedialog


def export_to_excel(data):

    file_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel files", "*.xlsx")],
        title="Save Excel File"
    )

    if not file_path:
        return

    wb = Workbook()
    ws = wb.active

    ws.append(["PID", "Arrival", "Burst", "Priority", "Completion", "Turnaround", "Waiting"])

    for row in data:
        ws.append(row)

    wb.save(file_path)