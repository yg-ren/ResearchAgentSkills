# Redstar run layout, launch behavior and builds

Read the actual cluster files before changing a run. Snapshot below was inspected on 2026-10-19 in the L48 `pipi.i2` channel. No production scripts were repaired as part of writing this skill.

## Execution chain

1. Channel `sendall.24s.sh IRREP...` reads `time-sources.list`, changes into each irrep and submits `../tl_master.24s.sh` with configuration and source arguments. **It consumes each irrep's `E.list` by rewriting it after each attempted submission.** It is not a dry-run/status command; preserve the original list and confirm submission success before consuming entries in any future fix. Current script does not robustly guard a failed `sbatch` before removing entries.
2. `tl_master.24s.sh` requests `-N 1`, partition `24s`, account written as `Spectrum24s` (accounting reports `CPU_ACCOUNT`), output/error `tl_master.{o,e}%j`, and 24 h. `sbatch --job-name` overrides the static `#SBATCH -J` value.
3. The master backgrounds an `srun` for each configuration × whitespace-separated source entry × `orthog.snk.*` piece. It calculates `nOMP = nproc / maxIdx` and launches `-n 1 --cpus-per-task nOMP --exclusive --exact`. Do not assume source entries run sequentially. A comma-separated source entry is split inside the Perl wrapper into sources for one Redstar invocation; that is a different grouping.
4. `tl_task.24s.sh` calls shared `run_redstar_npt.batch.pl` with the irrep's `run_redstar_npt.ini.pl`, configuration, task/sink indices, sources, threads and archived-INI directory. It redirects stdout/stderr to the per-configuration application log, reports failures, and gzips the log on success.
5. The irrep's small `run_redstar_npt.ini.pl` requires `../base.ini.pl`. The shared batch wrapper also loads `redstar_scripts.pl` and `exe.24s.pl`, computes `t_origin`, generates XML, then runs `redstar_corr_graph` (OMP=1) and `redstar_npt` (OMP=`nOMP`).
6. Successful shards are copied to `$SCRATCH_ROOT/CFG/dbs` and volatile `run_temp/corrs`; master merge helpers assemble the final work-area database.

The current source list contained only `0` and `config_bundling=4`. These describe that file snapshot, not safe defaults for every irrep. Several heavier irreps were previously tested with three configurations. CPU count and available RAM must come from the actual allocation; multiplying configurations, sources and sink pieces multiplies concurrent processes in this launcher. Existing `nproc` division should be reviewed before introducing a larger product that might give zero CPUs per process.

## Error propagation and recovery pitfalls

The master currently uses bare `wait`, then checks `$?`. Bash `wait` with no PID arguments does not collect individual failed child statuses into a useful aggregate; this explains why a parent can complete despite failed steps. A repair should capture every background PID and `wait` on each, preserve nonzero status, and handle merges explicitly. Merely inspecting `$?` after bare `wait` is insufficient.

`--kill-on-bad-exit=1` applies within an `srun` step, not automatically to all independently launched `srun` commands in the allocation. A single configuration can fail while the others finish.

Merge helpers assume matching `.sdbCFG.PIECE` files exist. `fileparse(): need a valid pathname` after a contraction failure can be a secondary missing-output error. They select files from scratch with broad patterns and do not consistently propagate `dbcombine`/copy errors. Inspect which successful shards reached work or volatile storage before retrying; don't rerun every completed configuration solely because the parent failed.

Scratch names include configuration/task index but not Slurm ID or irrep; shared graph names also omit irrep in some paths. Concurrent reruns of the same tuples can collide. Preserve logs and isolate reruns where appropriate; do not clean another live job's scratch/cache.

## Operator basis and paths

Current `base.ini.pl` snapshot:

- `num_vecs=640`, `Nt_corr=32`, light mass `U-0.0865`.
- Source operators `./orthog.list`; sinks `./orthog.snk.$orthogidx`.
- `../two.ops.xml` and ensemble `proj_op_weights/pion/weights.pion.*.xml` define operators and projected weights.
- `corr_tag="corr_full_b4"` labels output names; changing an operator list without a distinct output namespace risks mixing bases.
- Propagators: `prop_db_new_frontier`, one file per requested source label and configuration.
- Elementals: enumerates `meson_db_deriv` files ending in the configuration.
- `use_cp="false"`; the inspected `copy_lustre_file_test` returns the original shared-cache path when false. Inputs are **not automatically staged to local SSD**. Intermediate graph/output files go under scratch; in-memory tensors/caches can still grow.

Earlier conversation code mentioned `REDSTAR_MATRIX_MODE`, `matrix_extra` and `prepare_extra_lists.py`. The inspected live `base.ini.pl` has **no such mode switch**, and `prepare_extra_lists.py` was absent. Never enable an environment variable assuming this historical feature exists. Inspect actual source/sink lists and generated XML to establish full versus partial matrix coverage. A larger basis needs old–new cross terms as well as new–new terms; extra diagonal correlators alone do not complete it.

`copylist_test.sh [N]` was present: it defaults to eight lines from `../list`, writes per-irrep `E.list`, and accepts a positive count such as four. It overwrites those submission lists and does not submit. Do not run it over production lists without the requested scope.

When projected weights are missing, inspect the exact operator name **and momentum class** in the generated XML/weights, including normalization rules and their momentum cutoff. Historical `_p220`/`_p221` names were missed by a cutoff covering only lower momenta. A name or momentum-limit change should be validated against the current files; don't assume every fast failure is this bug.

## Editing and rebuilding

Resolve the installed binary from the current job log and `exe.24s.pl`, then inspect the configured build:

```bash
grep -E '^(top_srcdir|prefix|CXX) = ' $CHROMAFORM/build/redstar-colorvec-hadron-cpu-adat-superbblas/Makefile
```

Observed `top_srcdir` is `.../src/redstar`, prefix `.../install/redstar-colorvec-hadron-cpu-adat-superbblas`, compiler `g++`. Edit the source tree, build in its configured build directory, and install into the matching prefix when the user requests rebuilding/installing. Verify the executable path and timestamp afterwards. A source edit alone does not change the installed binary. The existing `build_redstar.24s.sh` invokes:

```bash
./chromaform --mpi=no CC=gcc CXX=g++ MAKE_JN=16 redstar openblas --env=./env_extra.sh
```

That wrapper describes a CPU build; it does not establish GPU support. Rebuilding/replacing a binary used by queued jobs can change what those jobs execute. Identify affected queued/running jobs and use a separate install prefix if the task requires isolation. Do not launch a heavy rebuild or production test merely while inspecting this skill.
