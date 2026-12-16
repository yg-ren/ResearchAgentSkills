#!/usr/bin/env python3
import argparse, csv
from pathlib import Path
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("comparison_csv", type=Path)
ap.add_argument("--output", type=Path, default=None)
a = ap.parse_args()
with a.comparison_csv.open() as f:
    rows = list(csv.DictReader(f))

keep = list(dict.fromkeys(row["variant"] for row in rows))
if not keep:
    ap.error("no comparisons in file")
fig, (ax, er) = plt.subplots(2, 1, figsize=(9, 8), sharex=True,
                             gridspec_kw={"height_ratios": [2, 1]})
for i, name in enumerate(keep):
    rr = sorted((r for r in rows if r["variant"] == name), key=lambda r:int(r["t"]))
    x=[int(r["t"]) for r in rr]; y=[float(r["level0_mean"]) for r in rr]
    e=[float(r["level0_jackknife_error"]) for r in rr]
    color, marker, ls = (f"C{i%10}", "os^DvPx"[i%7], "-" if i == 0 else "--")
    label=name.replace("exclude_cfg", "exclude cfg ").replace("drop_op", "drop op")
    ax.errorbar(x,y,yerr=e,color=color,marker=marker,linestyle=ls,ms=4,lw=1.2,
                capsize=2,label=label)
    er.plot(x,e,color=color,marker=marker,linestyle=ls,ms=4,lw=1.2,label=label)
for z in (ax,er):
    z.grid(axis="y",color="#DDDDDD",lw=.7)
    z.spines[["top","right"]].set_visible(False)
ax.set_title("Level-0 principal correlator: controlled basis/configuration comparisons")
ax.set_ylabel("principal correlator")
ax.legend(ncol=2,fontsize=8,frameon=False)
er.set_ylabel("jackknife error")
er.set_xlabel("t")
er.set_yscale("log")
fig.tight_layout(rect=(0,.02,1,1))
output = a.output or a.comparison_csv.with_name("controlled_comparison.pdf")
fig.savefig(output, bbox_inches="tight")
fig.savefig(output.with_suffix(".png"), dpi=180, bbox_inches="tight")
