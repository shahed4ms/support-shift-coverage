# Support Shift Coverage

A Python CLI that shows a support lead when the planned roster falls below
minimum staffing. It uses a sweep over shift start and end times, clips shifts
to operating hours, and validates the CSV before printing results.

## Run it

Use Python 3.10 or later. No external dependencies are required. The included
CSV contains four synthetic shifts.

```sh
python3 coverage_report.py demo.csv --opens 09:00 --closes 17:00 --minimum 2
python3 -m unittest -v
```

The CSV format is `start,end`, with one shift per row. Times are in 24-hour
`HH:MM` format. For example, `08:30,12:00` adds one staff member until noon.

```text
11:00-13:00: 1/2 staff
16:00-17:00: 1/2 staff
Understaffed minutes: 180
```

Each row represents one staffing assignment. The CLI handles one local day.
It assumes breaks are represented by separate shift segments. It has no model
for overnight shifts, staff identities, time zones, or skill requirements.

**Resume bullet** — Built a Python CLI that uses an interval sweep to detect
staffing shortfalls from CSV shift data, with tests for shift handoffs, empty
schedules, and end-to-end report output.
