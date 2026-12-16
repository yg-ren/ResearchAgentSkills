# Slurm operation and diagnostics

## Dated live settings, not policy guarantees

Observed 2026-10-19 using `sinfo`, `scontrol show partition`, `scontrol show node` and `sacctmgr`:

| Partition | Nodes | CPUs/node | Configured memory/node | GPUs/node | Example account | Partition MaxTime |
|---|---:|---:|---:|---:|---|---|
| `24s` | 100 (CPU nodes) | 64 | 1,024,000 MiB = 1000 GiB | none | `CPU_ACCOUNT` | 48 hours |
| `21g` | 8 (GPU nodes) | 64 | 1,031,400 MiB | 8 advertised | `GPU_ACCOUNT` | 48 hours |

Both observed partitions use `OverSubscribe=EXCLUSIVE`, `select/cons_tres` with `CR_CPU`, and a one-hour partition default. Current pipi.i2 requests one node and 24 hours. QOS/account constraints can further restrict a job. Do not retain the earlier assumption of a universal 10-hour limit. A debug QOS was previously discussed as 30 minutes, but its current availability/limit was not verified.

GPU model, GPU-use policy, and a working Redstar GPU build were not established. Moving the current CPU executable to `21g` does not make its contractions run on GPUs.

Scheduler snapshot: `sched/backfill`; `priority/multifactor`; fair-share and QOS weights 10000 each, age weight 0; usage decay half-life seven days; priority calculation every five minutes. Do not promise a wait time or that waiting alone gains an age boost with this configuration. Shorter requested runtime can fit backfill gaps, but setting an untested short limit can destroy useful work.

Recheck before resource changes:

```bash
sinfo -h -o '%P|%a|%l|%D|%c|%m|%G'
scontrol show partition 24s
scontrol show partition 21g
scontrol show node NODE_NAME
sacctmgr -nP show assoc where user=$USER format=Cluster,Account,Partition,User
```

## Read job state and application success

Replace `JOBID` or `JOBID1,JOBID2` with actual IDs. These are individual one-line commands:

```bash
squeue -h -r -u $USER -p 24s -o '%i|%T|%r|%l|%j|%Z'
squeue -h -r -u $USER -p 24s -t PENDING -o '%r' | sort | uniq -c
scontrol show job -dd JOBID
sacct -j JOBID1,JOBID2 --units=G --format=JobID%20,State%20,ExitCode,DerivedExitCode,Elapsed,Timelimit,MaxRSS,NTasks,AllocCPUS,NodeList
sstat -a -j JOBID --format=JobID%20,NTasks,AveRSS,MaxRSS
```

For a campaign summary (then investigate abnormal steps separately):

```bash
sacct -X -u $USER --partition=24s -S 2026-10-19 --format=JobID%15,JobName%70,State%25,ExitCode,DerivedExitCode,Elapsed,End
```

Set the date to the relevant interval. `sacct -p` means parsable output, **not partition**; use `--partition=24s` or `-r 24s`. `squeue -p` does mean partition. `sacct -X` suppresses steps and is inappropriate as the sole success check.

- `COMPLETED` parent + nonzero `DerivedExitCode` can conceal a failed `srun` step. Inspect every step and relevant output keys.
- `.batch` memory measures the shell/wrapper, not the separate Redstar steps. Earlier website rows showing about 35 MB did not represent the contractions.
- `MaxRSS` is a task maximum, not automatically a node total. These Redstar steps used `NTasks=1`; summing their peaks estimates a conservative simultaneous requirement, not a measured coincident peak. Polling can miss brief spikes (accounting frequency observed: 30 s).
- `TIMEOUT` means the allocation hit its limit; it does not exclude an earlier step failure. Exit code 1 alone does not identify OOM.
- `JobHeldUser` means held pending, not cancelled or failed. `Priority` and `Resources` describe why a job currently waits, not how long it will wait. The website can lag live `squeue`.
- Step IDs need not map to configuration order under concurrent launch. Use the batch log's `Some error in run in ...outCFG`, task `Cfg = ...`, and per-task log.

## Selective job changes

For an authorized hold/cancel/update, first obtain one queue snapshot with ID, owner, partition, name, workdir, state and limit. Filter by the intended campaign and explicit ID/range, exclude protected test IDs, and save the selected IDs/previous limits. Operate only on that selection. Do not use `scancel -u $USER` when only an old campaign is targeted.

Use `scontrol hold JOBID`, `scontrol release JOBID`, `scontrol update JobId=JOBID TimeLimit=HH:MM:SS`, or `scancel JOBID` only within the requested scope. Re-query afterwards to verify exact effects. A pending selection can start between query and mutation; handle that race explicitly when the instruction says pending-only. Increasing a running job's limit may require administrator privileges; do not promise it succeeds.

Shorter limits do not accelerate the program itself. Measure full completion and merge time for each changed basis/irrep/configuration mix, then provide margin. Preserve succeeded configurations when retrying a failed bundle.

## Usage

```bash
sshare -l -u $USER
sprio -u $USER
~/bin/slurm/corehours.sh 2026-10-19
~/bin/slurm/failjob.sh 2026-10-19 pipi.i2
```

The inspected `corehours.sh` estimates allocated CPU-hours as `AllocCPUS * ElapsedRaw / 3600` for partition `24s`, using `sacct -X` to avoid counting steps twice. For a full 64-CPU node, divide by 64 for node-hours. This is not CPU busy time or a verified project billing policy. `sshare`'s decayed usage/fair-share values are not an all-time usage total. Cancelled jobs that ran used resources; pending-only cancellations did not execute contractions.

The inspected `failjob.sh` filters abnormal parent states and can miss completed parents with failed steps. Use it to locate candidates, not to certify an entire campaign. `find_missing_sdbs.csh` checks file existence only, not database validity or matrix completeness.
