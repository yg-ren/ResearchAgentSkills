# 012_nm0A2M Z-fit cleanup

## Problem

The previous nine-operator production basis had no valid Z fit for local op1
at any state. Only local ops 0, 2, 7 and 8 had successful ground-state Z fits,
which caused the all-state Z histogram normalization to fail.

## Search

Starting from the nine-operator manual basis, the scan tested:

- all nine leave-one-out bases;
- all 32 subsets formed by optionally removing the five ground-Z-failing
  directions `1,3,4,5,6` while retaining `0,2,7,8`;
- all 255 dimension-2 through dimension-9 subsets containing local op8.

Every tested dimension-2 through dimension-9 reference basis was hard-pass
and cusp-free. This allowed fit quality and excited-state suppression to decide
among numerically safe bases.

## Excited-state control

The two-operator `{7,8}` basis has large early-time curvature. Adding op2 helps
but does not remove it. The four-operator `{0,2,7,8}` result is visually and
numerically indistinguishable from the five-, seven- and nine-operator ground
principal correlators. In a common `2exp_tmin9_tmax30` fit:

| basis | A | dm |
|---|---:|---:|
| `{0,2,7,8}` | 0.0146857(6206) | 0.264489(60781) |
| `{0,2,3,7,8}` | 0.0146441(6201) | 0.264993(60999) |
| `{0,2,3,5,6,7,8}` | 0.0145790(6188) | 0.265450(61214) |

The added operators therefore do not produce a resolved reduction in the
excited-state fraction or a resolved increase in its decay gap.

## Decision

Select `{0,2,7,8}`. It preserves the two parity-mixed directions that actually
improve the ground-state projection, removes five Z-unstable/redundant
directions, reproduces the previous production mass, and makes every retained
state-0/state-1 Z component fit successfully.

The old nine-operator production directory is preserved at
`../manual_pre_z_cleanup_9op/`; the selected result is installed at
`../manual/`.

Key plots are in `plots/`, especially:

- `keep_0_2_7_8_ordinary_2exp_explicit_paic_overlay.pdf`;
- `keep_0_2_3_5_6_7_8_ordinary_2exp_explicit_paic_overlay.pdf`;
- `keep_7_8_ordinary_2exp_explicit_paic_overlay.pdf`.

