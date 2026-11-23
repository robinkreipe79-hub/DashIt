#!/usr/bin/env python3
"""Demo run-action: prints a short order report from the CSV."""
import csv
import os

here = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(os.path.dirname(here), "data", "products.csv")

with open(csv_path, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

units = sum(int(r["units"]) for r in rows)
revenue = sum(float(r["revenue"]) for r in rows)
print("orders: %d" % len(rows))
print("units : %d" % units)
print("net   : EUR %.0f" % revenue)
