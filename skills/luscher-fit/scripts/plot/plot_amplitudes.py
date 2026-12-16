#!/usr/bin/env python3
"""Plot native LF P-wave .dat curves and lattice points.

Run `python3 plot_amplitudes.py` to read amp_pipi_*.Pwave.dat beside this
script and save PNG/PDF figures in plots/. Optional positional arguments
select particular curve files; --output-dir changes the figure directory.
Lattice points are read from the native LF discrete.data beside this script;
--lattice-data selects another native point file.
Matching NAME.out.xml files, when present beside each amplitude .dat file,
supply the saved correlated spectrum-fit chi2/dof for the phase-shift legend.
No fit model is evaluated, and no phase-shift chi2 is recomputed.

Native columns, ignoring || separators:
Ecm, delta, delta_err, k^3 cot(delta), its error, k^2, its error,
tan(delta)/k^3, its error. Phase shifts and their errors are in radians.
Only rows with k^2 > 0 are displayed, i.e. above the elastic threshold.
Bands show the native mean +/- one standard deviation. Minimal figure
styling follows Fig. 3 of the erratum to arXiv:1212.0830; energies remain
in the lattice units of the input data.

discrete.data comes from get_elastic_phase_shifts_ecm_data using the measured
Ecm_data.xml and its full errors, with higher partial waves set to zero.
Its phase shifts are already in degrees; negative values are displayed on
the equivalent branch shifted by 180 degrees. No fitted amplitude is used
to position the lattice points. See lattice_points.txt for the source and
regeneration command.
"""
from io import StringIO
from pathlib import Path
import argparse
import os
import re
import tempfile
import xml.etree.ElementTree as ET

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / f"rho-amplitude-mpl-{os.getuid()}")
)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read_curve(path):
    """Read observables and errors, without reconstructing the amplitude."""
    data = np.loadtxt(StringIO(path.read_text().replace("||", " ")), ndmin=2)
    if data.shape[1] != 9:
        raise ValueError(f"{path}: expected 9 numeric columns from plot_elastic")
    if not np.isfinite(data[:, :7]).all():
        raise ValueError(f"{path}: nonfinite values in plotted columns or k^2")
    if np.any(data[:, [2, 4, 6]] < 0):
        raise ValueError(f"{path}: negative uncertainty")
    if np.any(np.diff(data[:, 0]) <= 0):
        raise ValueError(f"{path}: energies must be strictly increasing")
    physical = data[data[:, 5] > 0]
    if len(physical) < 2:
        raise ValueError(f"{path}: fewer than two above-threshold points")
    return physical


def read_lattice(path):
    """Read LF's native labelled rows: E, error, phase, error, k3cot, error."""
    number = r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?"
    fields = ("ecm", "real[delta](deg)", "kcotd", "imag[delta](deg)")
    rows, labels = [], []
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        values = []
        for field in fields:
            match = re.search(re.escape(field) + rf"\s*=\s*({number})\s*\+/-\s*({number})", line)
            if match is None:
                raise ValueError(f"{path}: missing field {field}: {line}")
            values.extend(map(float, match.groups()))
        labels.append(line.split()[0])
        rows.append(values)
    data = np.asarray(rows)
    if not rows or len(set(labels)) != len(labels):
        raise ValueError(f"{path}: empty or duplicate lattice levels")
    if not np.isfinite(data).all() or np.any(data[:, 1::2] < 0):
        raise ValueError(f"{path}: invalid lattice value or uncertainty")
    if np.any(np.abs(data[:, 6:]) > 1e-6):
        raise ValueError(f"{path}: complex phase shifts need a separate threshold treatment")
    data[:, 2] %= 180.0
    return data[:, :6]


