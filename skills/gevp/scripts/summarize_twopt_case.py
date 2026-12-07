#!/usr/bin/env python3
"""Summarize reproducibility and selected-fit evidence from a TWOPT basis directory."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


FIT_RE = re.compile(r"acceptable ensem fit ::\s*([^\s]+)")
RANGE_RE = re.compile(r"_tmin(-?\d+)_tmax(-?\d+)")
AVG_RE = re.compile(r"ensem_model_avgs:\s*(.*)")
CHISQ_RE = re.compile(r"minimized with chisq/nDoF\s*=\s*(.*)")


def read_text(path: Path) -> str:
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


def xml_value(text: str, tag: str) -> str:
    match = re.search(rf"<{re.escape(tag)}>\s*([^<]+?)\s*</{re.escape(tag)}>", text)
    return match.group(1).strip() if match else "-"


def section_value(text: str, section: str, tag: str) -> str:
    section_match = re.search(
        rf"<{re.escape(section)}(?:\s[^>]*)?>(.*?)</{re.escape(section)}>",
        text,
        re.DOTALL,
    )
    return xml_value(section_match.group(1), tag) if section_match else "-"


def resolve_level(prin_corrs: Path, state: int) -> tuple[Path | None, str]:
    ordered = prin_corrs / f"ord{state}"
    if ordered.is_symlink():
        target = ordered.readlink()
        resolved = ordered.resolve(strict=False)
        return (resolved if resolved.exists() else None, f"ord{state}->{target}")
    if ordered.is_dir():
        return ordered, f"ord{state}"
    unordered = prin_corrs / f"unord{state}"
    if unordered.is_dir():
        return unordered, f"unord{state} fallback"
    return None, "missing"


def summarize(args: argparse.Namespace) -> str:
    basis = args.basis.resolve()
    xml_path = basis / "twopt.ini.xml"
    if not xml_path.exists():
        xml_path = basis / "out" / "ini.xml"
    xml = read_text(xml_path)

    lines = [
        f"# TWOPT case summary: `{basis}`",
        "",
        "## Configuration",
        "",
        f"- XML: `{xml_path if xml_path.exists() else 'missing'}`",
        f"- operators: `{basis / 'orthog.list'}`",
        f"- GEVP type: `{section_value(xml, 'gevp', 'type')}`",
        f"- ratio cut: `{xml_value(xml, 'ratio_cut')}`",
        f"- global fit range: `{xml_value(xml, 'tmin')}..{xml_value(xml, 'tmax')}`",
        f"- Ntmin: `{xml_value(xml, 'Ntmin')}`",
        f"- nexp_max: `{xml_value(xml, 'nexp_max')}`",
        f"- t0_ref: `{xml_value(xml, 't0_ref')}`",
        "",
        f"## Level {args.state} fits",
        "",
        "| t0 | mapping | selected fit | chi-square | model average | warnings |",
        "|---:|---|---|---|---|---|",
    ]

    t0_dirs = []
    out = basis / "out"
    for path in out.glob("t0_*"):
        match = re.fullmatch(r"t0_(-?\d+)", path.name)
        if match and path.is_dir():
            t0_dirs.append((int(match.group(1)), path))

    for t0, t0_dir in sorted(t0_dirs):
        level_dir, mapping = resolve_level(t0_dir / "prin_corrs", args.state)
        warnings = []
        if level_dir is None:
            lines.append(f"| {t0} | {mapping} | - | - | - | missing level directory |")
            continue

        log = read_text(level_dir / "log")
        fit_match = FIT_RE.search(log)
        fit_name = fit_match.group(1) if fit_match else "FAILED"
        chisq_match = CHISQ_RE.search(log)
        chisq = chisq_match.group(1).strip() if chisq_match else "-"
        avg_match = AVG_RE.search(log)
        avg = avg_match.group(1).strip().replace("|", "/") if avg_match else "-"

        range_match = RANGE_RE.search(fit_name)
        if range_match:
            fit_tmin, fit_tmax = map(int, range_match.groups())
            if fit_tmin > t0:
                warnings.append("fit starts after t0; left band is extrapolation")
            if not (fit_tmin <= fit_tmax):
                warnings.append("invalid fit range")
        if "9.99999" in log or "nan" in log.lower() or fit_name == "FAILED":
            warnings.append("failed/nonphysical fit marker")
        if not (level_dir / "summary.pdf").exists():
            warnings.append("summary.pdf absent")

        safe_avg = avg if len(avg) <= 110 else avg[:107] + "..."
        lines.append(
            f"| {t0} | {mapping} | `{fit_name}` | {chisq} | {safe_avg} | "
            f"{'; '.join(warnings) if warnings else '-'} |"
        )

    matching = basis / "out" / "fit_logs" / "matching.log"
    mass_table = basis / "out" / "fit_plots" / f"m_ord{args.state}"
    lines += [
        "",
        "## Evidence paths",
        "",
        f"- matching: `{matching}` ({'present' if matching.exists() else 'missing'})",
        f"- mass versus t0: `{mass_table}` ({'present' if mass_table.exists() else 'missing'})",
        "",
        "## Review reminders",
        "",
        "- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.",
        "- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.",
        "- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.",
        "- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("basis", type=Path, help="basis directory containing twopt.ini.xml and out/")
    parser.add_argument("--state", type=int, default=0, help="ordered state to summarize (default: 0)")
    parser.add_argument("--output", type=Path, help="write Markdown to this path instead of stdout")
    args = parser.parse_args()
    report = summarize(args)
    if args.output:
        args.output.write_text(report)
        print(f"Wrote {args.output}")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
