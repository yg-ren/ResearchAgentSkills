# TWOPT per-configuration matrix diagnostics

This tool reads the same `twopt.ini.xml` as TWOPT and reuses its correlator
reader, preprocessing, eigenvalue cuts, and GEVP implementation.  It does not
modify fit inputs or TWOPT output.

Set `GEVP_TOOLS` to the absolute path of `skills/gevp/scripts`. Build against a matching TWOPT source and build tree. The Makefile expects `src/`, `build/` and `install/` under `SPECTROFORM`. Set `SPECTROFORM_DEPS` when OpenMP, libxml2 and GMP are installed in a separate prefix. Use the same compiler and ABI as TWOPT. Adjust include paths or library names for other layouts.

```sh
make -C "$GEVP_TOOLS"/config_matrix_diagnostics SPECTROFORM=/path/to/spectroform
```

Run from the directory containing the XML (relative paths in the XML are
resolved from the current directory):

```sh
cd 000_A1mM/trim_correlated
"$GEVP_TOOLS"/config_matrix_diagnostics/config_matrix_diagnostics \
  twopt.ini.xml 11 diagnostics/t0_11 --controlled=cfg:0,op:1
python3 "$GEVP_TOOLS"/config_matrix_diagnostics/summarize.py diagnostics/t0_11
python3 "$GEVP_TOOLS"/config_matrix_diagnostics/plot_controlled_comparison.py \
  diagnostics/t0_11/controlled_comparison.csv
```

The program calls TWOPT's exact `full_prep`, then writes:

- `sample_matrix.csv`: eigensystem and conditioning of every jackknife matrix.
- `pseudo_matrix.csv`: diagnostics of per-configuration pseudo-values inferred
  from the delete-one jackknife samples.
- `matrix_elements.csv`: element-level sample and pseudo-value outlier scores.
- `time_summary.csv`: counts and quantiles by time.
- `gevp_samples.csv`: TWOPT-matched GEVP eigenvalues and adjacent-time overlaps.
- `operator_leave_one_out.csv`: the same key tests after dropping each operator.
- `summary.txt`: compact findings and important statistical interpretation.
- `configuration_ranking.csv` and `findings.txt`: focused postprocessed ranking
  and leave-one-operator comparison (created by `summarize.py`).
- `controlled_comparison.csv`: full-preprocessing comparisons using only the explicit zero-based indices after `--controlled=`. Here the first configuration and second operator are omitted in separate trials, each compared with the baseline. Omit the option for the usual uninterrupted dataset. The controlled-comparison plot requires this CSV.

Important: sample `k` is the estimate with configuration `k` omitted.  An
unusual jackknife sample therefore does not by itself prove configuration `k`
is bad.  `pseudo_matrix.csv` is the appropriate first view of configuration
level outliers.

## Multi-operator subset scan

`operator_subset_diagnostics` evaluates arbitrary retained-operator subsets
after loading and preprocessing the full matrix once.  Its manifest is TSV:

```text
id<TAB>keep_indices
baseline<TAB>0,1,2,3
drop_1_3<TAB>0,2
```

Use the compiled tools directory on PATH or call each program by absolute path. Run one batch with the following command.

```sh
operator_subset_diagnostics twopt.ini.xml manifest.tsv 8 15 10 metrics.csv
```

For a staged baseline/leave-one-out/leave-two-out workflow, first run:

```sh
python3 "$GEVP_TOOLS"/config_matrix_diagnostics/operator_subset_scan.py /absolute/path/to/source_basis --stage screen-loo \
  --manual-basis /absolute/path/to/manual_basis
python3 "$GEVP_TOOLS"/config_matrix_diagnostics/operator_subset_scan.py /absolute/path/to/source_basis --stage fit-loo \
  --manual-basis /absolute/path/to/manual_basis --jobs 1 --omp-threads 4
```

Only if the LOO comparison is inadequate, continue with `--stage screen-lto`
and `--stage fit-lto`.  Follow-up stages are `refs`, `tmax`, `config`,
`cutcheck`, and `report`.  The defaults inspect the full `Nt=40` through
timeslice 39, use `t=15..25` as the cusp window, and treat `t=26..39` as a
separate late-time diagnostic window.  Override these with `--plot-tmax`,
`--cusp-window`, and `--late-window`.

After explicit review of the computational cost and the
LOO/LTO result, optionally run all leave-three-out subsets with `--stage screen-l3`, then
fit only its ranked finalists with `--stage fit-l3`.  L3 is never entered
automatically.  The same matrix, cusp, full-time, fit-window, and Z-vector
acceptance tests still apply; a lower-dimensional hard pass is not sufficient.

TWOPT uses OpenMP internally. Start with one job and a bounded thread count.
The staged scanner is a ground-state study with example fit settings for
40 timeslices. Inspect `prepare_xml`, the fit endpoint, operator anchors,
and the shortlist before launching fits. It generates ordinary 1exp/2exp
averages with two choices of amplitude prior. Use a fresh `--output` per
analysis. Keep settings fixed across stages. Cached results use the directory
layout and counts, so a new dataset or selection must use a new directory.
The optional `--manual-basis` must be a subset of the source list.
