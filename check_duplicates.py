"""
Step 3: Check rfi_log.csv for duplicates.

Three checks:
  1. Any RFI number (rfi_id) that appears more than once.
  2. Any rows that are exact copies of another row.
  3. Possible duplicate questions: RFIs with the same subject submitted
     within 14 calendar days of each other (day 14 counts as "within").

Results are printed and saved to outputs/possible_duplicate_questions.csv.
"""
from pathlib import Path
import pandas as pd

# Read the RFI log. parse_dates turns the text dates into real dates
# so we can subtract one from another.
df = pd.read_csv("rfi_log.csv", parse_dates=["date_submitted"])
Path("outputs").mkdir(exist_ok=True)

# --- Check 1: repeated RFI numbers ---------------------------------------
repeated_ids = df[df["rfi_id"].duplicated(keep=False)]
print(f"1. RFI numbers that appear more than once: {repeated_ids['rfi_id'].nunique()}")

# --- Check 2: exact copy rows --------------------------------------------
exact_copies = df[df.duplicated(keep=False)]
print(f"2. Rows that are exact copies of another row: {len(exact_copies)}")

# --- Check 3: same subject within 14 days --------------------------------
# For every subject used more than once, compare each pair of RFIs.
pairs = []
for subject, group in df.sort_values("date_submitted").groupby("subject"):
    rows = group.to_dict("records")
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            first, second = rows[i], rows[j]
            gap = (second["date_submitted"] - first["date_submitted"]).days
            if gap <= 14:
                pairs.append({
                    "subject": subject,
                    "first_rfi": first["rfi_id"],
                    "first_date": first["date_submitted"].date(),
                    "first_status": first["status"],
                    "first_submitted_by": first["submitted_by"],
                    "second_rfi": second["rfi_id"],
                    "second_date": second["date_submitted"].date(),
                    "second_status": second["status"],
                    "second_submitted_by": second["submitted_by"],
                    "days_apart": gap,
                })

pairs = pd.DataFrame(pairs)
pairs.to_csv("outputs/possible_duplicate_questions.csv", index=False)
flagged = set(pairs["first_rfi"]) | set(pairs["second_rfi"]) if len(pairs) else set()
print(f"3. Same-subject pairs within 14 days: {len(pairs)} pairs, "
      f"{len(flagged)} RFIs, {pairs['subject'].nunique() if len(pairs) else 0} subjects")
pd.set_option("display.width", 200)
print(pairs[["subject", "first_rfi", "second_rfi", "days_apart", "first_status", "second_status"]].to_string(index=False))
