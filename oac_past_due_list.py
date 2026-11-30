"""
Step 5: Past-due RFI list for the weekly OAC meeting.

My question: Which open RFIs are past due, oldest first, and who owes
the answer? I want a one-page Excel list I can hand out at the OAC
(Owner-Architect-Contractor) meeting so the design team sees exactly
what is holding up the field.

Judgment calls:
  - "As of" date is the export date, 2026-10-30 (README.md).
  - Past due = status is Open AND date_required is before 2026-10-30.
  - "Oldest first" = most days past due first.
  - Void RFIs are left out (they are never Open anyway).
  - A second sheet lists open RFIs that are not yet late, so the meeting
    can see what is coming due.

Output: outputs/OAC_past_due_RFIs.xlsx
"""
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

AS_OF = pd.Timestamp("2026-10-30")
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)
XLSX = OUT / "OAC_past_due_RFIs.xlsx"

# --- Load and filter -----------------------------------------------------
df = pd.read_csv("rfi_log.csv", parse_dates=["date_submitted", "date_required", "date_answered"])
open_rfis = df[df["status"] == "Open"].copy()
open_rfis["days_open"] = (AS_OF - open_rfis["date_submitted"]).dt.days
open_rfis["days_past_due"] = (AS_OF - open_rfis["date_required"]).dt.days

past_due = open_rfis[open_rfis["date_required"] < AS_OF].sort_values("days_past_due", ascending=False)
coming_due = open_rfis[open_rfis["date_required"] >= AS_OF].sort_values("date_required")

# Columns in the order a PM would read them, with plain-English headers.
columns = {
    "rfi_id": "RFI",
    "subject": "Subject",
    "discipline": "Discipline",
    "assigned_to": "Ball in court",
    "submitted_by": "Raised by",
    "priority": "Priority",
    "date_submitted": "Submitted",
    "date_required": "Answer due",
    "days_open": "Days open",
    "days_past_due": "Days past due",
    "cost_impact": "Cost impact",
    "schedule_impact_days": "Schedule impact (days)",
}
past_due_sheet = past_due[list(columns)].rename(columns=columns)
coming_sheet = coming_due[list(columns)].rename(columns=columns).drop(columns="Days past due")

# Summary: who owes the most late answers
summary = (
    past_due.groupby("assigned_to")
    .agg(past_due_rfis=("rfi_id", "count"),
         oldest_days_past_due=("days_past_due", "max"),
         avg_days_past_due=("days_past_due", "mean"))
    .round(1)
    .sort_values("past_due_rfis", ascending=False)
    .reset_index()
    .rename(columns={"assigned_to": "Ball in court", "past_due_rfis": "Past-due RFIs",
                     "oldest_days_past_due": "Oldest (days past due)",
                     "avg_days_past_due": "Average days past due"})
)

# --- Write the workbook --------------------------------------------------
with pd.ExcelWriter(XLSX, engine="openpyxl", date_format="YYYY-MM-DD", datetime_format="YYYY-MM-DD") as xw:
    past_due_sheet.to_excel(xw, sheet_name="Past due", index=False, startrow=2)
    summary.to_excel(xw, sheet_name="Summary", index=False, startrow=2)
    coming_sheet.to_excel(xw, sheet_name="Open - not yet due", index=False, startrow=2)

# --- Make it readable when printed ---------------------------------------
wb = load_workbook(XLSX)
titles = {
    "Past due": f"Canyon View MOB - Open RFIs past due as of {AS_OF:%B %d, %Y} ({len(past_due)} RFIs, oldest first)",
    "Summary": f"Past-due RFIs by who owes the answer, as of {AS_OF:%B %d, %Y}",
    "Open - not yet due": f"Open RFIs not yet past due as of {AS_OF:%B %d, %Y} ({len(coming_due)} RFIs)",
}
header_fill = PatternFill("solid", fgColor="1F3864")
late_fill = PatternFill("solid", fgColor="F8CBAD")  # highlight > 90 days past due
for ws in wb.worksheets:
    ws["A1"] = titles[ws.title]
    ws["A1"].font = Font(bold=True, size=13)
    for cell in ws[3]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    # Column widths based on content
    for col in ws.iter_cols(min_row=3):
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(width + 2, 9), 48)
    ws.freeze_panes = "A4"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "3:3"

ws = wb["Past due"]
dpd_col = list(columns.values()).index("Days past due") + 1
for row in ws.iter_rows(min_row=4, max_row=ws.max_row):
    if row[dpd_col - 1].value is not None and row[dpd_col - 1].value > 90:
        for c in row:
            c.fill = late_fill
ws.cell(row=ws.max_row + 2, column=1,
        value="Shaded rows: more than 90 days past due. Source: rfi_log.csv, exported 2026-10-30.").font = Font(italic=True)
wb.save(XLSX)

# --- Print the key numbers -----------------------------------------------
print(f"Open RFIs: {len(open_rfis)} | past due: {len(past_due)} | not yet due: {len(coming_due)}")
print(f"More than 90 days past due: {(past_due['days_past_due'] > 90).sum()}")
print("\nBy ball in court:\n", summary.to_string(index=False))
print("\nPast-due list:\n", past_due[["rfi_id", "subject", "assigned_to", "priority", "days_past_due", "cost_impact", "schedule_impact_days"]].to_string(index=False))
print("\nNot yet due:\n", coming_due[["rfi_id", "subject", "assigned_to", "date_required"]].to_string(index=False))
print(f"\nSaved {XLSX}")
