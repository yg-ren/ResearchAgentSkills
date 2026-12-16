# Operator-basis scan report

## Decision criteria

A cusp is not considered cured if the replacement basis develops a broad valley or late-time upturn. Final ranking uses matrix/GEVP health first, then raw shape, then fit stability.

## Matrix/GEVP ranking

| rank | subset | dim | hard pass | max negative | min overlap | valley | upturn | condition |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `drop_0_5_7_10_12` | 8 | 1 | 0 | 0.9997 | 0.0013 | 0.0013 | 147 |
| 2 | `drop_0_5_10_12` | 9 | 1 | 0 | 0.9991 | 0.00132 | 0.00132 | 223 |
| 3 | `drop_0_5_9_10_12` | 8 | 1 | 0 | 0.9993 | 0.00132 | 0.00133 | 156 |
| 4 | `drop_0_5_7_9_10_12` | 7 | 1 | 0 | 0.9998 | 0.00133 | 0.00133 | 140 |
| 5 | `drop_0_2_5_9_10_12` | 7 | 1 | 0 | 0.9993 | 0.00134 | 0.00134 | 137 |
| 6 | `drop_0_2_5_7_10_12` | 7 | 1 | 0 | 0.9997 | 0.00134 | 0.00134 | 126 |
| 7 | `drop_0_2_5_10_12` | 8 | 1 | 0 | 0.9991 | 0.00134 | 0.00135 | 199 |
| 8 | `drop_0_2_5_7_9_10_12` | 6 | 1 | 0 | 0.9998 | 0.00137 | 0.00137 | 116 |
| 9 | `drop_0_2_7_10_12` | 8 | 1 | 0 | 0.9997 | 0.00151 | 0.00151 | 183 |
| 10 | `drop_0_7_10_12` | 9 | 1 | 0 | 0.9997 | 0.00153 | 0.00153 | 206 |
| 11 | `drop_0_2_7_9_10_12` | 7 | 1 | 0 | 0.9997 | 0.00155 | 0.00155 | 179 |
| 12 | `drop_0_7_9_10_12` | 8 | 1 | 0 | 0.9997 | 0.00156 | 0.00157 | 202 |
| 13 | `drop_2_7_10_12` | 9 | 1 | 0 | 0.9947 | 0.00164 | 0.00164 | 1.67e+03 |
| 14 | `drop_2_7_9_10_12` | 8 | 1 | 0 | 0.9944 | 0.00166 | 0.00167 | 1.64e+03 |
| 15 | `drop_2_10_12` | 10 | 1 | 0 | 0.9941 | 0.0017 | 0.00171 | 1.69e+03 |
| 16 | `drop_2_9_10_12` | 9 | 1 | 0 | 0.9938 | 0.00175 | 0.00175 | 1.66e+03 |
| 17 | `drop_0_2_5_7_9_10_11_12` | 5 | 1 | 0 | 0.9999 | 0.00177 | 0.00178 | 82.6 |
| 18 | `drop_2_5_7_10_12` | 8 | 1 | 0 | 0.9997 | 0.00178 | 0.00178 | 180 |
| 19 | `drop_0_5_7_9_10_11_12` | 6 | 1 | 0 | 0.9999 | 0.00179 | 0.00179 | 102 |
| 20 | `drop_2_5_7_9_10_12` | 7 | 1 | 0 | 0.9997 | 0.0018 | 0.0018 | 179 |

## Full TWOPT finalists

| subset | suite | successful t0 | median selected mass | mass MAD | max error |
|---|---|---:|---:|---:|---:|
| `drop_0_5_7_10_12` | `ordinary_1exp` | 8/8 | 0.103154 | 0.000467 | 0.000121 |
| `drop_0_5_7_10_12` | `ordinary_2exp_explicit_paic` | 8/8 | 0.102472 | 1.8e-05 | 0.00013 |
| `drop_0_5_7_10_12` | `ordinary_2exp_default_prior` | 8/8 | 0.1024725 | 1.75e-05 | 0.00013 |
| `drop_0_5_10_12` | `ordinary_1exp` | 8/8 | 0.1031545 | 0.000469 | 0.000121 |
| `drop_0_5_10_12` | `ordinary_2exp_explicit_paic` | 8/8 | 0.1024725 | 1.3e-05 | 0.000131 |
| `drop_0_5_10_12` | `ordinary_2exp_default_prior` | 8/8 | 0.1024725 | 1.3e-05 | 0.000131 |
| `drop_0_5_9_10_12` | `ordinary_1exp` | 8/8 | 0.103154 | 0.000469 | 0.00012 |
| `drop_0_5_9_10_12` | `ordinary_2exp_explicit_paic` | 8/8 | 0.1024735 | 1.05e-05 | 0.000123 |
| `drop_0_5_9_10_12` | `ordinary_2exp_default_prior` | 8/8 | 0.1024735 | 1.05e-05 | 0.000123 |
| `drop_0_5_7_9_10_12` | `ordinary_1exp` | 8/8 | 0.1031545 | 0.000467 | 0.00012 |
| `drop_0_5_7_9_10_12` | `ordinary_2exp_explicit_paic` | 8/8 | 0.1024675 | 1.25e-05 | 0.000123 |
| `drop_0_5_7_9_10_12` | `ordinary_2exp_default_prior` | 8/8 | 0.1024675 | 1.25e-05 | 0.000123 |
| `known7` | `ordinary_1exp` | 8/8 | 0.102777 | 0.00022 | 0.000131 |
| `known7` | `ordinary_2exp_explicit_paic` | 8/8 | 0.1021145 | 4.3e-05 | 0.000239 |
| `known7` | `ordinary_2exp_default_prior` | 8/8 | 0.1021145 | 4.25e-05 | 0.000239 |
| `known6_upturn` | `ordinary_1exp` | 8/8 | 0.102863 | 0.000148 | 0.000177 |
| `known6_upturn` | `ordinary_2exp_explicit_paic` | 8/8 | 0.1019735 | 0.000199 | 0.0579 |
| `known6_upturn` | `ordinary_2exp_default_prior` | 8/8 | 0.101974 | 0.000277 | 0.000963 |
| `swap6_op8_for_op10` | `ordinary_1exp` | 8/8 | 0.1030765 | 0.000371 | 0.000153 |
| `swap6_op8_for_op10` | `ordinary_2exp_explicit_paic` | 8/8 | 0.102446 | 3.25e-05 | 0.000172 |
| `swap6_op8_for_op10` | `ordinary_2exp_default_prior` | 8/8 | 0.102446 | 3.25e-05 | 0.000172 |

