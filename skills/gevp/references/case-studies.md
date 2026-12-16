# Preserved Case Studies

## Contents

1. Locally accepted low-state extraction
2. Local cusp from unstable state resolution
3. Cusp hidden by loss of plateau
4. Weak matrix direction with stable low state
5. Collective basis recovery without eigenvalue cuts
6. Staged LOO/LTO with no justified replacement
7. Explicit L3 extension finds a stronger candidate
8. Periodic control improves the fit while manual remains the production interface
9. Recursive deletion separates matrix health from plateau shape
10. Production-basis snapshots and two late-stage cleanup lessons
11. Rho first-four-state coverage and Z-protected trimming
12. Physics-first target-scoped refinement
13. Operator-weight normalization and visible versus hidden failures

The files below preserve selected evidence from pion and rho analyses, but the diagnostic lessons apply to general variational correlator fits.

## 1. Locally Accepted Low-State Extraction

Location: `assets/cases/good-plateau/`

Source case: `000_A1mM/manual`, level 0, `t0=12`, ordinary 2exp, no meaningful eigenvalue cut.

Useful evidence from the original local selection:

- `summary.pdf` and `summary.png`: the `t0=12` selected ordinary 2exp fit with a resolved small excited-state term;
- `level0-mass-vs-t0.dat`: the original cross-`t0` mass comparison;
- `level0-overlay.pdf`: common-axis cross-`t0` comparison;
- `matching.log`: level 0 remains consistently matched;
- `twopt.ini.xml` and `orthog.list`: exact reproducibility inputs.

Later full-`Nt=40` staged reanalysis showed that this basis is not uniformly
stable across `t0=8..15`: other `t0` values contain cusp/state-tracking failures,
and `t0=12` has a localized error excursion at `t=27..29`.  The selected
`t0=12` mass is nevertheless stable under `tmax=25..30` at about `0.46 sigma`,
and its 2exp amplitude and gap are resolved.

Lesson: this is a defensible *local extraction with documented limitations*,
not a universal good-plateau template.  Preserve the exact `t0`, model, full
time view, and window-sensitivity evidence when quoting it.

## 2. Local Cusp from Unstable State Resolution

Location: `assets/cases/cusp-state-mixing/`

Source case: `000_A1mM/trim_correlated`, `t0=11`.

Observed evidence:

- isolated negative level-0 jackknife principal values near `t=16,17`;
- strong local eigenvector rotation/state exchange;
- controlled configuration exclusions did not reliably cure the problem;
- operator/basis changes moved or reshaped the failure.

Use `controlled-comparison.png`, `findings.txt`, and the compact CSV files.

Lesson: diagnose the matrix samples and overlap block before deleting configurations. A cusp can reflect unstable resolution of a nearly degenerate subspace rather than one bad raw configuration.

## 3. Cusp Hidden by Loss of Plateau

Location: `assets/cases/valley-not-plateau/`

Source case: a five-operator leave-one-operator-out test that dropped op5.

The sharp cusp became less visible, but the normalized principal correlator developed a broad valley. The selected periodic 1exp fit was local and did not establish a wide plateau.

Lesson: disappearance of a sharp feature is not a cure if the baseline becomes curved or less precise. Require a stable plateau after any operator deletion or regularization.

## 4. Weak Matrix Direction with Stable Low State

Location: `assets/cases/stable-low-state-weak-high-modes/`

Source case: `112_nnmA2M/manual`, `t0=12`.

Matrix evidence:

- reference-matrix condition number around `1.06e3`;
- all 553 jackknife reference matrices positive;
- minimum-eigenvalue 5% quantile nearly equal to its median;
- level 0 remains positive through the useful fit region and has adjacent-time overlaps near one away from `t0`;
- weak high-state directions become noisy/indefinite at later times.

Fit evidence:

- selected `2exp_tmin14_tmax30` has a large backward-extrapolation band;
- late points carry little leverage;
- late-only 1exp gives a slightly higher mass than the early+late 2exp model;
- Z histograms look structured, but are normalized per operator.

Lesson: a weak matrix direction does not automatically invalidate the lowest state. Validate levels separately, and treat late-only versus multi-exponential mass differences as a model systematic.

## 5. Collective Basis Recovery Without Eigenvalue Cuts

Location: `assets/cases/collective-basis-recovery/`

