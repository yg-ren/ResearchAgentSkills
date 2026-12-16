# Physics-first target-scoped refinement

This package preserves the numerical evidence behind case study 12 in
`references/case-studies.md`. It combines two accepted, ordinary (not
weight-shifted) rho-channel refinements.

## What each source illustrates

- `002_E2P`, state 0, `t0=11`: the central values in the accepted late window
  have no monotonic rise while the errors grow monotonically. The accepted
  basis improves noise rather than pretending to move the plateau earlier.
- `111_E2P`, states 0 and 1, selected `t0=12`, matching `t0_ref=10`: the
  best-conditioned deletion is rejected because it delays the resolved
  two-exponential/model-relaxation window and worsens precision for both
  states. The promoted basis removes two redundant coordinates, protects a
  unique state-1 anchor, and improves both targets.

## Kinematic target

All quantities are in temporal lattice units. For `xi=a_s/a_t` and momentum
class `d`,

```text
P = (2*pi/(L*xi))*|d|
E_cm = sqrt(E_lab^2-P^2).
```

For `m_pi=0.06906`, `m_K=0.09698`, `xi=3.444`, `L=24`, and `d=(1,1,1)`,
the target window is `0.13812 <= E_cm <= 0.19396`. At `111_E2P`, state 0
(`0.148354`) and state 1 (`0.192990`) are targets; state 1 is close to the
upper threshold and should be rechecked in the precision stage. State 2
(`0.249576`) is outside the window and is not allowed to control the basis.

## The decisive basis tradeoff

| basis | dimension | condition at t0=12 | state-0 fit | mass | early resolved 2exp gate | decision |
|---|---:|---:|---|---:|---|---|
| old | 25 | 3010.7 | `2exp_tmin6_tmax27` | 0.198170(622) | pass | replace for noise |
| drop 4 | 24 | 1752.1 | `2exp_tmin6_tmax27` | 0.19828(60) | pass | quieter control |
| drop 6 | 24 | 615.9 | `2exp_tmin10_tmax27` | 0.19824(116) | fail | reject |
| drop 4,11 | 23 | 1580.2 | `2exp_tmin6_tmax27` | 0.198354(574) | pass | promote |

Conditioning is a safety gate, not the objective. The `drop_6` basis is
numerically cleanest and spectroscopically worse because the selected resolved
2exp window begins four time slices later, and both state errors increase. This
is model-relaxation evidence; it is not a claim that `tmin=6` is the visual
single-exponential plateau onset. Raw plateau shape must still be checked on a
common axis.

## State identity and time conventions

At `t0=12`, final ordered state 1 maps to `unord2` and has mass
`0.233625(467)`. `t0_ref=10` only anchors the matching; selected `t0=12` is
the plateau choice. Full mappings and masses are in
`state-tracking-111-e2p.csv`.

The minimum final state-0 absolute Z cosine against `t0=10` is `0.999644`
over `t0=8..15`. Old/final shared-coordinate cosines at `t0=12` are
`0.999954` (state 0) and `0.999879` (state 1). The basis change therefore
preserves both physical fingerprints despite raw-label changes.

The historical state-0 refinement decision calls state 1 a “guardrail” because
that was its operational role during the local search. After applying the CM
window, it is reclassified here as `target_near_upper_threshold`. The source
wording is preserved rather than silently rewritten.

An analogous basis is only a warm start. The `011_B2P` basis transferred from
the same-momentum `A1` operator pattern gives an early state-0 fit
(`tmin=7`) but a much later state-1 fit (`tmin=12`) at `t0=10`. The two rows in
`analog-basis-control-011-b2p.csv` are a compact reminder to validate every
target/guardrail state rather than copying another irrep by index.

## Data inventory

- `plateau-window-002-e2p.csv`: compact accepted plateau data.
- `raw/002_E2P/trim_noisy_and_correlated/state0_refinement_20260823/manual_vs_drop10_t0_11_ord0_fixed_axis.png`:
  previous 17D versus accepted 16D on one physical y axis; the legend predates
  promotion.
- `basis-tradeoffs-111-e2p.csv`, `noise-comparison-111-e2p.csv`, and
  `weak-mode-t12-111-e2p.csv`: conditioning, selected-fit-window, and noise
  evidence.
- `target-state-fit-comparison-111-e2p.csv` and copied candidate TWOPT logs:
  direct state-0/state-1 evidence for the joint gate.
- `state-tracking-111-e2p.csv` and `identity-checks-111-e2p.csv`: mass/Z
  identity evidence.
- `physics-inputs.csv` and `kinematic-targets-111-e2p.csv`: reproducible CM
  classification.
- `analog-basis-control-011-b2p.csv` and `raw/011_B2P/`: an analogous-family
  seed that still requires independent joint-state review.
- `raw/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/loo_scan/operator_map.csv`
  and `operator-decisions-111-e2p.csv`: exact old coordinate map and
  retained/dropped roles.
- `raw/111_E2P/manual/`: exact final XML/list and representative TWOPT outputs.
- `raw/002_E2P/manual/`: exact accepted state-0 data and inputs.
- `source-map.md`: raw-versus-derived provenance.

The copied data are a compact decision record, not a replacement for the raw
EDB or the installed production `manual/out` tree.
