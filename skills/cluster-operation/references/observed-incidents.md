# Dated evidence to inform future diagnosis

These findings describe particular runs and files, not their future state. Recheck before reuse.

## L48 expanded basis, October 2026

Four simultaneous configurations on a 64-CPU 24s node produced individual step MaxRSS near 275 GiB (`000_A1pP`), 263 GiB (`001_A1P`) and 258 GiB (`011_A1P`), with some failed steps. This made memory headroom a concern, but exit code 1 did not prove OOM.

Three-configuration retests of `000_A1pP`, `001_A1P`, `011_A1P`, `000_EpP`, `002_A1P`, `111_A1P` all completed in jobs 2000–2001. The largest per-step peak was 276.32 GiB; a three-way sum is about 829 GiB. Runtimes ranged from 4h39m to 9h35m. This is evidence for those tested inputs, not a universal guarantee for new bases, configurations, source groupings or memory limits.

A parent `COMPLETED` state concealed failed steps in earlier jobs 2002 and 2003. The bare-wait launcher behavior inspected on October 19 is consistent with that accounting pattern. Preserve per-step validation in future work.

## Input-file diagnosis on 2026-10-19

Six production failures (2004, 2005, 2006, 2007, 2008, 2009) included repeated configuration 1940a failures across irreps. Targeted read-only checks found:

- `prop_db_new_frontier/...light.t0_0.sdb1940a` was truncated at 2,071,990,272 bytes. Equivalent complete layout was 4,194,430,832 bytes. EOF was inside block 79, source 485/sink 12/source-spin 1; later source-spin chunks were absent. Damage was not confined to sink 12. This current EOF coordinate differs from the original late read failure at sink 503.
- `1340a/t0_0` and control `1920a/t0_0` passed all 160 stored payload checksums and header checksums. Native reading of source 106/sink 123 for 1340a also passed.
- All 32 available source files for 1340a/1940a were structurally inspected; only 1940a/t0_0 failed. Other source times were not exhaustively payload-checked.
- Native reads of four displacement records for momentum (-1,0,-2) at source and failing sink times passed for both configurations. This was not an exhaustive elemental audit.
- 1340a's provided failure timestamp was October 18 22:48:42 EDT; current file mtime was 22:48:46. A changing input/transient read is plausible; the historical cause and actor were not established.

Scripts and full reports were saved on the cluster under `~/runs/E/pipi.i2/input_checks_20261019/`, including `SUMMARY.txt`, `report.json`, `other_sources.json`, `native_records.json`, `native_probe.json` and `native_tool_validation.json`. A restore or later retry may supersede these findings. The skill contains reusable checker copies rather than depending on ephemeral `/tmp` files.

## Expanded propagator inspection on 2026-10-19 (22:08 EDT)

This supersedes the limited source coverage above. Through the authenticated VS Code cluster terminal, all 3,376 light propagator files in `prop_db_new_frontier` (211 configurations, 16 source labels each) were structurally/header checked. Exactly two failed: `1940a/t0_0` and newly found `2160d/t0_0`. The latter is truncated at 1,258,291,200 bytes inside block 47, physical source 266, sink 273 (separation 7), source-spin 1. Both files lack later source-spin chunks, so damage affects the entire source database.

All 48 files for configurations 1340a, 1940a and 2160d were requested for full payload checking: 46 passed all 160 stored block checksums apiece (7,360 checksums); the two truncated files failed before payload checking. Each passing file covers all 40 sink separations and four source spins. No size/mtime/ctime changed between inventory and final review. This is not full payload verification of all 3,376 files.

Installed `chromaform/install/adat-superbblas/bin/dbutil` independently failed to open/index the two bad files. Four good selected source/sink records from 1340a/t0_0, 1340a/t0_32, 1940a/t0_32 and 2160d/t0_32 yielded 16 finite 640x640 complex matrices each. In this build `dbutil check` is unsupported for the propagator handler; use `keysxml`/`get` and the S3T checker. Source inspection confirmed read-only input opens; S3T open failure falls back to legacy format, potentially yielding a misleading final legacy hash-header error.

Older sibling `prop_db.t40` files for the three configurations have readable metadata and 40 keys, but different generation dates/format. They were not certified as interchangeable replacements or used to repair anything. No shared inputs, production scripts, or jobs were changed.

