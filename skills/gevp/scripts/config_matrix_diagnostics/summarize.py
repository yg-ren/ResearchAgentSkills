#!/usr/bin/env python3
"""Create compact rankings/findings from config_matrix_diagnostics CSV files."""
import argparse
import csv
import math
from pathlib import Path


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--times", default="16,17")
    args = ap.parse_args()
    times = {int(x) for x in args.times.split(",")}
    out = args.output_dir

    pseudo = [r for r in rows(out / "pseudo_matrix.csv") if int(r["t"]) in times]
    ranking = sorted(pseudo, key=lambda r: float(r["max_abs_element_z"]), reverse=True)
    with (out / "configuration_ranking.csv").open("w", newline="") as f:
        fields = ["rank", "t", "configuration", "max_abs_element_z", "min_eigen", "condition"]
        w = csv.DictWriter(f, fields); w.writeheader()
        for rank, r in enumerate(ranking, 1):
            w.writerow({"rank": rank, **{k: r[k] for k in fields[1:]}})

    gevp = [r for r in rows(out / "gevp_samples.csv")
            if int(r["t"]) in times and r["level"] == "0"]
    negative = {}
    for t in sorted(times):
        negative[t] = [int(r["sample"]) for r in gevp
                       if int(r["t"]) == t and r["negative"] == "1"]

    op = [r for r in rows(out / "operator_leave_one_out.csv") if int(r["t"]) in times]
    improved = []
    baseline = sum(int(r["negative_level0_gevp_samples"]) for r in op
                   if r["dropped_op"] == "-1")
    for drop in sorted({int(r["dropped_op"]) for r in op if int(r["dropped_op"]) >= 0}):
        rr = [r for r in op if int(r["dropped_op"]) == drop]
        neg = sum(int(r["negative_level0_gevp_samples"]) for r in rr)
        overlap = min(float(r["adjacent_overlap_median"]) for r in rr)
        if neg < baseline:
            improved.append((drop, rr[0]["operator_name"], neg, overlap))

    top = ranking[:10]
    with (out / "findings.txt").open("w") as f:
        f.write("Focused configuration/GEVP findings\n")
        f.write(f"times={sorted(times)}\n\n")
        for t in sorted(times):
            f.write(f"level-0 negative pc.jack samples at t={t}: {negative[t]}\n")
        f.write("\nHighest configuration pseudo-value element z-scores:\n")
        for r in top:
            f.write(f"  t={r['t']} cfg={r['configuration']} zmax={float(r['max_abs_element_z']):.3f}\n")
        f.write("\nDropping an operator reduces the focused negative level-0 count:\n")
        for drop, name, neg, overlap in improved:
            f.write(f"  op{drop} {name}: negatives={neg}/{baseline}, min median adjacent overlap={overlap:.6f}\n")
        f.write("\nDo not delete a configuration from this ranking alone. Confirm candidates in raw Cij and\n")
        f.write("repeat the full analysis with controlled exclusions; multiple operator removals improving\n")
        f.write("the result indicates a collective near-singular subspace, not automatically one bad operator.\n")


if __name__ == "__main__":
    main()
