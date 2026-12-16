# Research Agent Skills

Three agent skills adapted from my day-to-day lattice QCD analysis and cluster work. Each skill describes what evidence to gather, how to compare competing interpretations, and what to write down for the next person reviewing the result.

| Skill | Input | Decision |
| --- | --- | --- |
| [GEVP spectroscopy](skills/gevp/SKILL.md) | A variational analysis of two-point correlators, with resamples and state matching | Which finite-volume energy levels have a defensible state assignment and fit window? |
| [Lüscher fits](skills/luscher-fit/SKILL.md) | Selected energy levels and their aligned resamples | Does the chosen scattering amplitude reproduce the correlated finite-volume spectrum? |
| [Cluster operation](skills/cluster-operation/SKILL.md) | Slurm accounting, application logs, and an expected-output manifest | Which units of work completed and which need investigation? |

### Inspect a pion fit

From the repository root, run the following with Python 3.10 or newer. Both commands use only the standard library and clean up their temporary directories.

```sh
python3 examples/try_gevp.py --real
python3 examples/try_gevp.py
```

The first command reads the [preserved pion fit](skills/gevp/assets/cases/good-plateau) at `t0=12`. Look for `2exp_tmin5_tmax30` and the model average `m=0.069173 +/- 0.000178765`. Compare the [fit plot](skills/gevp/assets/cases/good-plateau/summary.png) with the [scan across reference times](skills/gevp/assets/cases/good-plateau/level0-mass-vs-t0.dat). The second command uses synthetic data to show how an unordered state appears in the report.

### Explore the studies

- [GEVP case notes](skills/gevp/references/case-studies.md) explain the [archived plots, logs, XML and numerical tables](skills/gevp/assets/cases). They preserve selected evidence. A numerical refit needs the original correlator databases and operator inputs.
- [Lüscher 840](skills/luscher-fit/references/local-840.md) and [Lüscher 865](skills/luscher-fit/references/local-865.md) document the spectrum and fit choices. Supply the ensemble data, hadron definitions and splines for your own study. See the [plotting guide](skills/luscher-fit/references/plot-commands.md).
- [Slurm and Redstar](skills/cluster-operation/SKILL.md) includes a synthetic accounting exercise and [historical incidents](skills/cluster-operation/references/observed-incidents.md). Adapt the [directory map](skills/cluster-operation/references/layout.md) to your site. Record checks require ADAT `dbutil`. Use `check_redstar_records.py` for new checks. The original checker is preserved as `check_redstar_records_legacy.py`.

Personal paths, hostnames and job identifiers have been generalized. Historical XML paths describe the original layout. Check local paths and permissions before running site-specific commands. The optional Windows helpers interact with the focused application and clipboard.

### Use with an agent

Point an agent at the relevant `SKILL.md` and a local working dataset, or place the skill directory under your agent's configured skills root. A native spectroscopy or scattering run requires an appropriate installed fitter and ensemble inputs. The two Python exercises run offline.

### Tools for spectroscopy and scattering

Read the [GEVP command examples](skills/gevp/references/quickstart.md) and the [native fit guide](skills/luscher-fit/references/quickstart.md). For the optional plots and fit audit, install NumPy and Matplotlib in a virtual environment. Set the following variables from the repository root.

```sh
python3 -m pip install -r requirements.txt
export GEVP_TOOLS="$PWD/skills/gevp/scripts"
export LF_TOOLS="$PWD/skills/luscher-fit/scripts"
```

Set `TWOPT` and `LF` to the binary directories of your own installations of `twopt_variational` and `scattering_devel`, respectively. Neither package is distributed here. These tools use local data and native fit outputs. The [matrix diagnostics](skills/gevp/scripts/config_matrix_diagnostics/README.md) also require the matching TWOPT build tree.
