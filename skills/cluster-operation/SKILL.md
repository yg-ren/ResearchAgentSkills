---
name: cluster-operation
description: Review an existing Slurm scientific job using accounting records, application logs and an expected-output manifest. Use for step failures, partial outputs and record-level data checks.
---

# Checking a scientific batch job

Start with the logical units of work, such as configurations, source times, or momentum channels. Prepare a manifest of expected records for each unit. Obtain the job accounting table and application logs for the run being reviewed.

1. Inspect the parent allocation, the batch wrapper and each application step. Record states and exit codes separately. The parent can say `COMPLETED` while a launched application step failed. The parent’s derived exit code can help identify this case. [Slurm job exit codes](https://slurm.schedmd.com/job_exit_code.html)
2. Map each application step to its scientific input using an explicit configuration ID from its log or manifest. Concurrent work can start in a different order from the submitted input list.
3. Check whether each expected record exists and can be read through the native file or database reader. Compare physical keys, such as source time and momentum, with the requested inputs. A nonempty file alone establishes neither its key coverage nor its readability.
4. Trace partial output back to the earliest failing application step. Record the first diagnostic, the affected scientific unit, the valid units, and any remaining unknowns. Inspect memory on the relevant application step. Per-task peak `MaxRSS` values describe a different quantity from aggregate simultaneous node usage. [Slurm accounting fields](https://slurm.schedmd.com/sacct.html)
5. Classify each unit as complete, failed, or missing evidence. If a retry is requested, identify the affected units and preserve validated results from the first attempt.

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
