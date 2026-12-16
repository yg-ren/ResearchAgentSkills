# fits Layout and Retention

## Working layout during tests

Use the existing `fits` workspace for the ensemble and channel. Run TWOPT
from the basis directory that owns `twopt.ini.xml`, so relative database and
operator paths resolve. Prefer existing `$TWOPT` and `$GEVP_TOOLS` tools; do not
write a new fitting or plotting implementation for a routine fit.

```text
fits/
  twopt.ini.xml                  input template; may contain placeholders
  ops/
    single.ops.xml               shared operator dictionary
  elastic_region_irrep_state_best_t0.txt   accepted states and chosen t0
  IRREP/
    all/                        full-basis baseline; permanent
      twopt.ini.xml, orthog.list, log, out/
    diagnostics/                diagnostic baseline; permanent
      twopt.ini.xml, orthog.list, log, out/
      out/diagnostic.log        noisy operators and correlated pairs
    manual/                     accepted production basis and fit
      twopt.ini.xml, orthog.list, log, out/
      FINAL_RESULT.txt          selected basis/t0/window and final numbers
      plot/                     final figures and plotting inputs
        energy_stateSTATE_vs_tmin.pdf/.png
        energy_stateSTATE_vs_t0.pdf/.png
        prin_corr_levelSTATE_t0_overlay.pdf/.png
        twopt_plateau_*.pdf/.png
        native/                 native plot recipes/products as needed
    manual_weights/             optional separate accepted weight-source basis
    fit_history/                persistent findings and compact evidence
      history.txt               append decisions and parameter comparisons
      RUN_TAG/                  exact inputs and useful supporting records
    TRIAL_TAG/                  temporary basis/parameter comparison
```

The tree describes roles, not a command to recreate, rename, or delete existing
artifacts. Existing diagnostic folders may be named `diagnostic/`; protect
that spelling too. Not every run needs every optional plot or subdirectory.

`ops/` contains shared operator definitions. Never treat it as an irrep or
create `ops/manual/`, `ops/manual_weights/`, or `ops/fit_history/`. Discover
actual irrep directories from their inputs/known names, not every directory
matched by `*/`. Store shared-dictionary migration records with the existing
workspace or affected-irrep history outside `ops/`.

In `IRREP/{all,diagnostics,manual,manual_weights}/twopt.ini.xml`, use:

```xml
<opsXMLFiles>
  <elem>../../ops/single.ops.xml</elem>
</opsXMLFiles>
```

`orthog.list` selects the operators; the shared XML supplies their definitions.
Check that every selected key exists and matches the database definition. If
needed, add verified exact missing definitions to the shared dictionary,
preserving existing entries; do not guess legacy-name mappings. Use
`ops/single.ops.xml` as the shared working dictionary; do not create or retain
separate active `IRREP/ops.from_edb.xml` dictionaries. For legacy duplicates,
verify definition equivalence, preserve an exact historical snapshot and path
map in history, and migrate live consumers before removing the duplicate.
Saved native `out/ini.xml` can still contain old paths, so checking only the
top-level input is insufficient. Preserve as-run records and protected trees;
if a protected saved input needs a different live path, use a documented
working copy rather than altering the protected record. Do not leave broken
dependencies or silently rewrite history to achieve a cleaner listing.

## Finish tests and retain the selected weight source

For this user's workspace, completing tests includes cleanup: record the
results, conclusions, exact inputs, and compact evidence in `fit_history/`,
then remove completed disposable trial directories. Do not leave every scan
basis in the irrep root or move whole rejected output trees into history.
Finish this before the final handoff, once fit/weight selection and any
explicitly requested comparisons are complete.

Check where the **selected** weights were constructed before deleting trials:

- If their source basis is `manual/`, retain it and remove the other disposable
  trial bases. No separate `manual_weights/` is needed.
- If their source is a different trial basis, retain that complete source
  basis at the same directory depth as `manual_weights/`, updating live paths
  and provenance. Then remove the other completed trials. Keep its native
  inputs, outputs, selected weights, and decision sufficient for reproduction.
- Never rename or remove a protected `all/`, `diagnostic/`, or `diagnostics/`
  source. If a separate production weight location is needed for such a
  source, copy the accepted basis to `manual_weights/` and leave the protected
  tree intact.

Check retained plots and symlinks before removal. Preserve small tables needed
by comparison galleries in `fit_history/` and retarget live links there. Keep
as-run records with an explicit relocation map instead of silently rewriting
history. Verify final fit/weight files and protected trees after cleanup.

### Final cleaned folder structure

```text
fits/
  ops/
    single.ops.xml
  IRREP/
    all/                        protected original baseline
    diagnostics/                protected original diagnostics
    manual/                     final spectrum fit; weights too if sourced here
    manual_weights/             ONLY if selected weights use a different basis
    fit_history/                results, conclusions, inputs, compact evidence
```

