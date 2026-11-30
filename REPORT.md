# RFI Log Analysis: Canyon View Medical Office Building

Data: `rfi_log.csv`, 250 RFIs, exported **October 30, 2026** (used as the "as of" date).
Scripts: `check_duplicates.py` (Step 3) and `rfi_analysis.py` (Step 4). Tables are in `outputs/`.

## Judgment calls

| Decision | Choice | Why |
|---|---|---|
| Calendar or working days | **Calendar days** (date answered minus date submitted) | Matches how the README defines durations and how contracts usually state RFI turnaround |
| Void RFIs (withdrawn or duplicate) | **Left out of every measure** | They were never real open questions, so they would distort counts and turnaround |
| "As of" date | **2026-10-30**, the export date | Using today's date would make every open RFI look older than it was |
| Past due | Open RFI whose `date_required` is before 2026-10-30 | An RFI due on the export date itself is not yet late |

## The log at a glance

- **250 RFIs**: 221 Closed, 17 Open, 12 Void. The analysis uses the 238 non-Void RFIs.
- **Average time to answer: 8.4 calendar days** (221 closed RFIs).

## 1. How long do RFIs take to get answered?

![Average days to answer by discipline](outputs/avg_days_by_discipline.png)

| Discipline | RFIs | Avg days | Median | Longest |
|---|---|---|---|---|
| Fire Protection | 19 | 11.26 | 9.0 | 26 |
| Mechanical | 37 | 10.73 | 10.0 | 25 |
| Electrical | 29 | 9.62 | 8.0 | 27 |
| Plumbing | 12 | 9.42 | 9.5 | 17 |
| Architectural | 68 | 7.84 | 5.0 | 42 |
| Civil | 21 | 6.62 | 5.0 | 22 |
| Structural | 35 | 5.17 | 4.0 | 11 |

| Assigned to | RFIs | Avg days | Median | Longest |
|---|---|---|---|---|
| Owner | 8 | 17.25 | 11.0 | 42 |
| MEP Engineer | 93 | 10.24 | 9.0 | 26 |
| Architect | 66 | 7.02 | 5.0 | 32 |
| Civil Engineer | 21 | 6.62 | 5.0 | 22 |
| Structural Engineer | 33 | 4.97 | 4.0 | 11 |

**What this says:** All four MEP disciplines are slower than the project average. The structural engineer answers fastest and most consistently: no structural RFI took more than 11 days. The owner answers few RFIs, but they take the longest (17 days on average). That matters because owner RFIs are usually scope or program decisions that hold up the work behind them.

## 2. Which open RFIs are past due?

**13 of the 17 open RFIs were past due on October 30, 2026.** 12 of those 13 are assigned to the **MEP Engineer**. Full list: `outputs/open_rfis_past_due.csv`.

| RFI | Discipline | Assigned to | Required by | Days past due |
|---|---|---|---|---|
| RFI-079 | Electrical | MEP Engineer | 2026-04-02 | 211 |
| RFI-093 | Mechanical | MEP Engineer | 2026-04-23 | 190 |
| RFI-124 | Fire Protection | MEP Engineer | 2026-05-20 | 163 |
| RFI-122 | Mechanical | MEP Engineer | 2026-05-22 | 161 |
| RFI-139 | Mechanical | MEP Engineer | 2026-06-03 | 149 |
| RFI-145 | Mechanical | MEP Engineer | 2026-06-11 | 141 |
| RFI-155 | Mechanical | MEP Engineer | 2026-06-22 | 130 |
| RFI-158 | Plumbing | MEP Engineer | 2026-07-02 | 120 |
| RFI-176 | Mechanical | MEP Engineer | 2026-07-22 | 100 |
| RFI-224 | Electrical | MEP Engineer | 2026-09-24 | 36 |
| RFI-233 | Electrical | MEP Engineer | 2026-10-09 | 21 |
| RFI-243 | Electrical | MEP Engineer | 2026-10-29 | 1 |
| RFI-248 | Architectural | Architect | 2026-10-29 | 1 |

