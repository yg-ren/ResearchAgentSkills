# Local 840 rho configuration and worked example

Verified on 2026-09-28. These are project-specific facts and retained cases,
not immutable defaults for future spectra. Read the current analysis note
and actual XML values before reusing a case.

## Paths and inputs

| Item | Current path/value |
|---|---|
| TWOPT executable directory | `$HOME/software/spectroform/install/twopt_variational/bin` |
| LF executable directory | `$HOME/software/spectroform/scattering_stack/install/scattering_devel/bin` |
| Spectroscopy workspace | `$HOME/dbs/840/rho/fits` |
| Spectrum root | `$HOME/dbs/840/rho/spectrum` |
| Amplitude root | `$HOME/dbs/840/rho/amplitude` |
| BW root | `$HOME/dbs/840/rho/amplitude/Breit_Wigner` |
| Hadrons XML | `$HOME/dbs/840/rho/amplitude/hadrons.xml` |
| Existing spline manifest | `$HOME/dbs/840/LuscherF/splines.data.xml` |
| Spatial/temporal extent | L=24, T=128 |
| CM/scattering anisotropy | xi=3.444, sigma_xi=0.006 |
| Hadrons file pion mass/error | 0.06906 / 0.00013 |
| Hadrons file kaon mass/error | 0.09698 / 0.00009 |
| Current matched ensemble size | 553 members |

The mass-error tags' presence does not imply that the standard BW run varied
those masses. Keep these inputs and existing splines fixed for this
investigation. The user explicitly rejects a pion-mass scan because spline
regeneration is costly. Do not substitute older TWOPT preprocessing values
for the agreed scattering kinematics.

Working state:

`$HOME/dbs/840/rho/fits/FINAL_SELECTION.md`

The former `reference_data` directory contained rough data, not a validated paper spectrum. It was deleted with other superseded spectrum copies at the user's request on 2026-09-28.

## Reproducible mixed-spectrum example

Spectrum directory:

`$HOME/dbs/840/rho/spectrum`

Amplitude directory:

`$HOME/dbs/840/rho/amplitude/Breit_Wigner`

Full manifest, analysis and validation:

`$HOME/dbs/840/rho/fits/fit_history/FINAL_CLEANUP_20260927/evidence/TRIMMING_ERROR_AUDIT_20260925/BW_MIXED_WS_20260927`

Its historical `plan.json` records source ensembles, total **lab** errors, hashes,
native binaries, environment and staged paths. Its `README.md` has the CM
table; do not copy CM errors from that table into the ini's lab-error field.
Current source locations are in `$HOME/dbs/840/rho/fits/FINAL_SPECTRUM_SELECTION.tsv`; historical test paths were retired during cleanup. The user requested installation of the ordinary and shifted operator bases under each irrep's `manual` and `ws_manual`. On 2026-09-28 the user requested keeping only this final mixed Ecm/BW dataset. It is now canonical in `rho/spectrum` and `rho/amplitude/Breit_Wigner`; old ordinary data, backups and the dated mixed duplicate were removed after native verification. Use `fit_finite_volume_spectrum_BW.ini.xml` in the BW directory. Its original filename was restored on 2026-09-29 without changing the fitted configuration or results; older run records may name `fit.ini.xml`. No centre override fields are used.

| Irrep | States | Method and t0 |
|---|---|---|
| 000_T1mP | 0 | Built-in WS, t0=10 |
| 001_A1P | 0,1 | Built-in WS, t0=10 |
| 002_A1P | 0,1 | Built-in WS, t0=10 |
| 011_A1P | 0,1 | Built-in WS, t0=10 |
| 111_A1P | 0,1 | Built-in WS, t0=10 |
| 001_E2P | 0 | Built-in WS, t0=10 |
| 002_E2P | 0 | Accepted ordinary, t0=9 |
| 111_E2P | 0 | Accepted ordinary, t0=9 |
| 011_B1P | 0,1 | Built-in WS, t0=10 |
| 011_B2P | 0 | Built-in WS, t0=10 |

