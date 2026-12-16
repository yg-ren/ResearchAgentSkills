---
name: cluster-operation
description: Operate a Jefferson Lab LQCD cluster through SSH or an authenticated VS Code terminal; locate run scripts, inputs, logs and outputs; diagnose Slurm and Redstar failures; and prepare scoped job or build changes. Use for JLab 24s/21g operations, not standalone GEVP fitting or general local development.
---

# JLab cluster operation

Use these examples with a site and account you are authorized to operate. Substitute your SSH alias for `CLUSTER_ALIAS` and configure paths as described in [the directory map](references/layout.md). The incident reports use anonymized job labels.

This skill records a live inspection on **2026-10-19**; recheck changing settings before acting.

## Establish where you are

The local WSL machine and the cluster both have `$HOME` and similar run trees. They are different filesystems. Run `hostname -f`, `pwd -P`, and inspect the active shell before interpreting paths. Local WSL has neither Slurm nor the RAM required to benchmark production jobs. A local script can be older than the cluster copy.

Read [access.md](references/access.md) when connecting or using the user's Windows VS Code terminal. Direct SSH failing does not mean the authenticated VS Code session is unavailable. Tested desktop helpers are included. Rediscover window handles and inspect terminal focus; never reuse old handles/coordinates blindly.

Read [layout.md](references/layout.md) for ensemble names, aliases, input databases, scratch, logs, result paths and installed tools. Derive the current ensemble/channel from the actual run and its generated XML rather than assuming the L48 example always applies.

## Route the work

- Queue, accounting, usage, time limits, selective hold/cancel/retry: [slurm.md](references/slurm.md).
- Submission scripts, bundles, source/sink operator lists, scratch behavior, installation: [redstar.md](references/redstar.md).
- Missing/corrupt databases, physical source/sink times, native record reads: [databases.md](references/databases.md), with the two Python checkers in `scripts/`.
- Prior evidence relevant to memory sizing or repeat input failures: [observed-incidents.md](references/observed-incidents.md). These are dated observations, not permanent guarantees or current job state.

## Working conventions

The user prefers doing the authorized work and concise updates. Give cluster commands as **one physical line**; the interactive cluster shell is commonly tcsh. For Bash syntax, use `bash -c '...'` or a Bash script. Shell continuations pasted as separate lines have caused trouble.

Use the current task's authorization. Read-only inspection and new diagnostic artifacts can proceed for a diagnostic request. A skill invocation is not blanket authorization to submit thousands of jobs, cancel unrelated jobs, replace shared input databases, or message another person. When the user already authorized a concrete operation, do not ask again. Preserve explicitly protected test jobs and use an exact reviewed selection for bulk changes.

Prefer bounded checks that answer the question: job accounting plus the relevant application log, then the named input file and time. Avoid a full shared-cache payload scan when a targeted check suffices. Never run production contractions on the login node as a diagnostic.

Do not infer success from the parent job alone, `.batch` memory, equal file sizes, or an existing `.sdb`. Verify the failed/completed steps and the relevant output keys. Do not infer OOM solely from exit code 1 or a large MaxRSS.

Report what is verified, what is inferred, which files/jobs were changed, and what remains unknown. Preserve successful calculation results; distinguish retrying a missing configuration from resubmitting its entire bundle. Update dated references when new evidence supersedes them; keep secrets, credentials, and unrelated desktop contents out of the skill.

### A successful wrapper with a failed application step

The following accounting and manifest entries are synthetic.

| Row | State | ExitCode | DerivedExitCode | Application evidence |
| --- | --- | --- | --- | --- |
| 100 | COMPLETED | 0:0 | 1:0 | Wrapper returned normally |
| 100.0 | COMPLETED | 0:0 | | Log identifies unit B, both expected keys read successfully |
| 100.1 | FAILED | 1:0 | | Log identifies unit A, one of its two expected keys is missing |

Unit B is complete. Unit A failed and its output is partial. Use the log-to-unit mapping to localize the failure. An exit code of 1 with a missing record does not establish a memory failure. The first application error and input-record evidence are needed for a cause.

### Read a selected scientific record

For a local ADAT-format database, use the project’s record-checking utility with an installed ADAT `dbutil`. From the repository root, provide the input file, physical key and a new output directory.

```sh
python skills/cluster-operation/scripts/check_redstar_records.py sample.db --sink-time 6 --source-time 2 --output record-check
```

The utility enumerates keys, selects records matching the physical time and optional momentum, and extracts them into the new directory. It records the native reader’s exit codes, extracted byte counts, and any input metadata changes in `report.json`. The success status covers the selected keys. To check full expected coverage, compare the reported keys against the scientific manifest.
