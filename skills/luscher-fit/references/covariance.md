# Covariance, uncertainties and controlled comparisons

## Lab-to-CM conversion

For spatial extent L and integer momentum d in the project's convention:

```text
P^2 = (2 pi / (L xi))^2 |d|^2
Ecm = sqrt(Elab^2 - P^2)
```

The native converter evaluates the nonlinear transformation using ENSEM.
Its central value is the native ensemble mean of the transformed energy;
do not replace this silently by the square root of the mean lab energy.
Check that every actual transformed leave-one-out sample is physical and
finite. A negative radicand calls for investigating the input extraction,
not clipping samples or discarding configurations.

Given supplied lab total error `sigma_lab` and anisotropy error `sigma_xi`,
the installed implementation computes

```text
D_lab = mean(Elab / Ecm)
D_xi  = mean(P^2 / Ecm) / xi
sigma_cm_total^2 = (D_lab sigma_lab)^2 + (D_xi sigma_xi)^2
```

It uses **sample-wise derivative averages**, not ratios evaluated at central
means. That distinction was observable for the unusually broad E2 diagnostic
ensembles. If `[[sigma_lab]]` is absent or negative (e.g. `[[-1]]`), the native
code falls back to the statistical lab error, losing the extra model-average
contribution. Supply the full positive total error for the current workflow;
it replaces the lab error used for propagation, rather than adding to it.

Statistical and total errors are distinct fields in `Ecm_data.xml`. Check
both. Do not send a CM error as `[[...]]` and transform it again. Do not
append another model/window variance already included in the native total.

## Native sample serialization

Current TWOPT scalar `.jack` files have a header, then one `(time,value)`
row per stored ensemble member; mass files have scalar time zero. In this
build the stored values behave as **upscaled jackknife pseudo-values**.
For stored values x with N members, the native downscaled leave-one-out
replicas are

```text
x_LOO[i] = mean(x) - (x[i] - mean(x)) / (N - 1)
```

Perform nonlinear inspection on `x_LOO`, then use native-equivalent jackknife
normalization. For LOO CM samples y,

```text
mean = mean(y)
sigma_stat = std(y, ddof=1) * (N - 1) / sqrt(N)
```

For the stored scalar pseudo-values before nonlinear transformation,
`std(x, ddof=1)/sqrt(N)` reproduces the corresponding statistical error.
Do not reinterpret all `.jack` files this way based on extension alone:
confirm the current serialization, reader and native mean/error if changing
build or data source. Native LF remains the authority for the conversion.

## How this LF covariance is built

`Ecm_data.xml` groups correlated data under `Energy_Levels/elem`, e.g. key
`V24`. Inside `Val`, `DATA` holds keyed means, `error`, `stat_error` and
comments; `CORR` holds keyed correlations. Construct

```text
C_ij = R_ij * sigma_total[i] * sigma_total[j]
```

where R comes from the aligned native CM ensembles. Independently calculate
R from the actual LOO CM replicas and check against the output. Match by
full key, never display order. Symmetry, finite entries, unit diagonal,
eigenvalues and condition number are useful checks; also inspect whether
the native fitter resets singular values.

**Limit of this convention:** correlations are inferred from the replica
fluctuations and rescaled using total marginal errors. This does not measure
a separate full cross-channel covariance of model-choice systematics. The
xi uncertainty is included in each marginal error by the converter; the
routine does not itself construct a separately sampled common-xi covariance.
Do not claim complete nuisance-parameter propagation from this output.
Changing that convention requires a documented uncertainty study and care
to avoid counting the existing contribution twice.

The installed converter groups by `V<L>`, not an arbitrary ensemble ID.
Independent ensembles at different L form separate blocks. Distinct
independent ensembles sharing L require deliberate grouping support; do not
allow the volume label to create spurious cross-correlations.

## Reference-free averaging over operator bases and t0

When no extraction has a defensible preferred status, use an explicitly
declared outer mixture of credible basis/t0 choices. No literature value,
BW prediction or arbitrarily selected reference mass is needed. This is an
analysis convention for sensitivity to those choices, not a claim that the
scan discovers every systematic error or removes a bias common to all fits.

### Choose the alternatives before the amplitude fit

- A setup `a` is a joint `(operator basis, t0)` choice for the same physical
  state. Require supported state matching, acceptable matrix health, a
  credible plateau, identifiable fits and adequate native model support.
  Neither small errors nor good two-exponential chi-square alone suffice.
  Reject demonstrably unreliable extractions by recorded spectroscopy
  criteria; do not use their pathological errors as systematic alternatives.
