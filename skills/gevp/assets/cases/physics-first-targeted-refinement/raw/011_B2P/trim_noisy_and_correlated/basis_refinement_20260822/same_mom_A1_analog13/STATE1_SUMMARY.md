# TWOPT case summary: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13`

## Configuration

- XML: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/twopt.ini.xml`
- operators: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..28`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `9`

## Level 1 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord1->unord1 | `2exp_tmin12_tmax28` | 9.76 / (17 - 3) =  0.70 | A=0.0791485 +/- 0.00903688(0.00707059 ens.) , dm=0.280517 +/- 0.0513085(0.0306151 ens.) , m=0.250954 +/- 0.... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord1->unord1 | `2exp_tmin12_tmax28` | 8.91 / (17 - 3) =  0.64 | A=0.0622014 +/- 0.0108238(0.00878844 ens.) , dm=0.256737 +/- 0.0596983(0.0367836 ens.) , m=0.250731 +/- 0.0... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 10 | ord1->unord1 | `2exp_tmin12_tmax28` | 8.33 / (17 - 3) =  0.59 | A=0.0505142 +/- 0.014561(0.0115014 ens.) , dm=0.237116 +/- 0.0769124(0.045685 ens.) , m=0.250538 +/- 0.0009... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 11 | ord1->unord1 | `2exp_tmin13_tmax28` | 6.61 / (15 - 3) =  0.55 | A=0.0398802 +/- 0.0176127(0.013165 ens.) , dm=0.238606 +/- 0.0991055(0.0563273 ens.) , m=0.250534 +/- 0.001... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 12 | ord1->unord1 | `2exp_tmin13_tmax28` | 5.68 / (15 - 3) =  0.47 | A=0.0281698 +/- 0.0132323(0.00860039 ens.) , dm=0.295163 +/- 0.10262(0.0702217 ens.) , m=0.250863 +/- 0.000... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 13 | ord1->unord2 | `2exp_tmin12_tmax27` | 4.25 / (15 - 3) =  0.35 | A=0.0234559 +/- 0.0191757(0.0104522 ens.) , dm=0.283243 +/- 0.113725(0.06347 ens.) , m=0.250708 +/- 0.00139... | summary.pdf absent |
| 14 | ord1->unord2 | `2exp_tmin12_tmax27` | 2.46 / (14 - 3) =  0.22 | A=0.024431 +/- 0.0264859(0.0152881 ens.) , dm=0.245798 +/- 0.113835(0.0692504 ens.) , m=0.250336 +/- 0.0018... | summary.pdf absent |
| 15 | ord1->unord3 | `2exp_tmin12_tmax28` | 2.13 / (15 - 3) =  0.18 | A=0.00749216 +/- 0.00928591(0.00368847 ens.) , dm=0.37677 +/- 0.166307(0.0725602 ens.) , m=0.25161 +/- 0.00... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/out/fit_plots/m_ord1` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