Source case: `001_A2M/trim_noisy_and_correlated`, 13 original operators, level 0, `t0=8..15`.

This case is the positive control for non-unique operator problems. The full 13D reference matrices were positive in every jackknife sample, so there was no evidence for a few singular configurations. Nevertheless, the full basis had a median reference condition number around `8.6e3`, up to 435 negative ordered-ground samples, and a minimum adjacent-time overlap around `0.607`. Positivity alone therefore did not make the full GEVP reliable.

The diagnosis used all single deletions, all double deletions, explicit group/add-back controls, and a beam search over 5--10D subsets. It compared 492 distinct bases. The preferred fixed 8D subspace kept zero-based operators `1,2,3,4,6,8,9,11` and deleted `0,5,7,10,12`.

Evidence for the preferred subspace:

- all 553 jackknife reference matrices were positive for every `t0=8..15`;
- retained rank was exactly eight without a meaningful eigenvalue cut;
- no ordered-ground sample was negative in the fit region;
- worst median adjacent-time overlap was `0.999710`;
- median reference condition number fell to about `147`;
- all eight ground-state Z fits succeeded and normalized Z-vector directions were stable across `t0`;
- applying `ratio_cut=0.002` retained all eight modes and changed nothing.

The fit check prevented a false victory. The ordinary 1exp result at low `t0` still formed a broad valley and was selected only from late `tmin`; a credible late 1exp plateau emerged mainly at `t0=14,15`. The ordinary 2exp mass was stable across `t0`, with resolved amplitude and gap. At `t0=12`, the selected `t=7..30` fit gave `m=0.102484(119)`, `dm=0.39304(1107)`, `A=0.007993(565)`, and chi-square/dof `0.55`.

Contrast controls:

- deleting only `1,3,5,7,9,11` left 147 negative ground samples and poor state overlap;
- deleting one additional `pion_pion_2x` operator removed the sharp cusp but produced a late-time upturn and unstable 2exp behavior;
- `ratio_cut=0.002` on the original 13D basis changed retained rank with `t0` and still left hundreds of negative samples.

Lesson: distinguish “no isolated bad configurations” from “no matrix problem.” Here the pathology was a collective, time-dependent weak direction in operator space. A carefully validated fixed subspace solved the GEVP problem more cleanly than configuration deletion, one-at-a-time operator deletion, or a variable-rank eigenvalue cut. Do not label the deleted operators intrinsically bad; the result is a property of their joint span at the available statistical precision.

Preserved evidence:

- `scan-report.md`, `finalists.csv`, and `operator-map.csv`: search design, controls, exact basis, and numerical results;
- `one-exp-overlay.*` and `two-exp-overlay.*`: common-axis model comparison across `t0`;
- `effective-mass-t0-12.pdf` and `summary-t0-12.pdf`: representative effective-mass and selected-fit views;
- `twopt.ini.xml` and `orthog.list`: reproducibility inputs for the preferred ordinary 2exp fit.

## 6. Staged LOO/LTO with No Justified Replacement

Location: `assets/cases/staged-loo-lto-no-replacement/`

Source case: `000_A1mM/trim_correlated`, seven operators, level 0,
`t0=8..15`.  The scan tested the baseline, all seven single deletions, all 21
double deletions with the existing five-operator manual basis deduplicated, and
stopped there.  Fits used ordinary 1exp, explicit-PAIC 2exp, and default-prior
2exp models; plots covered all `t=0..39`, with cusp and late windows assessed
separately.

No LOO or LTO basis passed the full acceptance standard.  The smoothest
alternative, `drop_0_2`, removed the sharp cusp and had no negative ground
samples through `t=30`, but its full-time overlay became a broad, `t0`-dependent
valley.  Its `t0=12` mass shifted by `1.85 sigma` between `tmax=25` and 30.  The
manual control shifted by only `0.46 sigma`, retained resolved 2exp parameters,
and therefore remained the production choice specifically at `t0=12`:

```text
m  = 0.0691704 +/- 0.000131876
dm = 0.40290   +/- 0.010912
A  = 0.0039852 +/- 0.0003553
```

Changing `t0_ref` among 9, 10, and 11 did not change the ordered ground-mass
tables.  A `ratio_cut=0.002` produced a `t0`-dependent retained rank and was not
accepted.  Configuration pseudo-value diagnostics repeatedly highlighted some
samples, but the pattern was shared across bases and did not justify deleting
configurations.

