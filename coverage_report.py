"""Report gaps in planned support coverage from a CSV of same-day shifts."""

import argparse
import csv
import re
from collections import Counter
from pathlib import Path


def minute(value):
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError(f"invalid time {value!r}; expected HH:MM")
    hour, minutes = map(int, value.split(":"))
    return hour * 60 + minutes


def clock(value):
    return f"{value // 60:02d}:{value % 60:02d}"


def read_shifts(path):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != ["start", "end"]:
            raise ValueError("CSV header must be start,end")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"line {reader.line_num}: expected two fields")
            start, end = minute(row["start"]), minute(row["end"])
            if start >= end:
                raise ValueError(f"line {reader.line_num}: start must precede end")
            yield start, end


def coverage(shifts, opens, closes):
    """Yield half-open intervals with a constant number of active shifts."""
    changes = Counter({opens: 0, closes: 0})
    for start, end in shifts:
        start, end = max(start, opens), min(end, closes)
        if start < end:
            changes[start] += 1
            changes[end] -= 1
    active = 0
    boundaries = sorted(t for t, change in changes.items() if change or t in (opens, closes))
    for start, end in zip(boundaries, boundaries[1:]):
        active += changes[start]
        yield start, end, active


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--opens", default="09:00")
    parser.add_argument("--closes", default="17:00")
    parser.add_argument("--minimum", default=2, type=int)
    args = parser.parse_args()
    try:
        opens, closes = minute(args.opens), minute(args.closes)
        if opens >= closes or args.minimum < 1:
            raise ValueError("opening must precede closing and minimum must be positive")
        intervals = list(coverage(read_shifts(args.csv), opens, closes))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))

    gaps = [(start, end, active) for start, end, active in intervals if active < args.minimum]
    for start, end, active in gaps:
        print(f"{clock(start)}-{clock(end)}: {active}/{args.minimum} staff")
    print(f"Understaffed minutes: {sum(end - start for start, end, _ in gaps)}")


if __name__ == "__main__":
    main()
