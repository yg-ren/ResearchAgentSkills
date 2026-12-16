# TWOPT case summary: `$HOME/dbs/pion/fits/112_nnmA2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/112_nnmA2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/112_nnmA2M/manual/orthog.list`
- GEVP type: `auto`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin9_tmax30` | 24.83 / (22 - 3) =  1.31 | A=0.0453491 +/- 0.0130591(0.00734479 ens.) , dm=0.542808 +/- 29.4111(6.18598 ens.) , m=0.197308 +/- 0.00090... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin8_tmax30` | 23.79 / (22 - 3) =  1.25 | A=0.0330559 +/- 0.0128057(0.00694301 ens.) , dm=0.498804 +/- 16.5035(2.61758 ens.) , m=0.197393 +/- 0.00089... | - |
| 10 | ord0->unord0 | `2exp_tmin8_tmax30` | 23.31 / (22 - 3) =  1.23 | A=0.0247711 +/- 0.00973666(0.00633305 ens.) , dm=0.511072 +/- 2.00124(0.374265 ens.) , m=0.197419 +/- 0.000... | - |
| 11 | ord0->unord0 | `2exp_tmin9_tmax30` | 19.40 / (21 - 3) =  1.08 | A=0.0182322 +/- 0.00939175(0.00545947 ens.) , dm=1.10686 +/- 2.42(0.498832 ens.) , m=0.197505 +/- 0.0007562... | - |
| 12 | ord0->unord0 | `2exp_tmin14_tmax30` | 9.86 / (17 - 3) =  0.70 | A=0.0140723 +/- 0.00809441(0.00487719 ens.) , dm=1.82635 +/- 3.20712(0.638807 ens.) , m=0.19748 +/- 0.00073... | fit starts after t0; left band is extrapolation |
| 13 | ord0->unord0 | `2exp_tmin9_tmax30` | 14.55 / (21 - 3) =  0.81 | A=0.0143538 +/- 0.0148765(0.00679755 ens.) , dm=1.17439 +/- 2.88524(0.33052 ens.) , m=0.197206 +/- 0.001043... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/112_nnmA2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/112_nnmA2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
