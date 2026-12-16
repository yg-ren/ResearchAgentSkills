# Production basis snapshots

Snapshot date: 2026-07-20

These are compact, read-only evidence packages for the currently installed
production bases.  They preserve selection decisions and representative
outputs before rejected scan directories are removed.  They do not contain
the raw EDB and are not a full backup of each `out/` tree.

| channel | source production directory | operators | notable retained evidence |
|---|---|---:|---|
| `000_A1mM` | `000_A1mM/manual` | 5 | accepted local `t0=12` ordinary fit; full 000 reanalysis and periodic control are preserved in cases 6--8 |
| `001_A2M` | `001_A2M/manual` | 8 | collective fixed-subspace recovery; see case 5 |
| `002_A2M` | `002_A2M/manual` | 8 | exact current XML/list and representative fit/Z outputs |
| `011_A2M` | `011_A2M/manual` | 14 | late-platform production solution and selection note |
| `012_nm0A2M` | `012_nm0A2M/manual` | 4 | final Z-cleaned basis, rejected nine-op control, and cleanup report |
| `111_A2M` | `111_A2M/manual` | 10 | healthy basis plus `Ntmin=10,12,15` model-mixture controls |
| `112_nnmA2M` | `112_nnmA2M/manual` | 7 | retained production basis with weak-high-mode systematic; see case 4 |

Each channel directory normally contains:

- `twopt.ini.xml` and `orthog.list`;
- `case-summary.md` covering level 0 across all available `t0` values;
- `t0-12-log`, `t0-12-{m,dm,A}.vars`, `t0-12-SUMMARY_GNU_DATA`, and
  `t0-12-summary.pdf`;
- `m_ord0`, `matching.log`, and `z-histogram-t0-12-state0.pdf` when present;
- the channel's selection/diagnostic report when one exists.

## Deletion boundary

Before deleting basis-search directories, verify that the corresponding
production `manual/` still exists and matches the copied `twopt.ini.xml` and
`orthog.list`.  Keep:

1. every selected `manual/` directory until `get_weights` and downstream
   checks finish;
2. the raw EDB/data inputs referenced by the XML;
3. `000_A1mM/finite_temperature_fit` as the explicitly retained systematic
   control;
4. any result that is still being used to quote a fit-window, periodic-model,
   or basis-choice systematic.

Rejected scan trees may be removed only after this boundary is satisfied.  If
a scan result is still needed quantitatively, copy its exact XML, operator
list, selected-fit log/data, and comparison report here first.