- Use only native `twopt_variational` fits. Keep native multimodel averaging
  enabled, including its established exponential models, data dropping and
  window-search policy. For the current study, hold the allowed tmin/tmax
  ranges and other fit controls fixed: vary basis and t0 only. This does not
  mean disabling the existing inner averaging over fit windows.
- Keep the shifted/unshifted prescription, weight-shift gap and shift step
  fixed for each level. Keep the physics inputs, samples and binning fixed.
- Predeclare nonnegative weights `w[a]` summing to one. Equal weights over
  a balanced set of distinct credible setups are a transparent starting
  convention. Do not inverse-error weight, favor the smallest error, or
  tune weights/admissibility using the resulting BW fit or literature.
  Do not overweight a basis simply because it has more scanned t0 values;
  balance the grid or explicitly assign basis weights then conditional t0
  weights. Duplicated outputs are not additional evidence.
- These weights are not automatically Bayesian evidence weights: changing
  the basis/t0 changes the GEVP data. Do not compare native inner fit scores
  across setups as if they established outer posterior probabilities.
  Record exclusions and coverage; a single credible setup cannot determine
  a between-choice uncertainty. Missing coverage is not evidence of zero
  sensitivity.

### Central value and full marginal uncertainty

For each setup use native model-average lab energy `E[a]` and its **full**
reported model-average error `sigma_full[a]`, not just its jackknife spread.
With the declared fixed weights, calculate

```text
E_bar          = sum_a w[a] E[a]
V_within       = sum_a w[a] sigma_full[a]^2
V_choice       = sum_a w[a] (E[a] - E_bar)^2
sigma_total^2  = V_within + V_choice
```

This is the variance of a mixture: the inner layer already accounts for
the native fitted exponential models/window choices; the outer layer
accounts for the admitted basis/t0 alternatives. It does not assume the
alternative fits are independent measurements. Do not divide `V_choice`
by the number of choices, apply a standard-error-of-the-mean factor, or add
the old reference error again. Do not separately add basis and t0 spreads
from the same joint scan, which would count overlapping variation twice.
The mean becomes `E_bar`; retaining the old centre with this new error is a
different construction. A reference-centred RMS sensitivity allowance must
be labeled separately and must not also be added to this mixture variance.

### Ensemble construction and native LF input

1. Verify common configuration/bin identities, ordering, deletion convention
   and physical state across all inputs. With the same declared weights for
   every sample, form `x_bar[k] = sum_a w[a] x[a,k]` from the native
   `m.model_avg.jack` ensembles. Preserve the verified native serialization;
   linear averaging of aligned pseudo-values preserves that convention.
   This deterministic aggregation does not replace any TWOPT fitting.
2. Check the aggregate ensemble's native mean against `E_bar`. Its
   jackknife error generally differs from `sigma_total`; it does not
   automatically recover the full inner or outer mixture variance.
3. Use the aggregate lab ensemble as the LF input with a positive
   `[[sigma_total]]`. Do not use `[[-1]]` or a centre override `{{...}}` to
   implement outer averaging. Save the input hashes, weights, exclusions,
   native full errors and separate within/choice variance contributions.
4. Run native `make_Ecm_data_file` on the full spectrum to recompute
   correlations, then the native amplitude fitter. Check resulting means,
   both error fields, covariance and fit validity. Stage this as a candidate;
   defining the method alone does not promote a new production spectrum.

The declared convention here is to average in the **lab frame**, then use
the native nonlinear CM conversion and its propagation of the lab total
error and anisotropy error. Averaging separately converted CM ensembles is
a different prescription; do not silently equate the two or add the
anisotropy contribution a second time.

### Covariance limitation

The aggregate ensembles preserve the statistical correlations carried by
the aligned gauge samples, including between irreps. With positive supplied
total errors, LF rescales their CM correlation matrix as described above.
This is the native marginal-error convention; it is **not** automatically
the complete covariance of the outer mixture.

If joint full-spectrum alternatives and defensible full conditional
covariances `C[a]` are available in one common frame, the mixture covariance
would instead be

```text
E_bar_vector = sum_a w[a] E_vector[a]
C_mix = sum_a w[a] (C[a]
        + (E_vector[a] - E_bar_vector)(E_vector[a] - E_bar_vector)^T)
```

Constructing this requires a justified joint weighting of choices across
levels. Different irrep scan grids do not define such a joint distribution;
never pair setups merely by row number or invent cross-irrep systematic
correlations. Conversely, do not erase known gauge correlations by treating
irreps as independent. Report the chosen covariance convention, including
any unmodeled correlations of choice effects. A full-mixture covariance
study needs explicit implementation and propagation checks beyond simply
supplying `[[...]]`; it must not double count shared anisotropy uncertainty.

## Mixed shifted/unshifted spectra

