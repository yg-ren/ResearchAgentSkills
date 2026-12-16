# Source and derivation map

Snapshot date: 2026-08-23.

## Directly copied evidence

Files under `raw/111_E2P/manual/` come from
`$HOME/dbs/840/rho/fits/111_E2P/manual/` with their relative paths
preserved:

- `orthog.list`, `twopt.ini.xml`;
- `out/fit_plots/m_ord0`, `m_ord1`;
- `out/fit_logs/matching.log`;
- `out/t0_12/prin_corrs/ord0/{log,SUMMARY_GNU_DATA}`;
- `out/t0_12/prin_corrs/ord1/{log,SUMMARY_GNU_DATA}`;
- `out/t0_12/z/ord0/z.summary` and `ord1/z.summary`.

The old operator map and retained decision live under
`raw/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/`.
That tree also preserves `fits/drop_4/twopt.log`, `fits/drop_6/twopt.log`, the
final `drop_4_11` logs/summaries, and `targeted_screen/{metrics,timeseries}.csv`.
These files directly audit the selected state-0/state-1 fits and condition
metrics after the rejected full `out/` trees were cleaned.

Files under `raw/002_E2P/manual/` come from `002_E2P/manual/`. The fixed-axis
PNG is preserved under the corresponding `raw/002_E2P/trim_noisy_and_correlated/`
path and compares the previous 17D control with the then-candidate,
now-promoted 16D basis.

Files under `raw/011_B2P/` preserve the exact XML/list and two compact state
summaries for
`trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13`.
`analog-basis-control-011-b2p.csv` transcribes its `t0=10` selected fits. The
control is included to illustrate that family analogy is a candidate prior,
not an automatic production choice.

## Derived compact tables

- `plateau-window-002-e2p.csv` transcribes active `t=18..23` rows from the
  copied final `SUMMARY_GNU_DATA`.
- `basis-tradeoffs-111-e2p.csv` combines the retained decision, exact
  `t0=12` fit summaries, and `targeted_screen/metrics.csv` column
  `reference_condition_median`.
- `noise-comparison-111-e2p.csv`, mass spans, and old/final Z cosines are the
  compact audit values preserved in the copied `111_E2P` decision. The final
  relative errors/nonpositive counts were independently checked from
  `manual/out/t0_12/prin_corrs/unord0/pc.jack`.
- `state-tracking-111-e2p.csv` transcribes exact `m_ord0`, `m_ord1`, and
  `fit_logs/m_ord0`, `fit_logs/m_ord1` values from the old 25D control and
  final 23D output. The old source is
  `operator_basis_scan_v2/monotonic_fit/tmax_checks/drop_1_12/tmax_27/out/`.
- `weak-mode-t12-111-e2p.csv` transcribes the largest `C(t=12) ev0`
  coefficients from
  `operator_basis_scan_v2/monotonic_fit/twopt_fits/drop_1_12/ordinary_2exp_explicit_paic/out/decomp.log`.
- `physics-inputs.csv` records the user-supplied masses/anisotropy and ensemble
  spatial extent. `kinematic-targets-111-e2p.csv` applies
  `E_cm=sqrt(E_lab^2-[2*pi*sqrt(3)/(L*xi)]^2)` to selected `t0=12` masses.

## Preserved limitations and chronology

- The original `111_E2P` decision calls state 1 a guardrail because it was
  written during a state-0 refinement. The later CM classification makes it a
  provisional near-upper-threshold target. Both statements are preserved with
  their roles and timing explicit.
- Selected 2exp `tmin` values are model-relaxation windows, not raw visual
  plateau onsets. The package uses the `002_E2P` fixed-axis data as the direct
  central-shape example and requires new cases to preserve common-axis plots.
- Full rejected-candidate principal-correlator `out/` trees and raw per-sample
  matrix dumps were removed after compact metrics/logs were retained. The
  package supports the recorded decision but is not a replacement for those
  raw diagnostics or the EDB.
- The copied production XML is byte-exact and intentionally retains two stale
  comments: the active `ratio_cut` is `1e-15` although its comment mentions
  `0.1`, and `max_num_avg_fits` is `50` although its comment mentions `30`.
  Element values, not comments, are authoritative.

Rejected heavy `out/` trees are intentionally not duplicated. The compact
tables state when a baseline comparison is preserved only through the retained
decision audit.
