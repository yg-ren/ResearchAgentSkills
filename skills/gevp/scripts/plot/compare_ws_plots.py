#!/usr/bin/env python3
"""Compare ordinary and weight-shifted TWOPT principal correlators.

The ordinary fit folder and t0 are positional inputs.  The weight-shifted
folder is derived by prefixing the ordinary folder name with ``ws_``.

Examples
--------
    python3 compare_ws_plots.py 8 000_T1mP/all
    python3 compare_ws_plots.py 11 001_A1P/manual --states 0,1
    python3 compare_ws_plots.py 11 7 manual
    python3 compare_ws_plots.py 10 011_B2P/manual --ws 011_B2P/ws_trial

This tool is read-only with respect to TWOPT fit trees.  It writes one
multi-page PDF under WS_PLOT_COMPARISONS by default.
"""

from __future__ import annotations

import argparse
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from statistics import median
from typing import Any, Sequence


import _ws_analyze as wa


DEFAULT_STATES: dict[str, tuple[int, ...]] = {
    "000_T1mP": (0,),
    "001_A1P": (0, 1),
    "001_E2P": (0,),
    "002_A1P": (0, 1),
    "002_E2P": (0,),
    "011_A1P": (0, 1),
    "011_B1P": (0, 1),
    "011_B2P": (0,),
    "111_A1P": (0, 1),
    "111_E2P": (0,),
}


def finite(value: float) -> bool:
    return math.isfinite(value)


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", text).strip("_") or "comparison"


def display_label(name: str) -> str:
    shifted = name.startswith("ws_")
    label = name[3:] if shifted else name
    label = label.replace("trim_noisy_and_correlated", "trim")
    label = re.sub(r"_t0ref(\d+)", r" ref\1", label)
    label = label.replace("_", " ")
    return f"WS {label}" if shifted else label


def fmt(value: float, digits: int = 6) -> str:
    return f"{value:.{digits}g}" if finite(value) else "NA"


def jack_scalar(state: wa.StateData, name: str) -> tuple[float, float]:
    return wa.scalar_stats(getattr(state, name))


def paired_scalar(a: wa.JackData, b: wa.JackData) -> tuple[float, float]:
    if a.n != b.n or a.extent != 1 or b.extent != 1:
        return math.nan, math.nan
    return wa.jack_stats([a.samples[index][0] - b.samples[index][0] for index in range(a.n)])


def compact_value_error(value: float, error: float, error_digits: int = 3) -> str:
    """Format a value/error pair as 0.151463(334)."""
    if not finite(value) or not finite(error) or error < 0:
        return "NA"
    if error == 0:
        return f"{value:.6g}(0)"
    exponent = math.floor(math.log10(error))
    decimals = max(0, error_digits - 1 - exponent)
    rounded_error = round(error, decimals)
    if rounded_error > 0:
        rounded_exponent = math.floor(math.log10(rounded_error))
        if rounded_exponent != exponent:
            decimals = max(0, error_digits - 1 - rounded_exponent)
    uncertainty = int(round(error * (10 ** decimals)))
    return f"{value:.{decimals}f}({uncertainty:0{error_digits}d})"


def ordinary_equivalent_A(
    mass: float,
    mass_gap: float,
    amplitude: float,
    shift_energy: float,
    shift_dt: int,
    delta_t0: int,
) -> float:
    """Convert a shifted two-exponential fraction to ordinary convention."""
    if not all(finite(value) for value in (mass, mass_gap, amplitude)):
        return math.nan
    if amplitude == 1.0:
        return math.nan
    ground_factor = -math.expm1(-(mass - shift_energy) * shift_dt)
    excited_factor = -math.expm1(-((mass + mass_gap) - shift_energy) * shift_dt)
    if abs(ground_factor) < 1e-14 or abs(excited_factor) < 1e-14:
        return math.nan
    shifted_ratio = amplitude / (1.0 - amplitude)
    try:
        ordinary_ratio = (
            shifted_ratio * ground_factor / excited_factor
            * math.exp(-mass_gap * delta_t0)
        )
    except OverflowError:
        return math.nan
    denominator = 1.0 + ordinary_ratio
    if abs(denominator) < 1e-14:
        return math.nan
    return ordinary_ratio / denominator


