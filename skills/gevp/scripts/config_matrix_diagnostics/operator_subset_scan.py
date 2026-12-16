#!/usr/bin/env python3
"""Staged operator-subset diagnostics and TWOPT validation.

The staged mode evaluates a baseline and every leave-one-operator-out subset
first.  Leave-two- and leave-three-operator-out subsets are separate, explicit
stages.  Matrix and GEVP health are ranked before fit appearance, and every
TWOPT fit runs in an independent non-overwriting directory.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


HERE = Path(__file__).resolve().parent
DIAGNOSTIC_BIN = HERE / "operator_subset_diagnostics"
CONFIG_DIAGNOSTIC_BIN = HERE / "config_matrix_diagnostics"
SUMMARIZE_CONFIG = HERE / "summarize.py"
OVERLAY = HERE.parent / "plot/plot_prin_corr_t0_overlay.py"
EFFMASS = HERE.parent / "plot/plot_eff_mass.py"
SUITES = ("ordinary_2exp_explicit_paic", "ordinary_2exp_default_prior")


def parse_window(value: str) -> tuple[int, int]:
    try:
        lo, hi = (int(x) for x in value.split(":", 1))
    except (TypeError, ValueError) as exc:
        raise argparse.ArgumentTypeError("window must be START:END") from exc
    if lo < 0 or hi < lo:
        raise argparse.ArgumentTypeError("window must satisfy 0 <= START <= END")
    return lo, hi


def parse_int_list(value: str) -> list[int]:
    try:
        out = sorted({int(x) for x in value.split(",") if x.strip()})
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected comma-separated integers") from exc
    if not out:
        raise argparse.ArgumentTypeError("provide at least one integer")
    return out


def read_ops(path: Path) -> list[str]:
    return [x.strip() for x in path.read_text().splitlines() if x.strip()]


def subset_id(keep: frozenset[int], full: frozenset[int]) -> str:
    dropped = sorted(full - keep)
    return f"baseline{len(full)}" if not dropped else "drop_" + "_".join(map(str, dropped))


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def finite(value: object, default: float) -> float:
    try:
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError):
        return default


def write_manifest(path: Path, candidates: dict[str, frozenset[int]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        handle.write("id\tkeep_indices\n")
        for name, keep in sorted(candidates.items()):
            handle.write(f"{name}\t{','.join(map(str, sorted(keep)))}\n")


def run_command(
    command: list[str], cwd: Path, log: Path | None = None, *, check: bool = True,
    env: dict[str, str] | None = None,
) -> tuple[int, float]:
    started = time.monotonic()
    if log:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("w") as output:
            print(f"# started {time.ctime()} {command!r}", file=output, flush=True)
            proc = subprocess.run(command, cwd=cwd, stdout=output, stderr=subprocess.STDOUT, env=env)
            print(f"# finished {time.ctime()} exit_code={proc.returncode}", file=output)
    else:
        proc = subprocess.run(command, cwd=cwd, env=env)
    wall = time.monotonic() - started
    if check and proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, command)
    return proc.returncode, wall


def manual_subset(args: argparse.Namespace, ops: list[str]) -> frozenset[int]:
    path = args.manual_basis / "orthog.list"
    wanted = read_ops(path)
    lookup = {op: i for i, op in enumerate(ops)}
    missing = [op for op in wanted if op not in lookup]
    if missing:
        raise RuntimeError(f"manual basis is not a subset of source basis: {missing}")
    return frozenset(lookup[op] for op in wanted)


def merge_screening(root: Path) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    metrics: list[dict[str, str]] = []
    timeseries: list[dict[str, str]] = []
    for path in sorted((root / "screening").glob("*_metrics.csv")):
        metrics.extend(read_csv(path))
    for path in sorted((root / "screening").glob("*_timeseries.csv")):
        timeseries.extend(read_csv(path))
    seen_metrics: dict[tuple[str, str], dict[str, str]] = {}
    for row in metrics:
        seen_metrics[(row["subset_id"], row["t0"])] = row
    seen_ts: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in timeseries:
        seen_ts[(row["subset_id"], row["t0"], row["t"])] = row
    return list(seen_metrics.values()), list(seen_ts.values())


def aggregate(metrics: list[dict[str, str]], timeseries: list[dict[str, str]]) -> dict[str, dict]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    ts_grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in metrics:
        grouped[row["subset_id"]].append(row)
    for row in timeseries:
        ts_grouped[row["subset_id"]].append(row)
    result: dict[str, dict] = {}
    for name, rows in grouped.items():
        dimension = int(rows[0]["dimension"])
        ref_bad = max(int(r["reference_negative_samples"]) + int(r["reference_cholesky_failures"]) for r in rows)
        gevp_bad = sum(int(r["gevp_ok"]) == 0 for r in rows)
        rank_min = min(int(r["kept_modes"]) for r in rows)
        rank_max = max(int(r["kept_modes"]) for r in rows)
        max_negative = max(int(r["max_ground_negative_samples"]) for r in rows)
        solve_failures = max(int(r["solve_failures"]) for r in rows)
        min_overlap = min(finite(r["min_adjacent_overlap"], 0.0) for r in rows)
        max_error_amp = max(finite(r["max_local_error_amplification"], 1e9) for r in rows)
        max_jump = max(finite(r["max_effective_mass_jump_sig"], 1e9) for r in rows)
        cusp_amp = max(finite(r.get("cusp_max_error_amp"), 1e9) for r in rows)
        cusp_curve = max(finite(r.get("cusp_max_curvature_sig"), 1e9) for r in rows)
        late_amp = max(finite(r.get("late_max_error_amp"), 1e9) for r in rows)
        late_curve = max(finite(r.get("late_max_curvature_sig"), 1e9) for r in rows)
        valley = max(finite(r["valley_fraction"], 1e9) for r in rows)
        upturn = max(finite(r["late_upturn_fraction"], 1e9) for r in rows)
        conditions = [finite(r["reference_condition_median"], 1e99) for r in rows]
        cusp_overlaps = [
            finite(r["adjacent_overlap"], 1.0) for r in ts_grouped.get(name, [])
            if r["cusp_window"] == "1" and int(r["t"]) not in {int(r["t0"]), int(r["t0"]) + 1}
        ]
        cusp_negative = max([int(r["negative_samples"]) for r in ts_grouped.get(name, []) if r["cusp_window"] == "1"] or [0])
        late_negative = max([int(r["negative_samples"]) for r in ts_grouped.get(name, []) if r["late_window"] == "1"] or [0])
        hard = int(
            ref_bad == 0 and gevp_bad == 0 and solve_failures == 0
            and rank_min == rank_max == dimension and max_negative == 0 and min_overlap >= 0.98
        )
        cusp_warning = int(cusp_amp > 5.0 or cusp_curve > 5.0 or cusp_negative > 0 or (cusp_overlaps and min(cusp_overlaps) < 0.98))
        late_warning = int(late_amp > 5.0 or late_curve > 5.0 or late_negative > 0 or upturn > 0.01)
        result[name] = {
            "subset_id": name,
            "keep_indices": rows[0]["keep_indices"],
            "dimension": dimension,
            "hard_pass": hard,
            "cusp_warning": cusp_warning,
            "late_warning": late_warning,
            "reference_bad": ref_bad,
            "gevp_bad": gevp_bad,
            "solve_failures": solve_failures,
            "rank_min": rank_min,
            "rank_max": rank_max,
            "max_negative": max_negative,
            "cusp_negative": cusp_negative,
            "late_negative": late_negative,
            "min_overlap": min_overlap,
            "cusp_min_overlap": min(cusp_overlaps) if cusp_overlaps else 1.0,
            "max_error_amp": max_error_amp,
            "max_mass_jump_sig": max_jump,
            "cusp_max_error_amp": cusp_amp,
            "cusp_max_curvature_sig": cusp_curve,
            "late_max_error_amp": late_amp,
            "late_max_curvature_sig": late_curve,
            "max_valley_fraction": valley,
            "max_upturn_fraction": upturn,
            "median_reference_condition": statistics.median(conditions),
        }
    return result


def rank_key(row: dict) -> tuple:
    return (
        -int(row["hard_pass"]),
        int(row["reference_bad"]) + int(row["gevp_bad"]) + int(row["solve_failures"]),
        int(row["max_negative"]), max(0.0, 0.98 - float(row["min_overlap"])),
        int(row["cusp_warning"]),
        float(row["cusp_max_error_amp"]), float(row["cusp_max_curvature_sig"]),
        float(row["max_valley_fraction"]), float(row["max_upturn_fraction"]),
        int(row["late_warning"]), float(row["late_max_error_amp"]),
        float(row["median_reference_condition"]),
    )


def refresh_screening_outputs(args: argparse.Namespace, candidates: dict[str, frozenset[int]]) -> dict[str, dict]:
    root = args.output
    ops = read_ops(args.basis / "orthog.list")
    metrics, timeseries = merge_screening(root)
    summary = aggregate(metrics, timeseries)
    write_csv(root / "matrix_gevp_screening.csv", metrics)
    write_csv(root / "ground_timeseries.csv", timeseries)
    ranking = sorted(summary.values(), key=rank_key)
    write_csv(root / "subset_ranking.csv", [{"rank": i, **row} for i, row in enumerate(ranking, 1)])
    full = frozenset(range(len(ops)))
    manifests = []
    for name, keep in sorted(candidates.items()):
        manifests.append({
            "subset_id": name,
            "keep_indices": ";".join(map(str, sorted(keep))),
            "drop_indices": ";".join(map(str, sorted(full - keep))),
            "operators": " | ".join(ops[i] for i in sorted(keep)),
        })
    previous = {r["subset_id"]: r for r in read_csv(root / "subset_manifest.csv")}
    previous.update({r["subset_id"]: r for r in manifests})
    write_csv(root / "subset_manifest.csv", list(previous.values()))
    write_csv(root / "operator_map.csv", [{"index": i, "operator": op} for i, op in enumerate(ops)])
    return summary


def screen(args: argparse.Namespace, mode: str) -> None:
    ops = read_ops(args.basis / "orthog.list")
    full = frozenset(range(len(ops)))
    manual = manual_subset(args, ops) if args.manual_basis else None
    if manual == full:
        manual = None
    candidates: dict[str, frozenset[int]] = {}
    drop_count = {"loo": 1, "lto": 2, "l3": 3}[mode]
    finalist_count = {"loo": 2, "lto": 4, "l3": 6}[mode]
    if len(ops) <= drop_count:
        raise ValueError("too few operators for this stage")
    if mode == "loo":
        candidates[f"baseline{len(ops)}"] = full
        for drops in itertools.combinations(sorted(full), drop_count):
            keep = full - set(drops)
            candidates[subset_id(keep, full)] = keep
    else:
        for drops in itertools.combinations(sorted(full), drop_count):
            keep = full - set(drops)
            candidates[subset_id(keep, full)] = frozenset(keep)
    for name, keep in list(candidates.items()):
        if keep == manual:
            del candidates[name]
    if manual:
        candidates["manual_control"] = manual
    screening = args.output / "screening"
    manifest = screening / f"{mode}_manifest.tsv"
    metrics = screening / f"{mode}_metrics.csv"
    timeseries = screening / f"{mode}_timeseries.csv"
    log = screening / f"{mode}.log"
    write_manifest(manifest, candidates)
    expected_metrics = len(candidates) * (args.t0_max - args.t0_min + 1)
    expected_timeseries = expected_metrics * (args.plot_tmax + 1)
    if len(read_csv(metrics)) != expected_metrics or len(read_csv(timeseries)) < expected_timeseries:
        command = [
            str(DIAGNOSTIC_BIN), str(args.basis / "twopt.ini.xml"), str(manifest),
            str(args.t0_min), str(args.t0_max), str(args.t0_ref), str(metrics), str(timeseries),
            str(args.cusp_window[0]), str(args.cusp_window[1]),
            str(args.late_window[0]), str(args.late_window[1]),
        ]
        run_command(command, args.basis, log)
    summary = refresh_screening_outputs(args, candidates)
    dimension = len(ops) - drop_count
    pool = sorted((r for r in summary.values() if int(r["dimension"]) == dimension), key=rank_key)
    selected = []
    selected_keeps: set[str] = set()
    for row in pool:
        if row["keep_indices"] in selected_keeps:
            continue
        selected.append(row)
        selected_keeps.add(row["keep_indices"])
        if len(selected) >= finalist_count:
            break
    if mode in {"lto", "l3"}:
        previous_dimension = dimension + 1
        previous = sorted((r for r in summary.values() if int(r["dimension"]) == previous_dimension), key=rank_key)
        if previous and all(r["keep_indices"] != previous[0]["keep_indices"] for r in selected):
            selected.append(previous[0])
    for control in (f"baseline{len(ops)}", "manual_control"):
        if control in summary and all(r["subset_id"] != control for r in selected):
            selected.append(summary[control])
    rows = []
    for i, row in enumerate(selected):
        role = "ranked finalist" if i < finalist_count else "forced control"
        rows.append({**row, "role": role})
    write_csv(args.output / f"finalists_{mode}.csv", rows)
    shutil.copy2(args.output / f"finalists_{mode}.csv", args.output / "finalists.csv")
    print(f"{mode}: screened {len(candidates)} subsets; selected {len(rows)} fit bases")


def set_text(parent: ET.Element, tag: str, value: str) -> None:
    node = parent.find(tag)
    if node is None:
        node = ET.SubElement(parent, tag)
    node.text = value


def prepare_xml(args: argparse.Namespace, destination: Path, suite: str, *, tmax: int = 30, t0_ref: int | None = None, ratio_cut: str = "1e-15") -> None:
    tree = ET.parse(args.basis / "twopt.ini.xml")
    root = tree.getroot()
    corrs = root.find("corrs")
    gevp = root.find("./fit_t0/gevp")
    prin = root.find("./fit_t0/prin_corr_fitting")
    zfit = root.find("./fit_t0/z_fitting")
    t0range = root.find("t0_range")
    assert corrs is not None and gevp is not None and prin is not None and t0range is not None
    set_text(root, "output_dir", "out")
    set_text(corrs, "opsListFname", "orthog.list")
    for elem in corrs.findall("./dbFnames/elem") + corrs.findall("./opsXMLFiles/elem"):
        path = Path((elem.text or "").strip()).expanduser()
        elem.text = str((args.basis / path).resolve()) if not path.is_absolute() else str(path)
    set_text(gevp, "type", "eigen")
    cuts = gevp.find("eigen_cuts")
    if cuts is None:
        cuts = ET.SubElement(gevp, "eigen_cuts")
    set_text(cuts, "ratio_cut", ratio_cut)
    set_text(cuts, "nsigma_cut", "0")
    for fit in [prin] + ([zfit] if zfit is not None else []):
        set_text(fit, "tmin", "5")
        set_text(fit, "tmax", str(tmax))
        set_text(fit, "Ntmin", "10")
        set_text(fit, "noise_cut", "0.12")
    set_text(prin, "correlated", "true")
    set_text(prin, "ensem_model_avg", "true")
    set_text(prin, "max_num_avg_fits", "50")
    set_text(prin, "prob_ratio", "0.001")
    set_text(prin, "chisq_cut", "5.0")
    set_text(t0range, "t0_min", str(args.t0_min))
    set_text(t0range, "t0_max", str(args.t0_max))
    set_text(t0range, "t0_ref", str(t0_ref if t0_ref is not None else args.t0_ref))
    set_text(t0range, "t0_order_v2", "true")
    for node in list(prin.findall("finite_temperature")):
        prin.remove(node)
    fitq = prin.find("FitQuality")
    if suite == "ordinary_2exp_default_prior" and fitq is not None:
        prin.remove(fitq)
    if suite == "ordinary_2exp_explicit_paic" and fitq is None:
        fitq = ET.SubElement(prin, "FitQuality")
        ET.SubElement(fitq, "name").text = "PAIC"
    set_text(prin, "nexp_max", "2")
    if zfit is not None:
        set_text(zfit, "model_avg", "true")
        set_text(zfit, "ensem_model_avg", "false")
    try:
        ET.indent(tree, space="  ")
    except AttributeError:
        pass
    tree.write(destination, encoding="unicode")


def twopt_paths() -> tuple[Path, Path, Path]:
    root = Path(os.environ["TWOPT"]).expanduser().resolve()
    return root / "twopt", root / "plot_prin_corr.pl", root / "plot_Z_histograms.pl"


def op_map(root: Path) -> dict[int, str]:
    return {int(r["index"]): r["operator"] for r in read_csv(root / "operator_map.csv")}


def run_twopt_task(task: dict, args: argparse.Namespace) -> dict:
    work: Path = task["directory"]
    if (work / "out").is_dir():
        return {**task, "status": "skipped_existing_out", "wall_seconds": 0.0}
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = str(args.omp_threads)
    twopt, _, _ = twopt_paths()
    code, wall = run_command([str(twopt), "twopt.ini.xml"], work, work / "log", check=False, env=env)
    return {**task, "status": "ok" if code == 0 else f"failed_{code}", "wall_seconds": round(wall, 3)}


def run_tasks(tasks: list[dict], args: argparse.Namespace) -> list[dict]:
    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run_twopt_task, task, args): task for task in tasks}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(result["subset_id"], result.get("suite", ""), result["status"], result["wall_seconds"], flush=True)
    return results


def fit_finalists(args: argparse.Namespace, mode: str) -> None:
    finalists = read_csv(args.output / f"finalists_{mode}.csv")
    operators = op_map(args.output)
    tasks = []
    for row in finalists:
        keep = [int(x) for x in row["keep_indices"].split(";") if x]
        for suite in SUITES:
            work = args.output / "twopt_fits" / row["subset_id"] / suite
            work.mkdir(parents=True, exist_ok=True)
            if (work / "out").exists():
                continue
            (work / "orthog.list").write_text("\n".join(operators[i] for i in keep) + "\n")
            prepare_xml(args, work / "twopt.ini.xml", suite)
            tasks.append({"subset_id": row["subset_id"], "suite": suite, "directory": work})
    results = run_tasks(tasks, args)
    write_csv(args.output / f"fit_manifest_{mode}.csv", results)


MASS_RE = re.compile(r"^\s*(\d+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+(\S+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)\s+([-+0-9.eE]+)")


def parse_mass_file(path: Path, subset: str, suite: str, variant: str = "main") -> list[dict]:
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(errors="replace").splitlines():
        match = MASS_RE.match(line)
        if match:
            rows.append({
                "subset_id": subset, "suite": suite, "variant": variant, "t0": int(match.group(1)),
                "selected_mass": float(match.group(2)), "selected_error": float(match.group(3)),
                "fit_name": match.group(4), "chisq_dof": float(match.group(5)),
                "model_avg_mass": float(match.group(6)), "model_avg_error": float(match.group(7)),
            })
    return rows


def selected_rows(root: Path) -> list[dict[str, str]]:
    return (
        read_csv(root / "finalists_l3.csv")
        or read_csv(root / "finalists_lto.csv")
        or read_csv(root / "finalists_loo.csv")
    )


def reference_checks(args: argparse.Namespace) -> None:
    selected = [r for r in selected_rows(args.output) if r["role"] == "ranked finalist"][:2]
    manual = next((r for r in selected_rows(args.output) if r["subset_id"] == "manual_control"), None)
    if manual and all(r["subset_id"] != "manual_control" for r in selected):
        selected.append(manual)
    operators = op_map(args.output)
    tasks = []
    for row in selected:
        keep = [int(x) for x in row["keep_indices"].split(";") if x]
        for tref in (args.t0_ref-1, args.t0_ref+1):
            if not args.t0_min <= tref <= args.t0_max:
                continue
            work = args.output / "t0_ref_checks" / row["subset_id"] / f"t0_ref_{tref}"
            work.mkdir(parents=True, exist_ok=True)
            if (work / "out").exists():
                continue
            (work / "orthog.list").write_text("\n".join(operators[i] for i in keep) + "\n")
            prepare_xml(args, work / "twopt.ini.xml", "ordinary_2exp_explicit_paic", t0_ref=tref)
            tasks.append({"subset_id": row["subset_id"], "suite": f"t0_ref_{tref}", "directory": work})
    write_csv(args.output / "t0_ref_manifest.csv", run_tasks(tasks, args))


def tmax_checks(args: argparse.Namespace) -> None:
    selected = [r for r in selected_rows(args.output) if r["role"] == "ranked finalist"][:2]
    manual = next((r for r in selected_rows(args.output) if r["subset_id"] == "manual_control"), None)
    if manual and all(r["subset_id"] != "manual_control" for r in selected):
        selected.append(manual)
    operators = op_map(args.output)
    tasks = []
    for row in selected:
        keep = [int(x) for x in row["keep_indices"].split(";") if x]
        for tmax in args.fit_tmax_values:
            work = args.output / "tmax_checks" / row["subset_id"] / f"tmax_{tmax}"
            work.mkdir(parents=True, exist_ok=True)
            if (work / "out").exists():
                continue
            (work / "orthog.list").write_text("\n".join(operators[i] for i in keep) + "\n")
            prepare_xml(args, work / "twopt.ini.xml", "ordinary_2exp_explicit_paic", tmax=tmax)
            tasks.append({"subset_id": row["subset_id"], "suite": "ordinary_2exp_explicit_paic", "variant": f"tmax_{tmax}", "directory": work})
    write_csv(args.output / "tmax_manifest.csv", run_tasks(tasks, args))


def ratio_cut_check(args: argparse.Namespace) -> None:
    selected = [r for r in selected_rows(args.output) if r["role"] == "ranked finalist"][:2]
    manual = next((r for r in selected_rows(args.output) if r["subset_id"] == "manual_control"), None)
    if manual and all(r["subset_id"] != "manual_control" for r in selected):
        selected.append(manual)
    operators = op_map(args.output)
    work = args.output / "ratio_cut_0p002"
    work.mkdir(parents=True, exist_ok=True)
    manifest = work / "manifest.tsv"
    candidates = {r["subset_id"]: frozenset(int(x) for x in r["keep_indices"].split(";") if x) for r in selected}
    write_manifest(manifest, candidates)
    xml = work / "twopt.ini.xml"
    prepare_xml(args, xml, "ordinary_2exp_explicit_paic", ratio_cut="0.002")
    # The diagnostic reader needs the full source list; its manifest performs the subset selection.
    tree = ET.parse(xml)
    corrs = tree.getroot().find("corrs")
    assert corrs is not None
    set_text(corrs, "opsListFname", str((args.basis / "orthog.list").resolve()))
    tree.write(xml, encoding="unicode")
    run_command([
        str(DIAGNOSTIC_BIN), str(xml), str(manifest), str(args.t0_min), str(args.t0_max), str(args.t0_ref),
        str(work / "metrics.csv"), str(work / "timeseries.csv"), str(args.cusp_window[0]),
        str(args.cusp_window[1]), str(args.late_window[0]), str(args.late_window[1]),
    ], args.basis, work / "run.log")


def configuration_checks(args: argparse.Namespace) -> None:
    selected = [r for r in selected_rows(args.output) if r["role"] == "ranked finalist"][:2]
    manual = next((r for r in selected_rows(args.output) if r["subset_id"] == "manual_control"), None)
    if manual and all(r["subset_id"] != "manual_control" for r in selected):
        selected.append(manual)
    operators = op_map(args.output)
    for row in selected:
        keep = [int(x) for x in row["keep_indices"].split(";") if x]
        work = args.output / "configuration_checks" / row["subset_id"]
        work.mkdir(parents=True, exist_ok=True)
        (work / "orthog.list").write_text("\n".join(operators[i] for i in keep) + "\n")
        prepare_xml(args, work / "twopt.ini.xml", "ordinary_2exp_explicit_paic")
        output = work / f"t0_{args.t0_ref}"
        if not (output / "time_summary.csv").exists():
            run_command([str(CONFIG_DIAGNOSTIC_BIN), "twopt.ini.xml", str(args.t0_ref), str(output)], work, work / "diagnostic.log")
            run_command([sys.executable, str(SUMMARIZE_CONFIG), str(output)], work, work / "summarize.log", check=False)


def report(args: argparse.Namespace) -> None:
    finalists = selected_rows(args.output)
    ranking = read_csv(args.output / "subset_ranking.csv")
    _, plotter, zplot = twopt_paths()
    plots = args.output / "plots"
    plots.mkdir(parents=True, exist_ok=True)
    fit_rows: list[dict] = []
    for row in finalists:
        name = row["subset_id"]
        for suite in SUITES:
            work = args.output / "twopt_fits" / name / suite
            fit_rows.extend(parse_mass_file(work / "out/fit_plots/m_ord0", name, suite))
            if (work / "out").is_dir():
                for t0 in range(args.t0_min, args.t0_max + 1):
                    run_command([str(plotter), str(t0), "0", "pdf"], work, work / f"plot_t0_{t0}.log", check=False)
                out = plots / f"{name}_{suite}_overlay.pdf"
                run_command([
                    sys.executable, str(OVERLAY), "0", str(args.t0_min), str(args.t0_max),
                    "--basis-dir", str(work), "--output", str(out), "--xmax", str(args.plot_tmax),
                    "--cusp-window", f"{args.cusp_window[0]}:{args.cusp_window[1]}",
                    "--late-window", f"{args.late_window[0]}:{args.late_window[1]}", "--no-open",
                ], work, work / "overlay.log", check=False)
        zwork = args.output / "twopt_fits" / name / "ordinary_2exp_explicit_paic"
        if (zwork / "out").is_dir():
            run_command([str(zplot), str(args.t0_ref), "all", "0", "pdf"], zwork, zwork / "z_histogram.log", check=False)
            for t0 in sorted({args.t0_min, args.t0_ref, args.t0_max}):
                run_command([
                    sys.executable, str(EFFMASS), "pdf", str(t0), "0", "--out",
                    str(plots / f"{name}_effmass_t0_{t0}.pdf"), "--csv",
                    str(plots / f"{name}_effmass_t0_{t0}.csv"),
                ], zwork, zwork / f"effmass_t0_{t0}.log", check=False)
    for path in (args.output / "tmax_checks").glob("*/tmax_*/out/fit_plots/m_ord0"):
        fit_rows.extend(parse_mass_file(path, path.parents[3].name, "ordinary_2exp_explicit_paic", path.parents[2].name))
    write_csv(args.output / "fit_summary.csv", fit_rows)

    lines = [
        "# Staged operator-basis report", "",
        "## Decision rule", "",
        "Matrix/GEVP health is evaluated before fit appearance. The cusp window is "
        f"`t={args.cusp_window[0]}..{args.cusp_window[1]}` and the late diagnostic window is "
        f"`t={args.late_window[0]}..{args.late_window[1]}`. Fits stop at `t=30`, while plots extend through `t={args.plot_tmax}`.", "",
        "## Matrix/GEVP ranking", "",
        "|rank|subset|dim|hard|cusp warn|late warn|max negative|min overlap|cusp amp|cusp curvature|condition|",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in ranking[:20]:
        lines.append(
            f"|{row['rank']}|`{row['subset_id']}`|{row['dimension']}|{row['hard_pass']}|"
            f"{row['cusp_warning']}|{row['late_warning']}|{row['max_negative']}|"
            f"{float(row['min_overlap']):.4f}|{float(row['cusp_max_error_amp']):.3g}|"
            f"{float(row['cusp_max_curvature_sig']):.3g}|{float(row['median_reference_condition']):.3g}|"
        )
    lines += ["", "## Full TWOPT finalists", "", "|subset|suite|successful t0|mass median|mass MAD|max error|", "|---|---|---:|---:|---:|---:|"]
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in fit_rows:
        if row["variant"] == "main":
            grouped[(row["subset_id"], row["suite"])].append(row)
    for row in finalists:
        for suite in SUITES:
            values = grouped.get((row["subset_id"], suite), [])
            if values:
                masses = [r["selected_mass"] for r in values]
                med = statistics.median(masses)
                mad = statistics.median(abs(x-med) for x in masses)
                lines.append(f"|`{row['subset_id']}`|`{suite}`|{len(values)}/{args.t0_max-args.t0_min+1}|{med:.8g}|{mad:.3g}|{max(r['selected_error'] for r in values):.3g}|")
    lines += ["", "## Preserved evidence", "", "- `ground_timeseries.csv`: every retained ground-branch timeslice in the analysis range.", "- `configuration_checks/`: per-jackknife and pseudo-configuration diagnostics at the matching reference time.", "- `tmax_checks/` and `t0_ref_checks/`: fit leverage and ordering controls.", "- `plots/`: full-Nt common-axis overlays and effective masses."]
    (args.output / "report.md").write_text("\n".join(lines) + "\n")
    print(args.output / "report.md")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("basis", type=Path, help="source TWOPT basis directory")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--manual-basis", type=Path, default=None)
    parser.add_argument("--stage", choices=(
        "screen-loo", "fit-loo", "screen-lto", "fit-lto", "screen-l3", "fit-l3",
        "refs", "tmax", "config", "cutcheck", "report",
    ), required=True)
    parser.add_argument("--t0-min", type=int, default=8)
    parser.add_argument("--t0-max", type=int, default=15)
    parser.add_argument("--t0-ref", type=int, default=10)
    parser.add_argument("--plot-tmax", type=int, default=39)
    parser.add_argument("--cusp-window", type=parse_window, default=parse_window("15:25"))
    parser.add_argument("--late-window", type=parse_window, default=parse_window("26:39"))
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--omp-threads", type=int, default=4)
    parser.add_argument("--fit-tmax-values", type=parse_int_list, default=parse_int_list("25,26,27,28,29,30"))
    args = parser.parse_args()
    args.basis = args.basis.expanduser().resolve()
    args.output = (args.output or args.basis / "operator_basis_scan_v2").expanduser().resolve()
    if args.manual_basis:
        args.manual_basis = args.manual_basis.expanduser().resolve()
    if not DIAGNOSTIC_BIN.exists():
        raise RuntimeError(f"build {DIAGNOSTIC_BIN} first")
    if not 0 <= args.t0_min <= args.t0_ref <= args.t0_max:
        parser.error("require 0 <= t0_min <= t0_ref <= t0_max")
    if args.jobs < 1 or args.omp_threads < 1:
        parser.error("--jobs and --omp-threads must be positive")
    actions = {
        "screen-loo": lambda: screen(args, "loo"),
        "fit-loo": lambda: fit_finalists(args, "loo"),
        "screen-lto": lambda: screen(args, "lto"),
        "fit-lto": lambda: fit_finalists(args, "lto"),
        "screen-l3": lambda: screen(args, "l3"),
        "fit-l3": lambda: fit_finalists(args, "l3"),
        "refs": lambda: reference_checks(args),
        "tmax": lambda: tmax_checks(args),
        "config": lambda: configuration_checks(args),
        "cutcheck": lambda: ratio_cut_check(args),
        "report": lambda: report(args),
    }
    actions[args.stage]()


if __name__ == "__main__":
    main()