Lesson: a staged search is allowed to return “no replacement.”  A smoother
principal correlator is not better when the cusp has become a broad valley or
the mass is more window-dependent.  Stop before blind higher-order deletion,
retain the locally robust control, and document precisely which global
acceptance criteria it fails.

Preserved evidence:

- `report.md` and `subset-ranking.csv`: complete decision and matrix/GEVP ranking;
- `tmax-t0-12-summary.csv`: quantitative window-sensitivity comparison;
- `manual5-two-exp-overlay.*`: full-time view of the retained control;
- `drop-0-2-two-exp-overlay.*`: the smooth-but-window-dependent counterexample;
- `operator-map.csv`: exact zero-based operator mapping.

## 7. Explicit L3 Extension Finds a Stronger Candidate

Location: `assets/cases/l3-extension/`

Source case: the same `000_A1mM/trim_correlated` analysis as case 6.  After the
LOO/LTO stop decision, the user explicitly requested a higher-order search.
All 35 leave-three-out combinations were screened; six four-dimensional bases
passed hard matrix/GEVP criteria.

The leading basis, `drop_0_5_6`, keeps original operators `1,2,3,4`.  It has no
negative ground samples through `t=30`, a minimum adjacent-time overlap of
`0.999656`, no cusp warning, stable ground Z-vector direction, and no failed
ground Z fits.  At `t0=12`, explicit PAIC selects `2exp_tmin7_tmax28`:

```text
m  = 0.0685686(1309)
dm = 0.469397(8209)
A  = 0.0079561(4029)
```

The mass is stable across `t0=8..15` and moves only `0.63 sigma` when the
allowed `tmax` changes from 25 to 30.  The late full-time rise is smooth with
ground overlaps above `0.9999`, so it is classified as late-time/finite-extent
curvature rather than a GEVP swap.  Retained original operator 4 dominates the
ground-state Z histogram, so dropping original operator 5 does not remove all
pion ground-state overlap.

This result is `3.24 sigma` below the previous manual value. Its ordinary-fit
amplitude is almost twice as large, its between-model mass spread is about
`1.58` times larger, and the full-time normalized correlator rises clearly
after `t=30`.  However, the L3 basis also removes the cusp, so the smooth rise
may expose finite-time curvature that was previously obscured.  Even in the
common `t=7..25` window L3 has the larger amplitude, which means the difference
is not solely a `t>30` effect, but ordinary fits cannot cleanly separate
excited-state and thermal curvature.  Keep manual as the temporary production
default and L3 as an equally important systematic until a common-window
ordinary/periodic comparison is made.

Lesson: a previous staged stop is not a theorem, but a cleaner GEVP is not
automatically a better spectroscopy fit. The explicitly authorized L3 stage
found a stronger matrix basis, while the fit-model spread, amplitude, and late
shape prevent an immediate production replacement.  They also do not prove
manual physically superior when the ordinary model omits finite-time
propagation. One L3 hard pass
(`drop_0_4_6`) also produced a near-zero fitted mass, reinforcing that matrix
health alone is insufficient.  The later periodic comparison and final
production decision are preserved separately in case 8.

Preserved evidence:

- `l3-report.md`: complete decision and numerical checks;
- `two-exp-overlay.*`: full-time cross-`t0` view;
- `summary-t0-12.pdf`: selected-fit and candidate-model view;
- `finalists-l3.csv`: exact ranked L3 bases.

## 8. Periodic Control Improves the Fit While Manual Remains the Production Interface

Location: `assets/cases/finite-temperature-production-decision/`

Source result retained at:

```text
$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit
```

This case completes the `000_A1mM` sequence from cases 6 and 7.  The cleaner
four-dimensional `drop_0_5_6` basis keeps original operators `1,2,3,4`, has
fixed rank four, no negative ground samples through `t=30`, minimum adjacent
ground overlap `0.999656`, and no cusp in `t=15..25`.  Its smooth late rise is
not a GEVP swap.

At `t0=12`, ordinary 2exp gives `m=0.0685686(1309)` with a larger model spread
and nearly twice the manual excited amplitude.  Replacing only the fit model
with the standard `T=128` periodic 2exp kernel gives:

```text
periodic_2exp_tmin7_tmax28
m  = 0.0690357(1257)
dm = 0.491299(8562)
A  = 0.0067847(3536)
chi2/dof = 0.373
model-average m = 0.0689927(1401)
```