## Preserved evidence

- `operator_map.csv`, `subset_manifest.csv`: exact source and retained operators.
- `matrix_gevp_screening.csv`, `subset_ranking.csv`: per-t0 jackknife diagnostics and aggregate ranking.
- `twopt_fits/`: independent XML, orthog list, TWOPT log, matching log and fit output for every finalist.
- `plots/`: common-axis ordered-ground overlays.
- `plots/drop_0_5_7_10_12_effmass_t0_{12,14,15}.{pdf,csv}`: effective-mass checks for the preferred basis.

The final scientific choice should use the top hard-pass basis only if its 1exp overlay is plateau-like and both 2exp suites agree without unresolved amplitude/gap parameters. Otherwise the result remains model-driven or insufficient.

## Final assessment

The preferred candidate from this scan is `drop_0_5_7_10_12` (8D):

```text
keep 1  a_a1xD2_J2__J1_H0D4A2__001
keep 2  a_b0xD2_J1__J1_H0D4A2__001
keep 3  a_b1xD2_J1__J1_H0D4A2__001
keep 4  a_rho_2xD1_J1__J1_H0D4A2__001
keep 6  pion_b1xD1_J1__J0_H0D4A2__001
keep 8  pion_pion_2xD0_J0__J0_H0D4A2__001
keep 9  pion_pion_2xD2_J2__J2_H0D4A2__001
keep 11 pion_pionxD2_J2__J2_H0D4A2__001
```

Deleted operators are 0, 5, 7, 10 and 12. This is a collective basis result; it does not identify any one of these as an intrinsically bad operator.

Matrix/GEVP evidence:

- all reference matrices are positive for all 553 jackknife samples at `t0=8..15`;
- the retained rank is exactly 8 at every `t0` with `ratio_cut=1e-15`;
- the ordered ground state has no negative samples through the fit region;
- the worst median adjacent-time overlap is 0.999710;
- the median reference condition number is about 147;
- all eight ground-state Z fits succeed, and the normalized Z-vector has adjacent-`t0` absolute cosine above 0.999999.

Fit evidence:

- ordinary 1exp is not a universal plateau description. For `t0=8..12`, PAIC selects `tmin=20`, the selected masses run from 0.104858 down to 0.103044, and early-`t0` chi-square is poor. The common-axis overlay retains the broad valley/upturn.
- a useful late 1exp plateau emerges only for the larger reference times: `t0=14` gives 0.102688(113) on `t=19..30`, while `t0=15` gives 0.102548(121) on `t=16..30`.
- the ordinary 2exp result is very stable across `t0`: selected-mass median 0.1024725, MAD 0.0000175, full range 0.102404--0.102496. The model-average median is 0.1024625 with MAD 0.0000095.
- explicit PAIC and omitted-FitQuality/default-prior results are numerically indistinguishable for this basis. The prior is not driving the answer.
- at `t0=12`, the selected fit is `2exp_tmin7_tmax30`, with `m=0.102484(119)`, `dm=0.39304(1107)`, `A=0.007993(565)`, and chi-square/dof 0.55. Both extra parameters are resolved, unlike the degenerate 2exp behavior of the known 6D upturn basis.
- at fixed `tmin=7`, changing `tmax` from 25 to 30 moves `m` only from 0.102568(152) to 0.102484(119), below one standard deviation. Late points therefore provide a real stability check, although the early precise points still supply substantial leverage.

Ordering and cut checks:

- rerunning the top two candidates with `t0_ref=9` and `t0_ref=11` produces byte-identical `m_ord0` tables to `t0_ref=10`; ground-state matching is stable.
- on the original 13D basis, `ratio_cut=0.002` retains 11, 10, 9 and finally 8 modes as `t0` increases and still leaves up to 435 negative ground samples. It does not cure this case.
- on the preferred 8D basis, `ratio_cut=0.002` retains all 8 modes for every `t0`, so it changes nothing and is unnecessary.

## Conclusion

The scan does not support the claim that deleting one unique bad operator is sufficient. The unstable direction rotates in the original 13D space, and the known `drop {1,3,5,7,9,11}` 7D basis still has a cusp. The preferred 8D basis removes the GEVP cusp without relying on an eigenvalue cut, but its ground-state extraction should be described as a resolved 2exp result supported by a later 1exp plateau at `t0=14,15`, not as an early single-exponential plateau.
