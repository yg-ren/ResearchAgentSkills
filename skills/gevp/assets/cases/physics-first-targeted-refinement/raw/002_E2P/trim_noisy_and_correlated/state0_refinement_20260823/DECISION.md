# 002_E2P state-0 refinement decision (2026-08-23)

## Production choice

Promote `drop_rhox_j1_16` to `002_E2P/manual` and use `t0=11` for the
state-0 plot/fit review.  The promoted 16-operator basis is the previous
17-operator manual basis with only
`rho_rhoxD2_J2__J1_H1D4E2__002` removed.  The XML is unchanged and the
analysis is ordinary (not weight shifted).

This choice targets the user's request to reduce state-0 noise.  It does not
move the plateau onset earlier: the useful flat region remains approximately
`t=18..23`.  On a common physical axis at `t0=11`, however, the late-time mean
variance is 6.62% lower and the endpoint variance is 14.79% lower.  Errors grow
monotonically throughout the selected late window.

The selected two-exponential fit is stable and statistically equivalent to the
17D control:

| basis | m | A | dm | chi2/dof |
|---|---:|---:|---:|---:|
| previous manual 17D | 0.212818(780) | 0.031545(6878) | 0.244639(24367) | 0.81 |
| promoted 16D | 0.212687(773) | 0.033304(6938) | 0.238824(22771) | 0.84 |

The promoted model averages have smaller total uncertainties than the control:
16.6% for `m`, 26.5% for `A`, and 15.2% for `dm`.  The selected `A` is about
5.6% higher, but the shift is negligible relative to its uncertainty.

## Identity and health gates

- `ord0 -> unord0` at `t0=9,10,11`.
- Shared-operator fitted-Z cosine versus the 17D control is at least 0.999996.
- Candidate cross-t0 fitted-Z cosines are at least 0.999982.
- The 16D reference matrix is positive definite and full rank at `t0=9,10,11`.
- The raw high-mode matrix becomes indefinite at late time, but state-0 errors
  remain monotonic and the matched state is stable; this is accepted for this
  more complicated system.

## Rejected controls

- `family_b1_17`: valid identity and slightly smaller selected `A`, but the
  true late plateau is not improved, late errors increase 6-11%, and
  model-average uncertainties worsen.
- `family_b1_bpion_17`: rejected for severe late noise; at `t0=11`, the `t=23`
  state-0 error grows from 0.00486 to 0.02396.
- `drop_6` from the local screen was not fitted because its predicted mean
  variance gain is only 1.5% and it removes a stronger rho-pion direction.

## Reproducibility

- Previous manual orthog SHA-256:
  `a5aaab43e9e2109656138d0f47862bbf77dcd387188707d0ccc14e71b4c9e130`.
- Promoted orthog SHA-256:
  `e14fd7eedc44245f1c51062b324d467ca1ec4c8557aa62b14771eaaae6f6a523`.
- Unchanged XML SHA-256:
  `61364a183722c015c312f520ed61f3e8d902d2f5771e6df42d6c186c96e95b37`.
- Detailed promoted audit: `drop_rhox_j1_16/AUDIT.md`.
- Previous-control summary: `current17_BASELINE_SUMMARY.md`.
- Fixed-axis visual: `manual_vs_drop10_t0_11_ord0_fixed_axis.png`.
