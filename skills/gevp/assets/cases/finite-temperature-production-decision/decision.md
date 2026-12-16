# 000_A1mM periodic-model control and production decision

## Scope

This case preserves the final 2026-07-17 reanalysis of the
`000_A1mM/trim_correlated` seven-operator basis.  The reusable lesson is to
separate matrix/GEVP quality, fit-model adequacy, and downstream convention
compatibility.

The retained full result directory is:

```text
$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit
```

## Search sequence

1. Screen the seven-operator baseline and every leave-one-out basis.
2. Because LOO did not cure the cusp without a valley/upturn or fit instability,
   screen all 21 leave-two-out bases.
3. Retain the existing five-operator `manual` basis as a control when no LOO/LTO
   basis passes the full-time acceptance standard.
4. Only after explicit authorization, screen all 35 leave-three-out bases.
5. Fit the six hard matrix/GEVP passes and test `tmax`, `t0_ref`, Z stability,
   and per-configuration behavior.
6. Compare the leading fixed four-dimensional subspace with ordinary and
   periodic 2exp models; never mix the two model families in PAIC averaging.
7. Stress-test the periodic suite by allowing every stored late time.

## Matrix/GEVP result

The best L3 matrix basis is `drop_0_5_6`, which retains original zero-based
operators `1,2,3,4`.  Across `t0=8..15` it has fixed rank four, all reference
jackknife matrices positive, no solve failure, no negative ground samples
through `t=30`, minimum adjacent-time ground overlap `0.999656`, and no cusp
in `t=15..25`.  At `t0=12`, late ground overlaps through `t=39` exceed
`0.9999`.  The smooth rise after about `t=29` is therefore not a state swap.

Do not call original operators 0, 5, or 6 individually bad.  The improvement is
a property of the retained four-dimensional span.

## Fit-model result

At `t0=12`, the ordinary L3 fit selects:

```text
2exp_tmin7_tmax28
m  = 0.0685686(1309)
dm = 0.469397(8209)
A  = 0.0079561(4029)
chi2/dof = 0.478
```

The standard equal-amplitude periodic kernel with `T=128` selects:

```text
periodic_2exp_tmin7_tmax28
m  = 0.0690357(1257)
dm = 0.491299(8562)
A  = 0.0067847(3536)
chi2/dof = 0.373
model-average m = 0.0689927(1401)
```

Relative to ordinary L3, periodic modeling raises the mass by `2.57 sigma`,
reduces A by about 15%, and reduces the model-average total mass error from
about `0.0002275` to `0.0001401`.  Its mass is only `0.74 sigma` below the
manual ordinary value `0.0691704(1319)`.  This is strong evidence that omitted
finite-time curvature biased the ordinary L3 mass downward.

Allowing XML `tmax=40` uses the available data only through `t=39`.  PAIC
then selects `periodic_2exp_tmin14_tmax36`, doubles A, halves dm, and inflates
the model-average total mass error to `0.00521`.  It also destabilizes the
`t0=13` branch matching.  Treat this as a stress-test failure, not an improved
fit.  The accepted periodic compromise keeps allowed `tmax=30`, for which
PAIC selects data only through 28.

## Z and plotting controls

The periodic switch does not change the GEVP eigenvectors or the Z fit model:
Z still uses `const` and `const_plus_exp`.  The fitted principal mass enters
the Z nuisance-gap prior, and the final overlap normalization changes, so tiny
numerical differences are possible.  In a controlled `t0=12` comparison the
four ground-state Z central values agreed to the displayed precision.

`plot_prin_corr.pl` now displays ordinary and periodic fits using the common
vertical-axis convention

```text
lambda(t) / exp[-m(t-t0)]
```

The periodic fit itself remains periodic.  This common scaling exposes the
predicted finite-time upturn instead of dividing it out with `1/K).

## Final decision

Use the existing `000_A1mM/manual`, `t0=12`, ordinary explicit-PAIC 2exp
result as the production choice:

```text
m = 0.0691704(1319)
```

Retain `000_A1mM/finite_temperature_fit` as the cleaner and statistically
better periodic-model control/systematic.  The production choice is based on
compatibility with the downstream HadSpec workflow's ordinary-exponential
assumptions, not on evidence that the periodic fit is physically inferior.
Do not average the two results together or describe manual as the globally
cleaner GEVP basis.

## Preserved evidence

- `twopt.ini.xml`, `orthog.list`: exact periodic production-control input.
- `case-summary.md`: regenerated cross-`t0` fit inventory from the retained directory.
- `operator_map.csv`, `finalists_l3.csv`: source basis and complete ranked L3 controls.
- `summary.pdf`, `finite-temperature-fit-summary-t0-12.png`: selected periodic fit with common exponential display scaling.
- `SUMMARY_GNU_DATA`, `m.vars`, `dm.vars`, `A.vars`, `log`: selected and candidate fit evidence.
- `m_ord0`, `matching.log`: cross-t0 masses and state mapping.
- `periodic_T128_level0_overlay.*`: common-axis full-time comparison.
- `histo_t010_0.pdf`: retained-basis Z histogram.
- `fit-comparison.csv`: compact ordinary/periodic/window comparison.
