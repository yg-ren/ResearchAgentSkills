# 000_A1mM leave-three-out extension

## Scope

The seven-operator `trim_correlated` basis was extended from LOO/LTO to all
35 leave-three-out combinations. Together with the existing manual control,
the L3 screening batch contained 36 entries. Matrix/GEVP diagnostics used all
jackknife samples, `t0=8..15`, the full `t=0..39` range, cusp window `15..25`,
and late window `26..39`. No eigenvalue cut was used.

The six highest-ranked four-dimensional bases received ordinary 1exp,
explicit-PAIC 2exp, and default-prior 2exp fits. The best two also received
`tmax=25..30`, `t0_ref=9,11`, and per-configuration checks at `t0=12`.

## Matrix/GEVP result

Six four-dimensional bases pass the hard matrix/GEVP criteria. In all six,
every reference jackknife matrix is positive, retained rank is four, no solve
fails, no ground sample is negative through `t=30`, and the cusp window has no
overlap collapse.

The leading basis is `drop_0_5_6`, which keeps original indices `1,2,3,4`:

```text
1 pion_a1xD3_J131_J1__J0_A1__000
2 pion_b1xD1_J1__J0_A1__000
3 pion_b1xD3_J132_J3__J4_A1__000
4 pion_pion_2xD0_J0__J0_A1__000
```

Its minimum adjacent-time ground overlap over the complete scan is `0.999656`;
there are no negative ground samples and no cusp warning. At `t0=12`, all
late-time ground overlaps through `t=39` exceed `0.9999`, and the local error
amplification remains near one. The normalized correlator rises smoothly by
about 2.5% after `t≈29`; this is classified as late-time/finite-extent
curvature, not a state swap or GEVP failure. Raw high matrix modes become
indefinite near `t=27,29`, but the retained ground branch remains positive and
smooth.

## Fit result

For `drop_0_5_6`, explicit PAIC at `t0=12` selects:

```text
2exp_tmin7_tmax28
m  = 0.0685686 +/- 0.000130880
dm = 0.469397  +/- 0.00820931
A  = 0.0079561 +/- 0.000402902
chi2/dof = 0.4779
```

Both extra 2exp parameters are strongly resolved. Default-prior 2exp gives
the same result. Across `t0=8..15`, the explicit-PAIC mass has median
`0.0685605`, MAD `0.0000142`, and maximum adjacent-`t0` pull `0.65 sigma`.
Changing `t0_ref` from 10 to 9 or 11 leaves the ordered ground-mass table
byte-identical. All ground-state Z fits succeed, and the minimum adjacent-`t0`
absolute Z-vector cosine is `0.99999968`.

The `t0=12` `tmax` test is:

| allowed tmax | selected fit | mass |
|---:|---|---:|
|25|`2exp_tmin7_tmax25`|`0.0687000(1630)`|
|26|`2exp_tmin7_tmax26`|`0.0686512(1529)`|
|27|`2exp_tmin7_tmax27`|`0.0686263(1396)`|
|28|`2exp_tmin7_tmax28`|`0.0685686(1309)`|
|29|`2exp_tmin7_tmax28`|`0.0685686(1309)`|
|30|`2exp_tmin7_tmax28`|`0.0685686(1309)`|

The endpoint shift is `0.63 sigma`. The selected fit stops at `t=28`, before
the smooth late-time upturn; the late points therefore diagnose the data but
do not control the ordinary fit.

The next matrix-ranked basis, `drop_0_4_5`, is rejected because its mass moves
by `3.55 sigma` between allowed `tmax=25` and 30 and PAIC changes from
`tmin=5` to `tmin=8`. `drop_0_4_6` is also rejected despite a hard matrix pass:
its selected mass is consistent with zero and `A≈0.97`, showing that matrix
health alone does not identify a useful physical ground-state fit.

## Comparison with the previous manual result

The previous manual `t0=12` result is `0.0691704(1319)`. It differs from the
new L3 result by `3.24 sigma`. The L3 basis is better conditioned and removes
the cusp/error spike, but its fit-model behavior is worse:

- its selected excited-state amplitude is `0.0079561(4029)`, almost exactly
  twice the manual value `0.0039852(3553)`;
- its model-averaged total mass error is `0.0002275`, versus `0.0001788` for
  manual;
- after subtracting the within-fit statistical component in quadrature, its
  between-model mass spread is about `0.0001855`, versus `0.0001174` for
  manual, a factor of `1.58` larger;
- candidate masses visibly span a wider range, and the full-time normalized
  correlator develops a clear rise after `t=30`.

The larger L3 amplitude is already present in the common early-capped window
`2exp_tmin7_tmax25`: L3 gives `A=0.007258(658)`, while manual gives
`A=0.003253(1140)`.  Therefore the difference cannot be attributed solely to
the visible `t>30` rise.  Nevertheless, with ordinary exponentials only, a
smooth finite-extent contribution may be partially absorbed by `m`, `dm`, and
`A` even before `t=30`.  These data do not yet separate residual excited-state
contamination from thermal/backward curvature well enough to prove which basis
has the better physical mass extraction.

The Z histogram shows that retained original operator 4 has the dominant
ground-state overlap. Removing original operator 5 therefore does not remove
all pion ground-state overlap, although it changes the excited-state content
substantially; this is why a resolved 2exp fit remains necessary.

## Current recommendation

Do not declare a definitive winner from the ordinary fits alone.  Keep
`manual5`, `t0=12`, ordinary explicit-PAIC 2exp as the temporary production
default:

```text
m = 0.0691704(1319).
```

Keep `drop_0_5_6`, `m=0.0685686(1309)`, as an equally important operator-basis
systematic/control. It has the cleaner GEVP but stronger apparent late-time
curvature and larger ordinary-fit model spread.  Before calling manual better,
compare both bases with identical fit windows under ordinary and periodic 2exp
models and ask whether the periodic kernel reduces the L3 upturn, amplitude,
model spread, and mass difference.  Absence of a cusp is necessary but not
sufficient; conversely, a visible smooth upturn is not by itself proof of a
worse basis when the fit model omits finite-time propagation.

## Evidence

- `screening/l3_metrics.csv` and `screening/l3_timeseries.csv`
- `finalists_l3.csv`
- `plots/drop_0_5_6_ordinary_2exp_explicit_paic_overlay.pdf`
- `plots/drop_0_5_6_effmass_t0_12.pdf`
- `twopt_fits/drop_0_5_6/ordinary_2exp_explicit_paic/out/t0_12/prin_corrs/ord0/summary.pdf`
- `tmax_checks/drop_0_5_6/`
- `t0_ref_checks/drop_0_5_6/`
- `configuration_checks/drop_0_5_6/t0_12/`
