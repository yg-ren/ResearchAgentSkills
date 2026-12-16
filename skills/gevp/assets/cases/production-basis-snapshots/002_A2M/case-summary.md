# TWOPT case summary: `$HOME/dbs/pion/fits/002_A2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/002_A2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/002_A2M/manual/orthog.list`
- GEVP type: `auto`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `10`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin7_tmax30` | 13.22 / (23 - 3) =  0.66 | A=0.0307709 +/- 0.00355578(0.00255678 ens.) , dm=0.335011 +/- 0.0395962(0.0230017 ens.) , m=0.166481 +/- 0.... | summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin7_tmax30` | 12.96 / (23 - 3) =  0.65 | A=0.0216682 +/- 0.00342904(0.00223199 ens.) , dm=0.342742 +/- 0.0420149(0.022072 ens.) , m=0.166503 +/- 0.0... | summary.pdf absent |
| 10 | ord0->unord0 | `2exp_tmin7_tmax30` | 12.52 / (23 - 3) =  0.63 | A=0.0154174 +/- 0.00311065(0.00193822 ens.) , dm=0.344963 +/- 0.0434019(0.0220191 ens.) , m=0.166503 +/- 0.... | summary.pdf absent |
| 11 | ord0->unord0 | `2exp_tmin7_tmax30` | 12.83 / (23 - 3) =  0.64 | A=0.0107064 +/- 0.00265163(0.00157771 ens.) , dm=0.350176 +/- 0.043288(0.0215252 ens.) , m=0.166524 +/- 0.0... | - |
| 12 | ord0->unord0 | `2exp_tmin7_tmax30` | 11.66 / (23 - 3) =  0.58 | A=0.00756688 +/- 0.00217856(0.00128936 ens.) , dm=0.351322 +/- 0.0433652(0.0215485 ens.) , m=0.166518 +/- 0... | - |
| 13 | ord0->unord0 | `2exp_tmin7_tmax30` | 8.66 / (23 - 3) =  0.43 | A=0.00529591 +/- 0.00172286(0.0010122 ens.) , dm=0.354127 +/- 0.0432746(0.0213992 ens.) , m=0.166498 +/- 0.... | summary.pdf absent |
| 14 | ord0->unord1 | `2exp_tmin7_tmax30` | 7.65 / (23 - 3) =  0.38 | A=0.00375463 +/- 0.0013753(0.000813741 ens.) , dm=0.353964 +/- 0.0428291(0.0214699 ens.) , m=0.166483 +/- 0... | summary.pdf absent |
| 15 | ord0->unord0 | `2exp_tmin7_tmax30` | 8.16 / (23 - 3) =  0.41 | A=0.00335021 +/- 0.00144103(0.000906757 ens.) , dm=0.333035 +/- 0.0555336(0.0243387 ens.) , m=0.166336 +/- ... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/002_A2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/002_A2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
