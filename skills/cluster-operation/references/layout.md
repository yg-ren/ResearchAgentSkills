# Filesystems and tools

Site configuration observed on 2026-10-19. Paths below are cluster paths unless labeled local. Do not assume filesystem aliases or cache placement remain unchanged.

## Identity and ensemble

- Determine the cluster identity, SSH alias and home directory for the current session.
- Slurm cluster association name observed: `knl`, even for `24s`/`21g` partitions. Do not infer hardware from that association name.
- Main example, called `E` below:

```text
szscl21_48_512_b1p50_t_x4p300_um0p0865_sm0p0743_n1p265seo_per
```

Other run directories observed under `~/runs` include `szscl21_24_128_b1p50_t_x4p300_um0p0840_sm0p0743_n1p265_per` and `szscl21_24_256_b1p50_t_x4p300_um0p0856_sm0p0743_n1p265`. Inspect their own configuration; L48 paths, masses and vector count do not transfer automatically.

## Directory map

Set `CACHE_ROOT`, `VOLATILE_ROOT` and `WORK_ROOT` to the respective parent directories of the ensemble. `SCRATCH_ROOT` is the per-user scratch area on the compute node. `CHROMAFORM` is the root of the installed software tree. Replace `E`, `CFG`, `IDX` and `USER` with actual identifiers. The example account and node labels are placeholders.

| Purpose | Path / convention |
|---|---|
| Run root | `$HOME/runs/E/` |
| Channel | `E/pipi.i2/`, `E/pion/`, `E/kaon/`, `E/kbar/` |
| Irrep | Channel subdirectories such as `000_A1pP`, `001_A1P`, `012_nm0A1P`, `112_nnmA2P` |
| Master configuration list | `E/list`; per-irrep submission lists named `E.list` |
| Source lists | `E/t_sources_master.list`; channel `time-sources.list` |
| Projected weights | `E/proj_op_weights/pion/weights.pion.MOMCLASS.xml` |
| Shared launch/merge helpers | `$HOME/runs/run_scripts/` |
| Slurm utilities | `$HOME/bin/slurm/` (`failjob.sh`, `corehours.sh`, `find_missing_sdbs.csh`, `find_slurm_dirs.pl`) |
| Input cache root | `$CACHE_ROOT/E/` |
| Current L48 light propagators | Cache root `prop_db_new_frontier/E.prop.n640.light.t0_LABEL.sdbCFG` |
| Meson elementals | Cache root `meson_db_deriv/E.meson.n640.mom_MOM2.d_DISPS.t_WINDOW.sdbCFG` |
| Node-local scratch used by wrappers | `$SCRATCH_ROOT/CFG/IDX/`, sibling `dbs/` and `graphs/` |
| Batch stdout/stderr | Irrep working directory `tl_master.oJOBID`, `tl_master.eJOBID` |
| Application log | `$VOLATILE_ROOT/E/run_temp/CHANNEL/IRREP/E.IDX.outCFG` (successful tasks normally gzip this) |
| Generated input XML snapshots | Same log directory, `ini_files/E.redstar.ini.xmlCFG.IDX` |
| Shared graph cache | `$VOLATILE_ROOT/E/run_temp/graphs/CHANNEL/` |
| Extra per-task output copy | `$VOLATILE_ROOT/E/run_temp/corrs/` |
| Final correlators | `$WORK_ROOT/E/redstar/CHANNEL/sdbs/` |

Prefer the logical paths actually used by the run. A scratch path is on the executing compute node; looking at the same pathname on the login host does not inspect that node. The storage medium and scratch retention policy were not independently verified; `TmpDisk=0` in Slurm is not evidence of absent local storage.

Final L48 names look like `E.n640.pipi.i2.IRREP.t0_LABEL.corr_full_b4.sdbCFG`; older tags include `corr0` and `corr_full`. Validate the requested tag, irrep, source and configuration independently. A batch name contains only the first/last configuration, not the full list (which can include `a`, `b`, `c`, `d` suffixes).

Logs and snapshots omit the Slurm job ID. Retries can overwrite them; preserve them in a new diagnostic directory before rerunning a failing tuple. `tl_task.24s.sh` removes previous `.out` and `.out.gz` for that tuple.

## Programs

Let `C=$CHROMAFORM`.

| Component | Location |
|---|---|
| Redstar source | `C/src/redstar` |
| Configured build | `C/build/redstar-colorvec-hadron-cpu-adat-superbblas` |
| Installed CPU executables | `C/install/redstar-colorvec-hadron-cpu-adat-superbblas/bin/{redstar_corr_graph,redstar_npt}` |
| Native database utilities | `C/install/adat-superbblas/bin/` (`dbutil`, `dbcombine`; inspect available others) |
| Launcher executable selection | `~/runs/run_scripts/exe.24s.pl` |
| Build wrapper | `C/build_redstar.24s.sh`, environment `C/env_extra.sh` |

## Local WSL counterparts

- Local run copy: `$HOME/runs/E/pipi.i2/`; do not automatically sync it over the live cluster copy.
- Local downloaded correlators/analysis: `$HOME/dbs/865/{pipi.i2,pion,kaon}/`; test results were placed in `pipi.i2/sdbs/test`.
- Local ADAT source inspected: `$HOME/software/spectroform/src/adat` (may differ from installed cluster code).
- Install this directory as `~/.codex/skills/cluster-operation`.

## Cache staging is unresolved

Old ensemble `get_files_to_cache.sh` / `check_files_to_cache.sh` use `srmGet` / `srmLs` and legacy `/lustre/cache/.../prop_db` paths; one strips `_per`. They are not verified restoration procedures for current `prop_db_new_frontier`. Do not run them as a generic repair. The authoritative backup location and current data maintainer were not established by the inspection; ask the user when restoration is needed.
