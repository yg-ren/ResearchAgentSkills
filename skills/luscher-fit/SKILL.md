---
name: luscher-fit
description: Convert lattice spectra into correlated centre-of-mass data and fit rho Breit-Wigner or K-matrix amplitudes with native LF tools. Generate noninteracting levels with make_non_interacting and handle verified XML compatibility issues. Use for spectrum-to-Luscher fits, mixed shifted/unshifted spectra, covariance checks, and controlled amplitude or level-omission comparisons.
---

# Luscher Fit

Start with the [fit commands](references/quickstart.md) and [plot commands](references/plot-commands.md). Set `LF_TOOLS` to this skill’s `scripts` directory. The 840 and 865 studies refer to historical working directories. Substitute your own paths, masses and inputs.

Turn a documented finite-volume spectrum into a reproducible native
Lüscher fit with the requested BW or K-matrix amplitude. The primary fit
compares the **measured spectrum** with the levels predicted by the amplitude
and quantization condition. A
phase-shift plot is optional presentation, not a replacement for this fit.

## Read the relevant instructions

- For an end-to-end run, read [the native workflow](references/workflow.md):
  source manifest, input grammar, commands, XML setup and output checks.
- For noninteracting levels, read [generation and XML compatibility](references/noninteracting.md).
- For pole-plus-constant K-matrix fitting, read [the tested K-matrix workflow](references/kmatrix.md).
  It uses the same native derivative fitter with its own model and parameters.
- For the `amplitude/plot/` folder, amplitude bands, lattice phase-shift
  points, complex poles or the finite-volume spectrum (E_cm vs L/a_s), read
  [plot and pole generation](references/plotting.md). It records the existing
  scripts, folder setup, native commands, inputs, generated files and Python
  rendering steps; the current 840 layout and the FV-spectrum script are in
  [local-840.md](references/local-840.md).
- For uncertainty handling, mixed spectra, omissions or unexpected
  chi-square, read [covariance and interpretation](references/covariance.md).
