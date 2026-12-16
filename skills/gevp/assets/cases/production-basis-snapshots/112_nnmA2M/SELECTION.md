# 112_nnmA2M production selection

The existing seven-operator manual basis remains the selected production basis.

- Parent basis: `trim_noisy_and_correlated` (16 operators).
- Parent-basis result: all LOO and all 120 LTO subsets failed the matrix/GEVP acceptance test.
- The seven-operator manual basis was then tested with all LOO and LTO subsets.
- Cleaner five-operator matrices exist, but their selected two-exponential masses and model averages are less stable than the seven-operator result.
- At `t0=12`, the selected fit is `2exp_tmin14_tmax30`:
  - `m = 0.197489 +/- 0.000564031`
  - `dm = 0.467691 +/- 0.219934`
  - `A = 0.0130899 +/- 0.00515252`
  - `chisq/dof = 0.70`
- `tmax=25..30` changes the selected mass within statistical uncertainty; the model average becomes much better constrained toward `tmax=30`.
- `t0_ref=9` and `t0_ref=11` give identical ground-state mass files.
- The normalized ground-state Z-vector has minimum absolute cosine `0.998605` relative to `t0=10`.

The excitation parameters are only marginally above two standard deviations. Retain the five-operator `drop_2_6` fit in `../manual_stability_scan/` as a systematic control, not as the production replacement.

Full evidence is in `../operator_basis_scan/` and `../manual_stability_scan/`.