def fit_quality_label(curve_path):
    """Read saved spectrum-fit chi2 and dof, independently of curve rendering."""
    name = curve_path.name.removeprefix("amp_pipi_").removesuffix(".Pwave.dat")
    path = curve_path.with_name(f"{name}.out.xml")
    if not path.exists():
        return ""
    root = ET.parse(path).getroot()
    if root.tag != "FitSpectrumResult" or root.findtext("Minimum/IsValid") != "true":
        raise ValueError(f"{path}: expected a valid native spectrum-fit result")
    chi2 = float(root.findtext("Minimum/chisq"))
    dof = int(root.findtext("Minimum/nDoF"))
    if not np.isfinite(chi2) or chi2 < 0 or dof <= 0:
        raise ValueError(f"{path}: invalid chi2 or degrees of freedom")
    return (r"  $\chi^2/\mathrm{dof} = "
            + f"{chi2:.2f}/{dof} = {chi2/dof:.2f}" + "$")


def main():
    directory = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="Native P-wave .dat files")
    parser.add_argument("--output-dir", type=Path, default=directory / "fit_out/amp")
    parser.add_argument("--lattice-data", type=Path,
                        default=directory / "fit_amp/discrete.data")
    args = parser.parse_args()
    files = args.files or sorted((directory / "fit_amp").glob("amp_pipi_*.Pwave.dat"))
    if not files:
        parser.error(f"No amp_pipi_*.Pwave.dat files in {directory / 'fit_amp'}")
    curves = [(path, read_curve(path)) for path in files]
    lattice = read_lattice(args.lattice_data)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["STIXGeneral"],
        "mathtext.fontset": "stix", "font.size": 12,
        "axes.labelsize": 16, "axes.linewidth": .8,
        "axes.spines.top": False,
        "axes.spines.right": False, "xtick.direction": "in",
        "ytick.direction": "in", "pdf.fonttype": 42,
    })
    styles = {
        "BW": ("Breit–Wigner", "#217a7e", "-"),
        "Kmat": ("K-matrix", "#b45a39", "--"),
    }
    definitions = [
        ("phase_shift", 1, 2, 180 / np.pi,
         r"$\delta_1\,/\,{}^\circ$"),
        ("k3cot_delta", 3, 4, 1e3,
         r"$10^3\,(a_t k)^3\cot\delta_1$"),
    ]
    for filename, mean_col, error_col, scale, ylabel in definitions:
        fig, ax = plt.subplots(figsize=(7.0, 4.4))
        for index, (path, data) in enumerate(curves):
            name = path.name.removeprefix("amp_pipi_").removesuffix(".Pwave.dat")
            label, color, linestyle = styles.get(name, (name, f"C{index % 10}", "-"))
            if filename == "phase_shift":
                label += fit_quality_label(path)
            energy = data[:, 0]
            value = data[:, mean_col] * scale
            error = data[:, error_col] * scale
            ax.fill_between(energy, value-error, value+error,
                            color=color, alpha=.22, linewidth=0, zorder=2)
            ax.plot(energy, value, color=color, linestyle=linestyle,
                    linewidth=1.2, label=label, zorder=3)
        point_col, point_scale = (2, 1.0) if filename == "phase_shift" else (4, 1e3)
        ax.errorbar(lattice[:, 0], lattice[:, point_col] * point_scale,
                    xerr=lattice[:, 1], yerr=lattice[:, point_col + 1] * point_scale,
                    fmt="o", color="black", markerfacecolor="white", markersize=4,
                    markeredgewidth=.7, elinewidth=.7, capsize=2, capthick=.7,
                    label="Lattice", zorder=4)
        ax.set_xlim(min(d[0, 0] for _, d in curves), max(d[-1, 0] for _, d in curves))
        ax.set_xlabel(r"$a_t E_{\rm cm}$")
        ax.set_ylabel(ylabel)
        if filename == "phase_shift":
            ax.set_yticks(np.arange(0, 181, 30))
            ax.set_ylim(0, 180)
        ax.legend(loc="lower right" if filename == "phase_shift" else "lower left",
                  frameon=False, handlelength=2.2, fontsize=12)
        fig.tight_layout(pad=.8)
        for extension in ("png", "pdf"):
            output = args.output_dir / f"{filename}.{extension}"
            fig.savefig(output, dpi=200)
            print(output)
        plt.close(fig)


if __name__ == "__main__":
    main()
