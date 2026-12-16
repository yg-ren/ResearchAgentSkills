#!/usr/bin/env python3
"""Overlay one TWOPT principal-correlator level for several GEVP t0 values."""
import argparse
import re
import subprocess
import sys
import shutil
from pathlib import Path


def blocks(path):
    out, current, blanks = [], [], 0
    for line in path.read_text().splitlines():
        if not line.strip():
            blanks += 1
            if blanks >= 2 and current:
                out.append(current); current = []
        else:
            blanks = 0
            if not line.lstrip().startswith("#"):
                current.append(line.split())
    if current: out.append(current)
    return out


usage = "%(prog)s STATE T0START T0END [--basis-dir DIR] [--output FILE] [--no-open]"
ap = argparse.ArgumentParser(
    description=(
        "Plot the same ordered principal-correlator level across an inclusive GEVP t0 range.\n"
        "For each t0 in T0START through T0END, the script reads:\n"
        "  BASIS/out/t0_T0/prin_corrs/ordSTATE/SUMMARY_GNU_DATA\n"
        "If ordSTATE does not exist, it falls back to unordSTATE with a warning."
    ),
    usage=usage,
    epilog=(
        "POSITIONAL ARGUMENTS\n"
        "  STATE       Level number: 0 means ord0, 1 means ord1, etc.\n"
        "  T0START     First GEVP t0 value to compare.\n"
        "  T0END       Last GEVP t0 value to compare (inclusive).\n"
        "\n"
        "EXAMPLES\n"
        "  # Run from a TWOPT basis directory containing out/t0_*/:\n"
        "  cd /path/to/basis\n"
        "  python3 $GEVP_TOOLS/plot/plot_prin_corr_t0_overlay.py 0 10 15\n"
        "\n"
        "  # Run from anywhere and choose the PDF name:\n"
        "  python3 $GEVP_TOOLS/plot/plot_prin_corr_t0_overlay.py 0 10 15 \\\n"
        "      --basis-dir /path/to/basis \\\n"
        "      --output /tmp/level0_t0_overlay.pdf --no-open\n"
        "\n"
        "OUTPUT\n"
        "  By default, writes prin_corr_levelSTATE_t0_overlay.pdf and a matching PNG\n"
        "  in the current directory, then opens the PDF. Filled markers are active fit\n"
        "  points; faint open markers were excluded by TWOPT."
    ),
    formatter_class=argparse.RawDescriptionHelpFormatter,
)
ap.add_argument("state", type=int, metavar="STATE",
                help="ordered level number (0 reads ord0, 1 reads ord1, etc.)")
ap.add_argument("t0_start", type=int, metavar="T0START",
                help="first GEVP t0 value, e.g. 10")
ap.add_argument("t0_end", type=int, metavar="T0END",
                help="last GEVP t0 value, inclusive, e.g. 15")
ap.add_argument("--basis-dir", type=Path, default=Path.cwd(), metavar="DIR",
                help="TWOPT basis directory containing out/t0_* (default: current directory)")
ap.add_argument("--output", default=None, metavar="FILE",
                help="output PDF path (default: ./prin_corr_levelSTATE_t0_overlay.pdf)")
ap.add_argument("--no-open", action="store_true",
                help="write the PDF and PNG without launching a viewer")
ap.add_argument("--xmax", type=float, default=30.0,
                help="maximum displayed timeslice (default: 30; use 39 for full Nt=40)")
ap.add_argument("--cusp-window", default="21:22", metavar="START:END",
                help="timeslice interval to shade as the cusp diagnostic window")
ap.add_argument("--late-window", default=None, metavar="START:END",
                help="optional late-time interval to shade lightly")

if len(sys.argv) == 1:
    ap.print_help(sys.stderr)
    sys.exit(2)

a = ap.parse_args()


def parse_window(value, label):
    if value is None:
        return None
    try:
        lo, hi = (float(x) for x in value.split(":", 1))
    except (TypeError, ValueError):
        ap.error(f"{label} must be START:END")
    if lo > hi:
        ap.error(f"{label} start must not exceed end")
    return lo, hi


cusp_window = parse_window(a.cusp_window, "--cusp-window")
late_window = parse_window(a.late_window, "--late-window")

if a.t0_end < a.t0_start:
    ap.error("T0END must be greater than or equal to T0START")

t0_values = range(a.t0_start, a.t0_end + 1)

import matplotlib.pyplot as plt

