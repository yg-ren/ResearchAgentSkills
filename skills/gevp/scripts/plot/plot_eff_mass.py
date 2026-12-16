#!/usr/bin/env python3
"""Plot effective masses from twopt principal-correlator pc.jack files.

Run this from a twopt output directory with the output term first:

    python3 plot_eff_mass.py pdf <t0> <state>
    python3 plot_eff_mass.py qt <t0> <state>

The first form writes a PDF. The second writes the PDF and then opens a
gnuplot Qt window when X forwarding and a gnuplot qt terminal are available.

The selected file is:

    out/t0_<t0>/prin_corrs/ord<state>/pc.jack

The effective mass is computed per ensemble sample before averaging:

    meff(t;dt) = log(lambda(t) / lambda(t+dt)) / dt

The default uncertainty is the spread of the already rescaled twopt ensemble
samples. Use --err-method jackknife only for files that contain leave-one-out
jackknife estimates rather than twopt rescaleEnsemUp output.

By default the script plots every valid effective-mass point and keeps the x
axis spanning the full timeslice range. The twopt fit window is only used to
restrict plotted points when --fit-window-only is passed. The automatic y range
is chosen from early points up to --yref-tmax so the diagnostic view is not
dominated by late noisy error bars.
"""

from __future__ import annotations

import argparse
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def _int_text(text: str | None) -> int | None:
    if text is None:
        return None
    try:
        return int(text.strip())
    except ValueError:
        return None


def _direct_child_int(elem: ET.Element, tag_name: str) -> int | None:
    for child in list(elem):
        if child.tag.lower() == tag_name:
            return _int_text(child.text)
    return None


def find_xml_fit_range(base: Path = Path(".")) -> tuple[int | None, int | None, Path | None]:
    """Best-effort read of twopt/timeslice tmin/tmax from nearby XML files."""
    patterns = ("twopt.ini.xml", "*twopt*.xml", "*.ini.xml", "*.xml")
    xml_files: list[Path] = []
    seen: set[Path] = set()
    for pattern in patterns:
        for path in sorted(base.glob(pattern)):
            if path.is_file() and path not in seen:
                xml_files.append(path)
                seen.add(path)

    for path in xml_files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue

        preferred: list[ET.Element] = []
        fallback: list[ET.Element] = []
        for elem in root.iter():
            tmin = _direct_child_int(elem, "tmin")
            tmax = _direct_child_int(elem, "tmax")
            if tmin is None and tmax is None:
                continue
            tag = elem.tag.lower()
            if "prin" in tag or "corr" in tag or "pc" == tag:
                preferred.append(elem)
            else:
                fallback.append(elem)

        for elem in preferred + fallback:
            tmin = _direct_child_int(elem, "tmin")
            tmax = _direct_child_int(elem, "tmax")
            if tmin is not None or tmax is not None:
                return tmin, tmax, path

    return None, None, None


def discover_pc_jacks(base: Path = Path(".")) -> list[Path]:
    """Find likely twopt principal-correlator pc.jack files."""
    candidates: list[Path] = []
    direct = base / "pc.jack"
    if direct.is_file():
        candidates.append(direct)

    patterns = (
        "out/t0_*/prin_corrs/ord*/pc.jack",
        "out/t0_*/prin_corrs/unord*/pc.jack",
        "t0_*/prin_corrs/ord*/pc.jack",
        "t0_*/prin_corrs/unord*/pc.jack",
    )
    for pattern in patterns:
        candidates.extend(sorted(base.glob(pattern)))

    out: list[Path] = []
    seen: set[Path] = set()
    for path in candidates:
        key = path.resolve()
        if path.is_file() and key not in seen:
            out.append(path)
            seen.add(key)
    return out


def is_int_string(value: str) -> bool:
    try:
        int(value)
    except ValueError:
        return False
    return True


def pc_path_from_t0_state(t0: int, state: int, basis: str) -> Path:
    return Path("out") / f"t0_{t0}" / "prin_corrs" / f"{basis}{state}" / "pc.jack"


