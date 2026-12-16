# 000_A1mM staged operator-basis report

## Decision rule

Matrix/GEVP health is evaluated before fit appearance. The cusp window is `t=15..25` and the late diagnostic window is `t=26..39`. Fits stop at `t=30`, while plots show the full `Nt=40`.

## Matrix/GEVP ranking

|rank|subset|dim|hard|cusp warn|late warn|max negative|min overlap|cusp amp|cusp curvature|condition|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|`drop_0_2`|5|0|1|1|0|0.9384|3.16|0.986|886|
|2|`drop_0_6`|5|0|1|1|5|0.2618|7.61|7.37|691|
|3|`drop_1_2`|5|0|1|0|67|0.7514|41.1|1.51|456|
|4|`drop_0_3`|5|0|1|1|68|0.3447|245|8.56|1.03e+03|
|5|`drop_0`|6|0|1|1|78|0.3448|259|8.55|1.06e+03|
|6|`drop_1_5`|5|0|0|1|102|0.9947|4.99|0.488|124|
|7|`drop_0_1`|5|0|1|1|111|0.3005|297|8.76|778|
|8|`drop_1`|6|0|1|1|112|0.3386|7.98|8.48|878|
|9|`drop_1_3`|5|0|1|1|112|0.3385|7.96|8.47|856|
|10|`drop_4_5`|5|0|1|1|118|0.9900|5.45|0.776|54.7|
|11|`drop_3_5`|5|0|1|1|124|0.9882|5.06|0.7|798|
|12|`drop_3`|6|0|1|1|128|0.0004|6.88|8.18|1.18e+03|
|13|`baseline7`|7|0|1|1|129|0.3395|6.77|8.18|1.21e+03|
|14|`drop_0_4`|5|0|1|1|130|0.2179|20.5|4.89|530|
|15|`manual5`|5|0|1|0|131|0.6335|12.2|0.895|159|
|16|`drop_0_5`|5|0|1|1|151|0.9524|5.16|0.619|699|
|17|`drop_1_6`|5|0|1|1|158|0.2291|64.2|6.62|519|
|18|`drop_6`|6|0|1|1|170|0.2646|10.3|8.24|799|
|19|`drop_2_5`|5|0|1|1|172|0.8120|6.46|0.736|319|
|20|`drop_2`|6|0|1|1|175|0.6737|11.5|0.87|1.01e+03|

## Full TWOPT finalists

|subset|suite|successful t0|mass median|mass MAD|max error|
|---|---|---:|---:|---:|---:|
|`drop_0_2`|`ordinary_1exp`|8/8|0.06964755|0.000392|0.000143|
|`drop_0_2`|`ordinary_2exp_explicit_paic`|8/8|0.0690399|4.38e-05|0.000163|
|`drop_0_2`|`ordinary_2exp_default_prior`|8/8|0.06904005|4.38e-05|0.000163|
|`drop_0_6`|`ordinary_1exp`|8/8|0.06928335|0.000146|0.000186|
|`drop_0_6`|`ordinary_2exp_explicit_paic`|8/8|0.0691759|0.000164|0.00337|
|`drop_0_6`|`ordinary_2exp_default_prior`|8/8|0.0691332|0.000368|0.00165|
|`drop_1_2`|`ordinary_1exp`|8/8|0.0695707|0.0003|0.000173|
|`drop_1_2`|`ordinary_2exp_explicit_paic`|8/8|0.0691188|6.94e-05|0.000156|
|`drop_1_2`|`ordinary_2exp_default_prior`|8/8|0.0691189|6.93e-05|0.000156|
|`drop_0_3`|`ordinary_1exp`|8/8|0.06939175|0.000205|0.000202|
|`drop_0_3`|`ordinary_2exp_explicit_paic`|8/8|0.069162|0.0002|0.00783|
|`drop_0_3`|`ordinary_2exp_default_prior`|8/8|0.06912485|0.000392|0.00184|
|`drop_0`|`ordinary_1exp`|8/8|0.06938845|0.000197|0.000202|
|`drop_0`|`ordinary_2exp_explicit_paic`|8/8|0.0691678|0.000196|0.00802|
|`drop_0`|`ordinary_2exp_default_prior`|8/8|0.0691162|0.0004|0.00184|
|`baseline7`|`ordinary_1exp`|8/8|0.06930245|0.000136|0.000226|
|`baseline7`|`ordinary_2exp_explicit_paic`|8/8|0.069123|0.000262|0.00265|
|`baseline7`|`ordinary_2exp_default_prior`|8/8|0.069123|0.000262|0.00196|
|`manual5`|`ordinary_1exp`|8/8|0.06962535|0.000398|0.000159|
|`manual5`|`ordinary_2exp_explicit_paic`|8/8|0.0691075|7.54e-05|0.000169|
|`manual5`|`ordinary_2exp_default_prior`|8/8|0.06910755|7.54e-05|0.000169|

