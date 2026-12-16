# 012_nm0A2M production selection after Z cleanup

This directory is the selected four-operator ordinary, correlated,
explicit-PAIC two-exponential fit for downstream `get_weights` use.

## Basis

- Immediate parent: the previous nine-operator `manual` basis, preserved as
  `../manual_pre_z_cleanup_9op/`.
- Original parent: `trim_noisy_and_correlated` (15 operators).
- Retained original zero-based indices: `0,2,10,14`.
- Retained operators:
  - `a_a1xD0_J0__J1_H0C4nm0A2__012`
  - `a_rho_2xD1_J1__J1_H0C4nm0A2__012`
  - `pion_b1xD1_J1__J0_H0C4nm0A2__012`
  - `pion_pionxD0_J0__J0_H0C4nm0A2__012`
- GEVP: `eigen`, fixed rank 4, `ratio_cut=1e-15`.
- Ordering: `t0=8..15`, `t0_ref=10`.

The first eight operators of the previous manual basis are moving-frame
parity-mixed operators. They were therefore tested aggressively, but not
discarded solely because their ground-state Z was small. The two-operator
`{7,8}` basis and three-operator `{2,7,8}` basis have much stronger early-time
excited-state curvature. Adding old local operators 0 and 2 removes that
curvature. Adding old local operators 3, 5 and 6 after this produces no
resolved change in the level-0 principal correlator or its excited-state decay.

## Fit

- Ordinary, non-periodic 2exp.
- Correlated and ensemble-model-averaged.
- Explicit `FitQuality=PAIC`.
- XML range: `tmin=5`, `tmax=30`, `Ntmin=10`.

At `t0=12`, PAIC selects `2exp_tmin9_tmax29`:

```text
m        = 0.181868 +/- 0.000837072
dm       = 0.227485 +/- 0.0594102
A        = 0.0197388 +/- 0.00935334
chi2/dof = 0.841623
model-average m = 0.181925 +/- 0.00144532
```

For a fixed `tmin=9,tmax=30` comparison, this basis gives
`A=0.0146857(6206)` and `dm=0.264489(60781)`, while the seven-operator control
gives `A=0.0145790(6188)` and `dm=0.265450(61214)`. Thus the additional three
operators do not measurably accelerate excited-state decay; the difference in
the selected row is a near-tie in PAIC window ordering.

## Validation

- All reference matrices are positive in all jackknife samples for
  `t0=8..15`; retained rank is fixed at four and there are no solve failures.
- The level-0 branch has no negative samples through `t=30`, no cusp in
  `t=15..25`, and minimum adjacent overlap `0.999165`.
- `t0_ref=9,10,11` give identical ordered ground-mass files.
- The four- and seven-operator controls agree across `tmax=25..30` within much
  less than one standard deviation.
- All four retained operators have successful state-0 and state-1 Z fits at
  `t0=12`; `plot_Z_histograms.pl 12 all 0-1 pdf` runs successfully.
- Late-time negative samples occur only in the separate `t=26..39` diagnostic,
  predominantly beyond the fitted region; they are not a cusp or rank failure.

Complete evidence is in `../z_cleanup_scan/Z_CLEANUP_SELECTION.md`.