The mass moves upward by `2.57 sigma`, the amplitude falls by about 15%, the
model-average error shrinks by roughly 38%, and the mass becomes only `0.74
sigma` below manual ordinary `0.0691704(1319)`.  Thus finite-time curvature is
an important source of the apparent ordinary-fit basis disagreement.

The endpoint control is essential.  Setting XML `tmax=40` makes all stored
times through 39 available and causes PAIC to select `t=14..36`; A doubles, dm
halves, the model-average mass error grows to `0.00521`, and `t0=13` matching
fails.  Keep allowed `tmax=30`, for which PAIC selects only `t=7..28`.

The final analysis policy retains `000_A1mM/manual`, `t0=12`, ordinary 2exp as
the production result because the downstream HadSpec operator-extraction
workflow is assumed to use ordinary-exponential conventions.  The periodic
L3 result is retained as the statistically better finite-time/operator-basis
control.  This is a compatibility decision, not evidence that manual is the
cleaner GEVP basis or that periodic propagation is absent.

Lesson: separate three questions explicitly: which basis gives the cleaner
GEVP, which model best describes the correlator, and which convention the
downstream production interface can consume.  Preserve the better model
control when those answers differ.

Preserved evidence:

- `decision.md`: full search sequence, interpretation, and final policy;
- `fit-comparison.csv`: ordinary, periodic, short-window, and full-extent stress tests;
- `twopt.ini.xml`, `orthog.list`, `operator_map.csv`, `finalists_l3.csv`;
- `summary.pdf`, `finite-temperature-fit-summary-t0-12.png`, and `SUMMARY_GNU_DATA`;
- `periodic_T128_level0_overlay.*`, `m_ord0`, and `matching.log`;
- `histo_t010_0.pdf`, Z/fit parameter tables, and selected-fit log.

## 9. Recursive Deletion Separates Matrix Health from Plateau Shape

Source case: `012_nm0A2M/trim_noisy_and_correlated`, 15 original operators,
level 0, `t0=8..15`, ordinary correlated fits.  The first 13-dimensional
matrix-hard-pass basis, original `drop_10_12`, was rejected because its
normalized principal correlator retained a large monotonic slope.  This is a
direct counterexample to treating a full-rank, positive-reference GEVP as a
plateau certificate.

All 455 leave-three-out bases were screened.  Candidate shape was ranked with
effective-mass slope and early/late endpoint pulls in `t=15..30`, then leading
branches were recursively reduced through drop-4, drop-5, and drop-6.  Keeping
several branches mattered: a branch with one late negative sample had a much
flatter fit-region shape than the initially clean branch and became fully hard
passing after one further deletion.

The preferred nine-dimensional basis drops original zero-based indices
`6,8,9,11,12,13` and keeps `0,1,2,3,4,5,7,10,14`.  It has fixed rank nine,
positive reference matrices in all 553 jackknife samples, no negative ground
sample through `t=30`, minimum screening overlap `0.996705`, no cusp in
`t=15..25`, and a `t0=12` slope pull of `0.233`.  At `t0=12`, explicit PAIC
selects:

```text
2exp_tmin9_tmax29
m  = 0.181876(838)
dm = 0.227639(59679)
A  = 0.019631(9347)
chi2/dof = 0.869
```

The mass changes by less than one combined sigma for allowed `tmax=25..30`,
and `t0_ref=9,10,11` produce identical ground-mass files.  Full-matrix high
modes lose positivity at late times and the ground branch becomes unreliable
only beyond the fit region, especially near `t=34..39`.

Only four of nine ground-Z components fit successfully, but their normalized
direction has minimum absolute cosine `0.999991` relative to `t0=10`.  The
remaining retained operators mainly constrain the excited subspace; this is a
documented caveat, not automatic evidence to delete them.

Lesson: require matrix health and plateau shape as independent gates.  When a
higher-order search is authorized, recursive branch search can be more
informative than either stopping at the first hard pass or blindly enumerating
every deeper subset.  Keep a near-pass branch when its plateau is substantially
better, and let the next deletion determine whether the residual numerical
failure is removable.

Local evidence under the source-case directory:

```text
$HOME/dbs/pion/fits/012_nm0A2M/operator_recursive_scan/FINAL_SELECTION.md
```

## 10. Production-Basis Snapshots and Late-Stage Cleanup Lessons