def normalize_term_args(args: argparse.Namespace, parser: argparse.ArgumentParser) -> str:
    """Accept term-first input like `pdf 7 0`; trailing term remains compatible."""
    term = args.term

    if args.pc_jack and str(args.pc_jack[0]).lower() in ("pdf", "qt"):
        leading_term = str(args.pc_jack[0]).lower()
        if term is not None and term != leading_term:
            parser.error(f"conflicting output terms: --term {term} and leading {leading_term}")
        term = leading_term
        args.pc_jack = args.pc_jack[1:]

    if args.pc_jack and str(args.pc_jack[-1]).lower() in ("pdf", "qt"):
        trailing_term = str(args.pc_jack[-1]).lower()
        if term is not None and term != trailing_term:
            parser.error(f"conflicting output terms: {term} and trailing {trailing_term}")
        term = trailing_term
        args.pc_jack = args.pc_jack[:-1]

    if args.show and term is None:
        term = "qt"
    if term is None:
        parser.error("missing required arguments: use 'pdf <t0> <state>' or 'qt <t0> <state>'")
    if term == "qt":
        args.show = True
    return term

def resolve_pc_paths(args: argparse.Namespace, parser: argparse.ArgumentParser) -> list[Path]:
    if (args.t0 is None) != (args.state is None):
        parser.error("--t0 and --state must be provided together")

    if args.t0 is not None and args.state is not None:
        if args.pc_jack:
            parser.error("do not combine --t0/--state with explicit pc.jack files")
        return [pc_path_from_t0_state(args.t0, args.state, args.basis)]

    if len(args.pc_jack) == 2 and all(is_int_string(str(x)) for x in args.pc_jack):
        return [pc_path_from_t0_state(int(str(args.pc_jack[0])), int(str(args.pc_jack[1])), args.basis)]

    if args.pc_jack:
        return list(args.pc_jack)
    parser.error("missing input: use 'pdf <t0> <state>' or 'qt <t0> <state>'")


