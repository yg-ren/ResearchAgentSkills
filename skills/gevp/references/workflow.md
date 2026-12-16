# Diagnostic and Plateau-Selection Workflow

## Contents

1. Define the physics target and basis prior
2. Preserve evidence
3. Validate the matrix
4. Diagnose the GEVP
5. Assess the plateau
6. Measure fit leverage
7. Use Z overlaps correctly
8. Choose a result

## 1. Define the Physics Target and Basis Prior

Decide which states must be optimized before looking for a numerically quiet
basis.  When masses and energies are in temporal lattice units and the
anisotropy is `xi = a_s/a_t`, convert a total-momentum class `d` with

```text
a_t |P| = (2*pi/(L*xi)) * sqrt(d_x^2 + d_y^2 + d_z^2)
a_t E_cm = sqrt((a_t E_lab)^2 - (a_t |P|)^2).
```

For a two-particle target such as `2*m_pi <= E_cm <= 2*m_K`, classify each
resolved state using this CM energy, not its lab energy.  Record `L`, `xi`, the
masses, and the momentum vector with the decision.  Propagate the fitted energy
error, at least linearly, when a level lies near a threshold and label its
classification provisional until the precision stage.  Optimize every
in-window state that is needed downstream and retain adjacent states only when
they are necessary state-identity guardrails.  A very noisy higher state
outside the window need not control the basis choice.

Use the accepted basis at the same momentum or the corresponding irrep at a
nearby momentum as a warm start.  Preserve analogous operator families unless
channel-specific matrix, Z, or plateau evidence argues otherwise.  This is a
prior for an efficient search, not permission to copy a basis without an
independent fit.

Keep two time choices separate from the start:

- selected `t0`: the time whose joint plateaus and state coverage are preferred;
- `t0_ref`: the reference used to match local GEVP levels into `ordN` labels.

They can legitimately differ.

## 2. Preserve Evidence

Use `IRREP/fit_history/` as the persistent record of parameter changes and new
information. Update it after meaningful trials, including rejected and failed
trials, and before renewing the basis-local console `log`. Preserve findings
about noisy/correlated operators, weak modes, fit windows, masses, and plateau
stability with the exact basis and parameters. See
[workspace layout and retention](workspace.md) for the record contents and
which files are permanent, renewable, or disposable.

