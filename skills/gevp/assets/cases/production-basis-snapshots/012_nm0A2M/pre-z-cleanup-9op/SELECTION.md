# 012_nm0A2M production selection

This directory is the selected nine-operator ordinary, correlated,
explicit-PAIC two-exponential fit prepared for downstream `get_weights` use.

## Basis

- Parent: `trim_noisy_and_correlated` (15 operators).
- Dropped original zero-based indices: `6,8,9,11,12,13`.
- Retained original indices: `0,1,2,3,4,5,7,10,14`.
- GEVP: `eigen`, fixed rank 9, `ratio_cut=1e-15`.
- Ordering: `t0=8..15`, `t0_ref=10`.

## Fit

- Ordinary, non-periodic 2exp.
- Correlated and ensemble-model-averaged.
- Explicit `FitQuality=PAIC`.
- XML range: `tmin=5`, `tmax=30`, `Ntmin=10`.

At `t0=12`, PAIC selects `2exp_tmin9_tmax29`:

```text
m        = 0.181876 +/- 0.000838003
dm       = 0.227639 +/- 0.0596787
A        = 0.019631 +/- 0.0093469
chi2/dof = 0.869281
model-average m = 0.181921 +/- 0.00150624
```

## Validation and caveat

- Reference matrices are positive in all 553 jackknife samples for every
  `t0=8..15`; retained rank is fixed at nine.
- The level-0 branch has no negative sample through `t=30`, no cusp in
  `t=15..25`, and minimum screening overlap `0.996705`.
- `t0_ref=9,10,11` produce identical ground-mass files.
- `tmax=25..30` changes the `t0=12` mass by less than one combined sigma.
- High-mode/late-time failures occur beyond the fitted region, especially near
  `t=34..39`.
- Four of nine ground-Z components fit stably; the others primarily constrain
  the excited subspace.  The resolved normalized Z direction is stable across
  `t0` with minimum absolute cosine `0.999991` relative to `t0=10`.

The complete recursive search evidence remains in
`../operator_recursive_scan/FINAL_SELECTION.md`.  The superseded sloped
13-operator fit is preserved in `../manual_rejected_drop_10_12/`.