def read_pc_jack(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Return times and ensemble values with shape (nensem, Lt)."""
    with path.open("r", encoding="utf-8") as fh:
        header = fh.readline().split()
        if len(header) < 2:
            raise ValueError(f"{path}: first line does not look like '<nensem> <Lt> ...'")

        nensem = int(header[0])
        lt = int(header[1])

        rows: list[tuple[int, float]] = []
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            cols = raw.split()
            if len(cols) < 2:
                continue
            rows.append((int(cols[0]), float(cols[1])))

    expected = nensem * lt
    if len(rows) != expected:
        raise ValueError(f"{path}: expected {expected} data rows from header, got {len(rows)}")

    t = np.array([r[0] for r in rows[:lt]], dtype=int)
    values = np.array([r[1] for r in rows], dtype=float).reshape(nensem, lt)

    for j in range(nensem):
        tj = np.array([r[0] for r in rows[j * lt : (j + 1) * lt]], dtype=int)
        if not np.array_equal(tj, t):
            raise ValueError(f"{path}: timeslice labels differ in ensemble block {j}")

    return t, values


def jackknife_mean_err(samples: np.ndarray, axis: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Mean and error for leave-one-out jackknife samples."""
    n = samples.shape[axis]
    mean = np.mean(samples, axis=axis)
    err = np.sqrt((n - 1) / n * np.sum((samples - np.expand_dims(mean, axis)) ** 2, axis=axis))
    return mean, err


def sample_mean_err(samples: np.ndarray, axis: int = 0, *, stderr: bool) -> tuple[np.ndarray, np.ndarray]:
    """Mean and sample spread/error for ordinary ensemble samples."""
    n = samples.shape[axis]
    mean = np.nanmean(samples, axis=axis)
    spread = np.nanstd(samples, axis=axis, ddof=1)
    if stderr:
        spread = spread / np.sqrt(n)
    return mean, spread


def mean_err(samples: np.ndarray, method: str, axis: int = 0) -> tuple[np.ndarray, np.ndarray]:
    if method == "jackknife":
        return jackknife_mean_err(samples, axis=axis)
    if method == "stderr":
        return sample_mean_err(samples, axis=axis, stderr=True)
    if method in ("ensemble", "sample"):
        return sample_mean_err(samples, axis=axis, stderr=False)
    raise ValueError(f"unknown error method: {method}")


def effective_mass(values: np.ndarray, dt: int) -> tuple[np.ndarray, np.ndarray]:
    if dt >= values.shape[1]:
        raise ValueError(f"--dt={dt} is too large for Lt={values.shape[1]}")
    num = values[:, :-dt]
    den = values[:, dt:]
    ok = (num > 0.0) & (den > 0.0)
    meff = np.full_like(num, np.nan, dtype=float)
    meff[ok] = np.log(num[ok] / den[ok]) / float(dt)
    return meff, np.all(ok, axis=0)


def read_gnuplot_index(path: Path, wanted_index: int) -> list[str]:
    blocks: list[list[str]] = []
    block: list[str] = []
    with path.open("r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                if block:
                    blocks.append(block)
                    block = []
                continue
            if line.startswith("#"):
                continue
            block.append(line)
    if block:
        blocks.append(block)
    if wanted_index >= len(blocks):
        return []
    return blocks[wanted_index]


def infer_active_times_from_summary(pc_path: Path) -> set[int] | None:
    """Use twopt's selected active data points from SUMMARY_GNU_DATA when present."""
    data_path = pc_path.parent / "SUMMARY_GNU_DATA"
    if not data_path.is_file():
        return None
    rows = read_gnuplot_index(data_path, 1)
    times: set[int] = set()
    for row in rows:
        cols = row.split()
        if not cols:
            continue
        try:
            times.add(int(float(cols[0])))
        except ValueError:
            continue
    return times or None


def infer_label(path: Path) -> str:
    parts = path.parts
    for i, part in enumerate(parts):
        if part.startswith("t0_"):
            state = ""
            if i + 2 < len(parts):
                state = parts[i + 2]
            return f"{part}/{state}"
    label = path.parent.name
    return path.stem if label.startswith("_") else label


def auto_title(pc_paths: list[Path]) -> str:
    if len(pc_paths) == 1:
        return f"Effective mass: {infer_label(pc_paths[0])}"
    return "Principal-correlator effective masses"


def choose_auto_ylim(plotted: list[tuple[np.ndarray, np.ndarray, np.ndarray]], yref_tmax: float = 20.0) -> tuple[float, float] | None:
    """Choose a readable y range for diagnostic effective-mass plots.

    The plot should show the early-time curvature and the rough plateau scale,
    not be dominated by one late-time outlier error bar.  Use all central values
    up to yref_tmax, typical capped errors in that same window, and the actual
    t=1/t=10 error bars when present as anchors.
    """
    center_values: list[float] = []
    error_values: list[float] = []
    anchor_values: list[float] = []

    for tvals, mean, err in plotted:
        finite = np.isfinite(tvals) & np.isfinite(mean) & np.isfinite(err)
        if not np.any(finite):
            continue
        ref = finite & (tvals <= yref_tmax)
        if not np.any(ref):
            ref = finite

        center_values.extend(mean[ref].astype(float).tolist())
        ref_err = err[ref]
        error_values.extend(ref_err[(ref_err >= 0.0) & np.isfinite(ref_err)].astype(float).tolist())

        finite_idxs = np.nonzero(finite)[0]
        for anchor in (1.0, 10.0):
            if finite_idxs.size == 0:
                continue
            idx = finite_idxs[np.argmin(np.abs(tvals[finite_idxs] - anchor))]
            if abs(float(tvals[idx]) - anchor) <= 1.0 and err[idx] >= 0.0:
                anchor_values.append(float(mean[idx] - err[idx]))
                anchor_values.append(float(mean[idx] + err[idx]))

    finite_centers = [v for v in center_values if np.isfinite(v)]
    if not finite_centers:
        return None

    lo = min(finite_centers)
    hi = max(finite_centers)

    finite_errors = np.array([v for v in error_values if np.isfinite(v) and v >= 0.0], dtype=float)
    if finite_errors.size:
        if finite_errors.size >= 4:
            err_cap = float(np.nanpercentile(finite_errors, 80.0))
        else:
            err_cap = float(np.nanmax(finite_errors))

        capped_values: list[float] = []
        for tvals, mean, err in plotted:
            finite = np.isfinite(tvals) & np.isfinite(mean) & np.isfinite(err)
            if not np.any(finite):
                continue
            ref = finite & (tvals <= yref_tmax)
            if not np.any(ref):
                ref = finite
            clipped_err = np.minimum(np.maximum(err[ref], 0.0), err_cap)
            capped_values.extend((mean[ref] - clipped_err).astype(float).tolist())
            capped_values.extend((mean[ref] + clipped_err).astype(float).tolist())

        for value in capped_values + anchor_values:
            if np.isfinite(value):
                lo = min(lo, float(value))
                hi = max(hi, float(value))

    if hi <= lo:
        pad = max(abs(hi) * 0.10, 1.0e-3)
    else:
        pad = max(0.12 * (hi - lo), 1.0e-3)
    return float(lo - pad), float(hi + pad)

def gnuplot_quote(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def write_gnuplot_qt(
    plot_blocks: list[tuple[str, np.ndarray, np.ndarray, np.ndarray]],
    title: str,
    ylabel: str,
    ylim: tuple[float, float] | None,
    xlim: tuple[float, float] | None,
    out_path: Path,
) -> None:
    """Open the effective-mass plot with gnuplot's qt terminal."""
    data_path = out_path.with_suffix(".meff.dat")
    script_path = out_path.with_suffix(".qt.gnu")

    nonempty = [(label, t, mean, err) for label, t, mean, err in plot_blocks if len(t) > 0]
    if not nonempty:
        raise SystemExit("no effective-mass points available for gnuplot qt")

    with data_path.open("w", encoding="utf-8") as fh:
        for label, tvals, mean, err in nonempty:
            fh.write(f"# {label}\n")
            for tt, mm, ee in zip(tvals, mean, err):
                fh.write(f"{float(tt):.16g} {float(mm):.16g} {float(ee):.16g}\n")
            fh.write("\n\n")

    data_ref = gnuplot_quote(data_path.resolve().as_posix())
    title_q = gnuplot_quote(title)
    ylabel_q = gnuplot_quote(ylabel)
    colors = ("#000000", "#C0272D", "#00559C", "#2F7A79", "#F96600", "#800080", "#8D8D8D")

    plot_lines: list[str] = []
    for index, (label, _tvals, _mean, _err) in enumerate(nonempty):
        label_q = gnuplot_quote(label)
        color = colors[index % len(colors)]
        comma = ",\\" if index + 1 < len(nonempty) else ""
        plot_lines.append(
            f'     "{data_ref}" index {index} using 1:2:3 with yerrorbars '
            f'pt {5 + (index % 7)} ps PS lw LW lc rgb "{color}" title "{label_q}"{comma}'
        )

    xrange = ""
    if xlim is not None:
        xrange = f"set xrange [{xlim[0]:.16g}:{xlim[1]:.16g}]\n"
    yrange = ""
    if ylim is not None:
        yrange = f"set yrange [{ylim[0]:.16g}:{ylim[1]:.16g}]\n"

    script = (
        f'set term qt persist noraise noenhanced solid size 1200,800 title "{title_q}"\n'
        "LW = 1.2\n"
        "PS = 0.55\n"
        f'set title "{title_q}" offset 0,-0.6\n'
        'set xlabel "t" offset 0,1.0\n'
        f'set ylabel "{ylabel_q}" offset 1.8,0\n'
        "set tmargin 4\n"
        "set bmargin 5\n"
        "set lmargin 10\n"
        "set rmargin 4\n"
        "set grid\n"
        "set key top right\n"
        "set xtics 0,5\n"
        f"{xrange}"
        f"{yrange}"
        "plot \\\n"
        + "\n".join(plot_lines)
        + "\n"
    )
    script_path.write_text(script, encoding="utf-8")

    try:
        subprocess.run(["gnuplot", str(script_path)], check=True)
    except FileNotFoundError as exc:
        raise SystemExit("qt mode uses gnuplot, but `gnuplot` was not found in PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"gnuplot qt command failed with exit code {exc.returncode}: {script_path}") from exc

    print(f"wrote {data_path}")
    print(f"wrote {script_path}")

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, usage="%(prog)s <pdf|qt> <t0> <state> [options]")
    parser.add_argument(
        "pc_jack",
        nargs="*",
        type=Path,
        metavar="input",
        help="input after term: either t0 state, or explicit pc.jack file(s)",
    )
    parser.add_argument("--t0", type=int, default=None, help="GEVP t0; with --state selects out/t0_<t0>/prin_corrs/<basis><state>/pc.jack")
    parser.add_argument("--state", type=int, default=None, help="ordered/unordered state index used with --t0")
    parser.add_argument("--basis", choices=("ord", "unord"), default="ord", help="state directory prefix for t0/state input; default: ord")
    parser.add_argument("--dt", type=int, default=1, help="effective-mass separation; default: 1")
    parser.add_argument("--tmin", type=int, default=None, help="minimum t to show; default: all valid t")
    parser.add_argument("--tmax", type=int, default=None, help="maximum t to show; default: all valid t")
    parser.add_argument("--out", type=Path, default=Path("pc_meff.pdf"), help="output PDF/image path; default: pc_meff.pdf")
    parser.add_argument("--title", default=None, help="plot title; default: inferred from input")
    parser.add_argument("--ylim", nargs=2, type=float, default=None, metavar=("YMIN", "YMAX"), help="manual y range; default: robust auto range")
    parser.add_argument(
        "--err-method",
        choices=("ensemble", "jackknife", "stderr", "sample"),
        default="ensemble",
        help="uncertainty convention; default: ensemble spread for twopt rescaleEnsemUp output",
    )
    parser.add_argument("--csv", nargs="?", const=Path("pc_meff.csv"), type=Path, default=None, help="optional CSV output; default name if used: pc_meff.csv")
    parser.add_argument("--full-range", action="store_true", help="plot every valid t; retained for compatibility because this is now the default")
    parser.add_argument("--fit-window-only", action="store_true", help="restrict plotted points to twopt selected fit window when available")
    parser.add_argument("--yref-tmax", type=float, default=20.0, help="largest t used for automatic y-range selection; default: 20")
    parser.add_argument("--term", choices=("pdf", "qt"), default=None, help="output mode; normally given as trailing positional pdf/qt")
    parser.add_argument("--show", "--qt", action="store_true", help="also show an interactive gnuplot qt window; requires gnuplot and X forwarding")
    args = parser.parse_args()

    if args.dt < 1:
        parser.error("--dt must be positive")

    term = normalize_term_args(args, parser)
    pc_paths = resolve_pc_paths(args, parser)
    if not pc_paths:
        parser.error("missing input: use 'pdf <t0> <state>' or 'qt <t0> <state>'")
    missing = [path for path in pc_paths if not path.is_file()]
    if missing:
        parser.error("pc.jack file not found: " + ", ".join(str(path) for path in missing))

    global np
    import numpy as np
    import matplotlib

    selected_backend = "Agg"
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    xml_tmin = xml_tmax = None
    xml_path = None
    if args.fit_window_only and args.tmin is None and args.tmax is None:
        xml_tmin, xml_tmax, xml_path = find_xml_fit_range(Path("."))

    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    csv_rows: list[tuple[str, int, float, float]] = []
    plotted_for_ylim: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    plot_blocks: list[tuple[str, np.ndarray, np.ndarray, np.ndarray]] = []
    used_xml_range = False
    x_axis_min: int | None = None
    x_axis_max: int | None = None

    print(f"output term: {term}")
    print(f"matplotlib backend: {selected_backend}")
    if args.show:
        print("interactive terminal: gnuplot qt")
    print("input files:")
    for path in pc_paths:
        print(f"  {path}")

    for pc_path in pc_paths:
        t, values = read_pc_jack(pc_path)
        if len(t):
            x_axis_min = int(np.nanmin(t)) if x_axis_min is None else min(x_axis_min, int(np.nanmin(t)))
            x_axis_max = int(np.nanmax(t)) if x_axis_max is None else max(x_axis_max, int(np.nanmax(t)))

        meff_samples, all_positive = effective_mass(values, args.dt)
        t_eff = t[:-args.dt]

        mean, err = mean_err(meff_samples, args.err_method, axis=0)
        keep = np.isfinite(mean) & np.isfinite(err) & all_positive

        active_times = infer_active_times_from_summary(pc_path)
        if args.fit_window_only:
            if active_times is not None and args.tmin is None and args.tmax is None:
                keep &= np.array([(int(tt) in active_times and int(tt + args.dt) in active_times) for tt in t_eff], dtype=bool)
                print(f"{pc_path}: using selected twopt fit window from SUMMARY_GNU_DATA")
            else:
                tmin = args.tmin if args.tmin is not None else xml_tmin
                tmax = args.tmax if args.tmax is not None else xml_tmax
                if tmin is not None:
                    keep &= t_eff >= tmin
                if tmax is not None:
                    keep &= t_eff <= tmax
                if xml_path is not None and (args.tmin is None and args.tmax is None) and (xml_tmin is not None or xml_tmax is not None):
                    used_xml_range = True
        else:
            if args.tmin is not None:
                keep &= t_eff >= args.tmin
            if args.tmax is not None:
                keep &= t_eff <= args.tmax
            if active_times is not None and args.tmin is None and args.tmax is None and not args.full_range:
                print(f"{pc_path}: found selected twopt fit window in SUMMARY_GNU_DATA; plotting full valid t range")

        label = infer_label(pc_path)
        ax.errorbar(
            t_eff[keep],
            mean[keep],
            yerr=err[keep],
            marker="s",
            markersize=3.5,
            capsize=2.5,
            linewidth=1.0,
            linestyle="none",
            label=label,
        )
        plotted_for_ylim.append((t_eff[keep], mean[keep], err[keep]))
        plot_blocks.append((label, t_eff[keep], mean[keep], err[keep]))
        csv_rows.extend((label, int(tt), float(mm), float(ee)) for tt, mm, ee in zip(t_eff[keep], mean[keep], err[keep]))

        skipped = np.count_nonzero(~all_positive)
        if skipped:
            print(f"{pc_path}: skipped {skipped} t values with non-positive ensemble ratios")

    if used_xml_range:
        print(f"using XML fit range from {xml_path}: tmin={xml_tmin}, tmax={xml_tmax}")
    elif not args.fit_window_only and args.tmin is None and args.tmax is None:
        print("using full valid t range")

    ax.set_xlabel(r"$t$", labelpad=8)
    ax.set_ylabel(r"$m_{\rm eff}(t)$", labelpad=10)
    ax.set_title(args.title if args.title else auto_title(pc_paths), pad=12)
    xlim = None
    if x_axis_min is not None and x_axis_max is not None:
        xlim = (float(x_axis_min) - 0.5, float(x_axis_max) + 0.5)
        ax.set_xlim(xlim)
    chosen_ylim = tuple(args.ylim) if args.ylim else choose_auto_ylim(plotted_for_ylim, args.yref_tmax)
    if chosen_ylim is not None:
        ax.set_ylim(chosen_ylim)
    ax.grid(True, alpha=0.25)
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(frameon=False)
    fig.tight_layout(pad=1.2)
    fig.savefig(args.out)
    print(f"wrote {args.out}")

    if args.csv:
        with args.csv.open("w", encoding="utf-8") as fh:
            fh.write("label,t,meff,err\n")
            for label, tt, mm, ee in csv_rows:
                fh.write(f"{label},{tt},{mm:.16g},{ee:.16g}\n")
        print(f"wrote {args.csv}")

    if args.show:
        write_gnuplot_qt(plot_blocks, args.title if args.title else auto_title(pc_paths), "m_eff(t)", chosen_ylim, xlim, args.out)


if __name__ == "__main__":
    main()
