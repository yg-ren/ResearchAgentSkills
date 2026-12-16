# 111_A2M production selection

This directory is the selected ordinary, correlated, two-exponential PAIC fit.

- Parent basis: `trim_noisy_and_correlated` (16 operators).
- Parent-basis result: all LOO and all 120 LTO subsets failed the matrix/GEVP acceptance test.
- Deeper staged subset: `trim_more`, followed by LOO `drop_6` (10 retained operators).
- GEVP: `eigen`, `ratio_cut=1e-15`, `t0_ref=10`, `t0=8..15`.
- Fit: ordinary 2exp, `tmin=5`, `tmax=30`, `Ntmin=10`, correlated, PAIC model averaging.
- At `t0=12`, the selected fit is `2exp_tmin5_tmax27`:
  - `m = 0.148480 +/- 0.000191718`
  - `dm = 0.370529 +/- 0.0135610`
  - `A = 0.00509344 +/- 0.000628357`
  - `chisq/dof = 1.10`
- `tmax=25..30` changes the selected mass by less than `0.00008`; for `tmax>=27` the same fit is selected.
- `t0_ref=9` and `t0_ref=11` give identical ground-state mass files.
- The normalized ground-state Z-vector has minimum absolute cosine `0.999982` relative to `t0=10`.

This is the strongest of the four new selections: early two-exponential control, resolved excitation parameters, fixed rank, no ground-branch negative samples, and excellent fit-window stability.

Full evidence is in `../operator_basis_scan/` (the high-dimensional start) and `../operator_selection/` (the deeper staged subset).