**What this says:** Nine MEP RFIs have been past due for more than three months. That is the clearest action item in the log: escalate with the MEP engineer of record, and check whether any of these are holding up above-ceiling rough-in or inspections.

## 3. RFIs submitted per month (Void excluded)

| Month | RFIs | Month | RFIs |
|---|---|---|---|
| 2025-11 | 5 | 2026-05 | 32 |
| 2025-12 | 17 | 2026-06 | 24 |
| 2026-01 | 18 | 2026-07 | 19 |
| 2026-02 | 13 | 2026-08 | 25 |
| 2026-03 | 24 | 2026-09 | 18 |
| 2026-04 | 24 | 2026-10 | 19 |

RFI volume rose from mobilization and peaked in **May 2026 (32)**, then leveled off at about 18 to 25 per month.

## Duplicate check (Step 3)

- No RFI number appears twice, and no row is an exact copy of another.
- **19 pairs** of RFIs (26 RFIs, 8 subjects) share a subject and were submitted within 14 days of each other (day 14 counts as "within"). Examples: *Slab on grade joint layout* (RFI-007, 008, 012) and *Fire riser room clearance* (RFI-104, 110, 118, 124). Two of these pairs involve RFIs already marked Void (RFI-044, RFI-206). List: `outputs/possible_duplicate_questions.csv`.

A matching subject is a flag, not proof. Telling a true duplicate from a follow-up question means reading the question text and the answer, which this log does not include.

## How to check the Structural average (5.17 days) in Excel

How the script gets it: drop the Void rows → keep Closed rows → days = `date_answered − date_submitted` → keep Structural → average the 35 values.

In Excel:
1. Open `rfi_log.csv`.
2. In M1 type `days`. In M2 type `=IF(I2="","",I2-B2)` and fill it down to row 251. If you see dates, format column M as Number.
3. In an empty cell: `=AVERAGEIFS(M:M,C:C,"Structural",J:J,"Closed")` → **5.17**

## Step 5: My question: what goes on the OAC past-due list?

**Question:** Which open RFIs are past due, oldest first, and who owes the answer? I want a list I can hand out at the weekly OAC (Owner-Architect-Contractor) meeting. RFI aging is the item the design team is held to in that meeting, and a late answer shows up later as field delays and change orders.

**Output:** [`outputs/OAC_past_due_RFIs.xlsx`](outputs/OAC_past_due_RFIs.xlsx), made by `oac_past_due_list.py`. It has three sheets: *Past due* (oldest first; rows more than 90 days late are shaded), *Summary* (by who owes the answer), and *Open - not yet due*. Each sheet prints landscape on one page width.

| Ball in court | Past-due RFIs | Oldest (days past due) | Average days past due |
|---|---|---|---|
| MEP Engineer | 12 | 211 | 118.6 |
| Architect | 1 | 1 | 1.0 |

**Findings**

- **13 of the 17 open RFIs are past due, and 12 of those 13 are the MEP engineer's.** Nine have been late for more than 90 days. The oldest is RFI-079, *Light fixture type missing in Room 213*, which is 211 days past due.
- **Several late RFIs ask the same kind of question:** *RTU curb dimension mismatch* (RTU-2 and RTU-12), *Receptacle heights in Exam* rooms (3 RFIs), and *Condensate drain routing* (Level 2, and Level 4 in the not-yet-due list). One coordinated MEP response, or a short design meeting, could close a group of them at once.
- **Every past-due RFI shows 0 days of schedule impact, but 8 have a cost impact of Yes or TBD.** An RFI 100+ days late with "0 days" of impact is worth asking about: either the work was resequenced around it, or the impact has not been logged yet.
- **All 4 open RFIs that are not yet late are also MEP**, including two sprinkler questions on Level 4. The MEP backlog is still growing.
- Judgment call: RFI-245 is due on the export date itself (2026-10-30), so it is counted as *not yet due*.

**How to check it in Excel:** Open `rfi_log.csv` and filter `status` = Open (17 rows). In M2 type `=DATE(2026,10,30)-H2` and fill down. Count the rows where M is greater than 0: there should be **13**. Sort M from largest to smallest: the top row should be RFI-079 at **211**.
