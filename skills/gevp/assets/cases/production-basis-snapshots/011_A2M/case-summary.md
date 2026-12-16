# TWOPT case summary: `$HOME/dbs/pion/fits/011_A2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/011_A2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/011_A2M/manual/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.12 / (16 - 3) =  0.55 | A=0.0350749 +/- 0.00640004(0.0038965 ens.) , dm=0.74665 +/- 14.7004(1.63837 ens.) , m=0.1273 +/- 0.00038206... | fit starts after t0; left band is extrapolation |
| 9 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.58 / (16 - 3) =  0.58 | A=0.0258433 +/- 0.0065041(0.00382623 ens.) , dm=0.6931 +/- 1.54242(0.2948 ens.) , m=0.127293 +/- 0.00039563... | fit starts after t0; left band is extrapolation |
| 10 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.12 / (16 - 3) =  0.55 | A=0.0197389 +/- 0.00835246(0.00421046 ens.) , dm=0.682824 +/- 1.68191(0.377317 ens.) , m=0.127249 +/- 0.000... | fit starts after t0; left band is extrapolation |
| 11 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.19 / (16 - 3) =  0.55 | A=0.0156776 +/- 0.0336987(0.00565301 ens.) , dm=0.825287 +/- 1.82996(0.40384 ens.) , m=0.127214 +/- 0.00113... | fit starts after t0; left band is extrapolation |
| 12 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.40 / (16 - 3) =  0.57 | A=0.012649 +/- 0.00739048(0.00364002 ens.) , dm=1.00522 +/- 1.83743(0.412641 ens.) , m=0.1272 +/- 0.0004668... | fit starts after t0; left band is extrapolation |
| 13 | ord0->unord0 | `2exp_tmin15_tmax30` | 7.44 / (16 - 3) =  0.57 | A=0.00980266 +/- 0.00862404(0.00351589 ens.) , dm=1.01138 +/- 1.75051(0.325148 ens.) , m=0.127215 +/- 0.000... | fit starts after t0; left band is extrapolation |
| 14 | ord0->unord0 | `2exp_tmin15_tmax30` | 6.76 / (16 - 3) =  0.52 | A=0.00737645 +/- 0.00873372(0.00339385 ens.) , dm=0.82346 +/- 1.6174(0.170237 ens.) , m=0.12726 +/- 0.00062... | fit starts after t0; left band is extrapolation |
| 15 | ord0->unord0 | `2exp_tmin5_tmax29` | 16.42 / (24 - 3) =  0.78 | A=0.00728745 +/- 0.0223797(0.00725922 ens.) , dm=0.365976 +/- 0.230529(0.0435524 ens.) , m=0.127256 +/- 0.0... | - |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/011_A2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/011_A2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