Keep `diagnostic/` instead of or alongside `diagnostics/` if it already exists;
never rename a protected folder to match this diagram. Root templates, raw
inputs, and accepted-state inventories remain in their established locations.
No completed `b7_*`, `b8_*`, `b9_*`, `full12_*`, or other disposable test bases
should remain merely because a scan generated them. A folder's name alone
does not make it disposable: inspect its role and dependencies first.

Before removing the exact reviewed trial list:

1. Record the tested basis/time/model choices, numerical results, warnings,
   and accept/reject conclusions in `fit_history/`. Keep exact inputs and
   enough small native tables/logs to support the conclusions.
2. Verify the final weight source. Retain `manual/` or promote the separate
   source to `manual_weights/` as above. Preserve its complete needed native
   output, not just the exported XML. Update live collection/source links.
3. Preserve comparison-plot source data and repair links into disposable
   trials. Check export coefficients and final fit/weight files before and
   after the move or deletion.
4. Delete only the named disposable trials, explicitly excluding `all/`,
   `diagnostic/`, `diagnostics/`, `manual/`, `manual_weights/`, and
   `fit_history/`. Record what was removed and verify protected records and
   retained plots remain usable. Do not use an unreviewed wildcard deletion.

Example: the accepted 000 weights `(t0,tZ)=(11,14)` originate in `manual`.
Its 35 completed comparison bases were therefore removed after recording the
findings and relocating small gallery tables to `fit_history`; no
`manual_weights` was created. This does not authorize deleting `all/`.

## Permanent records

- **`all/`, `diagnostics/`, and `diagnostic/`: keep the entire existing trees
  at their original locations**, including inputs, outputs, diagnostic logs,
  plots, and data. No deletion, pruning, moving, archiving-away, or symlink
  replacement during cleanup. A backup or disk cap is not an exception.
  Test changed diagnostic settings in a new trial location so the baseline
  diagnostic evidence remains available.
- **`fit_history/`: keep the evolving scientific record.** Preserve informative
  failed/rejected trials as well as improvements. Do not replace history with
  only the latest preferred result or silently rewrite previous conclusions.
- **`manual/`: keep the accepted fit reproducible.** Retain its exact operator
  list, input XML, native `out/`, latest console `log`, final decision, final
  plateau, and required cross-`t0` overlays. Final figures and plotting inputs
  belong in `manual/plot/`; native plotting still runs from `manual/` against
  its own `out/`. Keep useful effective-mass and Z
  plots when they support the selection. PDF and high-resolution PNG serve
  export and display purposes; retain both when requested.
- **`manual_weights/`, when needed: keep the separate accepted weight-source
  basis reproducible.** Retain its exact inputs/list, required native `out/`,
  selected `weights/`, export, normalization plot, and decision. It does not
  replace the accepted spectrum fit in `manual/`.
- Keep raw EDB inputs and the shared operator dictionary. Keep native fit
  records such as `out/t0_T/prin_corrs/ordN/{log,full_log,m.vars,m.jack,
  m.model_avg.jack,pc.jack,SUMMARY_GNU_DATA}`, matching logs, and diagnostic
  outputs inside retained `out/` trees. The model-average jackknife ensemble
  carries statistical variation; record the separately reported total
  model-average error from `m.vars` as well.

## Three different kinds of log

1. **Operator diagnostics:** `diagnostics/out/diagnostic.log` reports noisy
   operators and strongly correlated pairs after preprocessing. Keep it and
   record relevant names/indices, settings, and implications in `fit_history`.
   These flags suggest candidates; they are not automatic deletion commands.
2. **Latest run console:** basis-local **`log`** captures TWOPT stdout/stderr.
   It can report failed decompositions, negative/weak eigenmodes, cuts, rank or
   matching problems, and fit failures. Use it with matrix/GEVP diagnostics
   when the plateau or noise is poor. An unstable direction is generally a
   linear combination of operators; inspect its components and state coverage,
   then validate any proposed trim with native fits. A good-looking plateau
   does not remove the need to check successful completion and warnings, but
   routine successful console output need not be archived for every run.
3. **Native scientific logs:** per-state `out/.../log`, `full_log`, and
   `out/fit_logs/matching.log` contain candidate fits, priors, correlations,
   model averages, and state identification. They remain part of the retained
   scientific output and are not the renewable top-level console file.

