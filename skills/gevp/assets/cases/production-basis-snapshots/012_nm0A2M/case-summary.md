# TWOPT case summary: `$HOME/dbs/pion/fits/012_nm0A2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/012_nm0A2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/012_nm0A2M/manual/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin7_tmax30` | 21.14 / (23 - 3) =  1.06 | A=0.0497756 +/- 0.0160217(0.00828423 ens.) , dm=0.302466 +/- 14.0104(1.20515 ens.) , m=0.181836 +/- 0.00103... | - |
| 9 | ord0->unord0 | `2exp_tmin10_tmax29` | 14.70 / (20 - 3) =  0.86 | A=0.0395323 +/- 0.0178001(0.0094613 ens.) , dm=0.258931 +/- 0.125739(0.0474013 ens.) , m=0.181766 +/- 0.001... | fit starts after t0; left band is extrapolation |
| 10 | ord0->unord0 | `2exp_tmin9_tmax29` | 14.50 / (20 - 3) =  0.85 | A=0.0323157 +/- 0.0216966(0.0100704 ens.) , dm=0.262298 +/- 0.157685(0.0534366 ens.) , m=0.181739 +/- 0.001... | - |
| 11 | ord0->unord0 | `2exp_tmin9_tmax29` | 14.22 / (20 - 3) =  0.84 | A=0.0246594 +/- 0.0221821(0.00897802 ens.) , dm=0.300571 +/- 0.559156(0.0710997 ens.) , m=0.181845 +/- 0.00... | - |
| 12 | ord0->unord0 | `2exp_tmin9_tmax29` | 14.31 / (20 - 3) =  0.84 | A=0.0192002 +/- 0.0226534(0.00815199 ens.) , dm=0.309442 +/- 0.301988(0.0814762 ens.) , m=0.181925 +/- 0.00... | - |
| 13 | ord0->unord0 | `2exp_tmin14_tmax29` | 5.85 / (16 - 3) =  0.45 | A=0.0144415 +/- 0.021717(0.00671598 ens.) , dm=0.435651 +/- 0.768688(0.149732 ens.) , m=0.182031 +/- 0.0014... | fit starts after t0; left band is extrapolation |
| 14 | ord0->unord0 | `2exp_tmin9_tmax30` | 14.68 / (21 - 3) =  0.82 | A=0.0104132 +/- 0.0265047(0.00613146 ens.) , dm=0.333593 +/- 0.189318(0.064508 ens.) , m=0.182287 +/- 0.001... | - |
| 15 | ord0->unord0 | `2exp_tmin9_tmax30` | 13.30 / (21 - 3) =  0.74 | A=0.00621685 +/- 0.0123925(0.00349238 ens.) , dm=0.382823 +/- 0.339442(0.0960259 ens.) , m=0.182507 +/- 0.0... | - |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/012_nm0A2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/012_nm0A2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
