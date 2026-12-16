# 111_E2P state-0 basis refinement (2026-08-23)

## Decision

Promote the 23-operator `drop_4_11` basis and use `t0=12` for inspection and production fitting. Keep `t0_ref=10` only for stable conventional `ord0`/`ord1` matching.

Relative to the previous 25D manual basis, remove the following zero-based local operators:

- 4: `b_pionxD1_J1__J1_H1D3E2__111`
- 11: `rho_rho_2xD2_J2__J2_H1D3E2__111`

The retained `b_pion_2xD1` operator covers the first removed direction. The retained `rho_rhoxD2_J2__J2_H1D3E2__111` operator is the state-fingerprint equivalent of the second removed direction. The projected two-pion state-1 anchor is retained.

## Why

The old 25D basis has a persistent weak mode at t=12..15, dominated by local operators 6, 14, 4, 10, 15, 3, 1, and 5. The strongest conditioning-only cut, operator 6, removed the bad jackknife directions but delayed the selected state-0 fit from `tmin=6` to `tmin=10`. It therefore failed the simultaneous plateau/noise criterion.

`drop_4_11` is the tested compromise that preserves the early state-0 shape and materially reduces the late noise:

| quantity at t0=12 | old 25D | final 23D |
|---|---:|---:|
| selected state-0 fit | `2exp_tmin6_tmax27` | `2exp_tmin6_tmax27` |
| state-0 mass | 0.198170(622) | 0.198354(574) |
| state-0 dm | 0.2665(16) | 0.26677(151) |
| state-0 A | 0.02053(346) | 0.020541(324) |
| nonpositive samples at t=18 | 65/553 | 0/553 |
| relative error at t=18 | 3.77% | 0.54% |
| nonpositive samples at t=23 | 195/553 | 62/553 |
| relative error at t=23 | 9.47% | 3.57% |
| first nonpositive state-0 time | 18 | 23 |
| C(t0) condition estimate | about 3011 | about 1580 |

The selected state-0 mass span over t0=8..15 improves from 0.002324 to 0.001744. The state-1 span improves from 0.002166 to 0.001508. The final state-0 Z fingerprint has an absolute cosine of at least 0.999644 with the t0=10 reference over all t0=8..15; at t0=12, the old/final shared-Z cosines are 0.999954 for state 0 and 0.999879 for state 1.

State 1 remains a guardrail rather than the optimization target. At t0=12 it is `ord1 -> unord2` and fits with `2exp_tmin7_tmax27`, mass 0.233625(467). The projected two-pion anchor remains in the basis.

## Controls rejected

- `drop_6`, `drop_6_11`, `drop_6_14`: excellent conditioning and late-noise suppression, but state-0 selected fit moves to `tmin=10`.
- `drop_4_14`, `drop_4_15`: reduce conditioning metrics but also move state 0 to `tmin=10` and increase mass uncertainty.
- `drop_4`: preserves the early plateau and is already much quieter, but `drop_4_11` gives modestly better late-time noise and mass precision.
- `drop_11`: preserves the plateau but does not remove the t=18 noise burst.

## Related t0 choices recorded from the visual review

- `011_B2P`: t0=10
- `111_A1P`: t0=11 (low priority)
- `111_E2P`: t0=12

## Promotion and cleanup

The final 23D output was promoted to `111_E2P/manual`. The manual directory contains exactly `orthog.list`, `out`, and `twopt.ini.xml`. Rejected one-t0 fit outputs, the superseded 25D manual output, and the multi-gigabyte raw controlled-diagnostic matrices were removed after their compact logs, rankings, and this decision record were preserved. This recovered about 5.2 GiB.
