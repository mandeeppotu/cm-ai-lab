"""
Step 4: Analyze the Canyon View MOB RFI log (rfi_log.csv).

Questions answered:
  1. How many days do RFIs take to get answered, by discipline and by
     who they are assigned to?
  2. Which open RFIs are past due as of the data export date?
  3. How many RFIs were submitted each month?

Judgment calls (stated so anyone can check them):
  - Days are CALENDAR days: date_answered minus date_submitted.
  - Void RFIs (withdrawn or duplicate) are left out of EVERY measure.
  - "As of" date is the export date in README.md: 2026-10-30, not today.
  - An open RFI is past due if its date_required is before 2026-10-30.

Outputs go to outputs/.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # draw charts to files, no window needed
import matplotlib.pyplot as plt

AS_OF = pd.Timestamp("2026-10-30")
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

# --- Load the data -------------------------------------------------------
# parse_dates turns the date text into real dates we can subtract.
df = pd.read_csv(
    "rfi_log.csv",
    parse_dates=["date_submitted", "date_required", "date_answered"],
)
print(f"Total RFIs in log: {len(df)}")
print("By status:", df["status"].value_counts().to_dict())

# --- Leave out Void RFIs -------------------------------------------------
active = df[df["status"] != "Void"].copy()
print(f"RFIs used in the analysis (Void left out): {len(active)}")

# --- Question 1: days to answer ------------------------------------------
# Only answered (Closed) RFIs have a date_answered, so only they have a duration.
closed = active[active["status"] == "Closed"].copy()
closed["days_to_answer"] = (closed["date_answered"] - closed["date_submitted"]).dt.days

def summarize(group_col):
    """Count, average, median, and longest days to answer for each group."""
    table = (
        closed.groupby(group_col)["days_to_answer"]
        .agg(rfis="count", avg_days="mean", median_days="median", max_days="max")
        .round(2)
        .sort_values("avg_days", ascending=False)
    )
    return table

by_discipline = summarize("discipline")
by_assignee = summarize("assigned_to")
by_discipline.to_csv(OUT / "days_to_answer_by_discipline.csv")
by_assignee.to_csv(OUT / "days_to_answer_by_assignee.csv")

overall_avg = closed["days_to_answer"].mean()
print(f"\nAverage calendar days to answer (all closed RFIs): {overall_avg:.2f}")
print("\nBy discipline:\n", by_discipline)
print("\nBy assigned to:\n", by_assignee)

# Chart: average days to answer by discipline
ax = by_discipline.sort_values("avg_days")["avg_days"].plot.barh(color="#3b6ea5", figsize=(8, 4.5))
ax.set_xlabel("Average calendar days to answer")
ax.set_ylabel("")
ax.set_title("Average days to answer an RFI, by discipline (closed RFIs, Void excluded)")
for i, v in enumerate(by_discipline.sort_values("avg_days")["avg_days"]):
    ax.text(v + 0.1, i, f"{v:.1f}", va="center")
plt.tight_layout()
plt.savefig(OUT / "avg_days_by_discipline.png", dpi=150)
plt.close()

# --- Question 2: open RFIs past due as of 2026-10-30 ----------------------
open_rfis = active[active["status"] == "Open"].copy()
past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
past_due["days_past_due"] = (AS_OF - past_due["date_required"]).dt.days
past_due = past_due.sort_values("days_past_due", ascending=False)
cols = ["rfi_id", "discipline", "subject", "submitted_by", "priority",
        "assigned_to", "date_submitted", "date_required", "days_past_due",
        "cost_impact", "schedule_impact_days"]
past_due[cols].to_csv(OUT / "open_rfis_past_due.csv", index=False)
print(f"\nOpen RFIs: {len(open_rfis)}, past due as of {AS_OF.date()}: {len(past_due)}")
print(past_due[["rfi_id", "discipline", "assigned_to", "date_required", "days_past_due"]].to_string(index=False))

# --- Question 3: RFIs submitted each month -------------------------------
per_month = (
    active.groupby(active["date_submitted"].dt.to_period("M"))
    .size()
    .rename("rfis_submitted")
)
per_month.index = per_month.index.astype(str)
per_month.to_csv(OUT / "rfis_submitted_per_month.csv")
print("\nRFIs submitted per month (Void excluded):\n", per_month.to_string())