This gives 13 shifted energies plus two ordinary energies, 15 total, with
full native model-average errors. **001_E2P stays shifted.** No energy from
the custom explicit-thermal fitting extension enters this mixture.

The built-in run used unmodified installed TWOPT, matrix `prep/weight_shift`,
original saved gaps and dt=3. Principal and Z multimodel averaging remained
enabled. Gap values were originally calculated using m_pi=0.06916 and
xi=3.457; they are fixed preprocessing choices and do not replace the LF
mass/anisotropy. At 002_E2P the native WS gap is zero, whereas the later
explicit-thermal model study used a different leading-pair gap. These are
distinct methods, not interchangeable outputs.

Existing detailed TWOPT evidence:

`$HOME/dbs/840/rho/fits/fit_history/FINAL_CLEANUP_20260927/evidence/TRIMMING_ERROR_AUDIT_20260925/INTERNAL_WS_ALL_20260927/README.md`

Both E2 t0=10 shifted averages were weakly identified; earlier shifted
t0=7–9 controls behaved better. This does not reject every shifted E2
extraction. The installed mixed spectrum retains the recorded extraction qualifications, especially
111_A1P nearby-t0 sensitivity. Ground-state plateau evidence remains a
requirement; BW chi-square does not resolve it.

### Reference results

| Input | chi2 / dof | a_t m_BW | g |
|---|---|---|---|
| Accepted ordinary | 28.030761 / 13 = 2.156212 | 0.149241388 +/- 0.000240834 | 5.616832 +/- 0.066020 |
| Explicit thermal t0=10 | 10.747900 / 13 = 0.826762 | 0.149428128 +/- 0.000335529 | 5.741686 +/- 0.147498 |
| Built-in WS, all t0=10, diagnostic | 5.285302 / 13 = 0.406562 | 0.149242056 +/- 0.000463884 | 5.351226 +/- 0.227248 |
| Mixed 13 WS + 2 ordinary | 9.434422 / 13 = 0.725725 | 0.149007235 +/- 0.000452442 | 5.406626 +/- 0.226523 |

All are native full nonlinear BW fits with two free parameters. The mixed
run had a valid minimum, no reset singular values, correlation condition
number 27.407, exactly retained within-source covariance blocks, and
independently reproduced chi-square. Errors shown are conditional native
Minuit errors. These numbers are reproduction references, not fit targets.

The included XML templates were also tested in a fresh temporary directory
using both native LF executables and a copied mixed-spectrum ini with all
empty curly markers removed. CM means, errors and covariance reproduced
exactly; the refit gave chi-square 9.43442185491285 with 13 dof, and its
mass/coupling/errors reproduced the retained result. Source inputs and
production outputs stayed unchanged.

Historical `Ecm_data.ini` files may contain empty `{{}}`. Under the user's
latest rule, remove empty markers from any newly prepared copy. Never use
that syntax without a definite, unambiguous, documented physical reason.
Do not rewrite old archived inputs merely to make their history conform.

## Disk and output conventions

The historical mixed-spectrum handoff used about 18.974 GB of tracked storage. The subsequent user-requested cleanup removed the trial trees and replaced all ten `manual`/`ws_manual` pairs; read `fit_history/FINAL_CLEANUP_20260927/README.md` for the current footprint.
Re-measure it; the remaining allowance is not a fresh 20 GB. After promotion, count the installed `manual`/`ws_manual` trees and retained history as well as `rho/spectrum`, `rho/amplitude` and any remaining task temporary data. The old audit directory no longer exists. Avoid
double-counting nested directories. Preserve raw correlators, selected
spectra, logs and splines.

Use named result directories under spectrum/amplitude and short manifests
under the analysis workspace. When displaying figures, open only the
requested comparison in a **new** VS Code window, with common axes and
irrep/state labels. Do not alter the user's working tabs.

Final canonical handoff and native verification: `$HOME/dbs/840/rho/fits/fit_history/FINAL_LF_20260928/README.md`. Only the mixed spectrum and BW data remain in the active spectrum/amplitude directories; historical numeric summaries are evidence, not alternate active datasets.

