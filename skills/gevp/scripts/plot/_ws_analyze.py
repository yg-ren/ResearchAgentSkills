#!/usr/bin/env python3
"""Compare a TWOPT weight-shifted result with its ordinary control.

Example
-------
python3 _ws_analyze.py \
  --ws 002_A1P/ws_manual --base 002_A1P/manual \
  --targets 0:11,1:11 --out-prefix /tmp/002_A1P_ws_manual

The script is deliberately read-only with respect to fit trees.  It writes a
summary CSV, point-level CSV, Markdown report, and (when matplotlib is
available) a common-axis PNG under ``--out-prefix``.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


FLOAT = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


@dataclass
class JackData:
    n: int
    extent: int
    samples: List[List[float]]


@dataclass
class SelectedFit:
    fit_name: str = ""
    chi2: float = math.nan
    ndata: int = 0
    npar: int = 0
    chi2_dof: float = math.nan
    tmin: int = -1
    tmax: int = -1
    par: Dict[str, float] = field(default_factory=dict)
    par_err: Dict[str, float] = field(default_factory=dict)


@dataclass
class StateData:
    root: Path
    label: str
    ord_state: int
    t0: int
    unord_state: int
    fit: SelectedFit
    m: JackData
    dm: Optional[JackData]
    A: Optional[JackData]
    pc: JackData
    notes: List[str] = field(default_factory=list)


def finite(x: float) -> bool:
    return math.isfinite(x)


def fmt(x: float, ndig: int = 6) -> str:
    if not finite(x):
        return "NA"
    return f"{x:.{ndig}g}"


def jack_stats(values: Sequence[float]) -> Tuple[float, float]:
    """Mean/error for TWOPT's jack files.

    The observed convention is an array of per-bin values whose logged error
    is sqrt(sum((x-mean)^2)/(N*(N-1))).
    """
    vals = [x for x in values if finite(x)]
    n = len(vals)
    if not vals:
        return math.nan, math.nan
    mean = sum(vals) / n
    if n < 2:
        return mean, math.nan
    err = math.sqrt(sum((x - mean) ** 2 for x in vals) / (n * (n - 1)))
    return mean, err


def read_jack(path: Path) -> JackData:
    with path.open() as handle:
        header = handle.readline().split()
        if len(header) < 2:
            raise ValueError(f"bad jack header in {path}")
        n, extent = int(header[0]), int(header[1])
        values: List[float] = []
        for lineno, line in enumerate(handle, 2):
            text = line.strip()
            if not text or text.startswith("#"):
                continue
            cols = text.split()
            if len(cols) < 2:
                raise ValueError(f"bad jack row {path}:{lineno}: {text}")
            values.append(float(cols[-1]))
    expected = n * extent
    if len(values) != expected:
        raise ValueError(
            f"{path}: header requests {n}x{extent}={expected} values, "
            f"found {len(values)}"
        )
    return JackData(
        n=n,
        extent=extent,
        samples=[values[i * extent : (i + 1) * extent] for i in range(n)],
    )


def optional_jack(path: Path) -> Optional[JackData]:
    return read_jack(path) if path.is_file() else None


def parse_matching(path: Path, wanted_t0: int) -> Dict[int, int]:
    """Return ordered -> unordered mapping for one matching.log block."""
    mapping: Dict[int, int] = {}
    current: Optional[int] = None
    t0_re = re.compile(r"^\*\*\*\s+t0\s*=\s*(\d+)\s+successful fit")
    map_re = re.compile(r"^unord\s+(\d+)\s+->\s+ord\s+(\d+)\s*:")
    with path.open(errors="replace") as handle:
        for line in handle:
            mt = t0_re.match(line.strip())
            if mt:
                current = int(mt.group(1))
                continue
            if current == wanted_t0:
                mm = map_re.match(line.strip())
                if mm:
                    unord, ordered = int(mm.group(1)), int(mm.group(2))
                    mapping[ordered] = unord
    return mapping


def parse_mord_row(path: Path, wanted_t0: int) -> Optional[Dict[str, object]]:
    """Fallback/cross-check parser for out/fit_logs/m_ordN."""
    row_re = re.compile(
        rf"^\s*(\d+)\s*\*?\|\s*unord(\d+)\s*\|\s*"
        rf"({FLOAT})\s*\+/-\s*({FLOAT})\s*\|\s*([^|]+?)\s*\|\s*"
        rf"({FLOAT})\s*/\s*\(\s*(\d+)\s*-\s*(\d+)\s*\)\s*=\s*({FLOAT})"
    )
    if not path.is_file():
        return None
    with path.open(errors="replace") as handle:
        for line in handle:
            match = row_re.match(line)
            if match and int(match.group(1)) == wanted_t0:
                return {
                    "unord": int(match.group(2)),
                    "m": float(match.group(3)),
                    "m_err": float(match.group(4)),
                    "fit_name": match.group(5).strip(),
                    "chi2": float(match.group(6)),
                    "ndata": int(match.group(7)),
                    "npar": int(match.group(8)),
                    "chi2_dof": float(match.group(9)),
                }
    return None


def parse_selected_fit(path: Path) -> SelectedFit:
    lines = path.read_text(errors="replace").splitlines()
    accept_re = re.compile(r"^\*\*\* acceptable ensem fit ::\s*(\S+)")
    chi_re = re.compile(
        rf"minimized with chisq/nDoF\s*=\s*({FLOAT})\s*/\s*"
        rf"\(\s*(\d+)\s*-\s*(\d+)\s*\)\s*=\s*({FLOAT})"
    )
    par_re = re.compile(
        rf"^\s*\d+\s*\|\s*(m|dm|A)\s*\|\s*({FLOAT})\s*\+/-\s*({FLOAT})"
    )
    fit = SelectedFit()
    start = None
    for idx, line in enumerate(lines):
        match = accept_re.match(line)
        if match:
            fit.fit_name = match.group(1)
            start = idx
            break
    if start is None:
        raise ValueError(f"no selected ('acceptable ensem') fit in {path}")
    for line in lines[start : start + 30]:
        mc = chi_re.search(line)
        if mc:
            fit.chi2 = float(mc.group(1))
            fit.ndata = int(mc.group(2))
            fit.npar = int(mc.group(3))
            fit.chi2_dof = float(mc.group(4))
        mp = par_re.match(line)
        if mp:
            name = mp.group(1)
            fit.par[name] = float(mp.group(2))
            fit.par_err[name] = float(mp.group(3))
    window = re.search(r"_tmin(\d+)_tmax(\d+)", fit.fit_name)
    if window:
        fit.tmin, fit.tmax = int(window.group(1)), int(window.group(2))
    if "m" not in fit.par:
        raise ValueError(f"selected fit parameter table not found in {path}")
    return fit


def load_state(root: Path, label: str, ordered: int, t0: int) -> StateData:
    out = root / "out"
    matching = out / "fit_logs" / "matching.log"
    if not matching.is_file():
        raise FileNotFoundError(f"missing {matching}")
    mapping = parse_matching(matching, t0)
    mord = parse_mord_row(out / "fit_logs" / f"m_ord{ordered}", t0)
    notes: List[str] = []
    unord = mapping.get(ordered)
    if unord is None and mord is not None:
        unord = int(mord["unord"])
        notes.append("ord->unord recovered from m_ord row (not matching.log)")
    if unord is None:
        raise ValueError(f"no ord{ordered} mapping at t0={t0} under {root}")
    if mord is not None and int(mord["unord"]) != unord:
        notes.append(
            f"mapping disagreement: matching.log unord{unord}, "
            f"m_ord row unord{mord['unord']}"
        )
    state_dir = out / f"t0_{t0}" / "prin_corrs" / f"unord{unord}"
    fit = parse_selected_fit(state_dir / "log")
    if mord is not None:
        if str(mord["fit_name"]) != fit.fit_name:
            notes.append(
                f"fit-name disagreement: state log {fit.fit_name}, "
                f"m_ord row {mord['fit_name']}"
            )
        if abs(float(mord["m"]) - fit.par["m"]) > max(
            5e-5, 0.05 * float(mord["m_err"])
        ):
            notes.append("rounded m_ord mass disagrees with selected state-log mass")
    return StateData(
        root=root,
        label=label,
        ord_state=ordered,
        t0=t0,
        unord_state=unord,
        fit=fit,
        m=read_jack(state_dir / "m.jack"),
        dm=optional_jack(state_dir / "dm.jack"),
        A=optional_jack(state_dir / "A.jack"),
        pc=read_jack(state_dir / "pc.jack"),
        notes=notes,
    )


def scalar_stats(jack: Optional[JackData]) -> Tuple[float, float]:
    if jack is None or jack.extent != 1:
        return math.nan, math.nan
    return jack_stats([row[0] for row in jack.samples])


def weight_shift_params(root: Path) -> Tuple[float, int]:
    """Read the single configured weight-shift E and dt from twopt.ini.xml."""
    text = (root / "twopt.ini.xml").read_text(errors="replace")
    block = re.search(r"<weight_shift>(.*?)</weight_shift>", text, re.S)
    if block is None:
        raise ValueError(f"no weight_shift block in {root / 'twopt.ini.xml'}")
    energy = re.search(rf"<E>\s*({FLOAT})\s*</E>", block.group(1))
    dt = re.search(r"<dt>\s*(\d+)\s*</dt>", block.group(1))
    if energy is None or dt is None:
        raise ValueError(f"cannot parse weight_shift E/dt in {root / 'twopt.ini.xml'}")
    return float(energy.group(1)), int(dt.group(1))


def unshifted_equivalent_A(state: StateData, shift_E: float, shift_dt: int) -> float:
    """Back-correct the central shifted two-exp amplitude to ordinary convention."""
    m, _ = scalar_stats(state.m)
    dm, _ = scalar_stats(state.dm)
    A, _ = scalar_stats(state.A)
    if not all(finite(x) for x in (m, dm, A)) or A <= 0 or A >= 1:
        return math.nan
    f_m = -math.expm1(-(m - shift_E) * shift_dt)
    f_excited = -math.expm1(-((m + dm) - shift_E) * shift_dt)
    if f_excited == 0:
        return math.nan
    shifted_ratio = A / (1 - A)
    ordinary_ratio = shifted_ratio * f_m / f_excited
    return ordinary_ratio / (1 + ordinary_ratio)


def normalized_plateau(state: StateData, tmax: int) -> List[List[float]]:
    """pc_i(t)/pc_i(t0)*exp(m_central*(t-t0)); ideal late value is 1-A.

    TWOPT's plotted summaries hold the selected mass at its central jackknife
    mean.  A per-sample mass would inject fit-mass uncertainty into every time
    slice and overstate point errors relative to SUMMARY_GNU_DATA.
    """
    if state.t0 >= state.pc.extent:
        raise ValueError(f"t0={state.t0} outside pc extent={state.pc.extent}")
    if state.m.extent != 1:
        raise ValueError(f"expected scalar m.jack, got extent {state.m.extent}")
    if state.m.n != state.pc.n:
        raise ValueError(
            f"m/pc jack count mismatch under {state.root}: {state.m.n} vs {state.pc.n}"
        )
    use_tmax = min(tmax, state.pc.extent - 1)
    central_mass = sum(row[0] for row in state.m.samples) / state.m.n
    result: List[List[float]] = []
    for pcrow in state.pc.samples:
        denom = pcrow[state.t0]
        if denom == 0 or not finite(denom):
            result.append([math.nan] * (use_tmax + 1))
            continue
        result.append(
            [
                pcrow[t] / denom * math.exp(central_mass * (t - state.t0))
                for t in range(use_tmax + 1)
            ]
        )
    return result


def series_stats(samples: Sequence[Sequence[float]], tmax: int) -> Tuple[List[float], List[float]]:
    means: List[float] = []
    errors: List[float] = []
    for t in range(tmax + 1):
        mean, err = jack_stats([row[t] for row in samples])
        means.append(mean)
        errors.append(err)
    return means, errors


def ols_slope(xs: Sequence[int], ys: Sequence[float]) -> float:
    if len(xs) < 2 or len(xs) != len(ys) or any(not finite(y) for y in ys):
        return math.nan
    xbar = sum(xs) / len(xs)
    ybar = sum(ys) / len(ys)
    denom = sum((x - xbar) ** 2 for x in xs)
    return sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / denom


def late_metrics(
    samples: Sequence[Sequence[float]],
    errors: Sequence[float],
    t0: int,
    late_start: int,
    late_end: int,
) -> Dict[str, float]:
    start = max(late_start, t0 + 1, 0)
    end = min(late_end, len(errors) - 1)
    times = list(range(start, end + 1))
    if len(times) < 2:
        return {
            "late_start": float(start),
            "late_end": float(end),
            "late_n": float(len(times)),
            "plateau": math.nan,
            "plateau_err": math.nan,
            "slope": math.nan,
            "slope_err": math.nan,
            "slope_z": math.nan,
            "drift_span": math.nan,
            "noise_median": math.nan,
            "noise_end": math.nan,
        }
    per_sample_plateau = [sum(row[t] for t in times) / len(times) for row in samples]
    per_sample_slope = [ols_slope(times, [row[t] for t in times]) for row in samples]
    plateau, plateau_err = jack_stats(per_sample_plateau)
    slope, slope_err = jack_stats(per_sample_slope)
    valid_errors = [errors[t] for t in times if finite(errors[t])]
    return {
        "late_start": float(start),
        "late_end": float(end),
        "late_n": float(len(times)),
        "plateau": plateau,
        "plateau_err": plateau_err,
        "slope": slope,
        "slope_err": slope_err,
        "slope_z": abs(slope / slope_err) if finite(slope_err) and slope_err > 0 else math.nan,
        "drift_span": slope * (end - start),
        "noise_median": median(valid_errors) if valid_errors else math.nan,
        "noise_end": errors[end] if 0 <= end < len(errors) else math.nan,
    }


def parse_targets(args: argparse.Namespace) -> List[Tuple[int, int]]:
    targets: List[Tuple[int, int]] = []
    if args.targets:
        for token in args.targets.split(","):
            token = token.strip()
            if not token:
                continue
            try:
                ordered, t0 = token.split(":", 1)
                targets.append((int(ordered), int(t0)))
            except ValueError as exc:
                raise ValueError(f"bad target {token!r}; expected ORD:T0") from exc
    elif args.states is not None and args.t0 is not None:
        targets = [(int(x.strip()), args.t0) for x in args.states.split(",") if x.strip()]
    else:
        raise ValueError("use --targets ORD:T0,... or both --states and --t0")
    if not targets:
        raise ValueError("empty target list")
    return targets


def state_row(
    state: StateData,
    metrics: Dict[str, float],
    shared_tmax: int,
    delta_m: float,
    delta_m_err: float,
    noise_ratio: float,
) -> Dict[str, object]:
    m, m_err = scalar_stats(state.m)
    dm, dm_err = scalar_stats(state.dm)
    A, A_err = scalar_stats(state.A)
    return {
        "source": state.label,
        "root": str(state.root.resolve()),
        "ord": state.ord_state,
        "t0": state.t0,
        "unord": state.unord_state,
        "fit_name": state.fit.fit_name,
        "fit_tmin": state.fit.tmin,
        "fit_tmax": state.fit.tmax,
        "chi2": state.fit.chi2,
        "ndata": state.fit.ndata,
        "npar": state.fit.npar,
        "chi2_dof": state.fit.chi2_dof,
        "m": m,
        "m_err": m_err,
        "dm": dm,
        "dm_err": dm_err,
        "A": A,
        "A_err": A_err,
        "asymptote_1_minus_A": 1 - A if finite(A) else math.nan,
        "pc_Lt": state.pc.extent,
        "njack": state.pc.n,
        "shared_tmax": shared_tmax,
        "late_start": int(metrics["late_start"]),
        "late_end": int(metrics["late_end"]),
        "late_n": int(metrics["late_n"]),
        "late_plateau": metrics["plateau"],
        "late_plateau_err": metrics["plateau_err"],
        "late_slope_per_t": metrics["slope"],
        "late_slope_err": metrics["slope_err"],
        "late_slope_abs_z": metrics["slope_z"],
        "late_drift_span": metrics["drift_span"],
        "late_noise_median": metrics["noise_median"],
        "late_noise_end": metrics["noise_end"],
        "ws_minus_base_m_paired": delta_m if state.label == "weight_shifted" else math.nan,
        "ws_minus_base_m_paired_err": delta_m_err if state.label == "weight_shifted" else math.nan,
        "ws_over_base_late_noise": noise_ratio if state.label == "weight_shifted" else math.nan,
        "notes": "; ".join(state.notes),
    }


def write_csv(path: Path, rows: Sequence[Dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_points_csv(path: Path, point_rows: Sequence[Dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(point_rows[0].keys()))
        writer.writeheader()
        writer.writerows(point_rows)


def markdown_report(
    path: Path,
    base_root: Path,
    ws_root: Path,
    bundles: Sequence[Dict[str, object]],
    csv_path: Path,
    points_path: Path,
    png_path: Optional[Path],
) -> None:
    lines = [
        "# TWOPT weight-shift comparison",
        "",
        f"- Ordinary control: `{base_root.resolve()}`",
        f"- Weight shifted: `{ws_root.resolve()}`",
        f"- Summary CSV: `{csv_path}`",
        f"- Point CSV: `{points_path}`",
    ]
    if png_path is not None:
        lines.append(f"- Common-axis plot: `{png_path}`")
    lines += [""]
    for bundle in bundles:
        ordered = int(bundle["ordered"])
        t0 = int(bundle["t0"])
        base_row = bundle["base_row"]
        ws_row = bundle["ws_row"]
        lines += [
            f"## ord{ordered}, t0={t0}",
            "",
            "| result | unord | selected fit | m | dm | raw A | ordinary-equiv A | chi2/dof | late plateau | late slope/t | median late error |",
            "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for row in (base_row, ws_row):
            lines.append(
                "| {source} | {unord} | {fit_name} | {m}({m_err}) | "
                "{dm}({dm_err}) | {A}({A_err}) | {A_unshifted_equiv} | {chi2_dof} | "
                "{late_plateau}({late_plateau_err}) | {late_slope_per_t}({late_slope_err}) | "
                "{late_noise_median} |".format(
                    **{key: fmt(float(value)) if isinstance(value, float) else value for key, value in row.items()}
                )
            )
        delta = float(ws_row["ws_minus_base_m_paired"])
        delta_err = float(ws_row["ws_minus_base_m_paired_err"])
        ratio = float(ws_row["ws_over_base_late_noise"])
        lines += [
            "",
            f"Paired mass shift (WS - ordinary): `{fmt(delta)} +/- {fmt(delta_err)}`.",
            f"Median late-error ratio (WS / ordinary): `{fmt(ratio)}`.",
            f"Shared point support was capped at `t <= {int(base_row['shared_tmax'])}`; "
            f"late metrics use `t={int(base_row['late_start'])}..{int(base_row['late_end'])}`.",
            "",
        ]
        notes = [str(x) for x in (base_row["notes"], ws_row["notes"]) if x]
        if notes:
            lines += ["Parser notes: " + " | ".join(notes), ""]
    lines += [
        "## Parser and metric assumptions",
        "",
        "- Ordered-to-unordered levels are read from the requested `t0` block in "
        "`out/fit_logs/matching.log` and cross-checked against `m_ordN`.",
        "- The selected fit is the first `acceptable ensem fit` in that unordered "
        "state's log. `m`, `dm`, `A`, and chi-square are read from its parameter block.",
        "- A jack error is `sqrt(sum((x_i-xbar)^2)/(N*(N-1)))`; this reproduces "
        "TWOPT's logged parameter errors for the checked files.",
        "- The normalized plateau is computed as "
        "`pc_i(t)/pc_i(t0) * exp(mean(m)*(t-t0))`, holding the selected mass fixed "
        "at its jackknife central mean as in TWOPT's plotted summaries. Under TWOPT's "
        "two-exponential convention, "
        "its late asymptote is `1-A`.",
        "- Raw shifted `A` is not directly comparable with ordinary `A`. The report's "
        "ordinary-equivalent value uses `r=A/(1-A)`, "
        "`f(E)=1-exp(-(E-E_shift)*dt)`, and "
        "`r_ordinary=r_shifted*f(m)/f(m+dm)` at the central fit values.",
        "- Mass differences are paired jackknife differences only when the two files "
        "have identical sample counts, reflecting the shared configuration ordering.",
        "- Late slope is an unweighted OLS slope calculated separately for each jack "
        "sample; median late error is the median pointwise jack error over the same window.",
        "- This is a diagnostic comparison, not proof that shifted and ordinary fit "
        "policies are otherwise identical; compare the reported fit windows/configuration.",
        "",
    ]
    path.write_text("\n".join(lines))


def percentile(values: Sequence[float], q: float) -> float:
    vals = sorted(x for x in values if finite(x))
    if not vals:
        return math.nan
    pos = (len(vals) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return vals[lo]
    return vals[lo] * (hi - pos) + vals[hi] * (pos - lo)


def make_plot(
    path: Path,
    bundles: Sequence[Dict[str, object]],
    plot_tmin: Optional[int],
    plot_tmax: Optional[int],
) -> bool:
    try:
        mpl_cache = Path("/tmp/ws_analyze_mplconfig")
        mpl_cache.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("MPLCONFIGDIR", str(mpl_cache))
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:  # optional dependency
        print(f"plot skipped: matplotlib unavailable ({exc})", file=sys.stderr)
        return False

    nrows = len(bundles)
    fig, axes = plt.subplots(
        nrows,
        2,
        figsize=(11.5, max(4.0, 3.5 * nrows)),
        squeeze=False,
    )
    for row_idx, bundle in enumerate(bundles):
        t0 = int(bundle["t0"])
        shared_tmax = int(bundle["shared_tmax"])
        xmin = max(t0, plot_tmin if plot_tmin is not None else t0)
        xmax = min(shared_tmax, plot_tmax if plot_tmax is not None else shared_tmax)
        if xmax <= xmin:
            xmin, xmax = t0, shared_tmax
        times = list(range(xmin, xmax + 1))
        combined: List[float] = []
        for key in ("base", "ws"):
            means = bundle[f"{key}_means"]
            errs = bundle[f"{key}_errors"]
            for t in times:
                if finite(means[t]):
                    combined.append(means[t])
                    if finite(errs[t]):
                        combined.extend((means[t] - errs[t], means[t] + errs[t]))
        # A robust common plateau zoom prevents one nearly unconstrained endpoint
        # from destroying both panels. Point-level CSV retains every value/error.
        low, high = percentile(combined, 0.01), percentile(combined, 0.99)
        if finite(low) and finite(high):
            span = max(high - low, 0.03)
            ylim = (low - 0.12 * span, high + 0.12 * span)
        else:
            ylim = None

        for col, key in enumerate(("base", "ws")):
            ax = axes[row_idx][col]
            means = bundle[f"{key}_means"]
            errs = bundle[f"{key}_errors"]
            state: StateData = bundle[key]
            color = "#3569b7" if key == "base" else "#c4473a"
            ax.errorbar(
                times,
                [means[t] for t in times],
                yerr=[errs[t] for t in times],
                fmt="o",
                ms=3.2,
                lw=0.8,
                capsize=1.5,
                color=color,
            )
            A, _ = scalar_stats(state.A)
            if finite(A):
                ax.axhline(1 - A, color="0.25", ls="--", lw=0.9, label="1-A")
            ax.axhline(1.0, color="0.65", ls=":", lw=0.8)
            ax.axvspan(
                bundle[f"{key}_metrics"]["late_start"],
                bundle[f"{key}_metrics"]["late_end"],
                color="0.7",
                alpha=0.12,
            )
            ax.set_xlim(xmin - 0.5, xmax + 0.5)
            if ylim is not None:
                ax.set_ylim(*ylim)
            ax.grid(alpha=0.2)
            ax.set_xlabel("t")
            if col == 0:
                ax.set_ylabel(r"$pc(t)/pc(t_0)e^{m(t-t_0)}$")
            title_label = "ordinary" if key == "base" else "weight shifted"
            ax.set_title(
                f"ord{state.ord_state}, t0={t0}: {title_label}\n"
                f"unord{state.unord_state}, {state.fit.fit_name}"
            )
            if finite(A):
                ax.legend(loc="best", fontsize=8)
    fig.suptitle(
        "TWOPT normalized principal correlators (identical x support and per-row y scale)\n"
        "1st-99th percentile common-axis zoom; full values are in the point CSV",
        fontsize=11,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=170)
    plt.close(fig)
    return True


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ws", required=True, type=Path, help="weight-shifted fit root")
    parser.add_argument("--base", required=True, type=Path, help="ordinary fit root")
    parser.add_argument(
        "--targets",
        help="comma-separated ordered-state:t0 pairs, e.g. 0:11,1:11",
    )
    parser.add_argument("--states", help="convenience ordered states, e.g. 0,1")
    parser.add_argument("--t0", type=int, help="common t0 used with --states")
    parser.add_argument("--late-start", type=int, default=15)
    parser.add_argument("--late-end", type=int, default=30)
    parser.add_argument(
        "--shared-tmax",
        type=int,
        default=36,
        help="hard cap after intersecting the two pc.jack extents",
    )
    parser.add_argument("--plot-tmin", type=int)
    parser.add_argument("--plot-tmax", type=int)
    parser.add_argument("--out-prefix", type=Path, default=Path("/tmp/ws_compare"))
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        targets = parse_targets(args)
        shift_E, shift_dt = weight_shift_params(args.ws)
        rows: List[Dict[str, object]] = []
        point_rows: List[Dict[str, object]] = []
        bundles: List[Dict[str, object]] = []
        for ordered, t0 in targets:
            base = load_state(args.base, "ordinary", ordered, t0)
            ws = load_state(args.ws, "weight_shifted", ordered, t0)
            shared_tmax = min(args.shared_tmax, base.pc.extent - 1, ws.pc.extent - 1)
            if shared_tmax < max(t0, 1):
                raise ValueError(
                    f"no useful common pc support for ord{ordered}, t0={t0}: "
                    f"Lt {base.pc.extent} vs {ws.pc.extent}"
                )
            base_norm = normalized_plateau(base, shared_tmax)
            ws_norm = normalized_plateau(ws, shared_tmax)
            base_means, base_errors = series_stats(base_norm, shared_tmax)
            ws_means, ws_errors = series_stats(ws_norm, shared_tmax)
            base_metrics = late_metrics(
                base_norm, base_errors, t0, args.late_start, min(args.late_end, shared_tmax)
            )
            ws_metrics = late_metrics(
                ws_norm, ws_errors, t0, args.late_start, min(args.late_end, shared_tmax)
            )

            base_m = [x[0] for x in base.m.samples]
            ws_m = [x[0] for x in ws.m.samples]
            if base.m.n == ws.m.n:
                delta_m, delta_m_err = jack_stats([w - b for w, b in zip(ws_m, base_m)])
            else:
                bm, be = jack_stats(base_m)
                wm, we = jack_stats(ws_m)
                delta_m, delta_m_err = wm - bm, math.hypot(be, we)
                ws.notes.append(
                    "mass delta is unpaired quadrature because jack counts differ "
                    f"({ws.m.n} vs {base.m.n})"
                )
            base_noise = base_metrics["noise_median"]
            ws_noise = ws_metrics["noise_median"]
            noise_ratio = (
                ws_noise / base_noise
                if finite(ws_noise) and finite(base_noise) and base_noise > 0
                else math.nan
            )
            base_row = state_row(
                base, base_metrics, shared_tmax, delta_m, delta_m_err, noise_ratio
            )
            ws_row = state_row(ws, ws_metrics, shared_tmax, delta_m, delta_m_err, noise_ratio)
            base_row["A_unshifted_equiv"] = base_row["A"]
            ws_row["A_unshifted_equiv"] = unshifted_equivalent_A(ws, shift_E, shift_dt)
            rows.extend((base_row, ws_row))
            for label, means, errors in (
                ("ordinary", base_means, base_errors),
                ("weight_shifted", ws_means, ws_errors),
            ):
                for t in range(shared_tmax + 1):
                    point_rows.append(
                        {
                            "ord": ordered,
                            "t0": t0,
                            "source": label,
                            "t": t,
                            "normalized_pc": means[t],
                            "normalized_pc_err": errors[t],
                        }
                    )
            bundles.append(
                {
                    "ordered": ordered,
                    "t0": t0,
                    "shared_tmax": shared_tmax,
                    "base": base,
                    "ws": ws,
                    "base_means": base_means,
                    "base_errors": base_errors,
                    "ws_means": ws_means,
                    "ws_errors": ws_errors,
                    "base_metrics": base_metrics,
                    "ws_metrics": ws_metrics,
                    "base_row": base_row,
                    "ws_row": ws_row,
                }
            )

        prefix: Path = args.out_prefix
        prefix.parent.mkdir(parents=True, exist_ok=True)
        csv_path = Path(str(prefix) + ".csv")
        points_path = Path(str(prefix) + ".points.csv")
        md_path = Path(str(prefix) + ".md")
        png_path = Path(str(prefix) + ".png")
        write_csv(csv_path, rows)
        write_points_csv(points_path, point_rows)
        plotted = make_plot(png_path, bundles, args.plot_tmin, args.plot_tmax)
        markdown_report(
            md_path,
            args.base,
            args.ws,
            bundles,
            csv_path,
            points_path,
            png_path if plotted else None,
        )
        print(md_path)
        print(csv_path)
        print(points_path)
        if plotted:
            print(png_path)
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
