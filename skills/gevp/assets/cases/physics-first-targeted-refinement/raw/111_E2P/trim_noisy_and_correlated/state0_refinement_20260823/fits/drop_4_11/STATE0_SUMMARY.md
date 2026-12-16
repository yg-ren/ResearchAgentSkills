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

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin12_tmax27` | 5.23 / (16 - 3) =  0.40 | A=0.0665867 +/- 0.0133281(0.00941916 ens.) , dm=0.225327 +/- 0.0473058(0.0276904 ens.) , m=0.19809 +/- 0.00... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin7_tmax27` | 12.32 / (20 - 3) =  0.72 | A=0.0510456 +/- 0.013169(0.00814264 ens.) , dm=0.238047 +/- 0.0571669(0.0283961 ens.) , m=0.198133 +/- 0.00... | summary.pdf absent |
| 10 | ord0->unord0 | `2exp_tmin14_tmax27` | 2.00 / (14 - 3) =  0.18 | A=0.0442131 +/- 0.0302731(0.0126039 ens.) , dm=0.238807 +/- 0.104534(0.0484834 ens.) , m=0.197879 +/- 0.001... | fit starts after t0; left band is extrapolation; summary.pdf absent |
| 11 | ord0->unord0 | `2exp_tmin10_tmax27` | 7.48 / (17 - 3) =  0.53 | A=0.0339308 +/- 0.0265146(0.0110125 ens.) , dm=0.26503 +/- 0.17448(0.0728222 ens.) , m=0.197936 +/- 0.00161... | summary.pdf absent |
| 12 | ord0->unord0 | `2exp_tmin6_tmax27` | 12.35 / (21 - 3) =  0.69 | A=0.0257213 +/- 0.0229268(0.0108195 ens.) , dm=0.257918 +/- 0.170211(0.0583432 ens.) , m=0.197989 +/- 0.001... | summary.pdf absent |
| 13 | ord0->unord1 | `2exp_tmin6_tmax27` | 6.49 / (19 - 3) =  0.41 | A=0.0173132 +/- 0.00861914(0.00448777 ens.) , dm=0.26849 +/- 0.0858502(0.0311141 ens.) , m=0.197963 +/- 0.0... | summary.pdf absent |
| 14 | ord0->unord2 | `2exp_tmin7_tmax25` | 4.13 / (14 - 3) =  0.38 | A=0.0174718 +/- 0.0212325(0.00816764 ens.) , dm=0.245159 +/- 0.0568864(0.027228 ens.) , m=0.19785 +/- 0.002... | summary.pdf absent |
| 15 | ord0->unord3 | `2exp_tmin6_tmax26` | 6.58 / (20 - 3) =  0.39 | A=0.0113633 +/- 0.0153499(0.00530399 ens.) , dm=0.263609 +/- 0.119813(0.0303962 ens.) , m=0.198291 +/- 0.00... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/840/rho/fits/111_E2P/trim_noisy_and_correlated/state0_refinement_20260823/fits/drop_4_11/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
