# Local GEVP Tool Layout

## Contents

1. Root and discovery
2. Running TWOPT and renewing its log
3. Matrix diagnostics
4. Plotting
5. Scanning
6. Operator-basis preparation
7. Resource and disk discipline
8. Production handoff in the rho workspace

## 1. Root and Discovery

Use the current categorized tree:

```bash
: "${GEVP_TOOLS:?Set GEVP_TOOLS to the absolute path of skills/gevp/scripts}"
find "${GEVP_TOOLS}" -maxdepth 2 -type f
```

The top-level groups are:

```text
config_matrix_diagnostics/  per-sample matrix and GEVP diagnostics
plot/                       principal-correlator and effective-mass plots
scan/                       cross-t0, cross-basis, and parameter scans
trimop/                     operator-basis preparation scripts
weights/                    normalization scans and projected-weight export
```

Resolve tools from this tree before running them. Do not assume Python, Perl, or shell utilities are stored directly in `$GEVP_TOOLS`.

For native `get_weights`, `weights/plot_weight_orthogonality_scan.pl`, and
`weights/extract_all_v_coeffs_xml_twopt.pl`, follow the
[operator-weight selection guide](operator-weights.md). It explains the
normalization convention, common axes, unfiltered error-bar review, and export
checks, with preserved numerical examples.

## 2. Running TWOPT and Renewing Its Log

Run TWOPT from the basis directory that owns `twopt.ini.xml` and
`orthog.list`. Before rerunning, record useful information from the previous
run and its exact parameters in `IRREP/fit_history/`, following
[workspace retention](workspace.md). Capture combined stdout/stderr in one
file named `log`, overwriting it for the new run:

```bash
twopt_bin="${TWOPT:-${HOME}/software/spectroform/install/twopt_variational/bin}/twopt"
(
  set +e
  printf '# command: %s twopt.ini.xml\n' "$twopt_bin"
  printf '# started: %s\n' "$(date --iso-8601=seconds)"
  "$twopt_bin" twopt.ini.xml
  twopt_status=$?
  printf '# finished: %s\n' "$(date --iso-8601=seconds)"
  printf '# exit_code: %d\n' "$twopt_status"
  exit "$twopt_status"
) > log 2>&1
```

The subshell returns the real TWOPT exit status, including on failure. If
using `tee` instead, capture `PIPESTATUS[0]` immediately. Always check the exit
status, expected outputs, and warnings. Mode/rank and matching details are
especially useful when a plateau is noisy, drifting, or unstable. Once the
fit is stable, retain the latest `log` and the useful conclusions in
`fit_history`; do not accumulate routine console-log versions.

Scripts that invoke TWOPT must provide the same guarantees even if they use a
language-level subprocess API: captured stdout/stderr, the exact command,
timestamps, and the executable's exit status. If an existing toolkit writes
`twopt.log`, preserve its useful contents and normalize the active console
filename to `log`; do not rewrite historical snapshots or native logs under
`out/`. Do not modify toolkit code merely to change this filename.

## 3. Matrix Diagnostics

Build when the TWOPT libraries or diagnostic source have changed:

```bash
make -C "${GEVP_TOOLS}/config_matrix_diagnostics"
```

Run from the basis directory containing `twopt.ini.xml` so relative input paths resolve:

```bash
"${GEVP_TOOLS}/config_matrix_diagnostics/config_matrix_diagnostics" \
  twopt.ini.xml 11 diagnostics/t0_11 --controlled=cfg:0,op:1

python3 "${GEVP_TOOLS}/config_matrix_diagnostics/summarize.py" \
  diagnostics/t0_11

python3 "${GEVP_TOOLS}/config_matrix_diagnostics/plot_controlled_comparison.py" \
  diagnostics/t0_11/controlled_comparison.csv
```

Interpret delete-one jackknife samples and pseudo-values as described in the tool's own `README.md`. Do not equate one unusual omitted-sample estimate with one proven bad configuration.

When leave-one-operator-out is non-unique or the weak direction rotates with
time, use the staged scanner from the already defensible parent basis.  Screen
LOO first and run LTO only when LOO does not meet the acceptance criteria:

```bash
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage screen-loo \
  --t0-min 8 --t0-max 15 --t0-ref 10 \
  --plot-tmax 39 --cusp-window 15:25 --late-window 26:39

python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage fit-loo --jobs 1 --omp-threads 8
```

If the LOO report justifies Stage 2, continue with:

