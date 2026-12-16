# Plot a validated spectrum fit

## Elastic P wave

Use a clean study directory containing `spectrum/Ecm_data.xml`, `amplitude/hadrons.xml` and validated fits under `amplitude/Breit_Wigner` and/or `amplitude/K_matrix`. Set `LF_TOOLS` to the skill's `scripts` directory and `LF` to the native executables. Copy the complete `plot` folder into the study once.

```sh
test ! -e amplitude/plot && cp -R "$LF_TOOLS/plot" amplitude/plot
cd amplitude/plot
bash plot.sh > curves.log 2>&1
```

The wrappers discover top-level `*.out.xml` files in sibling directories and reject duplicate basenames. Keep only intended P-wave fits there. They refresh derived outputs on each run. Inspect the energy range and sample count in `ini/plot_generic.Pwave.ini.xml`. The native `plot_amplitude` generates `fit_amp/amp_pipi_*.Pwave.dat`. Its bands propagate parameter covariance.

For measured phase points set `MPI` to the pion mass in temporal lattice units and `SPLINES` to your absolute spline-manifest path. Use the actual CM spectrum that went into the fit.

```sh
(
  cd fit_amp || exit 1
  "$LF/get_elastic_phase_shifts_ecm_data" ../../../spectrum/Ecm_data.xml \
    "$MPI" "$MPI" 0 1 2 1 "$SPLINES" > conversion.log 2>&1
)
python3 plot_amplitudes.py
```

The four integers encode `twoS, ell, twoJ, P1P2`. Here the product of intrinsic parities is +1 and the total parity is −1. The renderer expects the continuous phase in radians and `discrete.data` in degrees. It writes `fit_out/amp/phase_shift` and `fit_out/amp/k3cot_delta` as PNG and PDF. Check units, conventions, threshold and branch choice in your build. Horizontal and vertical errors are correlated.

If a pole analysis is physically justified, inspect the sheet and energy domain in `ini/poles_generic.ini.xml` before running the following.

```sh
bash poles.sh > poles.log 2>&1
python3 plot_poles.py
```

Inspect `fit_out/poles/pole_positions.pdf` and the native roots. The axes are `Re(a_t sqrt(s))` and `2 Im(a_t sqrt(s))`. Interpret a bare K-matrix parameter separately from the analytically continued pole.

## Finite-volume overlay

The supplied `plot_fv_spectrum.py` expects the P-wave K-matrix layout above, one measured volume, `pi` and `kaon` entries, and `../LuscherF/splines.data.xml` relative to the study root. Change the constants, anisotropy, masses and plot ranges as needed. Set consistent `xi` in the script and both controls under `ini/fv_spectrum_inputs/`. The supplied 3.5 is an example. Confirm that the spline files cover the requested volumes and irreps.

Run `python3 plot_fv_spectrum.py --ncols 4` from `amplitude/plot`. The script stages absolute paths for the native model call, caches native levels under `fit_amp/fv_spectrum_work/` and writes `fit_out/fv_spectrum/fv_spectrum.pdf` and a PNG. Cached results depend on all inputs. Use a new study or `--force` to regenerate the derived levels after changes.

## Joint S and D waves

For an isospin-two pion example, use `prepare_fit.py SD` with the same arguments as `Kmat` and a new output directory. The [amplitude](../assets/SD.amp.ini.xml) uses two `effective_range` waves. The [parameter template](../assets/SD.params.ini.xml) floats one `a` per wave with `r` fixed to zero. Replace all seeds and ranges as appropriate. Review the partial waves subduced into each irrep and any omitted-wave sensitivity. This example has no pole search.

After staging `amplitude/SD`, inspect its input files. The following uses the native fitter, the audit, then two native curve generators. Set `MPI` for this ensemble.

```sh
(
  set -e
  cd amplitude/SD
  "$LF/fit_finite_volume_spectrum_with_derivatives" \
    fit_finite_volume_spectrum_SD.ini.xml > fit.log 2>&1
  python3 "$LF_TOOLS/audit_fit.py" SD.out.xml SD.chisqs.xml \
    ../../spectrum/Ecm_data.xml > validation.json
  for wave in S D; do
    cp "$LF_TOOLS/../assets/plot_generic.${wave}wave.ini.xml" .
    "$LF/plot_amplitude" "plot_generic.${wave}wave.ini.xml" > "curve-$wave.log" 2>&1
  done
  python3 "$LF_TOOLS/render_sd.py" . --mpi "$MPI"
)
```

Adjust the plot templates in a working copy before using them with another energy range. The two panels display phase curves and parameter uncertainties. A mixed-irrep level constrains both waves, so plot measured energies on a spectrum figure. Any single-wave projection requires a branch choice and assumptions about the other wave.
