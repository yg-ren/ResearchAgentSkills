# Local 865 pipi.i2 (I=2) configuration and worked case

Current local (macOS) workspace: `$HOME/dbs/865/pipi.i2`. The LF
binaries are in
`$HOME/software/spectroform/scattering_stack/install/scattering_devel/bin`.

## Ensemble and channel

| Item | Value |
|---|---|
| Channel | I=2 pi-pi, S+D K-matrix (no resonance, no poles) |
| Spatial/temporal extent | L=48, T=128 |
| Anisotropy | xi=3.457, xi_err=0.00765000632259865 |
| Pion mass | 0.02841 (a_t) |
| Kaon mass | 0.07999 (a_t) |
| Configurations used in the fit | 209 |
| Noninteracting | pi:pi S0 and D2, Ls in a_s units |
| Elastic-window ceiling | 4 m_pi = 0.11364 (gray band above it) |

I=2 has no resonance, so do not add a pole search, `poles/`, `poles.sh` or
`plot_poles.py` to this workspace. The amplitude fit and the phase-shift
figure are the end products.

## 19-level spectrum and fit (2026-11-08)

The active spectrum is the published 18-level set plus the new 011_A2P state:

`$HOME/dbs/865/pipi.i2/spectrum/20261108_gevp209_19/Ecm_data.xml`

- 18 supported levels: all not-too-noisy levels with `n^2 <= 4`, including
  002 A1 state 0,1,2 and 002 B1 state 0.
- Plus `011 A2 0` from `fits/011_A2P/manual` (t0=11,
  E_cm=0.1086086 +/- 0.0006810).
- 19 levels total, 209 configurations, native full model-average errors,
  xi=3.457. The 18-level set has verified configuration IDs and order. The
  added 011 A2P EDB still needs an independent rebuild to verify its order.

K-matrix fit:

`$HOME/dbs/865/pipi.i2/amplitude/K_matrix/20261108_gevp209_19/Kmat.out.xml`

| Quantity | Value |
|---|---|
| IsValid | true |
| chisq / nData / nDoF | 18.8046 / 19 / 17 |
| chisq/dof | 18.80/(19-2) = 1.11 |
| JP0+_a | -4.4990 +/- 0.4825 |
| JP2+_a | -136312 +/- 61789 |

The D-wave scattering length is huge and weakly constrained (same in the
18-level fit: -165483 +/- 70778; 15-level: -112370 +/- 88648). Starting
Minuit from the default `a=-5, -100000` failed for the 19-level fit
(`IsValid=false`, `a_D` ran to -1.38e5). Starting from the 18-level best-fit
values converged immediately. Keep this initial-value choice in mind when
adding levels; it is a numerical scaling issue, not a bad dataset.

The 18-level comparison fit is `20261102_gevp209_supported18`
(chisq/dof=18.20/(18-2)=1.14). The 15-level candidate `20261102_gevp209`
(n^2<4 plus A2, chisq/dof=16.91/(15-2)=1.30) is retained in
`amplitude/plot/history/`.

## Plot workspace (840-style role split, no poles)

`$HOME/dbs/865/pipi.i2/amplitude/plot`:

```text
plot/
  plot.sh
  plot_amplitudes.py          # delegates to K_matrix/20261108_gevp209_19/plot_phase_shift.py --publish
  plot_fv_spectrum.py
  ini/
    plot_generic.Swave.ini.xml
    plot_generic.Dwave.ini.xml
    fv_spectrum_inputs/
      nonint_scan.ini.xml
      get_FV_E_vs_L.ini.xml
  fit_amp/
    amp_pipi_Kmat.Swave.dat
    amp_pipi_Kmat.Dwave.dat
    phase_points.csv
    lattice_points.txt
    phase_19/                 # native phase workspace (curves, points, fixed XML, checks)
    fv_spectrum_work/         # noninteracting table + model levels + logs
  fit_out/
    amp/phase_shift.{png,pdf}
    amp/provenance.json
    fv_spectrum/fv_spectrum.{png,pdf}
  history/                    # old 15/18-level run workspaces, tools, lattice, logs
```