Location: `assets/cases/production-basis-snapshots/`

This snapshot set records the currently installed production basis for
`000_A1mM`, `001_A2M`, `002_A2M`, `011_A2M`, `012_nm0A2M`, `111_A2M`, and
`112_nnmA2M`.  Each case contains the exact XML and operator list, a generated
cross-`t0` level-0 summary, the `t0=12` selected-fit log/parameter tables/data
and PDF, the ordered mass table, matching log, and a ground-state Z histogram
when available.  Read `INDEX.md` before deleting scan directories.

The `012_nm0A2M` cleanup is the counterexample to deleting every operator with
a weak ground-state Z fit.  The old nine-operator basis had only four reliable
ground-Z components.  Exhaustive safe-subset checks showed that the four-op
basis retaining original indices `0,2,10,14` preserved the mass and early-time
2exp control, while adding the other five directions produced no resolved
improvement.  All retained state-0 and state-1 Z fits then succeeded.  The
snapshot includes the rejected nine-op control and the full cleanup decision.

The `111_A2M` cleanup is the counterexample to diagnosing every model-average
outlier as an operator-basis failure.  The ten-op basis was positive,
fixed-rank, cusp-free, and had successful ground-Z fits.  One short-window
2exp candidate had `A=0.9455(1616)`, so its nominal ground weight was
unresolved; its small PAIC probability nevertheless dominated the mixture
variance.  Increasing `Ntmin` removed that weakly identified window without
changing the selected physical fit.  The snapshot preserves `Ntmin=10,12,15`
controls and the installed production output.

Important reproducibility note: the installed `111_A2M/manual/twopt.ini.xml`
captured on 2026-07-20 has principal-fit `Ntmin=13`, although older narrative
files describe the original `Ntmin=10` result and an intermediate validated
`Ntmin=12` control.  Treat the copied XML and output as authoritative; retain
the older documents only as the diagnostic history.

Lesson: after matrix/GEVP and plateau acceptance, perform a final Z and model-
mixture audit.  Remove operators only when a reduced basis preserves both
ground isolation and excited-state suppression.  If a single unidentified fit
causes the model-average spread, repair the candidate-window policy rather
than changing a healthy operator basis.

## 11. Rho First-Four-State Coverage and Z-Protected Trimming

Source case:

```text
$HOME/dbs/840/rho/fits/000_T1mP/trim_noisy_and_correlated
```

The full `/all` basis contains 29 operators.  Its reference condition is about
`1.23e6`, retained rank varies from 25 to 29, and every leave-one-out basis
still fails at least one reference/rank gate.  The failure is collective; it
cannot be assigned to one coordinate operator.

At `t0=12`, absolute scaled Z normalized within each ordered state exposes a
state-coverage pattern that the matrix correlations alone miss:

| ordered state | dominant original `/all` operators | within-state normalized absolute Z |
|---:|---|---|
| 0 | 22, 18, 23, 19, 16, 17, 4, 5, 6 | 1.000, 0.985, 0.911, 0.884, 0.819, 0.756, 0.690, 0.661, 0.634 |
| 1 | 26, then 18, 19, 0, 1, 2 | 1.000, 0.245, 0.234, 0.215, 0.208, 0.206 |
| 2 | 27, then 28; every other operator | 1.000, 0.392; below 0.008 |
| 3 | 28, then 23, 22, 6, 5, 27, 4, 19 | 1.000, 0.282, 0.274, 0.274, 0.272, 0.268, 0.268, 0.245 |

Operators 26, 27, and 28 are distinct projected two-particle anchors for
states 1, 2, and 3.  The matrix diagnostic labels 26/28 as correlated, but
their first-four-state Z fingerprints have cosine only `0.097968`; 26/27 is
`0.034599`, and 27/28 is `0.534182`.  Treating 26/28 as one replaceable group
therefore improves conditioning by discarding state information.

In contrast, the following first-four Z fingerprints are genuinely close:

```text
1/2   0.999993       4/5   0.999847       5/6   0.999829
0/1   0.999625       4/6   0.999383
0/2   0.999537      18/19  0.998182      22/23  0.999290
```

These similarities agree with the matrix evidence for redundant rho-like
families, although representative choice still requires a full GEVP test.
The matrix-correlated 20/24 pair is a caution in the other direction: its
first-four Z cosine is only `0.691`, so Z does not establish spectroscopic
interchangeability.

