---
name: gevp
description: Review lattice two-point spectroscopy with the generalized eigenvalue problem. Use for operator-basis comparisons, state matching, principal correlators, fit windows and model-averaged energies.
---

# Reviewing a finite-volume energy level

Start with the physical target. Record the momentum, irreducible representation, desired centre-of-mass energy range, and any nearby levels needed to establish the target's identity. Use the ensemble's anisotropy when converting a moving-frame target to lattice units.

1. Inspect the correlation matrix using the same rephasing, symmetrization and normalization as the production analysis. Check the eigenvalues and retained rank at the reference time in each jackknife sample. Identify weak directions shared by several operators.
2. Trace the level through adjacent times and reference times. Around an apparent crossing, examine the full overlap block and the operator overlap vectors. A sorted eigenvalue index can change physical identity across a crossing. Record the matching evidence for each accepted level.
3. Plot the principal correlator and effective mass on common axes across bases and reference times. Locate the interval supporting a plateau. Distinguish larger errors at late time from a sustained drift in the central values. A small fit residual can coexist with drift when the later points carry little weight.
4. Compare fit windows, one- and two-exponential candidates, and the native model average. Move one endpoint while fixing the other. Inspect extra amplitudes or gaps for identifiability and retain both the selected fit and the model average with their own uncertainties. For a periodic temporal extent, check backward-propagating terms where relevant.
5. If the basis is unstable, compare leave-one-operator-out variants with the same window and candidate family. Inspect whether losing an operator removes distinctive overlap with a target state. Restore it if improved conditioning comes at the cost of state identification. A weak direction spread over several operators can require a different basis.

For each state, report the basis, reference time, physical assignment, accepted window, energy and uncertainty convention. Describe which variation most affects the result. If the level depends on a fit model outside a resolved plateau, report the model dependence explicitly.

### Inspect a TWOPT output tree

From the repository root, run the local summary tool on a trusted basis directory. The optional `--output` argument saves the report to a path of your choice.

```sh
python skills/gevp/scripts/summarize_twopt_case.py BASIS_DIR --state 0
```

The tool extracts selected-fit names, fit ranges, chi-square entries and model-average log lines from existing TWOPT outputs. Treat an unordered fallback as requiring a state assignment. Use diagnostics, correlators and plots alongside the text report. For an offline example, run the [two-reference-time exercise](../../examples/try_gevp.py).

The generalized eigenvalue method relates the time dependence of the variational eigenvalues to finite-volume energies. [Blossier et al., JHEP 04 (2009) 094](https://arxiv.org/abs/0902.1265)