The phase scripts live in the fit directory, unlike 840 where they live in
`plot/`; `plot_amplitudes.py` is the thin launcher. The 19-level
`K_matrix/20261108_gevp209_19/plot_phase_shift.py`, `render_phase_shift.py`
and `publish_phase_shift.py` were copied from `20261102_gevp209_supported18`
and patched to:

- write the native workspace to `plot/fit_amp/phase_19/`;
- read the templates from `plot/ini/`;
- copy `amp_pipi_Kmat.{S,D}wave.dat`, `phase_points.csv` and
  `lattice_points.txt` to `plot/fit_amp/`;
- write `phase_shift.{png,pdf}` and `provenance.json` to `plot/fit_out/amp/`;
- assert `fitted_levels == 19`;
- include `('0 1 1','A2')` in the `moving_D_pure` diagnostic group.

The phase figure shows only the joint S- and D-wave curves and native fit
covariance bands, with masses and anisotropy fixed. `phase_points.csv` retains
diagnostic projections. The finite-volume spectrum shows the measured energy
points. Both plots use `18.80/(19-2) = 1.11` for chi-square/dof.

Run the phase plot from `amplitude/plot`:

```bash
bash plot.sh                  # regenerate native curves/points and publish
bash plot.sh --reuse-native   # render and publish from cached native outputs
```

`plot.sh` defaults `LF` and `PIPI_PYTHON` (the matelem environment), then
runs `plot_amplitudes.py --publish`; the latter launches
`K_matrix/20261108_gevp209_19/plot_phase_shift.py`.

## Finite-volume spectrum

`plot_fv_spectrum.py` is adapted from the 840 script:

| Constant | 865 value |
|---|---|
| FIT_XML | `amplitude/K_matrix/20261108_gevp209_19/Kmat.out.xml` |
| ECM_XML | `spectrum/20261108_gevp209_19/Ecm_data.xml` |
| INPUTS | `ini/fv_spectrum_inputs/` |
| WORK | `fit_amp/fv_spectrum_work/` |
| OUTPUT | `fit_out/fv_spectrum/fv_spectrum.{pdf,png}` |
| SCAN_L | 44..52 |
| ecm | 0.05..0.12 |
| Native irreps | 12, including `110_A2` |
| Thresholds | Gray dotted 2 m_pi line. Dark red dashed 4 m_pi line with gray shading above. |

Use the current presentation style in `plot_fv_spectrum.py`. Draw the fit
curves as orange solid lines (2.0 pt, `#e07b00`), draw the free curves above
them as blue-green dashes (1.4 pt, `#1f7a8c`, `linestyle=(0, (4, 3))`), and
draw measured energies as black open circles with error bars on top. The
vertical coordinates are the calculated or measured energies.

The `[011] B2` panel shows the free `(1,3)` shell, where the pair labels are the
two pion momentum norms squared. The native free list also contains the
`(2,2)` label `pi_D2A2_110,1__pi_D2A2_110,1___1` at
`a_t E_cm = 0.10877092` for `L/a_s = 48`. Bose symmetrization puts that shell
in `A1` and `A2`. The plotting filter in `parse_nonint` removes that entry
from the `B2` panel across all volumes.
[Dudek, Edwards and Thomas, Table III](https://arxiv.org/pdf/1203.6041#page=5)

Usage:

```bash
cd $HOME/dbs/865/pipi.i2/amplitude/plot
python3 plot_fv_spectrum.py                 # default layout: 5 columns <=10 panels, 4 otherwise
python3 plot_fv_spectrum.py --ncols 4       # 12 panels -> 3x4
python3 plot_fv_spectrum.py --ncols 6       # 12 panels -> 2x6
python3 plot_fv_spectrum.py --force         # rerun the native nonint/model generation
```

The native model generation for 12 irreps x 9 volumes takes about 30-35
minutes because of the automatic Im(iM) singularity searches; the outputs are
cached in `fit_amp/fv_spectrum_work/`, and a plain rerun only re-renders.
`get_FV_E_vs_L.ini.xml` was copied from the reference analysis’s 840 tree; its XML
declaration must be the first line, otherwise the native parser aborts with
exit -6.