```bash
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage screen-lto

python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage fit-lto --jobs 1 --omp-threads 8

python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage refs
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage tmax
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage config
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage cutcheck
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage report
```

Do not enter L3 automatically.  If the user explicitly requests it after the
LTO result is reviewed, enumerate the full leave-three-out stage and fit only
the ranked finalists:

```bash
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage screen-l3
python3 "${GEVP_TOOLS}/config_matrix_diagnostics/operator_subset_scan.py" \
  /absolute/path/to/basis --stage fit-l3 --jobs 1 --omp-threads 8
```

The scanner supports arbitrary operator counts and writes full-timeslice
diagnostics through `--plot-tmax`.  It separates hard GEVP failures, cusp-window
warnings, and late-time warnings.  Existing fit directories containing `out/`
are skipped.  On the current workstation, run only one heavy TWOPT or raw
matrix-diagnostic process at a time and start with a bounded OpenMP cap such as
eight threads.  Lower the cap if memory pressure, swapping, or desktop
responsiveness deteriorates; do not infer that more concurrent candidates are
safe merely because they are independent.

The scanner identifies the smooth ground branch separately at each `t0`; do
not assume the physical ground state is always `unord0`. Do not escalate to
L3, beam search, or add-back merely because every LOO/LTO candidate fails.
Preserve the best control unless the user explicitly expands the scope. A
hard-pass L3 basis must still survive model, window, cross-`t0`, Z-vector, and
full-time checks.

## 4. Plotting