First apply the [protected-folder rule](../SKILL.md#protected-workspace-folders).
Keep every irrep's `all/` and `diagnostics/` (or `diagnostic/`) and their complete
contents at their original locations. Compact evidence is not a replacement
for these folders. The deletion guidance below applies only to disposable
scan directories outside those protected trees.

Before deleting an eligible scan directory, retain:

- the exact input XML and operator list;
- useful console `log` excerpts (or the full log when needed to explain a
  failure or decision), with the exact command and exit status; routine
  successful console messages need not be archived for every run;
- the printed `out/ini.xml` used by the executable;
- `out/op_rescale_factors.dat` and operator phases;
- the selected principal-correlator `log`, `full_log`, `SUMMARY_GNU_DATA`, and `summary.pdf`;
- `out/fit_plots/m_ordN`, `matching.log`, and reconstruction chi-square;
- a common-axis cross-`t0` overlay;
- matrix/GEVP diagnostic summaries for known failures;
- the Z histogram and the underlying Z fit tables.

The archive must preserve enough information to reproduce why a fit was accepted, not merely its final mass.

## 3. Validate the Matrix Before Looking at Fits

Use the matrix after the production preprocessing chain:

```text
CorrReader -> rephase -> rescale -> symmetrize
```

For each relevant time and every jackknife sample, inspect:

- all eigenvalues and the minimum eigenvalue;
- negative-eigenvalue count;
- condition number and Cholesky success;
- the weak eigenvector's operator composition;
- anomalous matrix elements relative to their ensemble distributions.

Interpretation:

- A small but consistently positive eigenvalue can be safe.
- A modest condition number can still be dangerous if a few samples cross zero.
- A late-time full matrix can become indefinite because weak high-state directions drown in noise while the ground-state principal correlator remains usable.
- Compare the 5% quantile of the minimum eigenvalue with its median. Stability across samples matters more than the ensemble-mean value alone.

Do not infer a raw bad configuration directly from a delete-one jackknife sample. Confirm with pseudo-values/raw contributions and controlled leave-one-configuration-out tests.

Use condition number, fixed rank, and weak-mode composition to reject unsafe
candidates.  Do not rank safe candidates by conditioning alone: a more
aggressive cut can remove a useful physical direction and move an otherwise
early plateau to later time.  Compare both smaller and larger controlled bases
when a leave-one-operator-out scan has no clear winner; that outcome is natural
for a collective near-null direction.

## 4. Diagnose the GEVP

Inspect the principal eigenvalue samples and eigenvectors, not only their mean.

For a suspected cusp at time `t`:

1. Count negative principal samples at `t-1`, `t`, and `t+1`.
2. Compute the complete overlap matrix between eigenvectors at adjacent times.
3. If two states exchange diagonal and off-diagonal overlaps while their two-dimensional subspace remains stable, classify the event as state rotation/matching near a degeneracy.
4. Check whether fixed coefficients remove the relabeling while preserving the physical subspace.
5. Check whether a basis/eigenmode change preserves the plateau rather than merely hiding the local feature.

Ignore adjacent-overlap drops that pass through the exact normalization time `t0`: all generalized eigenvalues equal one there, so individual eigenvectors can be arbitrary inside the degenerate space.

Cross-`t0` ordering:

- `unordN` is the local GEVP label.
- `ordN` is the state after matching to `t0_ref` and is usually a symlink to an `unordM` directory.
- Missing `ord0` usually means matching did not complete; it does not prove the ground state is absent.
- Changing `t0_ref` should not change unord fits. It changes state labels/mapping.

## 5. Assess the Plateau Without Letting the Fit Define It

Plot with common axes across `t0`:

- principal correlator divided by the selected model or ground exponential;
- effective mass;
- active and inactive points;
- selected fit range;
- pointwise errors.

Distinguish:

- **Plateau**: a sustained, statistically flat interval repeated across nearby `t0` values.
- **Cusp**: a localized discontinuity or sharp curvature on an otherwise stable baseline.
- **Valley**: a broad decline followed by a rise. A local single-exponential fit at the bottom is not a plateau.
- **Model relaxation**: a monotonic approach to an asymptote that a resolved second exponential can describe.

A fit can be statistically acceptable while the plateau criterion fails.

Judge the centers and errors separately.  Increasing errors at late time are
expected in a complicated system and are not, by themselves, a rejection.  A
coherent rise or fall of the central values over the interval being claimed as
a plateau is a shape failure, even when those later errors are larger.  If the
trend is instead called model relaxation, require a resolved amplitude and gap
and show that the inferred asymptote is stable across windows and nearby `t0`.

For the common TWOPT ordinary 2exp convention,

```text
F(t) / exp[-m(t-t0)] = (1-A) + A*exp[-dm(t-t0)].
```

The late asymptote is therefore `1-A`.  A visibly low ratio or a large `A` is
direct evidence of contamination, not merely a plotting-scale choice.  It can
be usable when `A` and `dm` are well resolved and the relaxation is stable, but
it should lose to an otherwise comparable basis with an earlier, flatter, less
contaminated plateau.

Use identical y limits for every basis/`t0` comparison.  Autoscaling can make
two statistically similar plateaus look qualitatively different or hide a
small but coherent slope.

For large subset scans, quantify this gate before full fitting.  For every
candidate and `t0`, fit a weighted straight line to the effective mass in the
candidate plateau window and compare weighted early/late subwindow means.  Use
the slope pull and endpoint pull to rank candidates, but retain the common-axis
overlay as the final check.  A matrix hard pass with a sloped overlay is a
rejected spectroscopy candidate, not a successful plateau.

## 6. Measure Fit Leverage

Never assume all points inside `[tmin,tmax]` constrain the fit equally. For correlated fits, pointwise errors alone are not the exact weights, but block-removal tests reveal effective leverage.

Keep multimodel fit averaging enabled throughout these comparisons. Inspect
the 1exp and 2exp candidates within each native averaging run; do not disable
averaging or collapse the candidate suite for a late-window or endpoint test.
Follow the configuration and retained-candidate checks in
[twopt-specific.md](twopt-specific.md#2-paic-and-model-averaging).

Perform:

- fixed-`tmin`, varying-`tmax` fits;
- fixed-`tmax`, varying-`tmin` fits;
- late-only 1exp candidates within the multimodel averaging runs;
- early+late 2exp candidates within the multimodel averaging runs;
- removal of the last 3-5 points;
- comparison of selected and model-averaged masses.
- common-window ordinary and periodic suites when finite-time curvature is
  plausible;
- a full-extent endpoint stress test to expose late-only PAIC solutions,
  boundary hits, and model-average inflation.

If adding five late points changes chi-square by much less than five and barely shifts the mass, those points mostly verify consistency; they do not determine the mass.

Conversely, do not prefer the largest possible endpoint merely because the
periodic model can bend upward. Reject an endpoint extension when PAIC moves to
a late-only window, the amplitude/gap reorganize dramatically, the
model-average error explodes, or cross-`t0` matching becomes unstable.

Classify the result honestly:

- **plateau-driven**: a late 1exp window determines the mass;
- **model-driven**: precise early points plus a multi-exponential ansatz infer the asymptotic mass;
- **insufficient**: late-only and multi-exponential masses disagree without a defensible systematic envelope.

For multi-exponential fits, require the extra amplitude and gap to be resolved. As a starting diagnostic, flag candidates with:

```text
abs(A)/sigma_A <= 2
dm/sigma_dm <= 2
```

Also flag boundary hits, enormous errors, and strong parameter correlations. Do not overinterpret `A` and `dm` separately when their correlation is near one.

## 7. Use Z Overlaps Correctly

Check both:

- Z(t) plateaus for each operator/state;
- normalized Z-vector directions across `t0`.

TWOPT's `plot_Z_histograms.pl` normalizes each operator by its largest overlap across retained states. A bar at one means "largest state overlap for this operator," not equal absolute overlap across operators.

For basis selection, calculate both complementary normalizations.  For
operator `i` and state `n`, use

```text
operator-normalized: H(i,n) = |Z(i,n)| / max_m |Z(i,m)|
state-normalized:    S(i,n) = |Z(i,n)| / max_j |Z(j,n)|
```

`H` reproduces the histogram's state preference for each operator.  `S`
identifies which operators actually dominate one state.  Keep the unnormalized
scaled Z and its uncertainty beside both ratios; neither normalized plot
contains absolute significance.

For the declared target and guardrail states:

1. Form each operator's `K`-state Z fingerprint over several `t0` values.
2. Form each state's operator-space Z vector and compare its direction across
   `t0`, allowing for an overall sign.
3. Mark unique anchors: operators that dominate one target state and have no
   comparably strong substitute.
4. Mark spectroscopic redundancy only when operators have nearly parallel
   target-state fingerprints *and* the matrix/GEVP diagnostics support the
   same deletion.
5. Force-protect unique anchors during conditioning scans.  If conditioning
   and state coverage conflict, retain separate representatives or report the
   tradeoff instead of silently sacrificing a state.

A matrix-correlated pair can have nearly orthogonal target-state Z
fingerprints.  Conversely, nearly identical Z fingerprints do not prove that
two operators are interchangeable for matrix conditioning or higher-state
orthogonalization.  Both tests are necessary.

When one state is supported by only one large Z direction and a much smaller
secondary direction, classify it as structurally fragile.  Small-overlap
operators may still help indirectly by deflating higher states, so test them
with controlled leave-one-out/add-back GEVPs rather than deleting them from Z
height alone.

A good Z histogram supports state identification. It does not prove:

- that the matrix is well conditioned;
- that every retained high state is stable;
- that the mass has a late-time plateau;
- that the fit model is adequate.

Conversely, a missing ground-Z fit for one retained operator does not prove the
operator should be deleted.  It may primarily span an excited direction that
helps the GEVP isolate the ground state.  Record the resolved-component count,
form the normalized Z vector with unresolved components explicitly marked (or
set to zero only for a clearly labelled direction diagnostic), and compare its
direction across `t0`.

During basis comparisons, follow physical state identity rather than `ordN`.
If a stable higher state moves into a lower ordered slot after trimming, do not
call the new `ordN` an improved version of the missing state.  Require mass
continuity, a compatible Z fingerprint, and preservation of the number of
separately resolved nearby states.

Score the target states jointly.  A basis optimized for state 0 must retain the
mass and Z identity of every declared in-window neighbor; conversely, an
excellent state-1 plot does not rescue a contaminated state 0.  Protect a
unique projected/two-hadron anchor even when it participates in a correlated
matrix block, and remove a redundant representative only after the shared
state-space fingerprint is demonstrated.

## 8. Choose and Report a Result

For a low state, report:

- basis and preprocessing;
- declared CM-energy window, lattice anisotropy, and which states were targets
  versus guardrails;
- GEVP type and retained rank;
- selected `t0`, separately reported `t0_ref`, and ordering behavior;
- selected fit name/range and model-averaged result;
- late-only 1exp and resolved multi-exponential comparison;
- fit-window/model systematic;
- matrix and principal-sample health;
- cross-`t0` mass and Z-vector stability;
- explicit caveats for late-time information or high-state failures.
- the model assumed by downstream overlap/operator-extraction code;
- a separate production choice and fit-model/operator-basis systematic when
  downstream compatibility and best fit quality point to different results.
- a `prin_corr_levelSTATE_t0_overlay.png` in the selected basis directory for
  every accepted in-window state;
- the updated root-level `elastic_region_irrep_state_best_t0.txt` entry for
  every such state, using columns `irrep_name state best_t0`.

Do not translate a downstream ordinary-exponential convention into a physics
claim that periodic propagation is absent. Preserve the better periodic control
and its exact inputs even when the ordinary result remains the production
interface.

Prefer a slightly larger uncertainty with a traceable plateau argument over a smaller error produced by a weakly identified model.

Stage expensive work: screen matrix/decomposition and full-time shape
diagnostics first; construct interpretable smaller, larger, add-back, and
analogous-family candidates; then fit only a short list at the most informative
`t0`, checking every target state on common axes.  Run the full `t0` range only
for joint finalists.  Transfer analogous bases by operator family and physical
role, never by numeric index alone.  Promote the exact validated winner,
preserve compact decision data, and only then remove eligible rejected
reproducible output trees outside the protected `all/` and diagnostic folders.
