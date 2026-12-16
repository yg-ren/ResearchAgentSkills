# GEVP commands

From the repository root set `export GEVP_TOOLS="$PWD/skills/gevp/scripts"`. The Python plots need NumPy and Matplotlib. Native work also needs `TWOPT` pointing to the executable directory. Use trusted inputs and a fresh study directory. Substitute actual times, paths and state numbers for the examples below.

## Review existing output

```sh
cd /path/to/basis
mkdir -p plot
python3 "$GEVP_TOOLS/summarize_twopt_case.py" . --state 0 --output plot/state0.md
python3 "$GEVP_TOOLS/scan/plot_t0_scan.py" --basis-dir . --state 0 \
  --t0-range 8 12 --reference-t0 10 --output plot/energy_t0
python3 "$GEVP_TOOLS/plot/plot_prin_corr_t0_overlay.py" 0 8 12 --basis-dir . \
  --xmax 39 --cusp-window 15:25 --late-window 26:39 --output plot/overlay.pdf --no-open
python3 "$GEVP_TOOLS/plot/plot_eff_mass.py" pdf 10 0 --out plot/meff.pdf --csv plot/meff.csv
"$TWOPT/plot_prin_corr.pl" 10 0 pdf
```

The overlay takes two **inclusive endpoints**. It reads `SUMMARY_GNU_DATA` and `summary.ini.gnu`. If it warns about an unordered fallback, inspect `out/fit_logs/matching.log` and Z vectors before assigning a state. The scan plot requires ordered directories. Check the serialization of `pc.jack` before choosing an effective-mass error method. For matching native GNU recipes, `perl "$GEVP_TOOLS/plot/plot_prin_corr_common_ylim.pl" 0 8 9 10` writes extra summary files inside the level directories and needs gnuplot.

## Scan fit windows

For a fixed basis and `t0`, make `windows.csv` with explicit paths relative to the CSV. Each directory must contain `m.vars`.

```csv
allowed_tmin,level_dir
3,run3/out/t0_10/prin_corrs/ord0
4,run4/out/t0_10/prin_corrs/ord0
5,run5/out/t0_10/prin_corrs/ord0
```

```sh
python3 "$GEVP_TOOLS/scan/plot_tmin_scan.py" --manifest windows.csv \
  --reference-tmin 4 --t0 10 --output plot/energy_tmin
```

For a reference-time manifest use `t0,level_dir,rank` with `plot_t0_scan.py --manifest` and `--reference-t0`. The rank is optional. The reference band and the state-matching anchor `t0_ref` serve different purposes. The selected fit can start later than the allowed minimum.

Both plots also accept `--csv` with the first column `t0` or `allowed_tmin` followed by `selected_mass,selected_error,averaged_mass,stat_error,total_error,weight2`. Supply `weight2` as a fraction. Include `rank` in a reference-time scan to show rank changes. The tools write CSV, PDF and PNG files and may replace previous derived files with the same stem.

## Matrix diagnostics and scans

See the [build and batch instructions](../scripts/config_matrix_diagnostics/README.md) for the two C++ diagnostics. They link to your existing TWOPT build. Run the following from a basis with resolvable input paths.

```sh
diag="$GEVP_TOOLS/config_matrix_diagnostics"
"$diag/config_matrix_diagnostics" twopt.ini.xml 10 checks/t0_10
python3 "$diag/summarize.py" checks/t0_10 --times 16,17
python3 "$diag/operator_subset_scan.py" . --stage screen-loo --output checks/subsets \
  --t0-min 8 --t0-max 15 --t0-ref 10 --plot-tmax 39
```

Review `subset_ranking.csv`, `operator_map.csv` and `finalists_loo.csv` alongside target-state Z overlaps. Protect unique operators before fitting. Only use `--stage fit-loo` when the shortlist and XML choices are appropriate. Keep the same options and output directory between stages. Count-based caching cannot detect changed source inputs. Treat the ranking as a diagnostic. A different state may become the smoothest branch after a deletion.

For the separate parameter study, read `BASE`, the time grid, and `write_config` in [twopt_parameter_scan.py](../scripts/scan/twopt_parameter_scan.py) before running `python3 "$GEVP_TOOLS/scan/twopt_parameter_scan.py" . --stage pilot`. This starts real native jobs. The example targets an ordinary ground-state scan with `t0=8..15` and a fit endpoint of 30. Adjust it to your time extent. Keep the full model suite enabled and check run statuses, logs, candidate support and matching before interpreting the rankings.

## Shifted correlators and operator weights

```sh
python3 "$GEVP_TOOLS/plot/compare_ws_plots.py" 10 IRREP/manual --ws IRREP/ws_manual --states 0,1
python3 "$GEVP_TOOLS/trimop/non_int_E_diff.py" spectrum.ini.xml orthog.list
```

Run the comparison from the parent of `IRREP`. Verify sample identities first. The second command estimates the absolute free-energy gap for the lowest parsed pair from `Masses`, `L` and `xi`. Check the particle names and momentum convention. It makes no change to preprocessing.

Use the [weight guide](operator-weights.md) for `get_weights`, orthogonality plots and coefficient export. The Perl plotting scripts need gnuplot. The multipage scan uses Ghostscript. Use `perl "$GEVP_TOOLS/weights/plot_normalized_weight_matrix.pl" 12 13 2` in a basis with two extracted states for a matrix at `t0=12, tZ=13`.