For the required four-plot review set and the current new-window Remote CLI
handoff, follow [Showing Plots to This User](../SKILL.md#showing-plots-to-this-user).
The `code` examples below mean that Remote CLI when using VS Code server.
Generate the whole set before opening one comparison window.

Run plotting tools from the basis directory containing `out/t0_*`:

```bash
python3 "${GEVP_TOOLS}/plot/plot_eff_mass.py" pdf 12 0

perl "${GEVP_TOOLS}/plot/plot_prin_corr_common_ylim.pl" \
  0 9 10 11 12 13 14 15

python3 "${GEVP_TOOLS}/plot/plot_prin_corr_t0_overlay.py" \
  0 9 15 --xmax 39 \
  --cusp-window 15:25 --late-window 26:39 \
  --output level0-t0-overlay.pdf
```

After an irrep decision, generate the required production overlays from the
selected basis directory for every accepted state in the declared energy
window.  For example, for states 0 and 1 with an analyzed range `t0=8..15`:

```bash
for state in 0 1; do
  python3 "${GEVP_TOOLS}/plot/plot_prin_corr_t0_overlay.py" \
    "$state" 8 15 \
    --basis-dir . \
    --output "plot/prin_corr_level${state}_t0_overlay.pdf" \
    --xmax 39 --no-open
done
```

This writes both `prin_corr_levelSTATE_t0_overlay.pdf` and the required
`prin_corr_levelSTATE_t0_overlay.png`.  Derive the `t0` range from the
installed XML/analysis rather than copying `8..15` blindly.  Inspect
`out/fit_logs/matching.log` first: a fallback from `ordSTATE` to `unordSTATE`
is a warning that requires a physical-state identity check, not a successful
handoff by itself.

At the `fits` root, maintain
`elastic_region_irrep_state_best_t0.txt` with the header and column order
`irrep_name state best_t0`.  Verify that every listed row has its required PNG
under the selected basis's `plot/` directory.

Use `plot_eff_mass.py qt T0 STATE` for an interactive view. The overlay script opens its PDF unless `--no-open` is supplied. Inspect `matching.log` before accepting its `unordN` fallback as the intended physical state.

The local `$TWOPT/plot_prin_corr.pl` wrapper uses a common displayed scaling
for ordinary and periodic fits:

```text
lambda(t) / exp[-m(t-t0)]
```

For periodic outputs it writes the plotting-only transformation to
`summary.fit_names.ini.gnu`; it does not rewrite `SUMMARY_GNU_DATA` or refit.
Use this common convention for visual ordinary/periodic comparisons, and use
the selected fit name to restrict interpretation to the actual active window.

## 5. Scanning

Run cross-basis or single-basis comparison from the directory whose immediate subdirectories are the bases to compare:

```bash
python3 "${GEVP_TOOLS}/scan/base_comp.py" \
  T0_MIN T0_MAX NLEVEL SIG_CLUSTER MAX_REL_ERR RECON_LIMIT BASIS_LIST
```

For example:

```bash
python3 "${GEVP_TOOLS}/scan/base_comp.py" \
  8 15 1 10 0.1 1e16 only_one/
```

Treat `1e16` as one argument on the same command line. Run `base_comp.py` from the comparison parent. It stops if `plots/` already exists.

Run the non-overwriting parameter scanner from anywhere:

```bash
python3 "${GEVP_TOOLS}/scan/twopt_parameter_scan.py" \
  /absolute/path/to/basis --stage pilot
```

Use `--stage stage1`, `stage2`, or `all` only after checking the pilot estimate. Existing variant directories containing `out/` are skipped by design.

### tmin sensitivity plot

`scan/plot_tmin_scan.py` reproduces the two-panel format accepted in the
865 kaon `000_A1m` review: model-average total/statistical errors and selected
fit errors above, two-exponential model weight below. It reads results only;
it does not run fits, change their inputs, clean directories, or open viewers.
Dependencies: Python 3, NumPy, and Matplotlib.

From a scan's evidence directory, plot an existing table:

```bash
: "${GEVP_TOOLS:?Set GEVP_TOOLS to the absolute path of skills/gevp/scripts}"
python3 "${GEVP_TOOLS}/scan/plot_tmin_scan.py" \
  --csv mass_vs_allowed_tmin.csv \
  --reference-tmin 5 --reference-label "Allowed tmin 5" --t0 9 \
  --title 'Kaon $000\_A_{1}^{-}$: minimum fit-time sensitivity at $t_0=9$' \
  --ylabel '$a_t m_K$' --output mass_vs_tmin
code --new-window mass_vs_tmin.png
```

This exact table is retained in
`$HOME/dbs/865/kaon/fits/000_A1m/fit_history/tmin_scan_20261003/`.
It also has `plot_manifest.csv` for regeneration directly from the native
fit records. These archived data include allowed-`tmin=1` runs from before the
[user's minimum-fit-time rule](twopt-specific.md#minimum-fit-time-policy).
Keep them as historical evidence; do not run new fits at 1. The examples here
use the existing `tmin=5` control as the reference and label it accordingly;
they do not relabel that control as the original production result. Adapt the
title, mass/energy label, and reference row for other channels. `--t0` affects
the default title only; it does not select data.

The required CSV columns are:

| Column | Meaning |
|---|---|
| `allowed_tmin` | Earliest time allowed by the XML search, a unique integer |
| `selected_mass` | Native selected-fit mass |
| `selected_error` | Selected-fit statistical error |
| `averaged_mass` | Native ensemble model-average mass |
| `stat_error` | Statistical component of its uncertainty |
| `total_error` | Native total model-average error, including model spread |
| `weight2` | Sum of retained two-exponential weights, a fraction from 0 to 1 |

Additional columns such as `selected_fit`, `source`, and `attempted2` are
preserved in the output table. Do not substitute the spread of the written
`m.model_avg.jack` samples for the reported native total uncertainty.

Alternatively, let the tool extract those quantities from native `m.vars`.
Create a CSV manifest with explicit ordered-level directories. For example,
relative to the kaon scan directory above:

```csv
allowed_tmin,level_dir
5,tmin_05/t0_9/ord0
8,tmin_08/t0_9/ord0
12,../late12/t0_9/ord0
```

```bash
python3 "${GEVP_TOOLS}/scan/plot_tmin_scan.py" \
  --manifest plot_manifest.csv --reference-tmin 5 --reference-label "Allowed tmin 5" --t0 9 \
  --ylabel '$a_t m_K$' --output mass_vs_tmin_from_native
```

Manifest paths resolve relative to the manifest, not the shell's working
directory. They may point to a retained basis or compact archived fit records.
Check `matching.log` before selecting an ordered physical state; the tool
never silently falls back from `ordN` to `unordN`. In this TWOPT format the
first `-1` row of `m.vars` supplies the statistical error, and the second
supplies the total error. The parser requires both and checks the candidate
weight sum. When `full_log` is available, it records attempted-family counts
and warns if no two-exponential candidate was attempted.

`--reference-tmin` explicitly chooses the row used for the shaded reference
band; it is not the selected fit's actual start. The legend prefix defaults
to `Production`; use `--reference-label` for a different reference role.
`--output STEM` writes `STEM.pdf` (vector), `STEM.png` (300 dpi), and
`STEM.csv` (the plotted table, sorted by allowed `tmin`). It replaces those
derived outputs on rerun, but refuses to overwrite its input CSV. Use
`--dpi 600` for a sharper PNG and `--ylim LOW HIGH` for common comparison axes.
Inspect full error bars before choosing limits. The command never opens a
viewer; use `code --new-window` as shown above.

For new fit scans, exclude `tmin=1` from the allowed search minima.
For a controlled scan, keep the basis, preprocessing, ensemble, physical
state, `t0`, endpoint policy, and model suite comparable. Record the selected
window separately: an XML minimum of 5 can still select `tmin=14`. Keep native
multimodel averaging enabled. A zero two-exponential weight may mean rejected
fits or an unattempted family; inspect the search counts and `full_log` before
interpreting a smaller error as greater precision. See the
[candidate-search caveat](twopt-specific.md#candidate-availability-and-t0-selection).
This figure is an analysis visualization of native results, not the original
TWOPT principal-correlator summary plot.

### t0 sensitivity plot

`scan/plot_t0_scan.py` saves the user's accepted `t0` presentation: selected
and model-averaged masses with distinct statistical/total errors above,
two-exponential weight below, and shaded regions where the retained rank
differs from the reference row. It reads existing results only. It does not
run fits, change XML, select a production result, clean directories, or open
a viewer. Dependencies: Python 3, NumPy, Matplotlib, and the sibling
`plot_tmin_scan.py` native-output parser.

For one completed native basis:

```bash
: "${GEVP_TOOLS:?Set GEVP_TOOLS to the absolute path of skills/gevp/scripts}"
python3 "${GEVP_TOOLS}/scan/plot_t0_scan.py" \
  --basis-dir /absolute/path/to/basis --state 0 --t0-range 3 15 \
  --reference-t0 9 --ylabel '$a_t m_K$' --output mass_vs_t0
code --new-window mass_vs_t0.png
```

`--state` selects `ordN` (default 0). `--t0-range MIN MAX` requires every
requested point; omitting it discovers the available `out/t0_*` directories.
Missing ordered directories cause an error; there is no `unordN` fallback.
For standard native layouts, the tool checks the mapping in `matching.log`
against the ordered symlink, records the local level and matching anchor,
and obtains retained rank from the per-`t0` log. It never estimates rank by
counting directories in a compact archive. A missing matching log produces
a warning; check state identity separately using the retained matching/Z
evidence. These checks do not establish a good plateau or a safe matrix.

For results split between production and retained diagnostic runs, use a
CSV manifest with `t0,level_dir` and optional `rank`. Paths resolve relative
to the manifest, independently of the shell's working directory. For example,
from the historical kaon extension directory:

```csv
t0,level_dir,rank
9,../../manual/out/t0_9/prin_corrs/ord0,18
13,native/out/t0_13/prin_corrs/ord0,18
14,native/out/t0_14/prin_corrs/ord0,17
15,native/out/t0_15/prin_corrs/ord0,16
```

The full 13-point manifest and original data are retained in
`$HOME/dbs/865/kaon/fits/000_A1m/fit_history/t0_extension_20261003/`.
From that directory, reproduce the historical comparison with:

```bash
python3 "${GEVP_TOOLS}/scan/plot_t0_scan.py" \
  --manifest plot_manifest.csv --reference-t0 9 \
  --reference-label Historical \
  --title 'Historical kaon $000\_A_1^-$: GEVP $t_0$ scan through 15' \
  --ylabel '$a_t m_K$' --output mass_vs_t0_replot
```

These archived fits used XML `tmin=1` in both principal and Z fitting before
the user's minimum-fit-time rule. Replot them as historical evidence; do not
copy that minimum into a new fit. The native reader records available XML
search minima and warns about values below 2. **New principal and Z scans
must use `tmin >= 2`**, with native multimodel averaging enabled. To generate
new scan data, follow the matrix/GEVP screening and native-run workflow in
Sections 2–3; this plotting command never launches TWOPT.

A saved CSV is also supported:

```bash
python3 "${GEVP_TOOLS}/scan/plot_t0_scan.py" \
  --csv mass_vs_t0.csv --reference-t0 9 --matching-t0-ref 8 \
  --reference-label Historical --output mass_vs_t0_from_csv
```

Required CSV columns are `t0`, `selected_mass`, `selected_error`,
`averaged_mass`, `stat_error`, `total_error`, and `weight2`. The meanings are
the same as the [tmin plot columns](#tmin-sensitivity-plot), with unique GEVP
times replacing allowed fit minima. `weight2` is a fraction, not a percent.
Optional `rank` enables shading relative to the rank at `--reference-t0`;
without it, unknown ranks are not shaded. The tool warns about incomplete
rank metadata. Additional columns are preserved, including existing paired
shifts; this tool does not calculate paired errors or infer sample alignment.
The native reader separates the two `-1` rows of `m.vars` into statistical
and total uncertainty and records attempted-family counts from `full_log`.

`--reference-t0` chooses the mass reference band. It is distinct from
`--matching-t0-ref`, which labels the native state-matching anchor. The latter
is inferred from available native metadata; an explicit conflicting value
is rejected. Neither option changes fitted results. Known inconsistent
states, matching anchors, or ordinary/periodic suites are rejected. CSV-only
inputs cannot establish provenance absent from the table.

`--output STEM` writes `STEM.pdf`, `STEM.png` (300 dpi), and `STEM.csv` sorted
by `t0`. It replaces derived outputs but refuses to overwrite the input
table or manifest. Set `--dpi 600`, `--title`, `--ylabel`, `--reference-label`,
or `--ylim LOW HIGH` as needed; inspect full error bars before imposing zoom
limits. Keep the basis, ensemble, preprocessing and fit-search settings fixed
for this comparison, as stated in the axis caption. Record selected windows
separately, since native fitting reselects them at each `t0`.

This is a visualization of native fit results, not the original TWOPT plateau
summary. A narrow mass band does not replace principal-correlator, effective-
mass, matching, Z, or conditioning checks. Keep rank changes and unattempted
model families visible; do not promote a later `t0` just because its reported
error is smaller. The historical case-specific diagnostic/reproduction code
remains in `fit_history/t0_extension_20261003/analyze_extension.py`.

## 6. Operator-Basis Preparation

The bundled free-energy comparison tool is located in the following directory. The original workspace also used site-specific shell scripts for preparing basis directories.

```text
$GEVP_TOOLS/trimop/
```

Inspect any site-specific script before running it because it may replace existing fit directories. Use leave-one-operator-out results diagnostically; do not promote a trimmed basis merely because one cusp disappears.

## 7. Resource and Disk Discipline

Use the [disk-budget and compaction policy](workspace.md#disk-budgets-and-compact-storage):
default 5 GiB of live temporary output per workspace, with retained totals
reported separately. Measure allocated bytes before/after, plan archive peak
space, and compact completed eligible work before launching more trials.

Use a staged candidate funnel:

1. run cheap matrix/GEVP and full-time shape screening;
2. fit a short finalist list at the most informative `t0`;
3. run the full `t0` range only for bases that pass the joint target-state
   plateau gate;
4. generate common-axis plots and compact tables before promotion.

Before and after a scan, record directory sizes and free space. Apply the
[protected-folder rule](../SKILL.md#protected-workspace-folders) first:
every irrep's `all/` and `diagnostics/` (or `diagnostic/`) and all descendants
must remain intact at their original paths. Never classify their generated
matrices or `out/` trees as disposable scratch. Archiving them does not permit
deleting, moving, emptying, or compacting the originals.

Only outside those protected trees may large reproducible matrices and
rejected trial `out/` trees be treated as disposable scratch. Preserve exact
XML/list inputs, selected-fit logs/data, mass tables, matching, Z summaries,
and the written decision in `fit_history` before removing such trial output, and wait until
the finalist has been promoted. Never remove raw EDB/data inputs or the active
production `manual/` tree as part of cleanup either. Resolve each cleanup
target explicitly, including symlink targets, and exclude protected folders
and their descendants; do not use a broad wildcard or a rule that keeps only
`manual/`. Check afterward that the protected trees are unchanged. A disk cap
must be met by limiting new output or cleaning eligible trials, not by deleting
protected records.

## 8. Production Handoff in the Rho Workspace

For `$HOME/dbs/840/rho/fits`, install the accepted result under
`IRREP/manual/`. The required fit core is:

```text
orthog.list
out/
twopt.ini.xml
log
```

Build and compare trials under `IRREP/trim_noisy_and_correlated/`, never by
overwriting `manual/` in place.  Promote only after the exact trial has passed
the joint state and full-`t0` checks.

Verify that `out/ini.xml` corresponds to the installed inputs, that the chosen
`t0` has both requested `ordN` paths, and that
`out/fit_logs/matching.log` records the intended `t0_ref`. Keep diagnostic and
scan evidence in `diagnostics/` and `fit_history/`. Retain the final decision,
plateau and required cross-`t0` overlays in `manual/` as described in
[workspace layout](workspace.md); the older three-item layout is not a rule
to delete these useful outputs.
