# TWOPT-Specific Interpretation Notes

## Contents

1. Principal-correlator normalization and fit ranges
2. PAIC and model averaging
3. Eigenvalue cuts and operator deletion
4. Ordinary, periodic, and fixed-coefficient fits
5. Weight shifting is a separate control
6. Plot and directory conventions

## 1. Principal-Correlator Normalization and Fit Ranges

### Minimum fit-time policy

User instruction (2026-10-03): **never choose `tmin=1`**. Apply the `tmin >= 2`
lower bound to allowed search minima and all selected/model-averaged fit
windows in new runs, including principal-correlator and Z fitting. Check both
`prin_corr_fitting/tmin` and `z_fitting/tmin` before launching TWOPT; do not
inherit 1 from a template or include it as a scan/control point. Select the
actual minimum using plateau/contamination evidence, while retaining the
required native multimodel averaging. Values such as 5 in examples are not
universal defaults.

Preserve exact historical XML, logs, and fitted ensembles. When an existing
result used an allowed minimum of 1, explicitly flag that input even if the
selected fit starts later. Apply the rule to its next rerun; changing a saved
XML alone cannot make existing outputs compliant. Old rows may still be
shown when explaining or reproducing historical plots, clearly labelled as
predating this rule. They must not become defaults for a new fit. This rule
restricts fitting, not displaying early-time data for diagnostics.

### Normalization and selected windows

TWOPT excludes the exact normalization point `t0` from the active data.

The model still satisfies `F(t0)=1`. A selected fit can therefore have `tmin > t0`. This is a legitimate forward fit, but drawing a multi-exponential band far to the left of `tmin` is backward extrapolation, not fitted information. Uncertain gaps grow exponentially for `t < t0`, producing a large fan-shaped band.

A selected range can also begin below `t0` or straddle it.  Active points with
`t < t0` are fitted data, not extrapolation, but an early 2exp range there is a
model-relaxation/contamination fit rather than evidence that the visual
single-exponential plateau begins at `tmin`.  Report which fitted points lie on
each side of `t0`, exclude the normalization point itself, and require a
separate late flatness check before calling the result plateau-driven.

Prefer plotting the band only over the selected interval. If fit windows must remain near the anchor, test an explicit policy such as `tmin <= t0 + 2` rather than assuming `t0` must be an active data point.

Treat XML element values as authoritative.  Nearby comments can be stale; flag
any mismatch instead of interpreting or copying the comment as the active
setting.

## 2. PAIC and Model Averaging

Multimodel fit averaging must remain enabled in every run, including
diagnostics and fit-window scans. For principal-correlator fits, explicitly
set `<ensem_model_avg>true</ensem_model_avg>` and retain the 1exp/2exp candidate
suite (`nexp_max` at least 2). Preserve a broader established suite where
applicable. Do not reduce to `nexp_max=1`, set `max_num_avg_fits=1`, or choose
window/`Ntmin` settings that deliberately force a single candidate. Inspect
individual 1exp and 2exp results within the averaging run rather than turning
averaging off to obtain a diagnostic.

In this implementation, `ensem_model_avg=true` internally sets the separate
`model_avg` flag to false; that is the native ensemble-averaging branch, not
disabled averaging. Z fitting does not support ensemble averaging here: keep
`<model_avg>true</model_avg>` in `z_fitting`, retaining its native `const` and
`const_plus_exp` candidate suite. Do not enable the unsupported ensemble flag
for Z fits.

Check the input XML, `log`/`full_log`, retained candidate names/weights, and
model-average outputs such as `m.model_avg.jack`. Report the selected-fit
parameters separately from the model average and distinguish statistical
error from the total model-average error. A true averaging flag alone does
not establish a multimodel uncertainty: if only one candidate survives the
quality cuts, keep averaging enabled and report that limitation. Do not
relax quality cuts merely to manufacture multiple accepted models.

- Explicit `<FitQuality><name>PAIC</name></FitQuality>` uses PAIC without the implicit amplitude prior associated with the omitted default block in the locally inspected code.
- Omitting `<FitQuality>` selects default PAIC and additionally enables a Bayesian prior for amplitudes in this TWOPT version.
- PAIC can prefer a local or late-only fit with low chi-square even when the broader plateau is visually weak.
- Extending `tmax` to every stored time can introduce many weak late-only
  candidates. Treat large model-average inflation, `m`/`A` boundary solutions,
  or changed cross-`t0` matching as a failed endpoint stress test even when the
  selected candidate has a small chi-square.
- `ensem_model_avg=true` averages retained fit candidates; it does not guarantee that 1exp and 2exp both contribute meaningfully.
- `max_num_avg_fits` truncates the candidate list; `prob_ratio` and `chisq_cut` filter it.

Always inspect the fit names and parameter significance in `log`/`full_log`.

### Candidate availability and `t0` selection

Prefer `t0` values supported by many admissible fits across windows and relevant
model families, considering their actual weights and parameter identification.
Report retained counts by family, whether weights concentrate in one candidate,
and whether alternative families were actually attempted. A small model-average
error over a narrow candidate set is not evidence of complete extraction
uncertainty; do not rank `t0` by that error alone or enlarge the candidate set with
poorly determined fits merely to increase its count.

