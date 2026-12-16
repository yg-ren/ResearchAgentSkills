# Database failures and time localization

## Follow the first failure

Obtain parent and step accounting, then the irrep's `tl_master.oJOBID` / `.eJOBID`. Search `Some error in run in` for the exact application log. Check both plain and `.gz` variants; successful tasks normally gzip the log. The final `Fatal error running ...` is a wrapper summary: search earlier for database paths, missing keys, checksum/read errors, and source/sink times.

Use generated XML and `Open store database ...` lines to identify actual input files. A filename or comment alone is weaker evidence. For repeated failures of one configuration across different irreps/nodes, prioritize common input files. Do not assume all missing configurations share the same cause.

A 5-second failure can be missing weights, a bad database header or another initialization error. A later failure at a specific time can be missing/truncated payload. `Illegal seek` printed after a short read is not by itself proof that the storage is non-seekable: the library can report a stale `errno`. A legacy `Hash Meta Data Checksum error` can appear after an S3T reader falls back to a legacy reader; identify the actual format first.

## Distinguish time labels from physical keys

`light.t0_0` is a source **label**, not necessarily physical lattice time zero. The run applies a configuration-dependent time origin. Read `Time origin` and the database's actual XML keys. Elemental `t_WINDOW` filenames can represent offsets from that origin, not absolute physical times.

Verified L48 examples:

| Configuration | Origin / physical source for `t0_0` | Failure sink | Separation | Elemental filename window containing sink |
|---|---:|---:|---:|---|
| `1340a` | 106 | 123 | 17 | `t_16-23` |
| `1940a` | 485 | 503 | 18 | `t_16-23` |

Times wrap modulo 512 for this lattice. Check native keys before applying this mapping to another dataset.

## S3T checker

`scripts/check_redstar_inputs.py` supports the little-endian S3T v0 format seen in current propagators. Uses Python 3.9+ standard library, reads inputs only, and streams with 8 MiB buffers. It checks indices/extents/header checksum by default; `--payload` verifies stored block checksums. It detects a file changing during inspection. `--json` creates a new report and refuses overwrite.

Examples (`FILE` is the actual database pathname):

```bash
python3 check_redstar_inputs.py FILE
python3 check_redstar_inputs.py FILE --payload --json new_report.json
python3 check_redstar_inputs.py FILE --payload --at p=106 P=123
```

For the inspected propagator tensor, lowercase `p` is physical source and uppercase `P` physical sink. The checker derives axis labels from metadata. Other layouts may differ. Exit status 0 means the requested check passed; 1 means failure; 2 means unsupported. `UNSUPPORTED` on a legacy database does **not** mean corruption. Structural success does not verify every payload, and checksums do not prove the intended set of times/configurations/operators is scientifically complete.

S3T implementation reference: `superbblas/include/superbblas/storage.h` in the installed source/dependency version. The included checker was tested against valid/truncated/flipped-payload fixtures and native CRC computation, plus real 1920a and 1340a propagators (160 block checksums each). Do not extend a format parser based only on matching magic bytes.

## Native ADAT record reads

Installed tool observed: `$CHROMAFORM/install/adat-superbblas/bin/dbutil`.

```bash
$CHROMAFORM/install/adat-superbblas/bin/dbutil FILE keysxml /tmp/new_keys.xml
```

This reads the index/keys, not necessarily every payload. Use selected XML keys for `dbutil FILE get SELECTED_XML`, which **writes extracted .dat files to its current directory**. Work in a new diagnostic directory to avoid overwriting exports. Preserve entire key elements, including masses, momentum and phasings. Do not invent key XML or assume `dbutil check` supports every database type; the inspected implementation's check mode is type-specific.

`scripts/check_redstar_records.py` handles index export, exact key selection, isolated output directories, per-record native reads and a JSON report. It requires a new `--output` directory and defaults to at most 16 selected records. Pass `--dbutil` for another installation.

```bash
python3 check_redstar_records.py PROP_FILE --source-time 106 --sink-time 123 --output /tmp/new_prop_check
python3 check_redstar_records.py ELEMENTAL_FILE --sink-time 123 --mom -1 0 -2 --output /tmp/new_elemental_check
```

The parent directory of `--output` must exist. Successful native reads establish readability of the selected records, not correctness of all untested data. An L48 propagator key contains all 16 spin matrices (~100 MiB output); each 640×640 complex-double elemental record writes about 6.55 MB. Avoid exporting entire databases unnecessarily on login nodes.

## Repair scope

Compare metadata, index coverage, payload checksums and a known-good equivalent layout; equal file sizes or identical first 32 bytes are insufficient. Size/mtime changes near failure suggest a moving input but do not identify who changed it. Record evidence before replacement.

Do not delete shared cache files or substitute another configuration/source/mass to make a run proceed. Establish the authoritative complete copy or regeneration procedure with the user/data maintainer. When restoration is authorized, write a separate completed replacement and verify it before exposing it to readers. An old staging script referencing a different propagator directory is not proof of the correct recovery source.