## Amplitude plot workspace and finite-volume spectrum (2026-11-07)

Current local (macOS) workspace: `$HOME/dbs/840/rho`. The
`$HOME/...` paths above refer to the Linux/WSL copy; substitute the
host prefix. The LF binaries used locally are in
`$HOME/software/spectroform/scattering_stack/install/scattering_devel/bin`.

`amplitude/plot/` now separates hand-edited inputs, native working files and
final products. The authoritative layout and commands are in
[plotting.md](plotting.md); the essentials are:

```text
amplitude/plot/
  plot.sh  poles.sh  plot_amplitudes.py  plot_poles.py  plot_fv_spectrum.py
  ini/
    plot_generic.Pwave.ini.xml
    poles_generic.ini.xml
    fv_spectrum_inputs/{nonint_scan.ini.xml,get_FV_E_vs_L.ini.xml}
  fit_amp/        # copied fits, amp_pipi_*.dat, discrete.data, lattice_points.txt,
                  # generated plot_generic_run, fv_spectrum_work/
  fit_out/        # amp/, poles/, fv_spectrum/
  history/        # poles_20260930/ (retired nested workflow)
```

- There is no `fit_list`. `plot.sh` and `poles.sh` discover fits from
  `../*/`: every sibling of `plot/` except `plot/` that contains at least one
  top-level `*.out.xml`. This selects `Breit_Wigner` and `K_matrix` and skips
  `../reference_amplitude`, whose fits live in subdirectories. Duplicate
  basenames are rejected.
- Only the two `ini/*_generic*.ini.xml` files are hand-edited templates. The
  `*_run*.ini.xml` files are generated by `sed` and stay next to the native
  call: `fit_amp/plot_generic_run.Pwave.ini.xml` and
  `fit_out/poles/poles_generic_run.ini.xml`.
- `amplitude/K_matrix/noninteraction/` is the K-matrix fit's `<NonInt>`
  source. It moved from `amplitude/noninteraction/` on 2026-11-07. The live
  fit ini uses `noninteraction/noninteracting_energies.levels.xml`. As-run
  outputs (`K_matrix/Kmat.out.xml`, `plot/fit_amp/Kmat.out.xml`, and
  `plot/fit_out/poles/poles_Kmat.out.xml`) still embed the old path and were
  not rewritten; no live consumer reads the path from them.
- `plot_fv_spectrum.py` builds the finite-volume spectrum from
  `spectrum/Ecm_data.xml` and `K_matrix/Kmat.out.xml`. It stages
  `ini/fv_spectrum_inputs/nonint_scan.ini.xml` and
  `ini/fv_spectrum_inputs/get_FV_E_vs_L.ini.xml`, runs
  `make_non_interacting` and `get_finite_volume_spectrum_for_E_vs_L` in
  `fit_amp/fv_spectrum_work/`, and writes
  `fit_out/fv_spectrum/fv_spectrum.{pdf,png}`. `--ncols N` selects the panel
  grid (default: 5 columns for at most 10 panels, 4 otherwise).
- `get_FV_E_vs_L.ini.xml` was copied from the reference analysis’s
  `spectrum_plot/model/` tree. Only the four dependency paths and the
  Ls/energy window were changed (Ls 20..28, ecm 0.10..0.21) to match the
  figure and keep the automatic singularity search bounded. The XML
  declaration must be the first line; a comment before it makes the native
  parser abort with exit -6.
- Reproducibility: `plot_amplitude` (`nbins=4000`) and `find_poles`
  (`n_cfgs=4000`) resample synthetic parameters without a fixed seed, so
  error bands and pole points change slightly from run to run. Central
  values and the cached FV levels are stable; the FV figure is
  byte-identical across reruns.
- Portability: the wrappers avoid `declare -A` (macOS bash 3.2) and
  `plot_poles.py` starts with `from __future__ import annotations` for
  Python 3.9.
