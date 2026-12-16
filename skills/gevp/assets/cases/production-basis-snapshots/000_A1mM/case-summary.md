# TWOPT case summary: `$HOME/dbs/pion/fits/000_A1mM/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/000_A1mM/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/000_A1mM/manual/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin9_tmax30` | 10.04 / (22 - 3) =  0.53 | A=0.0234723 +/- 0.00282757(0.00128617 ens.) , dm=0.301242 +/- 0.0523339(0.0202219 ens.) , m=0.0690243 +/- 0... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin8_tmax30` | 10.80 / (22 - 3) =  0.57 | A=0.017411 +/- 0.00325699(0.00150608 ens.) , dm=0.305053 +/- 0.061034(0.0239089 ens.) , m=0.0689706 +/- 0.0... | - |
| 10 | ord0->unord0 | `2exp_tmin8_tmax30` | 10.84 / (22 - 3) =  0.57 | A=0.0123343 +/- 0.00357334(0.00148517 ens.) , dm=0.320038 +/- 0.0682823(0.0236031 ens.) , m=0.0689872 +/- 0... | summary.pdf absent |
| 11 | ord0->unord0 | `2exp_tmin5_tmax30` | 16.04 / (25 - 3) =  0.73 | A=0.00870456 +/- 0.00531859(0.00179619 ens.) , dm=0.336175 +/- 0.0842094(0.0246597 ens.) , m=0.0690095 +/- ... | - |
| 12 | ord0->unord0 | `2exp_tmin5_tmax30` | 12.04 / (25 - 3) =  0.55 | A=0.00418904 +/- 0.00173709(0.00046467 ens.) , dm=0.394223 +/- 0.0490351(0.0137716 ens.) , m=0.069173 +/- 0... | - |
| 13 | ord0->unord0 | `2exp_tmin5_tmax30` | 8.56 / (25 - 3) =  0.39 | A=0.00306807 +/- 0.00140228(0.000379003 ens.) , dm=0.388181 +/- 0.044307(0.0136008 ens.) , m=0.0691225 +/- ... | - |
| 14 | ord0->unord0 | `2exp_tmin5_tmax30` | 7.45 / (25 - 3) =  0.34 | A=0.00199999 +/- 0.000912503(0.000276826 ens.) , dm=0.393634 +/- 0.0385248(0.0140379 ens.) , m=0.0691089 +/... | summary.pdf absent |
| 15 | ord0->unord1 | `2exp_tmin5_tmax30` | 8.96 / (25 - 3) =  0.41 | A=0.00163408 +/- 0.00197976(0.000323488 ens.) , dm=0.379038 +/- 0.048914(0.0149821 ens.) , m=0.0691211 +/- ... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/000_A1mM/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/000_A1mM/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