Cluster evidence: `~/runs/E/pipi.i2/propagator_audit_20261019_214846/` (SUMMARY.txt, audit_summary.json, failed_inputs.tsv, structure.jsonl, payload.jsonl and detailed native/block reports). Local summary/evidence: `$HOME/cluster_reports/propagator_audit_20261019_214846/`.

## Propagator timestamp and volatile-log comparison on 2026-10-19 (23:02 EDT)

Read-only metadata inventory covered 85,013 database paths in the ensemble cache top-level prop* directories. In prop_db_new_frontier, 1,010 files carry October 18–19 modification times: 716 light and 294 strange. The 91 light/t0_0 files span October 18 22:48:46–23:02:33 EDT. Other recent light groups are t0_32, t0_416, t0_448, t0_480; strange groups are t0_448 and t0_480. Recent timestamps alone do not indicate damage. Sibling prop_db_t0.fix has 1,318 files dated October 18 18:20:41–18:39:12; prop_db_t0 also has recent entries. prop_db and prop_db.t40 have no October 16-or-later modification times.

For light/t0_0, current mtime and ctime agree: 1340a at October 18 22:48:46; 1940a at 22:51:34; 2160d at 22:52:09. Volatile 000_T2pP logs report Illegal seek at 22:48:42, 22:53:48 and 22:55:26 respectively. All three jobs had started hours earlier. The 2160d log now confirms a read failure at physical source 266/sink 280. Later October 19 jobs for 1940a and 2160d in 001_B1P, 001_B2P, 001_E2P and 002_B1P failed at open with legacy hash metadata checksum errors. This sequence supports an update/copy/restaging event overlapping running readers; it does not prove the process responsible or the historical byte contents. mtime can be preserved/set; ctime is inode status change, not creation time. Transfer/storage logs around October 18 22:48–23:03 EDT are needed to identify the writer/mechanism.

No size/mtime/ctime differences were found against matching earlier audit records, including all 3,376 light frontier files. Current full-payload checks for 1340a pass; 1940a/t0_0 and 2160d/t0_0 remain truncated. No shared inputs or jobs were changed. Cluster reports: ~/runs/E/pipi.i2/propagator_timestamps_20261019/. Durable WSL reports: $HOME/cluster_reports/propagator_timestamps_20261019/ (TIMELINE.txt, timestamp_inventory.json, failure_timeline.json and diagnostic scripts).

## Master-list source coverage on 2026-10-20 (12:40 EDT)

Live read-only comparison with E/list confirmed 211 master configurations, each with all 16 labels 0,32,...,480 for light and strange in prop_db_new_frontier. Light has 3,376 files and no extras; strange has 3,392 files with extra configuration 2140a (not in the master list; no light files for it). No expected source filenames or zero-byte files were found missing/bad. All 20 irrep submission lists match the master configuration set. All light file size/mtime/ctime values match the October 19 audit; unchanged good structural results were reused and the two known bad light/t0_0 files were rechecked and remain truncated. Strange payload/structural integrity was not checked. Channel time-sources.list is currently 0 only; ensemble t_sources_master.list contains all 16 labels but repeats 96. No production lists, jobs, or inputs were changed. Local evidence: $HOME/cluster_reports/propagator_coverage_20261020_124043/; cluster report: $HOME/runs/szscl21_48_512_b1p50_t_x4p300_um0p0865_sm0p0743_n1p265seo_per/pipi.i2/propagator_coverage_20261020_124043/coverage.json.

## Diagnostic cleanup on 2026-10-20

At the user's request, removed the investigation-generated reports/scripts and temporary native extracts from NODE_NAME after a verified local backup. All 267 diagnostic files in the five audit/coverage directories and six temporary directories were removed; eight root directories were deleted. Three run-tree directories (input_checks_20261019, propagator_audit_20261019_214846, propagator_timestamps_20261019) remain containing only the ensemble configuration list copied there later; those lists were preserved. Prior cluster report paths above are historical and no longer exist. Full report/script backup, extracted reports and cleanup receipt are now in $HOME/cluster_reports/cleanup_20261020/ on WSL. Native .dat samples and Python caches were discarded. No production inputs, original error logs, results, installed software, run scripts or jobs were changed. User reports the reference author confirmed a bug; mechanism and repair status have not been independently verified.
