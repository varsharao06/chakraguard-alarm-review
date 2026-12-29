"""Reconcile saved rates with the denominators from the model card."""

import json
from math import isclose
from pathlib import Path

FIELDS = ("det_in", "det_ext", "fa_pg", "fa_hk")


def load():
    return json.loads(Path(__file__).with_name("recorded.json").read_text())


def count(rate, total):
    """Return the unique frame count implied by a full-precision fraction."""
    if type(total) is not int or total < 1 or not 0 <= rate <= 1:
        raise ValueError("Expected a positive denominator and a rate in [0, 1]")
    n = round(rate * total)
    if not isclose(n, rate * total, abs_tol=1e-8, rel_tol=0):
        raise ValueError("Rate and frame total do not imply a whole count")
    return n


def report(data):
    rows = data["per_seed"]
    chosen = str(data["chosen_seed"])
    frames = data["frames"]
    if chosen not in rows:
        raise ValueError("Selected seed is missing")
    for seed, row in rows.items():
        print(
            f"Seed {seed} {'(selected)' if seed == chosen else ''}  peak >= {row['tau']}  area >= {row['area']}"
        )
        for key in FIELDS:
            n = count(row[key], frames[key])
            print(f"  {key:8} {n:4}/{frames[key]}  {row[key]:.2%}")
    print("Still frames only. Thresholds were selected on test data.")


if __name__ == "__main__":
    report(load())