State 2 is structurally fragile.  It has one dominant direction, operator 27,
one weaker secondary direction, 28, and effectively no direct rho-like
support.  Its Z direction is moderately stable across `t0`, but the fitted
principal eigenvalue is not.  Minimum absolute Z-vector cosines relative to
`t0=12` over `t0=8..15` are:

```text
state 0: 0.999976
state 1: 0.999715
state 2: 0.980141
state 3: 0.929422
```

Thus a stable state label does not certify a mass plateau.  State 3 has the
largest Z rotation even though its mass is more stable, while state 2 keeps a
recognizable Z identity but has unstable time dependence.

The `/all` selected-mass medians and MADs over `t0=8..15` are:

| ordered state | median | MAD | selected `tmin` behavior |
|---:|---:|---:|---|
| 0 | 0.1509960 | 0.0002050 | median 4, range 3--9 |
| 1 | 0.2065650 | 0.0000310 | median 8, range 7--9 |
| 2 | 0.2069730 | 0.0116815 | median 9.5, range 7--28 |
| 3 | 0.2923465 | 0.0004670 | median 7, range 6--7 |

The attractive low masses and early windows of `/all` do not rescue state 2:
its window range and mass MAD fail the plateau gate.  Small mass differences
for states 0 and 1 are comparable to individual fit errors and must not be
used as the sole basis-ranking metric.

A direct test of the tempting policy “retain every noisy operator and trim
only the reported correlated groups” enumerated 96 twenty-operator bases.
Every candidate had variable retained rank, typically 18--20.  Full fits of
the three leading controls reorganized the spectrum: the stable approximately
`0.293` state moved from ordered state 3 into ordered state 2, only one
approximately `0.206` branch remained, and that branch was unstable.  A good
ordered-state-2 plot was therefore a relabeled neighboring state, not recovery
of the missing physical state.

The weakest direct first-four probes were original operators 8, 15, 21, and
25, with maximum within-state normalized overlaps `0.008`, `0.040`, `0.081`,
and `0.104`.  They are rational deletion candidates from `/all`, but not
automatic deletions: original operator 25 remained in the accepted compact
basis because small low-state Z does not exclude useful higher-state
orthogonalization.  Conversely, adding original operator 5 to form a
13-operator control improved states 0 and 1 while leaving state 2 unresolved;
the user later restored the accepted 12-operator production basis.  Noise and
correlation labels therefore predict neither benefit nor harm by themselves.

The accepted 12-operator basis keeps original indices
`3,7,10,11,14,18,20,22,25,26,27,28`.  It protects all three projected anchors
and uses selected representatives of redundant rho families.  It is a stable
rollback point, not a solution to the state-2 coverage limitation.

Lesson: use a Z-protected deletion path.  First force-keep unique target-state
anchors, then remove repeated rho-like directions incrementally while testing
fixed rank over every jackknife sample.  Require preservation of both nearby
approximately `0.206` states by mass continuity and Z fingerprint.  Do not
reduce a matrix-correlated group to one member, accept a lower mass, or compare
the same `ordN` across bases without these identity checks.

Local evidence:

- `ALL_Z_FIRST4_OPERATOR_AUDIT.md` and `all_z_first4_analysis/`;
- `NOISY_UNIQUE_GROUP_SCAN_DECISION.md`;
- `FULL_BASIS_RESTART_DECISION.md`;
- `RESTORE_ACCEPTED12_20260813.md`;
- `analyze_all_z.py` for the reproducible two-normalization and stability
  tables.

## 12. Physics-First Target-Scoped Refinement

Location: `assets/cases/physics-first-targeted-refinement/`

Source cases: accepted ordinary (not weight-shifted) state-0 refinements for
`002_E2P` and `111_E2P` in the rho workspace.

The `002_E2P` data separate central-value shape from uncertainty growth.  At
the accepted `t0=11`, the normalized state-0 values over `t=18..23` fluctuate
between `0.969599` and `0.972896` without a monotonic rise, while their errors
increase monotonically from `0.00198886` to `0.00448139`.  The accepted 16D
basis reduced late variance but did not move the plateau earlier.  This is an
example where late error growth is acceptable and should not be misreported as
a rising plateau.  See `plateau-window-002-e2p.csv` and the fixed-axis PNG; its
legend says “current 17D” because it was generated before the 16D candidate was
promoted.