Mixing methods or t0 choices can be valid: they estimate the same physical
levels when extraction assumptions are supported. Before fitting:

1. Choose the source of each physical state from its plateau, matching,
   window/t0 stability and candidate support. Record that choice before
   inspecting the resulting BW chi-square.
2. Require identical configuration identities, order, binning and jackknife
   deletion convention within each correlation block. Equal counts do not
   prove alignment. Verify source preprocessing and any configuration cuts.
3. Use each chosen native ensemble and its own full total error. Do not take
   a shifted centre with an ordinary error, or combine selected and averaged
   outputs, without a separate justified statistical construction.
4. Run `make_Ecm_data_file` again on the combined list. Preserve cross-method
   correlations: neither a block-diagonal assembly nor the old inverse
   covariance is appropriate.
5. Check unchanged source means/errors and within-source covariance blocks;
   validate the newly computed cross-block entries and positive definiteness.

Built-in TWOPT shifting in the verified local control uses

```text
C_shift(t) = C(t) - exp(delta * dt) C(t + dt)
```

A forward exponential keeps its energy and changes amplitude. The fitted
mass is already an energy estimate; add/subtract neither delta nor a log
factor. Record gap and dt, as imperfect thermal cancellation can leave
residual contamination. Distinguish this matrix preprocessing from fitting
an explicit thermal term to a principal correlator.

The input centre-override syntax `{{...}}` is unrelated. **Never use it,
including empty `{{}}`, without a definite, unambiguous physical reason
documented before the change.** A nicer chi-square is not such a reason.

## Omission and amplitude comparisons

For dropping a level, append `(*)` to its valid ini line and rerun both LF
steps in separate directories. Retain the original measurement. Omit the
corresponding covariance rows/columns **before** inversion; do not slice the
full inverse covariance. Remaining means/errors/covariance should equal
the exact submatrix of the source spectrum. Confirm native nData and dof.

A full nonlinear refit has free amplitude parameters and a new minimum.
Evaluating saved predictions at old parameters is only a sensitivity test;
a linear parameter update is not a replacement native BW fit. If changing
amplitude model (e.g. pole plus constant), keep the data/covariance fixed
unless the task explicitly changes them. Use model-specific native XML and
count all free parameters; do not transplant BW assumptions into a new model.

## Understanding chi-square

For residual r = E_prediction - E_measurement,

```text
chi2 = r^T C^(-1) r
```

Correlations couple levels, so summing individual `(r_i/sigma_i)^2` does
not reproduce the fit and a common direction of energy shifts does not
determine whether chi-square rises or falls. In the special case that all
errors are scaled by a common k with R fixed, C scales by k^2 and chi-square
by 1/k^2; that arithmetic supplies no physical justification for the scaling.

If useful, evaluate fixed-parameter controls: old centres/old covariance,
new centres/old covariance, old centres/new errors with old R, and the full
new covariance. State what is held fixed. These changes are coupled and
not independent additive chi-square contributions. Then give the actual
native refit separately.

Removing weak, very uncertain points may barely lower total chi-square
while increasing chi-square/dof because dof falls. Do not remove them merely
to achieve a preferred ratio. A low ratio can reflect weak data or broad
errors; it is not an independent plateau or uncertainty-calibration check.

## Error interpretation and stability

The standard output gives native Minuit parameter errors conditional on the
chosen spectrum, covariance and amplitude form. It is not automatically an
amplitude-level jackknife fit, a full thermal/t0/model uncertainty budget, or
a physical-unit scale uncertainty. Comparisons sharing gauge samples need
paired uncertainty treatment; avoid quoting a cross-method significance
from independent quadrature of correlated errors.

Nearby-t0/window differences are useful sensitivities. Do not automatically
add their spread to a selected reference error: identify what is already
covered, correlations and weak candidates. When no preferred basis/t0
reference exists, use the outer-mixture prescription above, with the
averaged centre and conditional full variances. Its between-choice term is
a declared mixture variance, not proof of an independent physical error.
Do not manually delete a poor candidate after looking at BW. Keep multimodel
fitting enabled and repair justified upstream extraction issues through
native, documented controls.

## Verified local source locations

Use these primary code sources when output/build behavior is uncertain:

- `$HOME/software/spectroform/scattering_stack/src/scattering_devel/src/exe/make_Ecm_data_file.cc`
- `$HOME/software/spectroform/scattering_stack/src/scattering_devel/src/correlated_data.h`
- `$HOME/software/spectroform/scattering_stack/src/scattering_devel/src/exe/fit_finite_volume_spectrum_with_derivatives.cc`
- `$HOME/software/spectroform/scattering_stack/src/scattering_devel/src/amp_types/breit_wigner_elastic.cc`

Check the installed build and logs if source/binary provenance differs.