def ordinary_equivalent_A_samples(
    state: wa.StateData,
    shift_energy: float,
    shift_dt: int,
    target_t0: int,
) -> list[float]:
    """Linearized correlated samples of ordinary-equivalent A.

    TWOPT's A is the excited-state fraction, not an overall one-state
    coefficient.  For R=A/(1-A), weight shifting gives

      R_ws = R_ord * f(m+dm)/f(m),  f(E)=1-exp[-(E-E_shift)dt].

    The final exponential transports the ordinary ratio from the WS t0 to the
    manual t0, making different-t0 amplitudes directly comparable.  The exact
    nonlinear map can have artificial poles in noisy fit replicas, so the
    central value is mapped exactly and its correlated uncertainty is carried
    by a first-order expansion over all input samples.
    """
    if state.A is None or state.dm is None:
        return []
    if not (
        state.m.n == state.dm.n == state.A.n
        and state.m.extent == state.dm.extent == state.A.extent == 1
    ):
        return []
    delta_t0 = target_t0 - state.t0
    inputs = (state.m, state.dm, state.A)
    means = [jack_scalar(state, name)[0] for name in ("m", "dm", "A")]
    central = ordinary_equivalent_A(
        means[0], means[1], means[2], shift_energy, shift_dt, delta_t0
    )
    if not finite(central):
        return []
    gradients: list[float] = []
    for parameter, value in enumerate(means):
        step = max(abs(value) * 1e-6, 1e-8)
        above = list(means)
        below = list(means)
        above[parameter] += step
        below[parameter] -= step
        high = ordinary_equivalent_A(
            above[0], above[1], above[2], shift_energy, shift_dt, delta_t0
        )
        low = ordinary_equivalent_A(
            below[0], below[1], below[2], shift_energy, shift_dt, delta_t0
        )
        if not finite(high) or not finite(low):
            return []
        gradients.append((high - low) / (2.0 * step))

    converted: list[float] = []
    for index in range(state.m.n):
        converted.append(
            central + sum(
                gradients[parameter]
                * (inputs[parameter].samples[index][0] - means[parameter])
                for parameter in range(3)
            )
        )
    return converted


def pearson(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b) or len(a) < 3:
        return math.nan
    am = sum(a) / len(a)
    bm = sum(b) / len(b)
    numerator = sum((x - am) * (y - bm) for x, y in zip(a, b))
    da = sum((x - am) ** 2 for x in a)
    db = sum((y - bm) ** 2 for y in b)
    return numerator / math.sqrt(da * db) if da > 0 and db > 0 else math.nan


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or len(a) != len(b):
        return math.nan
    na = math.sqrt(sum(value * value for value in a))
    nb = math.sqrt(sum(value * value for value in b))
    if na == 0 or nb == 0:
        return math.nan
    return abs(sum(x * y for x, y in zip(a, b)) / (na * nb))


