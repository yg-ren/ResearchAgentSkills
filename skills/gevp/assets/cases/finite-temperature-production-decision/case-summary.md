# TWOPT case summary: `$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit`

## Configuration

- XML: `$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `7..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 7.66 / (21 - 3) =  0.43 | A=0.0472297 +/- 0.00128036(0.000756092 ens.) , dm=0.485166 +/- 0.479583(0.0309055 ens.) , m=0.0690392 +/- 0... | summary.pdf absent |
| 9 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 7.64 / (21 - 3) =  0.42 | A=0.0299164 +/- 0.00132236(0.00071174 ens.) , dm=0.484187 +/- 0.65156(0.0336808 ens.) , m=0.0690099 +/- 0.0... | summary.pdf absent |
| 10 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 7.60 / (21 - 3) =  0.42 | A=0.0187058 +/- 0.00139513(0.000630592 ens.) , dm=0.485027 +/- 0.441947(0.0336031 ens.) , m=0.069008 +/- 0.... | summary.pdf absent |
| 11 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 6.85 / (21 - 3) =  0.38 | A=0.0116827 +/- 0.00116939(0.000494226 ens.) , dm=0.488643 +/- 0.434797(0.0314509 ens.) , m=0.0690001 +/- 0... | summary.pdf absent |
| 12 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 6.72 / (21 - 3) =  0.37 | A=0.00728291 +/- 0.000961991(0.000388435 ens.) , dm=0.499411 +/- 0.450406(0.028255 ens.) , m=0.0689927 +/- ... | - |
| 13 | ord0->unord0 | `periodic_2exp_tmin7_tmax30` | 10.89 / (23 - 3) =  0.54 | A=0.00448528 +/- 0.000772319(0.00029787 ens.) , dm=0.50221 +/- 0.545055(0.0325636 ens.) , m=0.0689883 +/- 0... | summary.pdf absent |
| 14 | ord0->unord0 | `periodic_2exp_tmin7_tmax28` | 6.97 / (21 - 3) =  0.39 | A=0.0027873 +/- 0.000643578(0.00022447 ens.) , dm=0.503232 +/- 0.343128(0.0217817 ens.) , m=0.0689885 +/- 0... | summary.pdf absent |
| 15 | ord0->unord0 | `periodic_2exp_tmin7_tmax30` | 10.30 / (23 - 3) =  0.51 | A=0.00183407 +/- 0.000518294(0.000184845 ens.) , dm=0.478499 +/- 0.0791161(0.0147355 ens.) , m=0.0689439 +/... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/000_A1mM/finite_temperature_fit/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