- When estimating basis/t0 uncertainty without a preferred extraction, use
  [reference-free outer averaging](references/covariance.md#reference-free-averaging-over-operator-bases-and-t0).
- On the user's 840 rho project, read [local configuration and worked case](references/local-840.md)
  before assigning masses, anisotropy, paths or a reference spectrum.
- On the 865 pipi.i2 I=2 project, read [local 865 configuration and worked case](references/local-865.md)
  for the 19-level spectrum, the S+D fit, the no-pole rule and the plot layout.
- Reusable single-channel rho XML templates are under
  [assets](assets/fit.ini.xml). Adapt the channel and energy domain when
  applying them elsewhere; local numerical choices are not universal.

## Required practices for this user

1. **Use the native programs.** Run `$LF/make_Ecm_data_file`, then
   `$LF/fit_finite_volume_spectrum_with_derivatives`. Edit ini/XML files;
   do not replace Lüscher roots or amplitude minimization with Python fits.
   Reuse verified CM data when only changing the amplitude. Generate free
   levels with `$LF/make_non_interacting`; no spline regeneration is needed
   for that step. Python may stage inputs, adapt XML, inspect samples,
   verify arithmetic and plot.
2. **Correlator fits belong to `twopt_variational`.** Reuse validated native
   outputs. If new correlator fitting is requested, use TWOPT and retain
   multimodel averaging, the established 1exp/2exp suite and Z averaging.
   The user's spectroscopy skill is at
   `../gevp/SKILL.md` (GEVP, `$gevp`) when available.
   Use it for extracting/reselecting levels; this LF workflow is otherwise
   self-contained for already specified energy inputs.
3. **Carry full model-average uncertainty.** Use `m.model_avg.jack` and its
   separately reported total error in `m.vars`. The jackknife spread alone
   need not equal that error. Do not silently substitute the selected-fit
   `m.jack` or its error. Without a preferred basis/t0 reference, combine
   credible choices using the documented outer-mixture prescription: average
   conditional full variances and add the variance of their centres. Average
   aligned samples for the new central ensemble; supply the full total error
   separately. For the current basis/t0 study, keep tmin/tmax settings and
   native multimodel averaging fixed; do not add window scans.
4. **Never use `{{...}}`, including empty `{{}}`, unless there is a definite,
   unambiguous physical reason.** Document that physical justification and
   the exact intended correction before use. This native syntax overrides
   the lab-energy centre. Weighted shifting, convenience, compatibility with
   an old ini, or improving BW agreement are not physical reasons to use it.
   Ordinary input creation must omit it; strip empty markers when copying
   historical inputs. If the reason is uncertain, leave the centre unchanged.
5. **Choose energies from spectroscopy evidence.** Record the physical
   state, basis, t0, windows, method, candidate support and plateau status.
   Good two-exponential chi-square does not establish a ground-state plateau.
   Do not select energies, exclusions or error inflation to improve BW fit.
6. **Recompute correlations for the actual chosen spectrum.** This includes
   shifted/unshifted mixtures and different t0 choices. Require matching
   configuration/bin identities and ordering within a correlated ensemble;
   equal sample counts alone are insufficient.
7. **Keep physics inputs and expensive splines consistent.** In the current
   840 project, retain the existing pion mass, scattering anisotropy and
   spline data. The user requested no pion-mass scan or spline regeneration.
   Explain an incompatible-input dependency instead of silently changing it.
8. **Keep candidates separate from production updates.** New tests go into
   named directories. Preserve canonical inputs/results unless installation
   is requested. Fitting a candidate authorizes its separate native output,
   not automatic promotion. Preserve established input/output filenames when
   installing a result; do not replace them with shorter test filenames.
   The current 840 inputs are `fit_finite_volume_spectrum_BW.ini.xml` and
   `fit_finite_volume_spectrum_Kmat.ini.xml` in their respective directories.
9. **Respect the current disk cap.** The rho investigation has a 20 GB total
   growth limit, not 20 GB per run. Track the whole investigation, spectrum,
   amplitude and temporary output; reuse existing large data/splines. Do not
   delete retained evidence merely to make space.
10. **Present plots in a new VS Code window.** Use `code --new-window ...`;
    label irreps, states, methods and t0, with common axes for comparisons.
    Leave the working editor untouched. Numerical questions need no plots.

These are the user's current conventions. They do not fix one operator list,
t0, physical mass or model for every future ensemble.

## Execution outline

1. Resolve each selected extraction, or each declared outer-average choice,
   to exact native energy ensembles and full lab-frame errors. Record sources,
   hashes, physical states, sample provenance and any averaging weights.
   A preferred reference extraction is not required.
2. Create `rho/spectrum/RUN_TAG/Ecm_data.ini` and small energy copies under
   `data/`. Run native CM conversion with the agreed anisotropy.
3. Check retained keys, CM means, statistical/total errors and correlations.
4. Use the requested amplitude directory (`Breit_Wigner` or `K_matrix`);
   stage diagnostics in a separate run directory. Copy compatible native
   XMLs or adapt the BW assets, preserving filenames. Point them at the
   selected CM data and existing hadron/spline inputs. For supplied free
   levels, check the XML layout required by the installed fitter.
5. Run the native derivative fitter with the declared free parameters
   (two for the verified BW, three for the tested pole-plus-constant K-matrix).
   Keep commands, input files, stdout/stderr, exit status and native outputs.
6. Validate minimum, level/free-parameter counts, dof, covariance modes and
   predicted-level assignments. Reproduce correlated chi-square from saved
   predictions when diagnosing a result.
7. Report the chi-square denominator as the number of fitted energies minus
   the number of free parameters, for example `18.80/(19-2) = 1.11`. Include
   the parameters, error convention, method choices, material limitations and
   paths. Distinguish fixed-parameter evaluations from full nonlinear refits.
8. Use the existing plot and pole scripts as documented in
   [plotting](references/plotting.md#plot-and-report-conventions). For joint
   partial-wave fits, show only the fit curves and parameter uncertainty
   bands on the phase-shift figure, with measured energies on the finite-volume
   spectrum. Retain provenance for any level-to-phase diagnostics.

## Completion standard

Retain a traceable energy manifest, native `Ecm_data.ini/xml`, amplitude,
parameter and fit XMLs, command/exit records and logs, and a valid
`BW.out.xml` or `Kmat.out.xml` matching the requested levels and error treatment.
Keep the corresponding `*.chisqs.xml` for root-assignment and residual checks;
see the K-matrix reference for the verified ANSI-code logging defect. State
unresolved minimum, covariance or plateau issues; an invalid run is not a
physical result.

Pole continuation, physical-unit/width conversion, extra amplitude models,
jackknife amplitude refits and phase-shift plots are additional work when
requested or necessary to answer the question.

### Two files with different jackknife order

Two energy files contain leave-one-bin-out estimates from the same three bins. Values are invented and expressed in lattice units.

| Row in file | Level A bin | Level A | Level B bin | Level B |
| --- | --- | ---: | --- | ---: |
| 1 | b1 | 0.49 | b3 | 0.69 |
| 2 | b2 | 0.50 | b1 | 0.72 |
| 3 | b3 | 0.51 | b2 | 0.69 |

The means are 0.50 and 0.70. Join by bin so the B values paired with A are 0.72, 0.69 and 0.69. Using the delete-one jackknife factor `(N-1)/N` times the sum of paired deviations gives cross-covariance −0.00020. Pairing by row instead gives zero. A complete fit would also require the physical metadata and fitter inputs above.

For an example of determining an elastic scattering amplitude from finite-volume spectra, see [Dudek, Edwards and Thomas, Phys. Rev. D 87 (2013) 034505](https://arxiv.org/abs/1212.0830).
