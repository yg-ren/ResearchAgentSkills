# TWOPT case summary: `$HOME/dbs/pion/fits/001_A2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/001_A2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/001_A2M/manual/orthog.list`
- GEVP type: `auto`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin9_tmax30` | 8.55 / (22 - 3) =  0.45 | A=0.0377486 +/- 0.00135332(0.00102234 ens.) , dm=0.378043 +/- 0.024963(0.0122853 ens.) , m=0.10248 +/- 0.00... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin8_tmax30` | 8.50 / (22 - 3) =  0.45 | A=0.0260327 +/- 0.00146025(0.00100368 ens.) , dm=0.379535 +/- 0.0297903(0.0127826 ens.) , m=0.102473 +/- 0.... | - |
| 10 | ord0->unord0 | `2exp_tmin7_tmax30` | 10.31 / (23 - 3) =  0.52 | A=0.0178891 +/- 0.00143076(0.000918054 ens.) , dm=0.379603 +/- 0.0348278(0.0135494 ens.) , m=0.102466 +/- 0... | - |
| 11 | ord0->unord0 | `2exp_tmin7_tmax30` | 11.25 / (23 - 3) =  0.56 | A=0.0122512 +/- 0.00136289(0.000799624 ens.) , dm=0.382365 +/- 0.0473166(0.0153265 ens.) , m=0.102464 +/- 0... | - |
| 12 | ord0->unord0 | `2exp_tmin7_tmax30` | 10.98 / (23 - 3) =  0.55 | A=0.00839688 +/- 0.00117208(0.000659813 ens.) , dm=0.387057 +/- 0.053035(0.0160642 ens.) , m=0.102461 +/- 0... | - |
| 13 | ord0->unord0 | `2exp_tmin7_tmax30` | 10.48 / (23 - 3) =  0.52 | A=0.00576452 +/- 0.000987607(0.000534422 ens.) , dm=0.384335 +/- 0.038464(0.0141111 ens.) , m=0.102454 +/- ... | - |
| 14 | ord0->unord0 | `2exp_tmin8_tmax30` | 8.79 / (22 - 3) =  0.46 | A=0.00400984 +/- 0.00090754(0.000457048 ens.) , dm=0.387159 +/- 0.0896272(0.0181788 ens.) , m=0.102437 +/- ... | - |
| 15 | ord0->unord0 | `2exp_tmin8_tmax30` | 8.85 / (22 - 3) =  0.47 | A=0.00279955 +/- 0.000802997(0.000378328 ens.) , dm=0.384438 +/- 0.0865658(0.0184 ens.) , m=0.102428 +/- 0.... | - |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/001_A2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/001_A2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
