# Run a native fit

Start with the [input manifest and native commands](workflow.md). Use a fresh working directory for each study. Set `LF` to the absolute path of your LF binary directory and `LF_TOOLS` to the absolute path of this skill's `scripts/` directory.

For a real analysis choose the spectrum using the [GEVP review](../../gevp/SKILL.md) first. Preserve the original lab centres. Omit `{{...}}`, including empty markers, unless a specific physical correction is justified. Supply total errors in `[[...]]`. Recompute [correlations](covariance.md) for the actual aligned inputs after any change of level, basis or method.

From the study root, assume `spectrum/Ecm_data.xml` has passed conversion checks and the hadron and spline files belong to that ensemble. To stage BW and K-matrix candidates for the same elastic P-wave levels, run the following commands.

```sh
python3 "$LF_TOOLS/prepare_fit.py" BW --ecm spectrum/Ecm_data.xml \
  --hadrons amplitude/hadrons.xml --splines ../LuscherF/splines.data.xml \
  --out amplitude/Breit_Wigner

python3 "$LF_TOOLS/prepare_fit.py" Kmat --ecm spectrum/Ecm_data.xml \
  --hadrons amplitude/hadrons.xml --splines ../LuscherF/splines.data.xml \
  --nonint amplitude/noninteraction/noninteracting_energies.data.xml \
  --out amplitude/K_matrix
```

The helper creates new directories and absolute XML paths. It accepts a wrapped or levels-only [free-level file](noninteracting.md) for the [K-matrix model](kmatrix.md). Check the channel, wave labels, mass units, fit and search ranges, seeds, minimizer steps, and spline coverage. Staging checks file structure only. Review the local copy before starting the minimizer.

```sh
(
  set -e
  cd amplitude/Breit_Wigner
  "$LF/fit_finite_volume_spectrum_with_derivatives" \
    fit_finite_volume_spectrum_BW.ini.xml > fit.log 2>&1
  python3 "$LF_TOOLS/audit_fit.py" BW.out.xml BW.chisqs.xml \
    ../../spectrum/Ecm_data.xml > validation.json
)
```

Run the second candidate in `amplitude/K_matrix` using `Kmat` in place of `BW` in all three XML names. Check the command status, logs, optimizer and any missing or unmatched roots before reporting. The audit expects the exact fitted set in one volume, positive definite covariance, positive degrees of freedom and zero reset data modes. For other cases, use the [validation procedure](workflow.md#6-validate) with the appropriate covariance treatment. Report `chi²/(nData − nFreeParams)`, systematic choices and limitations.

For a different channel with simultaneous S and D waves, see [joint S/D inputs and plots](plot-commands.md#joint-s-and-d-waves). Use a separate spectrum, appropriate splines, irreps and free levels. Do not infer a resonant pole from the template.
