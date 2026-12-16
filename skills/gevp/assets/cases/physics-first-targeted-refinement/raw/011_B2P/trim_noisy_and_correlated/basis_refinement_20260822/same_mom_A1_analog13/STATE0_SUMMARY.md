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

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin7_tmax28` | 10.52 / (21 - 3) =  0.58 | A=0.0759002 +/- 0.0137357(0.00911108 ens.) , dm=0.218997 +/- 0.0339074(0.0206673 ens.) , m=0.185284 +/- 0.0... | summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin7_tmax28` | 11.01 / (21 - 3) =  0.61 | A=0.0610721 +/- 0.0159309(0.00986506 ens.) , dm=0.22112 +/- 0.0427103(0.0242103 ens.) , m=0.185152 +/- 0.00... | summary.pdf absent |
| 10 | ord0->unord0 | `2exp_tmin7_tmax28` | 11.50 / (21 - 3) =  0.64 | A=0.0494617 +/- 0.0180507(0.0106714 ens.) , dm=0.223471 +/- 0.0541081(0.0285989 ens.) , m=0.185052 +/- 0.00... | summary.pdf absent |
| 11 | ord0->unord0 | `2exp_tmin7_tmax28` | 11.40 / (21 - 3) =  0.63 | A=0.0413395 +/- 0.040902(0.0141345 ens.) , dm=0.225338 +/- 0.0726892(0.0299273 ens.) , m=0.184911 +/- 0.001... | summary.pdf absent |
| 12 | ord0->unord0 | `2exp_tmin7_tmax28` | 12.54 / (21 - 3) =  0.70 | A=0.0382099 +/- 0.0579336(0.0230198 ens.) , dm=0.223444 +/- 0.100949(0.0451082 ens.) , m=0.18469 +/- 0.0027... | summary.pdf absent |
| 13 | ord0->unord1 | `2exp_tmin8_tmax28` | 8.16 / (19 - 3) =  0.51 | A=0.0336586 +/- 0.0779467(0.0333468 ens.) , dm=0.227914 +/- 0.151309(0.0509173 ens.) , m=0.184455 +/- 0.003... | summary.pdf absent |
| 14 | ord0->unord1 | `2exp_tmin7_tmax28` | 10.64 / (20 - 3) =  0.63 | A=0.0288922 +/- 0.0713755(0.0271605 ens.) , dm=0.228404 +/- 0.175862(0.0480946 ens.) , m=0.184449 +/- 0.003... | summary.pdf absent |
| 15 | ord0->unord1 | `2exp_tmin7_tmax28` | 9.06 / (20 - 3) =  0.53 | A=0.0174967 +/- 0.02295(0.00927677 ens.) , dm=0.252395 +/- 0.314029(0.0608259 ens.) , m=0.184537 +/- 0.0018... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/840/rho/fits/011_B2P/trim_noisy_and_correlated/basis_refinement_20260822/same_mom_A1_analog13/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