basis_dir = a.basis_dir.expanduser().resolve()
if not (basis_dir / "out").is_dir():
    ap.error(
        f"{basis_dir} does not contain out/; run from a TWOPT basis directory "
        "or pass --basis-dir DIR"
    )

palette = ["#2166AC", "#D98C00", "#AA4499", "#557733", "#7A5195", "#8C564B"]
markers = ["o", "s", "^", "D", "v", "P"]
fig, ax = plt.subplots(figsize=(9, 5.5))
yranges = []

for k, t0 in enumerate(t0_values):
    d = basis_dir / f"out/t0_{t0}/prin_corrs/ord{a.state}"
    if not d.is_dir():
        fallback = basis_dir / f"out/t0_{t0}/prin_corrs/unord{a.state}"
        if fallback.is_dir():
            print(f"warning: {d} not found; using {fallback}", file=sys.stderr)
            d = fallback
        else:
            ap.error(f"neither {d} nor {fallback} exists; run TWOPT from this basis directory first")
    data = blocks(d / "SUMMARY_GNU_DATA")
    if len(data) < 3:
        raise RuntimeError(f"not enough data blocks in {d/'SUMMARY_GNU_DATA'}")
    active, excluded = data[1], data[2]
    color, marker = palette[k % len(palette)], markers[k % len(markers)]
    x = [float(r[0]) for r in active]; y = [float(r[1]) for r in active]; e = [float(r[2]) for r in active]
    ax.errorbar(x, y, yerr=e, color=color, marker=marker, linestyle="-", lw=1.15,
                ms=4.5, capsize=2, label=fr"$t_0={t0}$")
    if excluded:
        x = [float(r[0]) for r in excluded]; y = [float(r[1]) for r in excluded]; e = [float(r[2]) for r in excluded]
        ax.errorbar(x, y, yerr=e, color=color, marker=marker, markerfacecolor="white",
                    linestyle="none", alpha=.28, ms=4, capsize=1.5)
    text = (d / "summary.ini.gnu").read_text()
    m = re.search(r"set\s+yrange\[\s*([-+0-9.eE]+)\s*:\s*([-+0-9.eE]+)\s*\]", text)
    if m: yranges.append((float(m.group(1)), float(m.group(2))))

if yranges:
    lo, hi = min(x[0] for x in yranges), max(x[1] for x in yranges)
    pad = .025 * (hi-lo); ax.set_ylim(lo-pad, hi+pad)
ax.axhline(1, color="#333333", lw=.8, linestyle="--", zorder=-1)
if cusp_window:
    ax.axvspan(cusp_window[0]-.5, cusp_window[1]+.5, color="#E6E6E6", alpha=.45, zorder=-2)
if late_window:
    ax.axvspan(late_window[0]-.5, late_window[1]+.5, color="#F4E7C5", alpha=.22, zorder=-3)
ax.set_xlim(.5, a.xmax+.5)
ax.set_xlabel("t")
ax.set_ylabel("principal correlator / selected fit")
ax.set_title(f"Principal-correlator comparison across $t_0$ (level {a.state})")
ax.grid(axis="y", color="#DDDDDD", lw=.7)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, ncol=min(4, len(t0_values)))
window_note = f" Grey: t={cusp_window[0]:g}–{cusp_window[1]:g}." if cusp_window else ""
fig.text(.01, .01, "Filled markers: included fit data; open faint markers: excluded data." + window_note,
         fontsize=8, color="#555555")
fig.tight_layout(rect=(0, .035, 1, 1))
out = Path(a.output or f"prin_corr_level{a.state}_t0_overlay.pdf")
if out.suffix.lower() != ".pdf":
    ap.error("--output must end in .pdf")
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, bbox_inches="tight")
fig.savefig(out.with_suffix(".png"), dpi=180, bbox_inches="tight")
print(f"Wrote {out.resolve()}")
print(f"Wrote {out.with_suffix('.png').resolve()}")

if not a.no_open:
    viewer = shutil.which("wslview") or shutil.which("open") or shutil.which("xdg-open")
    if viewer is None:
        print("warning: no PDF viewer command found; use --no-open to suppress opening",
              file=sys.stderr)
        sys.exit(0)
    try:
        subprocess.Popen(
            [viewer, str(out.resolve())],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError as exc:
        print(f"warning: could not launch PDF viewer: {exc}",
              file=sys.stderr)
