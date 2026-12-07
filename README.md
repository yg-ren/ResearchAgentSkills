# Research Agent Skills

Three agent skills adapted from my day-to-day lattice QCD analysis and cluster work. Each skill describes what evidence to gather, how to compare competing interpretations, and what to write down for the next person reviewing the result.

| Skill | Input | Decision |
| --- | --- | --- |
| [GEVP spectroscopy](skills/gevp/SKILL.md) | A variational analysis of two-point correlators, with resamples and state matching | Which finite-volume energy levels have a defensible state assignment and fit window? |
| [Lüscher fits](skills/luscher-fit/SKILL.md) | Selected energy levels and their aligned resamples | Does the chosen scattering amplitude reproduce the correlated finite-volume spectrum? |
| [Cluster operation](skills/cluster-operation/SKILL.md) | Slurm accounting, application logs, and an expected-output manifest | Which units of work completed and which need investigation? |

### Try a case

With Python 3.10 or newer, run this from the repository root.

```sh
python examples/try_gevp.py
```

The example creates a synthetic two-point fit directory in temporary storage and runs the same summary tool used in the research workflow. One reference time has an ordered-state record. Another has only an unordered record. Compare the two table rows before deciding which one can support a physical-state assignment.

The Lüscher and cluster skills each include a small worked case you can review directly in the skill. All three cases use invented inputs. The expected conclusions are given so the cases can also be used as short agent exercises.

### Use with an agent

Point an agent at the relevant `SKILL.md` and a local working dataset, or place the skill directory under your agent's configured skills root. A native spectroscopy or scattering run requires an appropriate installed fitter and ensemble inputs. The examples run offline. The public edition contains the workflow instructions, a spectroscopy summary utility, an ADAT record checker, and synthetic cases. The underlying GEVP and finite-volume scattering methods are cited in the individual skills.