In the locally inspected ordinary `PrinCorrNExpFitDriver`, the search starts with
one exponential and begins the next family at `best_tmin - 1`. If that is below
the allowed lower bound, the driver stops before trying the next family. Thus
`nexp_max=2` and enabled averaging do not guarantee any two-exponential fit was
attempted. Look for `(best tmin) - 1 is less than tmin: not trying more
exponentials` in `full_log`; distinguish this search restriction from failure of
quality cuts. This caused an abrupt candidate-family change at t0=13 in the
111_A1P, allowed-tmin=15 scan. Its small inter-model spread did not cover the
unattempted family or cross-t0 sensitivity. Verify the current driver behavior
before applying this caveat to a different executable or fit suite.

## 3. Eigenvalue Cuts and Operator Deletion

`ratio_cut` compares reference-matrix eigenvalues with the largest eigenvalue and removes weak operator-space directions. It does not remove configurations or reduce the number of jackknife samples.

Consequences:

- errors can grow because a weak but informative direction was removed;
- retained rank can change with `t0` if the cut is applied independently at each reference time;
- a fixed projected basis can preserve a constant subspace, but it depends on the time used to define that subspace;
- deleting one coordinate operator is equivalent to removing the near-null direction only when that direction is aligned with that operator.

Use `nsigma_cut` with the same caution. It also regularizes weak directions; it is not a configuration-quality cut.

## 4. Ordinary, Periodic, and Fixed-Coefficient Fits

- Ordinary 1exp/2exp fits model forward exponentials.
- A periodic block selects a separate periodic model suite; do not average ordinary and periodic candidates together. The normalized kernel is

  ```text
  K(E,t;t0,T) = [exp(-Et)+exp(-E(T-t))]
                /[exp(-Et0)+exp(-E(T-t0))].
  ```

  A periodic 2exp fit is `(1-A)K(m)+A K(m+dm)`.
- Standard same-state periodic wrapping can be too small to cure a cusp, valley, or state swap.
- A periodic correction that raises an ordinary-fit mass, reduces model spread,
  and brings competing bases into agreement is evidence that the ordinary fit
  absorbed finite-time curvature. It is not proof that the basis with the
  ordinary result was better.
- `z_fitting` continues to use the same `const` and `const_plus_exp` models.
  Periodic principal fitting can still cause tiny Z differences because the
  fitted mass sets the nuisance-gap prior and changes the final overlap
  normalization. The GEVP eigenvector data themselves do not change.
- Fixed coefficients stop time-by-time eigenvector relabeling, but require checks of off-diagonal leakage and coefficient-time dependence.
- A visually smoother fixed-coefficient result is diagnostic evidence, not automatic proof that the fixed projection is the final physical choice.

## 5. Weight Shifting Is a Separate Control

Weight-shifted correlators change the preprocessing and the fitted spectral
content.  They are useful as an explicitly requested finite-temperature
control, but they are not an invisible refinement of an ordinary basis scan.
Keep ordinary and weight-shifted XML/output trees separate, compare them only
with their preprocessing clearly labelled, and do not introduce weight
shifting while the task is to choose the unshifted operator basis.

## 6. Plot and Directory Conventions

- Basis-local `log`: latest combined TWOPT stdout/stderr; renew on rerun after
  recording useful findings in `IRREP/fit_history/`. This is distinct from
  per-state `log` and `full_log` under `out/`, which contain fit evidence.
- `diagnostics/out/diagnostic.log` (relative to the irrep): retain its noisy
  operator and strongly correlated-pair findings. It does not replace
  per-sample matrix/GEVP checks. Follow [workspace retention](workspace.md).
- `unordN`: local level produced at one `t0`.
- `ordN`: matched level, usually a symlink to `unordM`.
- selected `t0`: the time chosen from plateau, precision, and state-coverage
  evidence; `t0_ref`: the anchor used to assign `ordN` labels.  Do not rewrite
  `t0_ref` merely to make it equal the preferred plot time.
- `summary.pdf`: selected model, data, correlations, and candidate parameter columns.
- The local `plot_prin_corr.pl` wrapper displays both ordinary and periodic
  results as `lambda(t)/exp[-m(t-t0)]`. For periodic fits it converts only the
  displayed function band and points; the fit remains periodic. This makes the
  finite-time upturn visible on the same vertical-axis convention as ordinary
  plots.
- Periodic `SUMMARY_GNU_DATA` remains in the upstream `1/K` plotting
  convention. Inspect `summary.fit_names.ini.gnu` for the wrapper's derived
  `TWOPT_EXP_SCALE` transformation; do not assume other scripts automatically
  apply it.
- red fit quantities: selected fit;
- model-average bands/values are separate and may include a broader systematic component;
- `SUMMARY_GNU_DATA`: selected fit curve, active/inactive points, correlation data, and parameter candidates;
- `out/fit_plots/m_ordN`: compact mass versus `t0` table;
- `out/fit_logs/matching.log`: cross-`t0` mapping;
- `9.99999`, NaN, absent summaries, or missing `ordN` are failure indicators requiring log inspection.

When a plot script expects `ordN` but only `unordN` exists, inspect matching before using an unord fallback. Do not create a symlink blindly.

Run `$TWOPT/plot_prin_corr.pl T0 STATE pdf` only from the basis directory that
owns the corresponding `out/t0_T0/prin_corrs/ordSTATE`.  If that path is
missing, check that the full `t0` fit and matching stage completed and inspect
`out/fit_logs/matching.log`; the plot wrapper does not create `ordN`.