Before another TWOPT run, extract useful information from the old console
`log` into `fit_history`, then overwrite `log` with the new run. Record the
exact command, start/end times, and true exit status using the
[logging recipe](local-tools.md#2-running-twopt-and-renewing-its-log). Retain a
full old console log only when its detailed failure context or decision
evidence is useful. Do not create timestamped console logs by default.

This user-authorized renewal is narrowly limited to the basis-local console
`log`, including when the basis lies in `all/` or `diagnostics/`. It does not
authorize overwriting diagnostic baselines or pruning protected contents.
Historical `twopt.log` names in archived evidence need not be rewritten.

## What to record when parameters change

For each meaningful trial, append a dated entry or add a distinct `RUN_TAG`
record in `fit_history`. Before changing the inputs again, retain enough to
associate each observation with the exact run:

- purpose, parent run, operator names and original index convention; what was
  added/removed and why;
- exact XML and operator list, database/shared-dictionary identity, command,
  exit status, and changed settings: `t0` range, selected `t0`, `t0_ref`,
  `tmin/tmax`, eigenvalue cuts, model families, and averaging settings;
- noisy/correlated operators, failed or weak directions and affected times,
  retained rank, state-matching or Z-overlap evidence, with useful log excerpts;
- selected-fit and model-averaged masses/energies, statistical and total errors,
  selected model/window, fit quality and model-weight support as relevant;
- observed early plateau, central-value drift versus growing errors,
  comparison with the parent, and accept/reject/remaining-uncertainty decision;
- compact supporting tables/plots and exact paths to retained outputs. If a
  trial will be removed, copy the evidence itself, not only links into it.

Record new information rather than duplicating all generated output. Keep
full logs when necessary to diagnose an unresolved problem. A failed trial
that rules out an operator trim or parameter choice is useful history.

## Files that need not accumulate

For completed tests in this workflow, remove the following disposable material
after retaining useful evidence. Keep cleanup within the reviewed test scope:

- empty or successful command-only plotting logs such as `final_plot.log` and
  `plot_t0_*.log`; keep a plotting failure's useful message until resolved;
- routine old console-log versions after their findings have been recorded;
- redundant plot drafts and reproducible plotting intermediates;
- rejected trial `out/` trees or large temporary matrices after preserving
  their compact evidence and validating/promoting the accepted result.

Inspect `tmpfiles/` before treating anything as scratch: native plotting tools
put both `.dat`/`.gnu` intermediates and finished PDFs there. Keep useful Z
histograms or other final figures in place, or preserve them with their source
data before cleaning eligible intermediates. Never delete an entire
`tmpfiles/` directory based on its name, especially inside a protected tree.

Run resource-heavy fits serially with bounded thread counts. Apply the disk
budget below before launching scans and compact completed eligible work as
you go; do not wait until the end of a large scan.

## Disk budgets and compact storage

Default budget: **5 GiB (5 × 1024³ bytes) of live temporary scan output per
workspace**, across concurrent trials, unless the user provides another
amount or scope. Previously specified limits remain in force, including the
865 pion limit of 5 GB of new TWOPT output. This is a working default, not a
claimed user limit on all retained data. Record the scope explicitly: temporary output, total per irrep,
or whole workspace. A requested total limit includes compressed archives.
Report retained production/history and protected-baseline usage separately;
never claim the whole workspace is below the temporary-output budget.

Measure allocated disk usage (`du -B1`) and free space before and after work,
and estimate peak usage including both loose files and a new archive during
verification. Finish and compact one trial before starting another when
needed. If required retained data alone exceed a requested total budget,
report that minimum and resolve the budget rather than deleting required
scientific data. A disk budget does not override protected-folder rules.

When the user asks to reduce a finalized workspace, inspect the largest file
classes first. Native per-operator Z outputs for every state at every scanned
`t0` can dominate storage even after all trial directories are gone. The
following lossless compaction is permitted outside protected folders:

1. Resolve the accepted states/times and any separate weight source from the
   current inventory and decision records. Keep the complete accepted `t0`
   output, the target and identity-guardrail Z details throughout the reviewed
   time range, all principal-correlator fits/ensembles, exact XML/list/logs,
   matching tables, scientific summaries, and required figures live. Preserve
   `z.summary` and `v.dat` for every state/time: native `get_weights` reads all
   states' `v.dat`, including states not requested for extraction. Preserve
   explicit systematic controls and `manual_weights/` needed downstream.
2. Enumerate only higher-state per-operator Z-detail files at unselected times,
   after checking their consumers. Compress them into a per-irrep archive in
   `fit_history/`; do not drop the scientific record. Record original relative
   paths, sizes, metadata and per-file hashes. Preserve existing historical
   manifests rather than rewriting them as if the files had always moved.
3. Verify every archive member against its original bytes before removing any
   loose copy. Delete only the enumerated, verified copies, never an entire
   `out/`, `z/`, or `tmpfiles/` tree. Leave ordered links, summaries and vector
   inputs resolving at their existing paths.
4. Supply and test an exact restoration command that validates paths and
   hashes and refuses to overwrite different live content. Explain that
   individual archived higher-state Z plots require restoration. Ground-state
   comparisons and accepted fits must remain usable without restoration.
5. Verify retained-file hashes, accepted selections, plot/weight dependencies
   and symlinks after compaction. Record before/after allocated sizes and the
   bytes recovered. Do not silently modify saved fit results or rerun fits.

Do not compact `all/`, `diagnostic/`, or `diagnostics/`, even losslessly.
Compression of finalized unselected detail is separate from ordinary trial
cleanup and is not permission to prune an accepted fit source indiscriminately.