The `111_E2P` refinement demonstrates the opposite failure mode.  The old 25D
basis and final 23D basis both select `2exp_tmin6_tmax27` for state 0 at
`t0=12`, while the tempting `drop_6` control improves the reference condition
estimate from about `3011` to `616` but moves the selected fit to
`2exp_tmin10_tmax27` and roughly doubles the mass error.  It was rejected.  The
final `drop_4_11` compromise has condition about `1580`, preserves the earlier
resolved 2exp/model-relaxation window, reduces nonpositive samples at `t=18`
from `65/553` to `0/553`, and reduces the relative error there from `3.77%` to
`0.54%`.  The selected `tmin` is not asserted to be a visual 1exp plateau
onset; raw common-axis shape remains a separate gate.

The weak reference direction explains why its largest coefficient was not an
automatic deletion verdict.  At `t=12`, old operator 6 has coefficient `0.62`,
larger than the two finally removed coordinates.  Deleting it produced the
best conditioning and the worse plateau.  The accepted pair instead removes
old operators 4 and 11, for which retained family/fingerprint counterparts
exist.  The unique projected two-pion state-1 anchor, old operator 20 (final
operator 18), is protected.

The physics scope was fixed before promotion.  With
`m_pi=0.06906`, `m_K=0.09698`, `xi=3.444`, `L=24`, and total momentum
`d=(1,1,1)`, the CM target is `0.13812 <= E_cm <= 0.19396`.  At selected
`t0=12`, states 0 and 1 give `E_cm=0.148354` and `0.192990`, respectively, so
both are targets; state 2 gives `0.249576` and is only a diagnostic.  State 1
is close to the upper threshold and remains a provisional target at this
stage.  It is stable at `0.233625(467)` even though its local label is
`unord2`.

The retained local decision calls state 1 a guardrail because that was its role
during the state-0 search.  The subsequent CM calculation reclassifies it as a
near-upper-threshold target.  This chronological distinction is explicit in
the case package.

This also separates the two time conventions.  `t0_ref=10` remains the
matching anchor, while `t0=12` is the selected plateau time.  From `t0=8..15`,
the final state-0 Z vector has absolute cosine at least `0.999644` with the
`t0=10` reference.  At `t0=12`, old/final shared-coordinate Z cosines are
`0.999954` for state 0 and `0.999879` for state 1.  Ordered labels must
therefore be followed through their changing `unordN` targets, not compared by
raw level number.

The preserved `011_B2P` same-momentum `A1` analogue supplies the transfer
control.  At `t0=10`, state 0 selects `tmin=7` while state 1 selects `tmin=12`.
The analogous family pattern is therefore a useful seed but still requires an
independent joint-state plateau check.

Lesson: define the CM target first; use conditioning to screen unsafe bases;
then choose by early plateau shape, noise, cross-`t0` mass/Z identity, and all
in-window states jointly.  Growing errors can be acceptable, central drift is
not.  Generate candidates from weak modes and analogous operator families, but
do not delete the largest coefficient or copy another channel blindly.  Keep
weight shifting separate, run heavy fits serially, promote only the exact
validated winner to `manual`, and retain compact evidence before deleting
reproducible trial output.

Local evidence includes exact final XML/list inputs, raw selected-fit
log/data, cross-`t0` masses and mappings, Z summaries, operator/weak-mode
tables, the CM calculation, and a provenance map.

## 13. Operator-Weight Normalization and Visible Versus Hidden Failures

The [operator-weight guide](operator-weights.md) preserves two 865 pion cases
under `assets/cases/weight-normalization-865/`, with complete normalized/raw
projection data, existing plots, native coefficients, exact ordered bases,
exported XML, decisions, and source hashes.

The 012 full18 `(t0,tZ)=(11,16)` case is the main positive example: all
middle-time cross-projection error bars are within ±0.2 and nearly all late
bars are within ±0.6, while a small residual diagonal trend remains. The
000 seven-operator `(11,14)` case records the user's chosen compromise:
useful middle-time behavior and a near-unit diagonal coexist with sustained,
partly off-scale late errors. It must not be called uniformly clean.

Lesson: inspect every projection and both error-bar ends, rank when and how
widely noise develops before tiny diagonal offsets, and retain limitations
that fixed plot axes conceal. Quiet orthogonality does not prove a flat
principal plateau or authorize changing the accepted spectrum mass.
