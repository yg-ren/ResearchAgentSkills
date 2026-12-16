# Choosing Optimized Operator Weights

Use this guide for native TWOPT `get_weights` scans, normalization review, and
projected-operator export. It records lessons from the 865 pion selections.
The numerical guides and plotting preferences below belong to that workflow;
they are not universal acceptance thresholds for other ensembles or states.

## Contents

1. [What makes a useful selection](#1-what-makes-a-useful-selection)
2. [Time choices and normalization conventions](#2-keep-time-choices-and-normalization-conventions-distinct)
3. [Native tools and a reproducible review](#3-native-tools-and-a-reproducible-review)
   - [Projected-operator names and uncertainty](#projected-operator-names-and-uncertainty)
4. [Preserved normalization data](#4-preserved-normalization-data)

## 1. What makes a useful selection

First pass the usual matrix, ground-state identity, and principal-correlator
checks. Positive reference matrices, a plausible mass, or a quiet normalization
plot alone do not establish a reliable extraction. Check all jackknife samples
and tracking through the relevant times. Higher states used as identity
guardrails need not be accepted excited-state spectroscopy.

Start with the largest already defensible basis. Weak ground-state Z overlap
or late noise in an individual operator does not establish that the operator
is dispensable: it may help remove excited-state contamination. Trim only when
the joint plateau, identity, and normalization comparison supports it. Neither
seven operators nor the full basis is automatically best across irreps.

Review **every available ord0–ordj curve**, including both sides of each error
bar. These are projections against comparison states, not a plot of each
individual operator coefficient. Identify the actual basis from its ordered
`orthog.list`; a page number or time label does not identify its size.

For the 865 pion ground-state plots, use these visual guides:

- The diagonal should stay near 1 without a sustained unexplained trend.
- Most cross-projections should stay near 0, roughly within ±0.2 over
  `t=10..20`; inspect their uncertainties as well as central values.
- Over `t=20..30`, most should remain within roughly ±0.6. Examine the last
  stored time too, even when it lies beyond this comparison window.
- Keep the common display `t=5..31`, `y=-0.5..1.2`. Do not zoom tightly around
  0 or 1 and lose the overall pattern. Report off-scale values and error bars
  from the numerical data; display limits are not data cuts.

Rank the onset, persistence, severity, and number of noisy cross-projections
before tiny differences in diagonal offset. Multiple large errors starting
around 10 are worse than a localized late exception. A central value near
zero with a huge uncertainty is not strong evidence for good orthogonality.
Conversely, do not reject an otherwise useful choice solely for one late bar.
Sustained, multi-time failures must not be described as isolated spikes.

Then compare diagonal flatness, offset, early relaxation, and agreement of the
underlying principal fits. Separate a drifting central value from growing
errors. Good cross-projections do not cure a diagonal trend or establish an
early plateau. Retain an existing fit-time cap when the late upturn remains.

Counts of points with `abs(R) <= guide` and `abs(R)+sigma <= guide`, worst
excursions, and the onset of multi-curve noise help describe a plot. They are
not a substitute for viewing it, a universal scalar ranking, or independent
statistical tests: times and curves are correlated. Comparison-state labels
and their normalizations can change across reference times, so a ratio of
maximum errors need not compare the same physical state.

Prefer a choice supported by neighboring safe `(t0,tZ)` values over a lone
attractive page. An expanded scan can legitimately reconfirm the old choice;
do not force a new winner. State the tested range and any unresolved edge.

## 2. Keep time choices and normalization conventions distinct

Record `t0_ref` (state-matching anchor), the `t0` used for weights, the saved
eigenvector time `tZ`, and the reference chosen for the accepted spectrum
separately. A better weight set does not itself authorize replacing the
model-averaged mass, spectrum files, or dispersion inputs. Native weight
extraction uses the selected principal energy saved in its input, not an
arbitrarily substituted model-averaged energy.

For the current toolkit, let `B_0j(t)` denote the native `orthog.dat` value,
which already includes the native time/energy factors, and let `C0` be the
selected corrected overlap in `weights.dat`. The scan plot uses

```text
R_00(t) = B_00(t) / C0
R_0j(t) = B_0j(t) / sqrt(C0)         when only ground weights were extracted
R_0j(t) = B_0j(t) / sqrt(C0*Cj)      when both corrected overlaps are available
```

The current projected-correlator convention targets 1 for
`exp(E_native*t) w† C_raw(t) w`; do not introduce a legacy `2E` factor or
renormalize the exported native coefficients a second time. Keep the selected
normalization model and its model average separately recorded. Leave native
model averaging enabled; absence of a retained constant/1exp candidate does
not by itself mean averaging was disabled.

The plotting tool propagates normalization uncertainty by marginal
quadrature, omitting covariance with the correlator and between normalization
factors. Its `naive_total_error` is a diagnostic approximation, not a new
correlated jackknife fit. Do not fit those plotted marginal errors as though
independent or manually adjust weights to force a flatter curve.

## 3. Native tools and a reproducible review

Use existing programs; no new scientific fitting or plotting implementation
is needed. Run from the actual basis directory owning `twopt.ini.xml`,
`orthog.list`, and the saved native `out/` tree. Maintain the correct `PWD`
because the XML exporter records it. First inventory existing weight outputs,
safe saved references, resources, and the prior decision. Reuse existing
pairs rather than blindly rerunning them.

For example, a missing reference 11 with fit cap 31 can be generated by:

```bash
weights_bin="${TWOPT:-${HOME}/software/spectroform/install/twopt_variational/bin}/get_weights"
OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  "$weights_bin" 1 11 11 31 > log 2>&1
```

Use the [run-record convention](local-tools.md#2-running-twopt-and-renewing-its-log)
around the invocation to record the command, times, true exit status, and
resource measurements. Renew only the top-level console `log` after recording
useful findings in `fit_history`; preserve native scientific logs/results.
The installed program generates eight `tZ` choices from `t0-3` through
`t0+5`, excluding `tZ=t0`. The first argument `1` requests the ground ordered
state, while its `orthog.dat` still contains all comparison-state curves.
The last argument is the normalization fit cap, not the plot's right edge.
Extraction requires compatible saved native fits/vectors and raw input data.
Changing fit inputs or caps requires an explicitly preserved run context;
do not silently mix outputs from different settings.

Plot an existing scan with:

```bash
perl $GEVP_TOOLS/weights/plot_weight_orthogonality_scan.pl \
  --weights-dir weights --ord 0 --t0 8:11 --tmin 5 --tmax 31 \
  --yrange=-0.5:1.2 --output weights/normalization_t0_8-11_scan.pdf --no-open
```

`--t0` and `--tz` accept a single integer or `LOW:HIGH`, not comma lists.
`--tmin`/`--tmax` here change only the display. Use `--keep-pages` when needed.
Inspect the original TWOPT principal-fit plots alongside normalization; a
drawn model band beyond its fitted range is extrapolation. Follow the main
skill's plot-opening preference when presenting results.

The scan tool shows all curves without filtering on their error size. Some
older native GNU files used expressions such as `$3<0.3`; check for these
before interpreting an apparently clean plot. Adjust the generated GNU layout
when necessary so the whole legend is visible: for example, 18 curves need
three rows of six, and 20 curves can use four rows of five. Keep a consistent
style and label the irrep, exact basis/count, `(t0,tZ)`, projected state, and
any fit cap. A prettier cropped plot is not improved normalization.

Export using the established version-3 wrapper from the chosen basis:

```bash
# Replace the arguments with the validated selection and established operator name.
perl $GEVP_TOOLS/weights/extract_all_v_coeffs_xml_twopt.pl \
  3 T0 TZ 0 orthog.list PROJECTED_NAME weights.pion.MOM.xml
```

Argument order is `VERSION T0 TZ STATE OPS_LIST PROJECTED_NAME OUTPUT_XML`.
The exporter reads `weights/ordSTATE_t0T0_tZTZ/weights.dat` relative to the
current basis directory and pairs its coefficients with `orthog.list`.
It exports existing native weights; it does not perform a new weight fit.
Use the selected weight times, which may differ from the spectrum's `t0`.
For the verified 865 `112_nnmA2M` selection, the command from its `manual/` is:

```bash
perl $GEVP_TOOLS/weights/extract_all_v_coeffs_xml_twopt.pl \
  3 12 16 0 orthog.list pion_proj0_p211_H0C4nnmA2 weights.pion.112.xml
```

Here `3` is the XML version, `12` is `t0`, `16` is `tZ`, and `0` is the
ordered state. These times describe that saved selection, not defaults for
other fits. Resolve the script in the categorized `weights/` directory;
the old flat `$GEVP_TOOLS/extract_all_v_coeffs_xml_twopt.pl` path is not current.

For the current 865 dictionary interface, use the seven-argument invocation
shown and validate full operator definitions separately against the as-run
dictionary. Confirm that coefficient order and values match native
`weights.dat` exactly, and that exported names correspond to `orthog.list`
with only the expected momentum suffix removed. Check real/imaginary parts,
state, time annotations, and canonical momentum type. Canonical momentum
labels need not equal the fitted matrix's component ordering (e.g. 221 vs
122); follow the established 840/865 projected-operator convention.

### Projected-operator names and uncertainty

Verified ground-state pion names for the current 840/865-style interface:

| Irrep | Output XML | Projected operator name | XML `mom_type` |
|---|---|---|---|
| `000_A1mM` | `weights.pion.000.xml` | `pion_proj0_p000_A1` | `0 0 0` |
| `001_A2M` | `weights.pion.001.xml` | `pion_proj0_p100_H0D4A2` | `1 0 0` |
| `002_A2M` | `weights.pion.002.xml` | `pion_proj0_p200_H0D4A2` | `2 0 0` |
| `003_A2M` | `weights.pion.003.xml` | `pion_proj0_p300_H0D4A2` | `3 0 0` |
| `011_A2M` | `weights.pion.011.xml` | `pion_proj0_p110_H0D2A2` | `1 1 0` |
| `022_A2M` | `weights.pion.022.xml` | `pion_proj0_p220_H0D2A2` | `2 2 0` |
| `012_nm0A2M` | `weights.pion.012.xml` | `pion_proj0_p210_H0C4nm0A2` | `2 1 0` |
| `111_A2M` | `weights.pion.111.xml` | `pion_proj0_p111_H0D3A2` | `1 1 1` |
| `112_nnmA2M` | `weights.pion.112.xml` | `pion_proj0_p211_H0C4nnmA2` | `2 1 1` |
| `221_nnmA2M` | `weights.pion.221.xml` | `pion_proj0_p221_H0C4nnmA2` | `2 2 1` |

File momentum labels retain the irrep convention, while these projected names
and XML momentum classes use absolute components in descending order. Thus
file `112` uses `p211`, and file `012` uses `p210`. The irrep/helicity suffix
must also match; do not infer it by sorting momentum digits alone or reuse
the 112 name for other channels. The exporter derives XML `mom_type` from
the supplied projected name, so a guessed name can also encode wrong momentum.

These ten names and all 167 constituent names/coefficients were verified
against the 865 selection table, native `weights.dat`, ordered `orthog.list`,
and exports in `$HOME/dbs/865/pion/proj_op_weights/`. Keep constituent
operator names exact, removing only the expected trailing `__MOM` key suffix.
Do not silently translate legacy names or discard nonzero imaginary parts.
Recheck the chosen source and time annotations on each new export; the table
is a naming reference, not proof that a different basis or weight is valid.

**User instruction: if the correct projected or constituent operator name is
uncertain, research first, then stop for explicit user confirmation.**

1. Inspect the relevant HadSpec GitHub repository using the user's existing
   configured GitHub SSH authentication. For projected weights, the previously
   used repository is `<operator-dictionary-repository>`.
   Use an existing checkout or a separate temporary checkout; keep research
   read-only with respect to the remote repository. Use the configured SSH
   access without printing or copying private keys. If access fails, report
   the failure and ask the user; do not invent a name.
2. Find matching hadron, momentum class, irrep/helicity, state and XML-version
   examples in the repository's XMLs and documentation. Record the repository,
   commit, file paths, relevant examples, and proposed mapping in the irrep's
   `fit_history/`. Distinguish an exact precedent from an inferred extension.
3. Present the concrete proposed operator name, output filename and `mom_type`,
   with links to the source examples, then **stop and ask the user to confirm**.
   Explain that this pause follows the user's naming rule recorded here.
   Do not export, rename, replace, or install an uncertain mapping before the
   user replies, even if the research has produced a convincing candidate.

Already established names used with the same verified convention do not need
repeated confirmation. This rule does not request a new GitHub lookup or
reapproval for every routine export.

### Retain and install the selected export

Keep the selected native outputs, XML, plot, inputs, and decision with their
accepted source basis: `manual/` when the weights come from that basis, or
`manual_weights/` when a separate trial basis supplies the final weights.
Retain comparisons, warnings, exact commands, and numerical exceptions in
`fit_history/`, then remove the other completed trial folders following the
[cleanup and source-retention rule](workspace.md#finish-tests-and-retain-the-selected-weight-source).
When publishing to the ensemble `proj_op_weights/` collection,
update only the target irrep's XML, provenance/selection record, checksums, and
plot page, preserving the others. Keep the spectrum selection separate.
See [workspace retention](workspace.md) and
[resource discipline](local-tools.md#7-resource-and-disk-discipline): serial
extractions and reuse limit growth; disk limits never permit deletion of
`all/`, `diagnostic/`, or `diagnostics/`.

## 4. Preserved normalization data

The examples below retain all native comparison curves and times, not just
the visible or favorable points. Each directory includes the existing PNG,
`normalized.dat`, raw `orthog.dat`, native `weights.dat` and `C.vars`, ordered
basis, exported XML, fit input, source decision, descriptive metrics, and
source paths/SHA-256 hashes. These are compact evidence snapshots, not
standalone refits: large correlator databases/vectors are not bundled and
relative input paths refer to the original basis.

**Main positive example: 012, all 18 operators, `(t0,tZ)=(11,16)`.**
[Plot](../assets/cases/weight-normalization-865/012_t0_11_tZ_16/normalization.png),
[complete normalized data](../assets/cases/weight-normalization-865/012_t0_11_tZ_16/normalized.dat),
[provenance](../assets/cases/weight-normalization-865/012_t0_11_tZ_16/provenance.json).
All 187 cross-projection points in `10..20` have their full diagnostic error
bars within ±0.2. In `20..30`, all centers and 186/187 full bars are within
±0.6. The diagonal mean over `15..25` is 1.00435. This is useful near-unit
normalization with quiet cross-projections, not a perfectly flat early
plateau: the diagonal retains early relaxation and a descriptive shift of
−0.00662 between means over `12..17` and `25..30`. At 31, ord16 is
`0.32960 ± 0.36189`, outside the late full-bar guide.

**User-chosen comparison: 000, seven operators, `(11,14)`, W0030/B01/R01.**
[Plot](../assets/cases/weight-normalization-865/000_t0_11_tZ_14/normalization.png),
[complete normalized data](../assets/cases/weight-normalization-865/000_t0_11_tZ_14/normalized.dat),
[provenance](../assets/cases/weight-normalization-865/000_t0_11_tZ_14/provenance.json).
The diagonal is near 1 and the middle-time pattern is useful: 65/66 cross
centers and 62/66 full bars lie within ±0.2 over `10..20`. It is a record of
the user's accepted compromise, not an example of uniformly clean late
orthogonality. Only 48/66 late full bars are inside ±0.6; ord6 has sustained
large errors, including `−1.25480 ± 1.36558` at 28 and
`0.67125 ± 3.30533` at 31. The standard axes hide parts of these failures.
Do not use this picture alone to define a numerical acceptance rule.

`normalized.dat` has a block for each `# state=0 state2=j` and columns:

```text
t  normalized_value  stat_error  normalization_error  naive_total_error  raw_value  raw_error
```

The counts above include both window endpoints and use column 5 for the full
bar. `metrics.json` also records extrema and diagonal differences; these
arithmetic summaries are not correlated-fit uncertainties or significance
estimates. Verify `SHA256SUMS` before using an example as a regression reference.

Other 865 decisions reinforce the distinction: 112's quiet cross-projections
at `(12,16)` coexist with about 1% diagonal drift. For 221, the expanded scan
reconfirmed `(9,12)` with fit cap 25; it did not remove the late upturn.
Reference 12 was excluded despite positive reference matrices because of
ground-sample sign/tracking failures. Consult each irrep's
`fit_history/weights_review_20261003/DECISION.txt` for those source records.
