# Native spectrum-to-BW workflow

Contents: source manifest; spectrum ini; CM conversion; BW XMLs; native run;
validation; reporting.

## 1. Identify the exact spectrum

The converter expects **lab-frame** energy ensembles in temporal lattice
units, not already converted CM energies. Record each level's spatial extent
L, integer momentum d, LF irrep, physical level number, native source path,
method, basis, t0/t0_ref, time-window policy, and weight-shift gap/dt if used.
Record the ensemble filename/hash, total model-average lab error, and
configuration/bin identities/order. Existing spectra are not automatically
the intended input: distinguish canonical, candidate and diagnostic results.

Local `001_A1P` maps to native LF `001 A1`, `001_E2P` to `001 E2`, and
`000_T1mP` to `000 T1m`. The directory's final `P` is omitted from the LF
irrep, but do not remove the actual parity label or generalize this mapping
blindly to other projects. Resolve `ordN` using TWOPT matching outputs;
never silently replace a missing ordered state by `unordN`.

Use `out/t0_T/prin_corrs/ordN/m.model_avg.jack`. In the installed TWOPT build,
the final `m.vars` line gives the model-average mean/error and the third
token is the total error; inspect the format before parsing. Earlier lines
give candidate names/weights. Cross-check weights sum to one and, when
needed, the total variance against
`sum_k w_k [sigma_k^2 + (m_k - m_avg)^2]`. The selected-fit plot band and
`m.jack` are different outputs.

## 2. Write Ecm_data.ini

Create a fresh `rho/spectrum/RUN_TAG` directory and copy only selected small
energy ensembles into `data/`, preserving native serialization and ordering.
Use one nonblank line per level:

```text
24 001 A1 0 ./data/mass.001_A1P_0.jack [[0.000964911]] || native WS; t0=10; source=/absolute/native/ord0
```

The number here illustrates syntax; read the actual lab total error from
the chosen extraction.

| Field or syntax | Meaning |
|---|---|
| First five fields | L, momentum string, irrep, level number, energy filename |
| `[[sigma]]` | Lab-frame **total error**, not variance or CM error |
| `|| text` | Provenance/comment |
| `(*)` | Deactivate this level for an omission test |
| `{{value}}` | Override the lab central value by translating its ensemble |

**User rule: never use `{{...}}`, including empty `{{}}`, without a definite,
unambiguous physical reason documented before use.** Normal workflows omit
the field. Remove empty markers when copying old inputs; do not populate or
retain an override for compatibility or fit improvement. Weighted shifting
happens in TWOPT before the GEVP and is not represented by this field. No
shift gap is added to the extracted rho-channel energy.

The installed parser concatenates `path_to_energy_level_files + filename`
literally. Use `./` with relative paths when running in the spectrum
directory, or `""` with absolute filenames. Do not prefix an absolute path.
Avoid blank lines and standalone prose comments: the local parser expects
at least five fields and has a restrictive comment-skip rule. Put comments
after `||`. Keys must be unique. `(*)` is recognized anywhere on the line,
so reserve that text for an intentional omission.

## 3. Run native CM conversion

From the new spectrum directory, using fresh filenames:

```bash
LF_BIN="${LF:-$HOME/software/spectroform/scattering_stack/install/scattering_devel/bin}"
set -o noclobber
"$LF_BIN/make_Ecm_data_file" Ecm_data.ini ./ 3.444 0.006 Ecm_data.xml \
  'Run provenance; exact method choices; full native model-average errors' \
  > make_Ecm.log 2>&1
lf_status=$?
printf '%s\n' "$lf_status" > make_Ecm.exit_status
test "$lf_status" -eq 0
```

The xi values above belong to the current 840 project. CLI:

```text
make_Ecm_data_file energy_level_list path_to_energy_level_files xi xi_err Ecm_output_file [metadata comments]
```

Record command, working directory, start/end time, binary hash and exit
status. Shell `noclobber` protects the log, not the XML written internally.
Do not run over existing outputs. A failed `test` needs explicit control
flow/error handling to stop a larger orchestration script. Inspect status
and XML before running the amplitude fit.

The converter transforms native ENSEM energies, constructs correlations
within each `V<L>` group and propagates marginal errors. It neither fits the
BW nor generates splines. See [covariance.md](covariance.md) for exact checks.

## 4. Configure the amplitude

Create `rho/amplitude/Breit_Wigner/RUN_TAG`. Prefer the current compatible
native ini/XMLs; edit only the intended choices. Included assets reproduce
the verified elastic rho convention:

- `BW.amp.ini.xml`: one `breit_wigner` partial wave with `twoJ=2`, `P=-1`,
  pion-pion channel, `twoS=0`, `ell=1`, `twoJ=2`.
- `BW.params.ini.xml`: free `m` and `g`; example starts 0.150 and 5.7.
  Input `<error>` sets the minimizer seed/step, not the result uncertainty.
  Native output names are `JP1-_m` and `JP1-_g`.
- `fit.ini.xml`: data/model/parameter/hadron/spline paths, search controls,
  native minimizer settings and output names. This is the bundled template
  name; preserve the project's existing fit-input filename when installing it.
  For the 840 BW workflow, use `fit_finite_volume_spectrum_BW.ini.xml`.

