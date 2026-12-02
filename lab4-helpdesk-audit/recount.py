"""Reproduce the Lab 4 metrics from a caller-supplied ticket export."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

TARGET = {"P1": 4, "P2": 24, "P3": 72, "P4": 120}


def recount(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        unique = dict.fromkeys(tuple(row.items()) for row in csv.DictReader(file))
    rows = [dict(row) for row in unique]
    quarter = [row for row in rows if "2026-07-01" <= row["opened_at"] < "2026-10-01"]
    valid = [row for row in quarter if row["status"] == "Closed"
             and row["closed_at"] >= row["opened_at"]]
    hardware = [row for row in valid if row["category"].strip().casefold() == "hardware"]

    def rate(group):
        count = sum(float(row["resolution_hours"]) > TARGET[row["priority"]] for row in group)
        return {"count": count, "total": len(group), "rate_pct": round(count / len(group) * 100, 1)}

    return {
        "quarter_volume": len(quarter),
        "valid_closed": len(valid),
        "open_tickets": sum(row["status"] == "Open" for row in quarter),
        "mean_resolution_hours": round(mean(float(row["resolution_hours"]) for row in valid), 2),
        "breaches": rate(valid),
        "hardware_breaches": rate(hardware),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    print(json.dumps(recount(parser.parse_args().csv), indent=2))
