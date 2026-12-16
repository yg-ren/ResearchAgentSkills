# 011_A2M production selection

This directory is the selected ordinary, correlated, two-exponential PAIC fit.

- Parent basis: `trim_noisy_and_correlated` (22 operators).
- Parent-basis result: all LOO and all 231 LTO subsets failed the matrix/GEVP acceptance test.
- Deeper staged subset: `trim_more`, followed by LTO `drop_9_11` (14 retained operators).
- GEVP: `eigen`, `ratio_cut=1e-15`, `t0_ref=10`, `t0=8..15`.
- Fit: ordinary 2exp, `tmin=5`, `tmax=30`, `Ntmin=10`, correlated, PAIC model averaging.
- At `t0=12`, the selected fit is `2exp_tmin15_tmax30`:
  - `m = 0.127179 +/- 0.000299807`
  - `dm = 0.434403 +/- 0.187900`
  - `A = 0.0122486 +/- 0.00352877`
  - `chisq/dof = 0.57`
- `t0_ref=9` and `t0_ref=11` give identical ground-state mass files.
- The normalized ground-state Z-vector has minimum absolute cosine `0.999945` relative to `t0=10`.

Important caveat: this is a late-platform solution. For `tmax>=27`, the selected window begins at `tmin=15`. The mass is stable for `tmax=27..30`, but the `tmax=25` result is higher by about `0.0007`. Keep this as a fit-window systematic.

Full evidence is in `../operator_basis_scan/` (the high-dimensional start) and `../operator_selection/` (the deeper staged subset).
