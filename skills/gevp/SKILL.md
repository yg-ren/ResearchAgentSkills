---
name: gevp
description: Diagnose variational-correlator and GEVP outputs, refine operator bases, select defensible principal-correlator fit windows, and construct optimized operator weights. Use for TWOPT or similar lattice spectroscopy involving anisotropy-corrected CM targets, matrix conditioning, state identity, effective masses, central drift versus growing errors, t0/t0_ref/tZ scans, eigenvalue cuts, operator deletion/add-back, analogous irrep bases, Z overlaps, PAIC/model averaging, 1exp/2exp fits, normalization/orthogonality plots, get_weights exports, cusps, valleys, or jackknife error spikes.
---

# GEVP

See the [command examples](references/quickstart.md) and [annotated cases](references/case-studies.md). Use `GEVP_TOOLS` for this skill’s `scripts` directory. Workspace, plotting and retention conventions describe the original studies. Confirm the user’s paths and scope before making changes or removing files.

## Objective

Define the physics target first, use matrix conditioning as a safety screen, and
promote a basis only when plateau shape and physical-state identity pass.  Then
validate the input matrix, GEVP tracking, and fit model separately. Treat a
visually attractive PDF, a low chi-square, and a stable mass as distinct pieces
of evidence.

## Start Here

Read [workspace layout and retention](references/workspace.md) when preparing
`fits`, changing run parameters, recording findings, or cleaning trials.
Use `IRREP/fit_history/` as the lasting record of what was learned; use one
basis-local `log` for the latest TWOPT run.

