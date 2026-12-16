# TWOPT case summary: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11`

## Configuration

- XML: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/twopt.ini.xml`
- operators: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..27`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 1 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord1->unord1 | `2exp_tmin12_tmax27` | 8.10 / (16 - 3) =  0.62 | A=0.0903879 +/- 0.00703427(0.00422048 ens.) , dm=0.345064 +/- 0.0391446(0.0177881 ens.) , m=0.232926 +/- 0.... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord1->unord1 | `2exp_tmin7_tmax27` | 15.88 / (20 - 3) =  0.93 | A=0.0665921 +/- 0.00809054(0.00475686 ens.) , dm=0.333049 +/- 0.0475479(0.021117 ens.) , m=0.232811 +/- 0.0... | summary.pdf absent |
| 10 | ord1->unord1 | `2exp_tmin11_tmax27` | 8.44 / (17 - 3) =  0.60 | A=0.0508655 +/- 0.0121664(0.00597045 ens.) , dm=0.310327 +/- 0.0669755(0.0248016 ens.) , m=0.232595 +/- 0.0... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 11 | ord1->unord1 | `2exp_tmin10_tmax27` | 6.00 / (17 - 3) =  0.43 | A=0.035724 +/- 0.00977546(0.00531537 ens.) , dm=0.320671 +/- 0.0668523(0.0274192 ens.) , m=0.232804 +/- 0.0... | summary.pdf absent |
| 12 | ord1->unord2 | `2exp_tmin7_tmax27` | 7.52 / (19 - 3) =  0.47 | A=0.0264797 +/- 0.0152825(0.00675414 ens.) , dm=0.328472 +/- 0.0878448(0.0298845 ens.) , m=0.232843 +/- 0.0... | summary.pdf absent |
| 13 | ord1->unord2 | `2exp_tmin7_tmax27` | 4.44 / (19 - 3) =  0.28 | A=0.0141073 +/- 0.00889807(0.00319318 ens.) , dm=0.373399 +/- 0.0676347(0.0232322 ens.) , m=0.233671 +/- 0.... | summary.pdf absent |
| 14 | ord1->unord4 | `2exp_tmin7_tmax27` | 4.06 / (20 - 3) =  0.24 | A=0.0102681 +/- 0.00519267(0.00221054 ens.) , dm=0.367145 +/- 0.0591714(0.021711 ens.) , m=0.233429 +/- 0.0... | summary.pdf absent |
| 15 | ord1->unord4 | `2exp_tmin7_tmax26` | 5.89 / (19 - 3) =  0.37 | A=0.00854793 +/- 0.00581998(0.00248025 ens.) , dm=0.353807 +/- 0.0765408(0.0247623 ens.) , m=0.233033 +/- 0... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/out/fit_plots/m_ord1` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