## Preserved evidence

- `ground_timeseries.csv`: every retained ground-branch timeslice through `t=39`.
- `configuration_checks/`: per-jackknife and pseudo-configuration diagnostics at `t0=12`.
- `tmax_checks/` and `t0_ref_checks/`: fit leverage and ordering controls.
- `plots/`: full-Nt common-axis overlays and effective masses.

## Final assessment

No LOO or LTO basis satisfies the full acceptance standard across `t0=8..15`.
The current `manual5` result therefore remains the preferred production choice,
but specifically at `t0=12`; it must not be described as a uniformly stable
cross-`t0` basis.

The most informative alternative is `drop_0_2`, which keeps source-basis
operators `1,3,4,5,6`.  Relative to `manual5`, it replaces
`pion_a0xD3_J131_J0__J0_A1__000` with
`pion_pion_2xD0_J0__J0_A1__000`.  It has no negative ordered-ground samples in
`t=5..30`, and at `t0=12` its `t=27,28,29` overlaps are all above `0.99994`.
However, its worst non-normalization overlap is `0.9384` (`t0=11`, `t=22`),
its full-`Nt` overlay is a broad valley rather than a common plateau, and its
`t0=12` selected mass moves from `0.0693785(1403)` at `tmax=25` to
`0.0689989(1501)` at `tmax=30`, a `1.85 sigma` shift.  It is therefore a clean
demonstration that removing a cusp can expose model/window dependence rather
than cure the extraction.

For `manual5`, the corresponding `t0=12` mass moves only from
`0.0692598(1456)` to `0.0691704(1319)`, or `0.46 sigma`.  Its selected ordinary
2exp fit remains

```text
2exp_tmin5_tmax30
m  = 0.0691704 +/- 0.000131876
dm = 0.40290   +/- 0.010912
A  = 0.0039852 +/- 0.0003553
chi2/dof = 0.55
```

Both excited-state parameters are strongly resolved.  The ordinary 1exp mass
at `t0=12` is `0.0695578(1365)`, so the preferred result remains a resolved
2exp extraction, not an early single-exponential plateau.

Changing `t0_ref` between 9, 10, and 11 produces byte-identical `m_ord0` tables
for `drop_0_2`, `drop_0_6`, and `manual5`; ordering is not driving the result.
Ground-state Z-vector directions are also stable: the minimum adjacent-`t0`
absolute cosine is `0.9999994`, `0.9999255`, and `0.9999941`, respectively.

The `ratio_cut=0.002` diagnostic is unsuitable here.  It changes retained rank
with `t0`: both leading alternatives fall from five to four modes starting near
`t0=11`, while `manual5` falls to four modes at `t0=15`.

Configuration diagnostics repeatedly rank configurations 120 and 230 as
large raw-matrix pseudo-value candidates, but the pattern is shared across
bases and does not establish a configuration-level cause.  No configuration
is deleted.

## Decision

Keep the existing `manual5`, `t0=12`, ordinary 2exp result
`m=0.069170(132)`.  Quote the `t=27..29` error excursion and the `tmax` check as
a documented systematic validation.  Do not replace it with a smoother LTO
curve, do not apply `ratio_cut=0.002`, and do not continue to blind
leave-three-out or add operators from `all/`.