Replace the asset tokens `@ECM_DATA@`, `@AMPLITUDES@`, `@PARAMS@`, `@HADRONS@`,
`@SPLINES@` by actual absolute paths. XML-aware edits avoid escaping errors:

```python
import xml.etree.ElementTree as ET
x = ET.parse(template_path)
for field, path in paths.items():
    x.find(field).text = str(path)
ET.indent(x)
x.write(output_path, encoding="utf-8", xml_declaration=True)
```

`paths` maps the five elements `EcmData`, `Amplitudes`, `Params`, `Hadrons`,
`Splines` to existing files. Verify no unresolved tokens and save hashes.

| Control | Verified 840 example |
|---|---|
| ecm_min / ecm_max | 0.08 / 0.21 |
| ecm_ranges/elem | 0.09 0.19 |
| n_subdivs / effort / post_width | 100 / 2 / 1.e-5 |
| target_avg_chisq_per_level / max_sigma_per_level | 3.5 / 3.0 |
| search_only_near_levels / search_using_eigenvalues | false / false |
| auto_generate_ImiM | true |
| minuit_type / minuit_strategy | MnMigrad / 2 |
| set_minuit_precision / minos | false / false |
| chisq_evals_filename / output_filename | BW.chisqs.xml / BW.out.xml |

These inherited numerical/search controls are not universal physics choices.
`target_avg_chisq_per_level` is not a desired final chi-square to tune toward.
Inspect logs if root searches miss levels. `auto_generate_ImiM` concerns
amplitude singularity handling, not regeneration of the Lüscher splines.

Check existing spline coverage for L, momentum, irrep, partial waves,
mass/anisotropy inputs and energy domain. Do not silently exceed the supported
domain. An elastic BW used beyond its physical channel regime requires an
explicit model qualification; extra channels/partial waves are not added
automatically.

## 5. Run native derivative fitting

From the new amplitude directory:

```bash
export OMP_NUM_THREADS=8
export OPENBLAS_NUM_THREADS=1
LF_BIN="${LF:-$HOME/software/spectroform/scattering_stack/install/scattering_devel/bin}"
set -o noclobber
"$LF_BIN/fit_finite_volume_spectrum_with_derivatives" fit_finite_volume_spectrum_BW.ini.xml > fit.log 2>&1
lf_status=$?
printf '%s\n' "$lf_status" > fit.exit_status
test "$lf_status" -eq 0
```

Thread counts are the verified local example; adapt to actual resources.
Run one heavy native job at a time here. Monitor disk and long runs. Examine
a failed search/minimum and make a bounded, justified diagnostic change;
do not launch unbounded scans or spline rebuilding as a generic retry.

At each trial amplitude the code predicts finite-volume levels, compares
them with the measured correlated energies, and minimizes the residuals.
Keep `BW.out.xml`, `BW.chisqs.xml`, full log and command/exit records.

## 6. Validate

1. Both commands exit zero; XML parses; retained data and parameters are finite.
2. All requested keys and `nData` match. Native sorting differs from ini
   order: identify levels by `(V, d, irrep, level_num)`.
3. `FitSpectrumResult/Minimum/IsValid` is true. Read `minuitLog`, `nFreeParams`,
   `nDoF`, `nResetDataSV` and convergence diagnostics. For 15 levels and two
   free parameters with no reset modes, dof=13. Recheck native dof handling
   if covariance-mode treatment changes.
4. Reconstruct covariance from CM total errors and `CORR`: check symmetry,
   unit correlation diagonal, eigenvalues and reported mode resets. Do not
   diagonalize/shrink merely to improve the fit.
5. Extract parameters from `MinimumParams/GlobalParams/VALUES/elem` using
   `Key`, `Val/value`, `Val/error`. Use the parameter `CORR` for derived
   errors; input parameter steps are not output uncertainties.
6. For a residual audit, find the `BW.chisqs.xml` evaluation whose `vars`
   match the minimum in `ParamNames` order. Do not assume it is the last
   evaluation. Match predicted levels by full keys. With no reset modes,
   `r.T @ solve(C,r)` must reproduce native chi-square. Otherwise reproduce
   the exact native SVD handling.
7. For mixtures, compare retained within-source covariance blocks. For
   omissions, check the exact retained covariance submatrix. Verify protected
   original files remain unchanged for a diagnostic.

Use extra starts/stronger native minimization when convergence, level
assignment or competing minima remain unresolved. Keep spectrum and errors
fixed for such comparisons. Do not repeat converged checks without a reason.

## 7. Report

Give exact spectrum choices, chi-square/dof, native mass/coupling and error
convention, covariance/minimum checks, limitations and paths. Nominal p-values
are descriptive when total errors/covariance include model-average choices;
do not claim exact calibration.

The fitted BW `m` is not automatically a complex pole position. The installed
p-wave convention uses `Gamma(E)=g^2 k^3/(6 pi E^2)` with
`k=sqrt(E^2/4-m_pi^2)` for equal pions. A pole requires analytic continuation;
conversion to physical units requires the temporal lattice scale and its
uncertainty. Do not invent those from the BW fit.

Keep sensitivity, physical acceptance and production installation distinct.
Record substantial completed work in the project's current-analysis note.