def operator_lines(root: Path) -> list[str]:
    path = root / "orthog.list"
    if not path.is_file():
        return []
    return [line.strip() for line in path.read_text(errors="replace").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def direct_state(root: Path, label: str, ordered: int, t0: int, unord: int,
                 note: str | None = None) -> wa.StateData:
    state_dir = root / "out" / f"t0_{t0}" / "prin_corrs" / f"unord{unord}"
    notes = [note] if note else []
    return wa.StateData(
        root=root,
        label=label,
        ord_state=ordered,
        t0=t0,
        unord_state=unord,
        fit=wa.parse_selected_fit(state_dir / "log"),
        m=wa.read_jack(state_dir / "m.jack"),
        dm=wa.optional_jack(state_dir / "dm.jack"),
        A=wa.optional_jack(state_dir / "A.jack"),
        pc=wa.read_jack(state_dir / "pc.jack"),
        notes=notes,
    )


def unord_numbers(root: Path, t0: int) -> list[int]:
    base = root / "out" / f"t0_{t0}" / "prin_corrs"
    found: list[int] = []
    for path in base.glob("unord*"):
        match = re.fullmatch(r"unord(\d+)", path.name)
        if match and all((path / name).is_file() for name in ("log", "m.jack", "pc.jack")):
            found.append(int(match.group(1)))
    return sorted(found)


def fitted_z(root: Path, t0: int, unord: int, operator_count: int) -> list[float]:
    values: list[float] = []
    for op in range(operator_count):
        path = root / "out" / f"t0_{t0}" / "z" / f"unord{unord}" / f"op{op}" / "C.jack"
        if not path.is_file():
            return []
        mean, _ = wa.scalar_stats(wa.read_jack(path))
        values.append(mean)
    return values


def load_ordinary(root: Path, label: str, ordered: int, t0: int) -> wa.StateData:
    try:
        return wa.load_state(root, label, ordered, t0)
    except (FileNotFoundError, ValueError) as ordered_error:
        try:
            return direct_state(
                root, label, ordered, t0, ordered,
                f"ordered matching unavailable ({ordered_error}); used unord{ordered} fallback",
            )
        except (FileNotFoundError, ValueError) as direct_error:
            raise ValueError(
                f"cannot load ordinary state {ordered} at t0={t0}: "
                f"ordered lookup: {ordered_error}; direct fallback: {direct_error}"
            ) from direct_error


def match_ws_state(root: Path, label: str, ordered: int, t0: int,
                   ordinary: wa.StateData, operator_count: int,
                   same_basis: bool) -> wa.StateData:
    try:
        return wa.load_state(root, label, ordered, t0)
    except (FileNotFoundError, ValueError) as ordered_error:
        ordinary_mass, ordinary_mass_error = jack_scalar(ordinary, "m")
        ordinary_z = fitted_z(
            ordinary.root, ordinary.t0, ordinary.unord_state, operator_count
        ) if same_basis else []
        candidates: list[tuple[float, int, float, float, float]] = []
        failures: list[str] = []
        for unord in unord_numbers(root, t0):
            try:
                candidate = direct_state(root, label, ordered, t0, unord)
            except (OSError, ValueError) as error:
                failures.append(f"unord{unord}: {error}")
                continue
            mass, mass_error = jack_scalar(candidate, "m")
            if not finite(mass) or mass <= 0 or mass > 2:
                continue
            combined_error = math.sqrt(ordinary_mass_error ** 2 + mass_error ** 2)
            mass_scale = max(0.002, 5 * combined_error)
            z_overlap = math.nan
            if ordinary_z:
                z_overlap = cosine(
                    ordinary_z, fitted_z(root, t0, unord, operator_count)
                )
            score = abs(mass - ordinary_mass) / mass_scale
            if finite(z_overlap):
                score += 3.0 * (1.0 - z_overlap)
            candidates.append((score, unord, mass, mass_error, z_overlap))
        if not candidates:
            detail = f"; candidate errors: {'; '.join(failures[:3])}" if failures else ""
            raise ValueError(
                f"cannot match weight-shifted state {ordered} at t0={t0}; "
                f"ordered lookup: {ordered_error}{detail}"
            )
        score, unord, mass, mass_error, z_overlap = min(candidates)
        mass_difference = abs(mass - ordinary_mass)
        tolerance = max(0.015, 10 * math.sqrt(ordinary_mass_error ** 2 + mass_error ** 2))
        if mass_difference > tolerance:
            ranked = ", ".join(
                f"unord{item[1]} m={item[2]:.6f} score={item[0]:.2f}"
                for item in sorted(candidates)[:4]
            )
            raise ValueError(
                f"no plausible WS partner for ordinary state {ordered} m={ordinary_mass:.6f}; "
                f"nearest candidates: {ranked}"
            )
        overlap_text = f", |Z overlap|={z_overlap:.5f}" if finite(z_overlap) else ""
        note = (
            f"ordered matching unavailable ({ordered_error}); selected unord{unord} "
            f"by mass/Z fallback: m={mass:.8f}, |delta m|={mass_difference:.6g}"
            f"{overlap_text}, score={score:.3f}"
        )
        return direct_state(root, label, ordered, t0, unord, note)


def plateau_shape(state: wa.StateData, tmax: int) -> tuple[list[list[float]], float, float]:
    samples = wa.normalized_plateau(state, tmax)
    amplitude, amplitude_error = jack_scalar(state, "A")
    plateau = 1.0 - amplitude if finite(amplitude) else 1.0
    if plateau == 0:
        plateau = 1.0
    return [[value / plateau for value in row] for row in samples], amplitude, amplitude_error


def state_comparison(ordinary: wa.StateData, shifted: wa.StateData,
                     shift_energy: float, shift_dt: int,
                     operator_count: int, same_basis: bool,
                     late_start: int, late_end: int,
                     plot_tmax: int | None) -> tuple[list[dict[str, float]], dict[str, Any]]:
    ordinary_tmax = ordinary.pc.extent - 1
    shifted_tmax = shifted.pc.extent - 1
    available_tmax = max(ordinary_tmax, shifted_tmax)
    tmax = available_tmax if plot_tmax is None else min(available_tmax, plot_tmax)
    tmin = 0
    if tmax <= tmin:
        raise ValueError(f"no plot range after t0={tmin}; available tmax={tmax}")

    ordinary_samples, ordinary_A, ordinary_A_error = plateau_shape(
        ordinary, ordinary_tmax
    )
    shifted_samples, shifted_A, shifted_A_error = plateau_shape(
        shifted, shifted_tmax
    )
    ordinary_mean, ordinary_error = wa.series_stats(ordinary_samples, ordinary_tmax)
    shifted_mean, shifted_error = wa.series_stats(shifted_samples, shifted_tmax)

    ordinary_mass, ordinary_mass_error = jack_scalar(ordinary, "m")
    shifted_mass, shifted_mass_error = jack_scalar(shifted, "m")
    mass_difference, mass_difference_error = paired_scalar(shifted.m, ordinary.m)
    ordinary_dm, ordinary_dm_error = jack_scalar(ordinary, "dm")
    shifted_dm, shifted_dm_error = jack_scalar(shifted, "dm")
    shifted_A_equivalent_samples = ordinary_equivalent_A_samples(
        shifted, shift_energy, shift_dt, ordinary.t0
    )
    if shifted_A_equivalent_samples:
        shifted_A_equivalent, shifted_A_equivalent_error = wa.jack_stats(
            shifted_A_equivalent_samples
        )
    else:
        shifted_A_equivalent = math.nan
        shifted_A_equivalent_error = math.nan
    amplitude_difference = math.nan
    amplitude_difference_error = math.nan
    if (
        ordinary.A is not None
        and len(shifted_A_equivalent_samples) == ordinary.A.n
    ):
        amplitude_difference, amplitude_difference_error = wa.jack_stats([
            shifted_A_equivalent_samples[index] - ordinary.A.samples[index][0]
            for index in range(ordinary.A.n)
        ])

    z_overlap = math.nan
    if same_basis and operator_count:
        z_overlap = cosine(
            fitted_z(ordinary.root, ordinary.t0, ordinary.unord_state, operator_count),
            fitted_z(shifted.root, shifted.t0, shifted.unord_state, operator_count),
        )

    decay_ratio = math.exp(-(ordinary_mass - shift_energy) * shift_dt)
    required_correlation = 1.0 - 0.5 * (1.0 - decay_ratio) ** 2
    rows: list[dict[str, float]] = []
    for time in range(tmin, tmax + 1):
        correlation = math.nan
        synthetic_ratio = math.nan
        if time + shift_dt < ordinary.pc.extent:
            now = [row[time] for row in ordinary.pc.samples]
            later = [row[time + shift_dt] for row in ordinary.pc.samples]
            correlation = pearson(now, later)
            difference = [
                x - math.exp(shift_energy * shift_dt) * y
                for x, y in zip(now, later)
            ]
            now_mean, now_error = wa.jack_stats(now)
            difference_mean, difference_error = wa.jack_stats(difference)
            if now_mean and difference_mean and now_error > 0:
                synthetic_ratio = (
                    (difference_error / abs(difference_mean)) /
                    (now_error / abs(now_mean))
                )
        ordinary_value = ordinary_mean[time] if time <= ordinary_tmax else math.nan
        ordinary_value_error = (
            ordinary_error[time] if time <= ordinary_tmax else math.nan
        )
        shifted_value = shifted_mean[time] if time <= shifted_tmax else math.nan
        shifted_value_error = (
            shifted_error[time] if time <= shifted_tmax else math.nan
        )
        error_ratio = math.nan
        if (
            time <= ordinary_tmax and time <= shifted_tmax
            and ordinary_value_error > 0
        ):
            error_ratio = shifted_value_error / ordinary_value_error
        rows.append({
            "t": time,
            "ordinary_shape": ordinary_value,
            "ordinary_shape_error": ordinary_value_error,
            "ws_shape": shifted_value,
            "ws_shape_error": shifted_value_error,
            "ws_over_ordinary_error": error_ratio,
            "ordinary_adjacent_correlation": correlation,
            "synthetic_shift_relative_noise_ratio": synthetic_ratio,
        })

    window = [row for row in rows if late_start <= row["t"] <= late_end]
    ratios = [row["ws_over_ordinary_error"] for row in window
              if finite(row["ws_over_ordinary_error"])]
    correlations = [row["ordinary_adjacent_correlation"] for row in window
                    if finite(row["ordinary_adjacent_correlation"])]
    synthetic = [row["synthetic_shift_relative_noise_ratio"] for row in window
                 if finite(row["synthetic_shift_relative_noise_ratio"])]
    ordinary_late = wa.late_metrics(
        ordinary_samples, ordinary_error, ordinary.t0, late_start, late_end
    )
    shifted_late = wa.late_metrics(
        shifted_samples, shifted_error, shifted.t0, late_start, late_end
    )
    metrics: dict[str, Any] = {
        "state": ordinary.ord_state,
        "t0": ordinary.t0,
        "ordinary_t0": ordinary.t0,
        "ws_t0": shifted.t0,
        "ordinary_unord": ordinary.unord_state,
        "ws_unord": shifted.unord_state,
        "ordinary_mass": ordinary_mass,
        "ordinary_mass_error": ordinary_mass_error,
        "ws_mass": shifted_mass,
        "ws_mass_error": shifted_mass_error,
        "paired_ws_minus_ordinary_mass": mass_difference,
        "paired_ws_minus_ordinary_mass_error": mass_difference_error,
        "ordinary_dm": ordinary_dm,
        "ordinary_dm_error": ordinary_dm_error,
        "ws_dm": shifted_dm,
        "ws_dm_error": shifted_dm_error,
        "ordinary_A": ordinary_A,
        "ordinary_A_error": ordinary_A_error,
        "ws_raw_A": shifted_A,
        "ws_raw_A_error": shifted_A_error,
        "ws_ordinary_equivalent_A": shifted_A_equivalent,
        "ws_ordinary_equivalent_A_error": shifted_A_equivalent_error,
        "paired_ws_minus_ordinary_A": amplitude_difference,
        "paired_ws_minus_ordinary_A_error": amplitude_difference_error,
        "ordinary_fit": ordinary.fit.fit_name,
        "ordinary_fit_tmin": ordinary.fit.tmin,
        "ordinary_fit_tmax": ordinary.fit.tmax,
        "ordinary_chi2_dof": ordinary.fit.chi2_dof,
        "ws_fit": shifted.fit.fit_name,
        "ws_fit_tmin": shifted.fit.tmin,
        "ws_fit_tmax": shifted.fit.tmax,
        "ws_chi2_dof": shifted.fit.chi2_dof,
        "ordinary_plot_tmax": ordinary_tmax,
        "ws_plot_tmax": shifted_tmax,
        "z_overlap_absolute_cosine": z_overlap,
        "operator_count": operator_count,
        "same_operator_basis": same_basis,
        "weight_shift_energy": shift_energy,
        "weight_shift_dt": shift_dt,
        "late_window_start": late_start,
        "late_window_end": late_end,
        "median_ws_over_ordinary_error": median(ratios) if ratios else math.nan,
        "median_ordinary_adjacent_correlation": median(correlations) if correlations else math.nan,
        "minimum_ordinary_adjacent_correlation": min(correlations) if correlations else math.nan,
        "median_synthetic_shift_relative_noise_ratio": median(synthetic) if synthetic else math.nan,
        "equal_absolute_noise_required_correlation": required_correlation,
        "ordinary_late_slope": ordinary_late["slope"],
        "ordinary_late_slope_error": ordinary_late["slope_err"],
        "ws_late_slope": shifted_late["slope"],
        "ws_late_slope_error": shifted_late["slope_err"],
        "ordinary_notes": ordinary.notes,
        "ws_notes": shifted.notes,
        "njack": ordinary.pc.n,
    }
    return rows, metrics


def percentile(values: Sequence[float], fraction: float) -> float:
    ordered = sorted(value for value in values if finite(value))
    if not ordered:
        return math.nan
    position = max(0.0, min(1.0, fraction)) * (len(ordered) - 1)
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def focused_ylim(rows: list[dict[str, float]], late_start: int, late_end: int,
                  override: tuple[float, float] | None) -> tuple[float, float]:
    if override is not None:
        return override
    focus = [row for row in rows if late_start <= row["t"] <= late_end] or rows
    central = [
        value
        for row in focus
        for value in (row["ordinary_shape"], row["ws_shape"])
        if finite(value)
    ]
    errors = [
        value
        for row in focus
        for value in (row["ordinary_shape_error"], row["ws_shape_error"])
        if finite(value) and value > 0
    ]
    if not central:
        return 0.9, 1.1
    low = percentile(central, 0.03)
    high = percentile(central, 0.97)
    typical_error = median(errors) if errors else 0.0
    central_span = max(high - low, 0.02)
    padding = max(0.015, 2.5 * typical_error, 0.20 * central_span)
    lower = min(low - padding, 1.0 - 0.25 * padding)
    upper = max(high + padding, 1.0 + 0.25 * padding)
    if upper - lower < 0.06:
        midpoint = 0.5 * (upper + lower)
        lower, upper = midpoint - 0.03, midpoint + 0.03
    return lower, upper


def slope_text(value: float, error: float) -> str:
    if not finite(value) or not finite(error):
        return "NA"
    significance = value / error if error > 0 else math.nan
    return f"{value:+.3g} +/- {error:.2g} ({fmt(significance, 3)} sigma)"


def fit_window_text(fit_name: str, tmin: int, tmax: int,
                    chi2_dof: float) -> str:
    model = fit_name.split("_tmin", 1)[0] if fit_name else "fit"
    window = f"t={tmin}-{tmax}" if tmin >= 0 and tmax >= tmin else "window NA"
    return f"{model}; {window}; chi2/dof={fmt(chi2_dof, 4)}"


def make_figure(rows: list[dict[str, float]], metrics: dict[str, Any],
                irrep: str, ordinary_name: str, ws_name: str,
                y_override: tuple[float, float] | None):
    os.environ.setdefault("MPLCONFIGDIR", "/tmp/compare_ws_plots_mplconfig")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    times = [int(row["t"]) for row in rows]
    ordinary = [row["ordinary_shape"] for row in rows]
    ordinary_error = [row["ordinary_shape_error"] for row in rows]
    shifted = [row["ws_shape"] for row in rows]
    shifted_error = [row["ws_shape_error"] for row in rows]
    late_start = int(metrics["late_window_start"])
    late_end = int(metrics["late_window_end"])
    ylow, yhigh = focused_ylim(rows, late_start, late_end, y_override)
    ordinary_label = display_label(ordinary_name)
    ws_label = display_label(ws_name)

    manual_color = "#3569b7"
    ws_color = "#c4473a"
    figure = plt.figure(figsize=(10.8, 8.3), facecolor="white")
    axis = figure.add_axes([0.10, 0.09, 0.86, 0.56])
    manual_window = (
        int(metrics["ordinary_fit_tmin"]), int(metrics["ordinary_fit_tmax"])
    )
    ws_window = (int(metrics["ws_fit_tmin"]), int(metrics["ws_fit_tmax"]))
    for start, end, color, band_bottom, band_top in (
        (*manual_window, manual_color, 0.965, 0.995),
        (*ws_window, ws_color, 0.925, 0.955),
    ):
        if start >= 0 and end >= start:
            axis.axvspan(
                start, end, ymin=band_bottom, ymax=band_top,
                color=color, alpha=0.55, zorder=1,
            )
            axis.axvline(start, color=color, alpha=0.45, lw=0.8, ls=":", zorder=1)
            axis.axvline(end, color=color, alpha=0.45, lw=0.8, ls=":", zorder=1)
    axis.errorbar(times, ordinary, yerr=ordinary_error, fmt="o-", ms=3.4,
                  lw=1.0, capsize=1.5, color=manual_color,
                  label=f"{ordinary_label} (t0={metrics['ordinary_t0']})")
    axis.errorbar(times, shifted, yerr=shifted_error, fmt="s--", ms=3.2,
                  lw=1.0, capsize=1.5, color=ws_color,
                  label=f"{ws_label} (t0={metrics['ws_t0']})")
    axis.axhline(1.0, color="0.25", lw=0.9, ls=":")
    axis.set_xlim(min(times) - 0.4, max(times) + 0.4)
    axis.set_ylim(ylow, yhigh)
    axis.set_xlabel("t")
    axis.set_ylabel("principal correlator / fitted plateau")
    axis.grid(alpha=0.2)
    axis.legend(loc="best")
    mass_delta = metrics["paired_ws_minus_ordinary_mass"]
    mass_delta_error = metrics["paired_ws_minus_ordinary_mass_error"]
    comparison_rows = [
        [
            "Mass",
            compact_value_error(
                metrics["ordinary_mass"], metrics["ordinary_mass_error"]
            ),
            compact_value_error(metrics["ws_mass"], metrics["ws_mass_error"]),
            compact_value_error(mass_delta, mass_delta_error),
        ],
        [
            f"Amplitude A\n(ordinary convention @ t0={metrics['ordinary_t0']})",
            compact_value_error(
                metrics["ordinary_A"], metrics["ordinary_A_error"]
            ),
            compact_value_error(
                metrics["ws_ordinary_equivalent_A"],
                metrics["ws_ordinary_equivalent_A_error"],
            ),
            compact_value_error(
                metrics["paired_ws_minus_ordinary_A"],
                metrics["paired_ws_minus_ordinary_A_error"],
            ),
        ],
    ]
    figure.text(
        0.055, 0.965,
        f"{irrep} state {metrics['state']}: "
        f"{ordinary_label} (t0={metrics['ordinary_t0']}) vs "
        f"{ws_label} (t0={metrics['ws_t0']})",
        ha="left", va="top", fontsize=15, fontweight="bold", color="#17212b",
    )
    figure.text(
        0.055, 0.925,
        f"Full t: {ordinary_label} 0-{metrics['ordinary_plot_tmax']}, "
        f"{ws_label} 0-{metrics['ws_plot_tmax']} | selected fit windows: "
        f"{ordinary_label} {manual_window[0]}-{manual_window[1]} (blue), "
        f"{ws_label} {ws_window[0]}-{ws_window[1]} (red)",
        ha="left", va="top", fontsize=9.5, color="#4f5e6b",
    )
    table_axis = figure.add_axes([0.055, 0.765, 0.90, 0.105])
    table_axis.axis("off")
    table = table_axis.table(
        cellText=comparison_rows,
        colLabels=[
            "Quantity",
            f"{ordinary_label} (t0={metrics['ordinary_t0']})",
            f"{ws_label} -> ordinary",
            "WS - manual",
        ],
        colWidths=[0.30, 0.235, 0.235, 0.23],
        cellLoc="center", colLoc="center", bbox=[0, 0, 1, 1],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11.5)
    table.scale(1.0, 1.30)
    for (row, column), cell in table.get_celld().items():
        cell.set_edgecolor("#d4dce2")
        cell.set_linewidth(0.7)
        cell.PAD = 0.055
        if row == 0:
            cell.set_facecolor("#e7edf2")
            cell.get_text().set_fontweight("bold")
            cell.get_text().set_fontsize(10.5)
            cell.get_text().set_color(
                manual_color if column == 1 else ws_color if column == 2 else "#17212b"
            )
        else:
            cell.set_facecolor("#f7f9fa" if row % 2 else "white")
            cell.get_text().set_color("#17212b")
            if column == 0:
                cell.get_text().set_fontweight("bold")
    figure.text(
        0.055, 0.725,
        f"WS A is converted to the ordinary convention at manual "
        f"t0={metrics['ordinary_t0']}; its error uses correlated "
        "first-order propagation.",
        ha="left", va="top", fontsize=8.8, color="#4f5e6b",
    )
    figure.text(
        0.055, 0.701,
        r"$R=A/(1-A);\quad R_{eq}=R_{WS}\,f(m)/f(m+\Delta m)\,"
        rf"e^{{-\Delta m({metrics['ordinary_t0']}-{metrics['ws_t0']})}},\quad "
        rf"f(E)=1-e^{{-(E-E_{{shift}}){metrics['weight_shift_dt']}}},\quad "
        r"A_{eq}=R_{eq}/(1+R_{eq})$",
        ha="left", va="top", fontsize=8.5, color="#4f5e6b",
    )
    figure.text(
        0.955, 0.025,
        f"Full t shown; y-scale focused on t={late_start}-{late_end}; "
        "extreme error bars may be clipped",
        ha="right", va="bottom",
        fontsize=8, color="#6b7580",
    )
    return figure


def parse_states(text: str | None, irrep: str) -> list[int]:
    if text is None:
        return list(DEFAULT_STATES.get(irrep, (0, 1)))
    states = sorted({int(piece.strip()) for piece in text.split(",") if piece.strip()})
    if not states or any(state < 0 for state in states):
        raise argparse.ArgumentTypeError("--states must be comma-separated non-negative integers")
    return states


def parse_window(text: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+):(\d+)", text)
    if not match or int(match.group(1)) > int(match.group(2)):
        raise argparse.ArgumentTypeError("--window must be START:END, for example 15:30")
    return int(match.group(1)), int(match.group(2))


def parse_ylim(text: str) -> tuple[float, float]:
    pieces = text.split(":")
    try:
        limits = float(pieces[0]), float(pieces[1])
    except (IndexError, ValueError) as error:
        raise argparse.ArgumentTypeError(
            "--ylim must be LOW:HIGH, for example 0.94:1.06"
        ) from error
    if len(pieces) != 2 or not all(finite(value) for value in limits) or limits[0] >= limits[1]:
        raise argparse.ArgumentTypeError(
            "--ylim must be LOW:HIGH with LOW smaller than HIGH"
        )
    return limits


def derive_ws(ordinary: Path) -> Path:
    if ordinary.name.startswith("ws_"):
        raise ValueError("the ordinary folder name must not start with 'ws_'")
    return ordinary.with_name(f"ws_{ordinary.name}")


def open_pdf(path: Path) -> str:
    explorer = Path("/mnt/c/Windows/explorer.exe")
    if not explorer.is_file():
        return "Windows explorer.exe not found; PDF was not opened"
    try:
        display_path = str(path.resolve())
        wslpath = Path("/usr/bin/wslpath")
        if wslpath.is_file():
            converted = subprocess.run(
                [str(wslpath), "-w", display_path], check=False,
                capture_output=True, text=True,
            )
            if converted.returncode == 0 and converted.stdout.strip():
                display_path = converted.stdout.strip()
        completed = subprocess.run(
            [str(explorer), display_path], check=False,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if completed.returncode == 0:
            return "opened PDF in the Windows default viewer"
        return f"explorer.exe returned status {completed.returncode}; PDF was not opened"
    except OSError as error:
        return f"could not open gallery: {error}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compare TWOPT plots in FOLDER with its sibling ws_FOLDER. "
            "The fit trees are read-only; no TWOPT calculation is run."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("t0", type=int, help="ordinary-fit GEVP t0 to compare")
    parser.add_argument(
        "ws_t0_or_folder", metavar="WS_T0|FOLDER",
        help="WS t0 in the short form, or the folder in the legacy same-t0 form",
    )
    parser.add_argument(
        "folder", nargs="?", type=Path, metavar="FOLDER",
        help="ordinary fit folder for the MANUAL_T0 WS_T0 FOLDER form",
    )
    parser.add_argument("--ws", type=Path, help="weight-shifted folder override")
    parser.add_argument(
        "--ws-t0", type=int,
        help="weight-shifted GEVP t0; defaults to the ordinary t0",
    )
    parser.add_argument("--states", help="ordered states, comma separated; defaults depend on irrep")
    parser.add_argument("--window", type=parse_window, default=(15, 30),
                        help="late-time diagnostic window START:END")
    parser.add_argument(
        "--tmax", type=int,
        help="last plotted time slice; default is the full support of either series",
    )
    parser.add_argument("--ylim", type=parse_ylim,
                        help="fixed focused y-axis LOW:HIGH; otherwise chosen robustly")
    parser.add_argument("--output", type=Path,
                        help="output PDF, or a directory in which comparison.pdf is written")
    parser.add_argument("--no-open", action="store_true", help="do not open the PDF")
    args = parser.parse_args()

    if args.folder is None:
        ordinary_arg = Path(args.ws_t0_or_folder)
        shifted_t0 = args.ws_t0 if args.ws_t0 is not None else args.t0
    else:
        if args.ws_t0 is not None:
            parser.error("do not combine positional WS_T0 with --ws-t0")
        try:
            shifted_t0 = int(args.ws_t0_or_folder)
        except ValueError:
            parser.error(
                "WS_T0 must be an integer in the MANUAL_T0 WS_T0 FOLDER form"
            )
        ordinary_arg = args.folder

    ordinary = ordinary_arg.expanduser().resolve()
    shifted = (args.ws.expanduser().resolve() if args.ws else derive_ws(ordinary))
    if not ordinary.is_dir():
        parser.error(f"ordinary folder does not exist: {ordinary}")
    if not shifted.is_dir():
        parser.error(f"weight-shifted folder does not exist: {shifted}")
    requested_outputs = (
        (ordinary, "ordinary", args.t0),
        (shifted, "weight-shifted", shifted_t0),
    )
    for root, name, requested_t0 in requested_outputs:
        output = root / "out" / f"t0_{requested_t0}"
        if not output.is_dir():
            parser.error(f"{name} t0 output does not exist: {output}")

    irrep = ordinary.parent.name
    try:
        states = parse_states(args.states, irrep)
    except (ValueError, argparse.ArgumentTypeError) as error:
        parser.error(str(error))
    ordinary_ops = operator_lines(ordinary)
    shifted_ops = operator_lines(shifted)
    same_basis = bool(ordinary_ops) and ordinary_ops == shifted_ops
    operator_count = len(ordinary_ops) if same_basis else 0
    shift_energy, shift_dt = wa.weight_shift_params(shifted)
    late_start, late_end = args.window
    fits_root = ordinary.parent.parent
    t0_slug = (
        f"t0_{args.t0}"
        if shifted_t0 == args.t0
        else f"manual_t0_{args.t0}_ws_t0_{shifted_t0}"
    )
    default_name = f"{slug(ordinary.name)}_vs_{slug(shifted.name)}_{t0_slug}.pdf"
    if args.output:
        requested_output = args.output.expanduser().resolve()
        output_pdf = (
            requested_output if requested_output.suffix.lower() == ".pdf"
            else requested_output / "comparison.pdf"
        )
    else:
        output_pdf = (
            fits_root / "WS_PLOT_COMPARISONS" / slug(irrep) /
            f"{slug(ordinary.name)}_vs_{slug(shifted.name)}" / default_name
        )
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    pages: list[tuple[list[dict[str, float]], dict[str, Any]]] = []
    errors: list[tuple[int, str]] = []
    for state_number in states:
        print(f"state {state_number}: loading {ordinary.name} and {shifted.name} ...", flush=True)
        try:
            ordinary_state = load_ordinary(
                ordinary, ordinary.name, state_number, args.t0
            )
            shifted_state = match_ws_state(
                shifted, shifted.name, state_number, shifted_t0,
                ordinary_state, operator_count, same_basis,
            )
            rows, metrics = state_comparison(
                ordinary_state, shifted_state, shift_energy, shift_dt,
                operator_count, same_basis, late_start, late_end, args.tmax,
            )
            pages.append((rows, metrics))
        except (OSError, ValueError, ArithmeticError) as error:
            print(f"state {state_number}: skipped: {error}", file=sys.stderr)
            errors.append((state_number, str(error)))

    if not pages:
        print("no PDF created because no requested state could be compared", file=sys.stderr)
        return 2

    os.environ.setdefault("MPLCONFIGDIR", "/tmp/compare_ws_plots_mplconfig")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    with PdfPages(output_pdf, metadata={
        "Title": (
            f"{irrep}: {ordinary.name} t0={args.t0} versus "
            f"{shifted.name} t0={shifted_t0}"
        ),
        "Author": "compare_ws_plots",
        "Subject": "Ordinary and weight-shifted TWOPT principal-correlator comparison",
    }) as pdf:
        for rows, metrics in pages:
            figure = make_figure(
                rows, metrics, irrep, ordinary.name, shifted.name, args.ylim
            )
            pdf.savefig(figure)
            plt.close(figure)

    print(f"created {len(pages)}/{len(states)} state comparisons")
    print(f"PDF: {output_pdf}")
    if errors:
        print("skipped states: " + ", ".join(str(state) for state, _ in errors), file=sys.stderr)
    if not same_basis:
        print(
            f"warning: operator lists are not identical "
            f"({len(ordinary_ops)} vs {len(shifted_ops)}); Z overlap is omitted",
            file=sys.stderr,
        )
    if not args.no_open:
        print(open_pdf(output_pdf))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
