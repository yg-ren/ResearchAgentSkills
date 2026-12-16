#!/usr/bin/env python3
"""Plot LF pole positions in the complex energy plane, with a zoom panel.

Run python3 plot_poles.py; it reads fit_out/poles/poles_*.out.xml.
Outputs: fit_out/poles/pole_positions.png and .pdf.
Optional positional arguments select other native pole-result XML files.

Reads only saved pole results and the pion mass for the threshold marker;
does not evaluate or fit an amplitude. XML supplies the sheet and J^P labels
that are absent from *.line.out.dat. All lower-half-plane J^P=1- poles on
the selected sheet are displayed; the script never selects just the first.

Following Fig. 14 of https://arxiv.org/abs/1507.02599, the vertical coordinate
is 2 Im(a_t sqrt(s_0)) = -a_t Gamma, not Im(a_t sqrt(s_0)) itself. Error bars
are the native marginal +/-1 standard deviation errors (the imaginary error
is also multiplied by two). They are not a joint confidence contour.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / f"rho-amplitude-mpl-{os.getuid()}")
)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle
from matplotlib.ticker import MaxNLocator
import numpy as np


@dataclass
class PoleSet:
    name: str
    points: np.ndarray  # Re, Re_err, 2*Im, 2*Im_err
    threshold: float | None


def read_poles(path, sheet):
    root = ET.parse(path).getroot()
    if root.tag != "FindPolesOutput":
        raise ValueError(f"{path}: expected native FindPolesOutput XML")
    points = []
    for sector in root.findall("Poles/elem"):
        if (sector.findtext("Key/First"), sector.findtext("Key/Second")) != ("2", "-1"):
            continue
        for pole in sector.findall("Val/elem"):
            if pole.findtext("sheet", "").strip() != sheet:
                continue
            result = pole.find("sqrt_s_pole")
            if result is None:
                raise ValueError(f"{path}: missing sqrt_s_pole")
            x, dx, y, dy = (float(result.findtext(key)) for key in
                            ("re_mean", "re_err", "im_mean", "im_err"))
            if not np.isfinite([x, dx, y, dy]).all() or dx < 0 or dy < 0:
                raise ValueError(f"{path}: invalid pole value or uncertainty")
            if y < 0:
                points.append([x, dx, 2*y, 2*dy])
    if not points:
        raise ValueError(f"{path}: no lower-half-plane J^P=1- poles on {sheet}")
    threshold = None
    if sheet == "pi:pi[-]":
        for hadron in root.findall("FitSpectrumResult/Hadrons/elem"):
            if hadron.findtext("name") == "pi":
                threshold = 2*float(hadron.findtext("mass"))
                if not np.isfinite(threshold) or threshold <= 0:
                    raise ValueError(f"{path}: invalid pion threshold")
                break
    name = path.name.removeprefix("poles_").removesuffix(".out.xml")
    return PoleSet(name, np.asarray(points), threshold)


def padded_limits(values, errors):
    low, high = np.min(values-errors), np.max(values+errors)
    span = max(high-low, abs(float(np.mean(values)))*1e-4, 1e-8)
    return low-.35*span, high+.35*span


def main():
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--sheet", default="pi:pi[-]", help="Native sheet label")
    parser.add_argument("--output-dir", type=Path,
                        default=directory / "fit_out/poles")
    args = parser.parse_args()
    files = args.files or sorted((directory / "fit_out/poles").glob("poles_*.out.xml"))
    if not files:
        parser.error(
            f"No poles_*.out.xml files in {directory / 'fit_out/poles'}; "
            "run ./poles.sh first"
        )
    sets = [read_poles(path, args.sheet) for path in files]
    thresholds = [s.threshold for s in sets if s.threshold is not None]
    if thresholds and not np.allclose(thresholds, thresholds[0], rtol=0, atol=1e-10):
        parser.error("Pole files use different pion thresholds")
    points = np.vstack([s.points for s in sets])
    zoom_x = padded_limits(points[:, 0], points[:, 1])
    zoom_y = padded_limits(points[:, 2], points[:, 3])
    x_span = zoom_x[1]-zoom_x[0]
    main_x = [zoom_x[0]-2*x_span, zoom_x[1]+2*x_span]
    if thresholds:
        main_x[0] = min(main_x[0], thresholds[0]-x_span)
    main_y = (min(3*zoom_y[0], -.001), 0.)

    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral"],
        "mathtext.fontset": "stix", "font.size": 11,
        "axes.labelsize": 15, "axes.linewidth": .8,
        "xtick.direction": "in", "ytick.direction": "in", "pdf.fonttype": 42,
    })
    fig = plt.figure(figsize=(6.7, 7.0))
    overview = fig.add_axes((.18, .62, .77, .28))
    zoom = fig.add_axes((.29, .10, .60, .34))
    for ax in (overview, zoom):
        ax.spines["bottom"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.xaxis.tick_top()
        ax.xaxis.set_label_position("top")
        ax.ticklabel_format(axis="both", style="plain", useOffset=False)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.yaxis.set_major_locator(MaxNLocator(5))
    overview.set_xlim(main_x)
    overview.set_ylim(main_y)
    zoom.set_xlim(zoom_x)
    zoom.set_ylim(zoom_y)
    overview.set_xlabel(r"$\mathrm{Re}(a_t\sqrt{s_0})$", loc="right", labelpad=10)
    overview.set_ylabel(r"$2\,\mathrm{Im}(a_t\sqrt{s_0})$")

    styles = {
        "BW": ("Breit–Wigner", "#217a7e", "o"),
        "Kmat": ("K-matrix", "#b45a39", "s"),
    }
    for index, pole_set in enumerate(sets):
        label, color, marker = styles.get(pole_set.name, (pole_set.name, f"C{index % 10}", "o"))
        x, dx, y, dy = pole_set.points.T
        for ax in (overview, zoom):
            ax.errorbar(x, y, xerr=dx, yerr=dy, fmt=marker,
                        color=color, markerfacecolor="white", markersize=4,
                        markeredgewidth=.8, elinewidth=.9, capsize=2,
                        capthick=.8, label=label, zorder=3)
    if thresholds:
        overview.plot(thresholds[0], 0, "v", color=".4", markersize=4, clip_on=False)
        overview.annotate(r"$\pi\pi$", (thresholds[0], 0), xytext=(0, -9),
                          textcoords="offset points", ha="center", va="top", color=".4")
    overview.legend(loc="lower left", frameon=False, fontsize=11)
    overview.add_patch(Rectangle((zoom_x[0], zoom_y[0]),
                                zoom_x[1]-zoom_x[0], zoom_y[1]-zoom_y[0],
                                fill=False, edgecolor=".6", linewidth=.65, linestyle="--"))
    for side in (0, 1):
        fig.add_artist(ConnectionPatch(
            xyA=(zoom_x[side], zoom_y[0]), coordsA=overview.transData,
            xyB=(side, 1), coordsB=zoom.transAxes,
            color=".65", linewidth=.65, linestyle="--", clip_on=False, zorder=1))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for extension in ("png", "pdf"):
        output = args.output_dir / f"pole_positions.{extension}"
        fig.savefig(output, dpi=220)
        print(output)
    plt.close(fig)


if __name__ == "__main__":
    main()
