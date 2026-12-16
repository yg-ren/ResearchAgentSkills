# Native pole-plus-constant K-matrix fit

Verified on 2026-09-29. Use the same
`$LF/fit_finite_volume_spectrum_with_derivatives` executable as the BW fit.
Change the declared amplitude/parameter configuration, not the spectrum or
its errors, for an amplitude comparison. Reuse verified `Ecm_data.xml` and
existing hadron/spline inputs; use the main workflow when new CM data are
actually needed.

## Working files and model

The current directory is `$HOME/dbs/840/rho/amplitude/K_matrix`.
Preserve these established names:

| File | Purpose |
|---|---|
| `Kmat.amp.ini.xml` | Amplitude model and fixed controls |
| `Kmat.params.ini.xml` | Initial values and minimizer steps |
| `fit_finite_volume_spectrum_Kmat.ini.xml` | Data paths, search and minimization controls |
| `Kmat.out.xml` | Native minimum, parameter errors and embedded inputs |
| `Kmat.chisqs.xml` | Trial evaluations and predicted spectra |

The verified amplitude has `twoJ=2`, `P=-1`, model
`kmatrix_poles_poly_fast`, and one channel:

```xml
<annotation>pi:pi/1^P_1</annotation>
<hadron1>pi</hadron1>
<hadron2>pi</hadron2>
<twoS>0</twoS>
<ell>1</ell>
<twoJ>2</twoJ>
```

Within its `fixed_params`, the tested choices are:

```xml
<n_poles>1</n_poles>
<poly_order>0</poly_order>
<chew_man>true</chew_man>
<chew_man_sub_point>pole0</chew_man_sub_point>
```

This is a pole plus a constant polynomial background with the installed
Chew-Mandelstam convention. Copy the full existing XML structure, including
the `Channels/elem` nesting. Do not infer new normalization or subtraction
settings from a schematic K-matrix formula. The retained `s_norm` line is
commented out, not an active setting.

Under `Params/PartialWaveParams/elem` with the same `twoJ/P`, the tested
three free parameters and seeds are:

| Exact input parameter name | Initial value | Input `error` (step) |
|---|---:|---:|
| `m_pole0` | 0.134 | 0.01 |
| `g_pi:pi/1^P_1_pole0` | 0.45 | 0.1 |
| `gamma_pi:pi/1^P_1\|pi:pi/1^P_1_order0` | 0.1 | 0.01 |

The backslash above escapes a Markdown table separator; the XML parameter
name contains a literal `|`, with no backslash. Native output keys prefix
these names with `JP1-_`. Input `error` values are minimizer steps, not
measured uncertainties. The K-matrix coupling and bare pole parameter are
not automatically the BW coupling and physical resonance pole.

## Fit configuration and run

Resolve paths relative to the actual working directory. Current values:

```xml
<EcmData>../../spectrum/Ecm_data.xml</EcmData>
<Amplitudes>Kmat.amp.ini.xml</Amplitudes>
<Params>Kmat.params.ini.xml</Params>
<Hadrons>../hadrons.xml</Hadrons>
<Splines>../../../LuscherF/splines.data.xml</Splines>
<NonInt>../noninteraction/noninteracting_energies.levels.xml</NonInt>
```

Create/check the last file using [the noninteracting workflow](noninteracting.md).
The generated `.data.xml` and the fitter-compatible `.levels.xml` have
different root layouts in the verified build.

Retain these tested local search choices when reproducing the run:

| Control | Value |
|---|---|
| `ecm_min`, `ecm_max` | 0.08, 0.21 |
| `ecm_ranges/elem` | `0.09 0.19` |
| `n_subdivs`, `effort`, `post_width` | 100, 2, 1e-5 |
| `target_avg_chisq_per_level`, `max_sigma_per_level` | 5.0, 5.0 |
| `search_using_eigenvalues` | true |
| `search_only_near_levels`, `deeply_bound_state_search` | false, false |
| `flavour_matching`, `auto_generate_ImiM` | false, true |
| `verbosity`, `verbose` | 3, false |
| `minuit_type`, `minuit_strategy` | MnMigrad, 2 |
| `set_minuit_precision`, `minos` | false, false |

These are reproduction settings, not universal requirements. Search-control
chi-square thresholds are not targets for the final physical fit. Do not
silently switch off eigenvalue searching or change seeds to fix an XML
reader error.

From the K-matrix directory, the native command is:

```bash
"$LF/fit_finite_volume_spectrum_with_derivatives" \
  fit_finite_volume_spectrum_Kmat.ini.xml
```

Capture stdout/stderr and exit status. The verification used
`OMP_NUM_THREADS=4`, `OPENBLAS_NUM_THREADS=1` and completed in about 36 s.
For diagnostics, copy the ini to a fresh run directory, resolve input paths
to their absolute targets, and keep the same local output names there.
Check for existing `Kmat.out.xml`/`Kmat.chisqs.xml` before running: protecting
a shell log does not protect files written by the executable. Preserve
filenames and do not promote a diagnostic over the accepted BW result.

## Validation, known logging defect and reference result

Require exit zero, `Minimum/IsValid=true`, correct retained levels, free
parameter count, `nDoF`, covariance-mode treatment and finite parameters.
Use the main workflow's keyed residual check against the same CM covariance.

With eigenvalue searching, native warning strings can contain ANSI terminal
colour sequences. In the verified run these appeared inside `warnings` in
`Kmat.chisqs.xml`, making that raw diagnostic file invalid XML. The main
`Kmat.out.xml` remained valid. Preserve the original diagnostic; strip only
the verified escape sequences in memory or a separately identified parsed
copy before residual checks:

```python
from pathlib import Path
import re
import xml.etree.ElementTree as ET

raw = Path("Kmat.chisqs.xml").read_text()
clean = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", raw)
evaluations = ET.fromstring(clean)
```

If parsing still fails, investigate the remaining defect; do not delete
arbitrary XML text or silently repair numerical fields. Find the evaluation
matching the minimum using `ParamNames` and `vars`, not simply the last
evaluation. The verified correlated residual reproduced native chi-square
to about `2e-12` after this in-memory parsing adjustment.

The completed local test used the existing 15-level mixed spectrum with its
full native model-average errors. It did **not** apply the reference-free
basis/t0 outer average described in [the covariance reference](covariance.md).

| Quantity | Verified result |
|---|---:|
| Chi-square / dof | 8.57313541763976 / 12 = 0.71442795147 |
| Data / free parameters / reset covariance modes | 15 / 3 / 0 |
| `m_pole0` | 0.14881667204 +/- 0.00049745057 |
| `g_pi:pi/1^P_1_pole0` | 0.45008527004 +/- 0.02351816454 |
| Constant `gamma` | 3.70824962761 +/- 3.40657705422 |
| Nominal upper-tail p-value | 0.7388928188 |

Parameter errors are conditional native Minuit errors. Compute a nominal
goodness-of-fit p-value with `scipy.stats.chi2.sf(chisq, nDoF)`, not the CDF;
use the saved native dof. It describes agreement under the assumed
covariance, not the probability the model is true or proof of a complete
systematic-error budget. A lower raw chi-square after adding a parameter
does not alone establish that the K-matrix is preferred to BW.

Evidence is under
`$HOME/dbs/840/rho/fits/fit_history/KMAT_INPUT_CHECK_20260929`:
`original_format/fit.log` records the reproduced abort;
`compatible_format/Kmat.out.xml` and `run.json` record the completed fit;
`verification.json` records the independent residual check;
`installation.json` records the compatibility copy and the single `NonInt`
path change. These numbers are reproducibility checks, not tuning targets.