**Finish the task with a clean irrep root.** Record completed tests and their
conclusions in `fit_history/`, then delete disposable trial folders. If the
selected weights come from `manual/`, keep that basis; otherwise retain their
complete source basis as `manual_weights/`. Preserve protected baselines and
repair retained plot dependencies before removal. Follow the
[final folder layout and cleanup procedure](references/workspace.md#finish-tests-and-retain-the-selected-weight-source).
`ops/` is shared input data, never an irrep with its own `manual/` or
`fit_history/`.

**Budget disk use explicitly.** Unless the user specifies another limit, use
5 GiB for live temporary scan output across one workspace; report retained
production/history storage separately. Finalized higher-state Z-fit details
at unselected times may be archived losslessly after dependency and checksum
checks. Keep accepted fit/weight sources directly usable and preserve all
protected trees. See [disk budgets and compact storage](references/workspace.md#disk-budgets-and-compact-storage).

1. Apply the [protected-folder rule](#protected-workspace-folders) before any
   cleanup. For disposable scan directories outside those protected trees,
   preserve the minimal evidence before deletion. Run:

   ```bash
   scripts/summarize_twopt_case.py BASIS_DIR --state 0 --output case-summary.md
   ```

   Then compare the intended production directory with
   `assets/cases/production-basis-snapshots/INDEX.md`.  Keep the selected
   production basis, its raw EDB/data inputs, and any explicitly retained
   systematic control until downstream weight extraction has completed.  The
   compact skill assets preserve decisions and representative outputs; they
   are not a replacement for the raw correlator database.

2. Read [references/workflow.md](references/workflow.md) for the full diagnostic sequence.
3. Read [references/twopt-specific.md](references/twopt-specific.md) when interpreting TWOPT XML, `ordN`, PAIC, cuts, periodic fits, or plot behavior.
4. Read [references/case-studies.md](references/case-studies.md) when comparing a new symptom with the preserved examples under `assets/cases/`.
5. Read [references/local-tools.md](references/local-tools.md) before invoking local GEVP utilities; the tools are grouped by function rather than stored flat under `$GEVP_TOOLS`.
6. Read [operator-weight selection](references/operator-weights.md) for `get_weights`, `(t0,tZ)` scans, normalization/orthogonality review, and export. It includes real good-normalization data and the user's accepted compromise.

## Choosing Operator Weights

Judge the whole normalization pattern: all cross-projections, the onset and
persistence of large errors, and diagonal drift. Tiny differences from 1 must
not outrank conspicuous multi-curve noise. Inspect both sides of error bars,
including numerical values outside the display. For this user's 865 pion
review, keep common axes `t=5..31`, `y=-0.5..1.2`; the ±0.2 middle-time and
±0.6 late-time guides are contextual preferences, not universal hard cuts.

Retain as many operators as the joint plateau, identity, and normalization
checks support. Use existing native TWOPT and weight tools, compare neighboring
safe time choices, and record limitations even for an accepted choice. Keep
weight selection separate from the accepted spectrum/model-averaged mass.
The [weight-selection guide](references/operator-weights.md) contains the
workflow, normalization convention, and complete 012/000 numerical examples.

Use the corresponding projected-operator name for each irrep when exporting
weights with `$GEVP_TOOLS/weights/extract_all_v_coeffs_xml_twopt.pl`; follow the
[verified pion names and naming checks](references/operator-weights.md#projected-operator-names-and-uncertainty).
**If the correct name is uncertain, research the relevant HadSpec GitHub
repository using the user's configured GitHub SSH access, then stop and ask
the user to confirm the proposed name before export or installation.** This
is the user's explicit naming rule; research alone does not replace that
confirmation once uncertainty has arisen.

## Protected Workspace Folders

**Never delete an irrep's `all/` or `diagnostics/` folder or any of their
contents during workspace cleanup.** Protect `diagnostic/` as well when that
singular spelling is used. These are important permanent baseline and
diagnostic records, not disposable trials. Keep them at their original paths;
do not move, rename, empty, prune, or replace them with compact archives or
symlinks. This includes their generated `out/` trees, logs, plots, and inputs.

An archive in `fit_history`, reproducibility from XML, a disk limit, or a
general instruction such as "delete test folders" or "leave only manual"
does not authorize removing these protected folders or their contents.
Exclude them explicitly when constructing cleanup targets. Meet storage
limits by reducing new work or cleaning genuinely disposable trials outside
the protected trees. See [resource and disk discipline](references/local-tools.md#7-resource-and-disk-discipline).

The user's renewable console-log convention is a narrow exception: a real
rerun may overwrite that basis's top-level `log` after useful findings are
recorded in `fit_history`. This does not authorize removing protected folders,
overwriting their diagnostic evidence, or pruning their `out/` trees.

## Required Diagnostic Order

Always inspect in this order:

1. **Physics target and comparable-basis prior**: define the requested CM-energy window, including anisotropy, before deciding which states matter.  Start related momenta/corresponding irreps from analogous operator families when available, but validate each channel independently.
2. **Matrix before fitting**: reconstruct the same rephased, rescaled, symmetrized matrix used by the GEVP; inspect all jackknife samples, not only the ensemble mean.
3. **GEVP behavior**: inspect retained rank, principal-eigenvalue signs, adjacent-time eigenvector overlaps, full overlap blocks near suspected swaps, and cross-`t0` mapping.
4. **Data shape without the selected fit**: inspect the raw principal correlator and effective mass with common axes across `t0` and bases.
5. **Fit leverage and model identification**: vary `tmin`, `tmax`, and model family; determine which time block actually controls the result.
6. **Z overlaps and state coverage**: inspect both TWOPT's per-operator normalization and absolute Z normalized within each target state.  Use cross-`t0` Z-vector stability to identify physical states, protect unique state anchors, and distinguish spectroscopic redundancy from matrix correlation.  Never use Z as a substitute for matrix or mass stability.
7. **Decision**: classify the dominant limitation as configuration outliers, operator/basis conditioning, state matching/near degeneracy, fit-model mismatch, or insufficient late-time information.

## Non-Negotiable Rules

- **Never choose `tmin=1`.** This user's minimum allowed fit time is
  `tmin >= 2` for new principal-correlator and Z fits, including production,
  diagnostic, window, basis, and `t0` scans. Enforce it in the input search
  range and check the selected/averaged candidate windows; a later selected
  fit does not excuse an XML search minimum of 1. Choose a defensible later
  start from the data; 2 is a lower bound, not a prescribed default. See the
  [minimum-fit-time policy](references/twopt-specific.md#minimum-fit-time-policy)
  for inherited templates and historical results.
- **Never disable multimodel fit averaging.** This applies to production,
  diagnostic, late-window, model, basis, and `t0` comparison runs. Keep native
  ensemble model averaging enabled for principal-correlator fits and preserve
  the multimodel candidate suite. Do not replace it with a single selected fit
  or configure a one-candidate run as a workaround. Compare individual 1exp
  and 2exp candidates within the enabled averaging workflow. Use the exact
  principal-correlator and Z-fit settings and output checks in
  [references/twopt-specific.md](references/twopt-specific.md#2-paic-and-model-averaging).
- **Every fit must use code in `twopt_variational`.** This includes production,
  diagnostic, fit-window, model, basis, and `t0` comparison fits. Use its native
  correlated fitting, Minuit, and ENSEM machinery; do not substitute SciPy or
  another independent fitting implementation. Python may orchestrate native
  runs, inspect outputs, transform samples, and plot, but must not fit them.
  If a required model is unavailable through the current executable, make an
  explicit, isolated extension within `twopt_variational`, build and validate
  it, and retain the source patch, executable, input, and fit logs. Label such
  extensions clearly. Running a `$TWOPT` plotting script does not make an
  externally computed fit a TWOPT fit: plotted fit results must come from the
  native fitting code, and their provenance must be stated.
- Do not delete a configuration from a negative final principal-correlator jackknife value alone.
- Do not delete an operator merely because it has a large component in a near-null direction. A near-null direction is generally a linear combination, not a coordinate operator.
- Do not collapse a matrix-correlated pair or group to one representative until
  the target-state Z fingerprints are also shown to be redundant.  Two
  operators can be matrix-correlated yet anchor different physical states.
- Before any trim search, identify and force-protect operators that uniquely
  dominate a requested state.  If a state has only one strong Z direction and
  one much weaker secondary direction, report a structural coverage problem;
  arbitrary noisy add-backs are not evidence-based replacements.
- Do not rank bases by ordered level number alone.  Track the same physical
  states through masses, Z fingerprints, and cross-`t0` matching, and require
  the requested number of nearby states to remain separately resolved.
- Do not infer that a basis is better merely because it returns a lower mass.
  Require cross-`t0`, window, model, and state-identity stability; quote the
  shift against the fit errors and systematic spread.
- Pairwise correlation pruning is not a complete conditioning test.  Screen
  every jackknife sample for fixed rank and collective near-null directions
  after the proposed group reductions.
- Do not claim a cusp is cured if it disappears only after the plateau becomes a broad valley or loses precision.
- Stop operator deletion when no LOO/LTO candidate improves both GEVP health and fit-window stability. Retain the locally robust control unless the user explicitly authorizes a tractable higher-order stage; if authorized, enumerate that stage completely and apply the same fit/full-time acceptance tests instead of promoting a lower-dimensional hard pass.
- Do not interpret an eigenvalue ratio cut as removing configurations. It truncates directions in operator space.
- Do not call a basis free of configuration outliers merely because every reference matrix is positive. A collectively weak operator direction can remain positive at `t0` yet destabilize the late-time GEVP.
- Prefer a fixed-rank operator subspace over a time-dependent eigenvalue truncation when the subspace stays positive in every jackknife sample and the cut becomes numerically inactive.
- Do not call a low chi-square a plateau when late points have little leverage.
- Do not promote a matrix/GEVP hard pass when the normalized correlator still
  has a statistically or visually significant monotonic slope.  Matrix health
  and plateau shape are separate acceptance gates.
- Distinguish increasing uncertainty from central-value drift.  Monotonic error
  growth at late time can be natural and acceptable after a useful plateau;
  a sustained rise or fall of the central values is a separate shape failure.
- Treat conditioning as a screen, not the objective.  Reject a deletion that
  greatly improves a condition number but delays the target plateau, enlarges
  unresolved contamination, or damages a requested neighboring state.
- Optimize the requested target and its necessary state-identity guardrails
  together.  Do not spend basis capacity stabilizing an irrelevant, very noisy
  higher state outside the declared physics window.
- A failed leave-one-out scan is evidence that the weak direction may be
  collective, not evidence that the search or original basis has failed.
  Compare controlled smaller and larger bases while protecting unique Z
  anchors; stop only when no tested direction improves the joint acceptance
  gates.
- Keep the selected inspection/production `t0` distinct from `t0_ref`.
  `t0_ref` is a matching-label convention and need not be the visually best
  plateau time.
- Treat weight shifting as a separate preprocessing/systematic choice.  Do not
  introduce it during an ordinary-basis comparison unless the user explicitly
  asks for that control.
- When higher-order operator deletion is explicitly authorized, recurse in
  interpretable stages (LOO, LTO, L3, then LOO from several leading branches)
  and retain more than one branch.  A nearly passing branch with a much flatter
  plateau can become optimal after one additional deletion.
- Do not trust a multi-exponential fit whose extra amplitude or gap is unresolved, boundary-dominated, or highly unstable across windows.
- Do not draw or interpret a fit band outside its selected range as fitted information.
- Keep ordinary and periodic model suites separate in comparisons.
- If periodic modeling materially changes the mass or model spread, do not rank
  operator bases from ordinary fits alone; preserve the common-window periodic
  control even when an ordinary downstream pipeline determines the production
  convention.
- Distinguish the statistically or physically preferred fit model from the
  chosen production interface. Downstream compatibility is a valid policy
  reason but is not evidence that omitted finite-time propagation is negligible.
- Report selected-fit and model-averaged parameters separately.
- **Prefer `t0` values with broad support from many admissible fit candidates**
  across windows and relevant model families. Do not choose `t0` simply because
  its model-average error is smallest. Check candidate availability, parameter
  identification, and weights as well as mass/state stability; many nearly
  identical windows or negligible-weight candidates do not provide the same
  support as several well-constrained alternatives. Inspect search logs to
  distinguish unattempted models from rejected fits. See the candidate-search
  caveat in [references/twopt-specific.md](references/twopt-specific.md#2-paic-and-model-averaging).
- Capture each TWOPT run's combined stdout/stderr in the basis-local file
  `log`, renewing it on each run instead of accumulating `twopt.*.log` files.
  Before renewal, record useful warnings, instability evidence, parameter
  comparisons, and trimming decisions in `IRREP/fit_history/`; retain the
  relevant excerpts or a full failed-run log when needed. Record the command,
  times, and real exit status. Always check completion and warnings, even for
  a stable plateau; inspect detailed mode failures when noise or shape is
  poor. Follow the [logging recipe](references/local-tools.md#2-running-twopt-and-renewing-its-log)
  and [retention rules](references/workspace.md). Native diagnostic and
  per-state fit logs under `out/` are separate scientific records.
- Before deleting disposable rejected basis directories outside the protected
  `all/` and diagnostic trees, snapshot the exact production
  `twopt.ini.xml`, `orthog.list`, level-0 selected-fit log/data/PDF, mass table,
  matching log, Z histogram, and selection report.  Do not rely on a prose
  report whose XML settings no longer match the installed production output.

## Acceptance Standard

Require these promotion gates before weighing supporting diagnostics:

- the target/guardrail set and CM-energy window are declared;
- the effective mass and normalized correlator show a repeatable plateau whose
  useful interval starts early enough and whose central value has no sustained
  trend, or the result is explicitly classified as a resolved model-driven
  extraction rather than a plateau;
- the mass and physical-state identity are stable under reasonable `tmin`,
  `tmax`, `t0`, and model changes;
- every requested state remains separately resolved through mass and Z
  fingerprints, and every downstream state is in the declared window or is
  explicitly retained only as a guardrail.

Then require most of the following supporting checks:

- the reference matrix is positive in every jackknife sample and its weak directions are stable;
- retained rank is constant across the chosen `t0` range, or rank changes are explicitly controlled;
- principal correlators do not acquire isolated negative samples in the fit region;
- adjacent-time state overlaps are stable away from the exact normalization time;
- late points materially constrain the result, or the result is explicitly described as model-driven;
- Z overlap vectors and state labels remain stable across `t0`;
- fit parameters beyond the target mass are actually resolved;
- the result survives a late-time endpoint stress test without PAIC moving to
  weakly identified late-only or boundary-dominated models.

Apply these criteria over the full available time extent. Separate the fit
window, the expected cusp window, and the late-time diagnostic window.  Growing
errors or loss of irrelevant high modes after the useful target plateau are
documented warnings, not automatic rejection.  A full-time valley, coherent
central-value upturn, or delayed GEVP failure is disqualifying when it enters
the claimed plateau, changes the selected fit, or destroys target-state
identity.

If these conditions fail, state the limitation and quote a systematic variation instead of tuning until one plot looks good.

A failed or unresolved ground-Z component does not by itself prove that the
operator is useless: an operator with little ground overlap can still constrain
the excited subspace and improve ground-state isolation.  Report how many Z
components are resolved and test the direction of the resolved subvector.

## Showing Plots to This User

User preference, 2026-11-01: after each irrep decision, **show the complete
review set together in one new VS Code window**. Generating files or linking
them in chat does not replace opening the plots for review. When working
one irrep at a time, finish this handoff and wait for the user's review before
starting the next irrep.

For each accepted target state, show:

1. **tmin scan at the selected t0**: selected and model-averaged energies with
   distinct statistical/total errors above, and 2exp weight below.
2. **t0 scan at the selected fit-search tmin**: the same energy/error and model-
   weight presentation, with explicit rank-change shading where applicable.
3. **Cross-t0 principal-correlator overlay at that same selected tmin**:
   use the existing toolkit overlay with common axes across the full analyzed
   t0 range and verified physical-state matching. Add an effective-mass plot
   from the toolkit when needed for the physics review.
4. **Native principal-correlator fit summary at the selected t0/tmin settings**:
   use the installed TWOPT plotting command and matching native output.
   The current command is `$TV/plot_prin_corr.pl T0 STATE pdf` (the user's
   shorthand `plot_prin.pl` refers to this plot; verify the installed name).

Use the selected basis and data version for all four. Record the selected XML
search minimum separately from the native candidate's actual fitted
`tmin..tmax`; these need not coincide. After changing the selected fit-search
minimum, rerun/reuse the matching native t0 scan and regenerate its t0 plot,
overlay and selected-fit summary. Do not substitute an energy-versus-t0 plot
for the principal-correlator overlay. Include relevant diagnostic/guardrail
states when discussing their limitations, identifying them as diagnostics.

**Use the existing toolkit for these routine plots.** Do not write custom
plotting implementations or replace its established layout. Use
`$GEVP_TOOLS/scan/plot_tmin_scan.py`, `$GEVP_TOOLS/scan/plot_t0_scan.py`,
`$GEVP_TOOLS/plot/plot_prin_corr_t0_overlay.py`, and the installed TWOPT native
plotting tools. Small orchestration commands may invoke them and organize
outputs. If a required capability is missing, inspect the toolkit and explain
the specific gap before introducing new plotting code.

Use the accepted [tmin](references/local-tools.md#tmin-sensitivity-plot) and
[t0](references/local-tools.md#t0-sensitivity-plot) plotting tools for the scan
format; they read native results or saved tables and do not fit.

This workspace runs through a **VS Code server**. Use its Remote CLI and the
terminal's `VSCODE_IPC_HOOK_CLI`, with one invocation containing the whole set:

```bash
"$VSCODE_REMOTE_CLI" --new-window \
  "$PLOT_DIR/energy_state0_vs_tmin.pdf" \
  "$PLOT_DIR/energy_state0_vs_t0.pdf" \
  "$PLOT_DIR/prin_corr_level0_t0_overlay.pdf" \
  "$PLOT_DIR/twopt_plateau_state0_t0_${SELECTED_T0}.pdf"
```

Resolve `VSCODE_REMOTE_CLI` to the installed
`$VSCODE_AGENT_FOLDER/cli/servers/*/server/bin/remote-cli/code` (or the equivalent
Remote CLI already on PATH); use absolute plot paths. Do not use macOS `open`,
the server's desktop `code`, or `--reuse-window` for this handoff. This new-window
preference supersedes the earlier current-window preference. Generate figures
with `--no-open` where supported. If the native wrapper automatically opens
the wrong window/viewer, render its retained native GNU recipe without invoking
that viewer, then include the PDF in the same Remote CLI call. A successful
CLI request confirms delivery, not independently observed client rendering.

Keep each basis's inputs/log/native `out/` together and put final figures and
plot inputs under its `plot/` directory, normally `IRREP/manual/plot/`.
Native plotting commands still run from the basis directory and use its `out/`.

## Required Per-Irrep Handoff

After completing an irrep analysis, generate a cross-`t0` principal-correlator
overlay for every accepted state in the declared physics-energy window.  Put
the PNG in the selected basis's `plot/` directory, normally `IRREP/manual/plot/`, with the
exact name:

```text
prin_corr_levelSTATE_t0_overlay.png
```

The standard plotting tool also writes a same-named PDF; the PNG is required.
Use the full analyzed `t0` range, verify ordered-state identity through
`matching.log`, and regenerate the plot whenever the installed `out/`, XML,
operator list, or state decision changes.  Do not silently treat the plotting
tool's `unordN` fallback as the intended physical state.

Maintain a root-level plain-text inventory in a multi-irrep `fits`
workspace:

```text
elastic_region_irrep_state_best_t0.txt
```

It must contain one whitespace-separated row per accepted in-window state,
with exactly these columns in this order:

```text
irrep_name state best_t0
```

Update the inventory after each irrep decision and check that every row has a
corresponding overlay PNG in that irrep's selected basis `plot/` directory.  Do not
assign a fabricated best `t0` to a kinematically in-window but unresolved or
optional level; document such a level separately until it passes the
acceptance standard.

## Local Reusable Tools

Use one root variable for the current tool tree:

```bash
: "${GEVP_TOOLS:?Set GEVP_TOOLS to the absolute path of skills/gevp/scripts}"
```

Run matrix diagnostics from a basis directory so relative XML/EDB paths resolve:

```bash
"${GEVP_TOOLS}/config_matrix_diagnostics/config_matrix_diagnostics" \
  twopt.ini.xml T0 /tmp/case-diagnostics
```

Use its per-sample matrix eigenvalues, conditions, GEVP values, overlap matrices, configuration rankings, and operator leave-one-out tables. Keep diagnostics non-destructive unless the user explicitly requests a production change.

Use the exact current paths and safety notes in [references/local-tools.md](references/local-tools.md) for plotting, scanning, and basis-preparation utilities. Resolve every utility through its categorized subdirectory; do not infer a flat path from the filename.

### Inspect a TWOPT output tree

From the repository root, run the local summary tool on a trusted basis directory. The optional `--output` argument saves the report to a path of your choice.

```sh
python skills/gevp/scripts/summarize_twopt_case.py BASIS_DIR --state 0
```

The tool extracts selected-fit names, fit ranges, chi-square entries and model-average log lines from existing TWOPT outputs. Treat an unordered fallback as requiring a state assignment. Use diagnostics, correlators and plots alongside the text report. For an offline example, run the [two-reference-time exercise](../../examples/try_gevp.py).

The generalized eigenvalue method relates the time dependence of the variational eigenvalues to finite-volume energies. [Blossier et al., JHEP 04 (2009) 094](https://arxiv.org/abs/0902.1265)
