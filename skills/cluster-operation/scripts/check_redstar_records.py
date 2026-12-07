#!/usr/bin/env python3
"""Read selected scientific records with ADAT dbutil and write a local audit report."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET


def file_stamp(path):
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def run_reader(reader, database, arguments, directory, prefix):
    with (directory / f"{prefix}.stdout").open("wb") as stdout, (
        directory / f"{prefix}.stderr"
    ).open("wb") as stderr:
        result = subprocess.run(
            [str(reader), str(database), *arguments],
            cwd=directory,
            stdout=stdout,
            stderr=stderr,
            timeout=120,
        )
    return result.returncode


def matches(key, args):
    if key.findtext("t_slice") != str(args.sink_time):
        return False
    if args.source_time is not None and key.findtext("t_source") != str(args.source_time):
        return False
    if args.mom is not None:
        momentum = [int(value) for value in key.findtext("mom", "").split()]
        if momentum != args.mom:
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="existing input database")
    parser.add_argument("--sink-time", type=int, required=True)
    parser.add_argument("--source-time", type=int)
    parser.add_argument("--mom", type=int, nargs=3, metavar=("PX", "PY", "PZ"))
    parser.add_argument("--output", type=Path, required=True, help="new local directory")
    parser.add_argument("--dbutil", default="dbutil", help="native ADAT reader")
    parser.add_argument("--max-records", type=int, default=16)
    args = parser.parse_args()
    if args.max_records < 1:
        parser.error("--max-records must be positive")
    database = args.database.resolve()
    if not database.is_file():
        parser.error("input must be an existing database file")
    try:
        initial = file_stamp(database)
    except OSError as exc:
        parser.error(f"cannot read input metadata: {exc}")
    executable = shutil.which(args.dbutil)
    if executable is None:
        parser.error("cannot find dbutil; supply --dbutil to select an installed reader")
    reader = Path(executable).resolve()
    directory = args.output.resolve()
    try:
        directory.mkdir()
    except OSError as exc:
        parser.error(f"cannot create new audit directory: {exc}")

    report = {
        "database": database.name,
        "sink_time": args.sink_time, "source_time": args.source_time,
        "momentum": args.mom, "selected_count": 0, "records": [], "errors": [],
    }
    try:
        keys_path = directory / "keys.xml"
        if run_reader(reader, database, ["keysxml", str(keys_path)], directory, "keys"):
            raise ValueError("key enumeration failed; see keys.stderr")
        keys = [key for key in ET.parse(keys_path).getroot() if matches(key, args)]
        report["selected_count"] = len(keys)
        if not keys:
            raise ValueError("no records match the physical key")
        if len(keys) > args.max_records:
            raise ValueError("selection exceeds --max-records")
        for index, key in enumerate(keys):
            dest = directory / f"record_{index:03d}"
            dest.mkdir()
            selected = ET.Element("Keys")
            selected.append(key)
            keyfile = dest / "selected.xml"
            ET.ElementTree(selected).write(keyfile, encoding="utf-8", xml_declaration=True)
            code = run_reader(reader, database, ["get", str(keyfile)], dest, "read")
            outputs = {f.name: f.stat().st_size for f in sorted(dest.glob("*.dat")) if f.is_file()}
            report["records"].append({
                "key": ET.tostring(key, encoding="unicode"),
                "returncode": code, "output_bytes": outputs,
            })
            if code or not outputs or any(size == 0 for size in outputs.values()):
                report["errors"].append(f"record {index} failed to yield nonempty data")
    except (ValueError, OSError, ET.ParseError, subprocess.TimeoutExpired) as exc:
        report["errors"].append(str(exc))
    try:
        if file_stamp(database) != initial:
            report["errors"].append("input changed during check")
    except OSError as exc:
        report["errors"].append(str(exc))
    report["status"] = "FAIL" if report["errors"] else "SELECTED_RECORDS_READ_OK"
    (directory / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report["status"])
    return int(bool(report["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
