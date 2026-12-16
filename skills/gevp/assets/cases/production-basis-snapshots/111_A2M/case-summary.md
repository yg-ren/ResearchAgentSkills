# TWOPT case summary: `$HOME/dbs/pion/fits/111_A2M/manual`

## Configuration

- XML: `$HOME/dbs/pion/fits/111_A2M/manual/twopt.ini.xml`
- operators: `$HOME/dbs/pion/fits/111_A2M/manual/orthog.list`
- GEVP type: `eigen`
- ratio cut: `1e-15`
- global fit range: `5..30`
- Ntmin: `13`
- nexp_max: `2`
- t0_ref: `10`

## Level 0 fits

| t0 | mapping | selected fit | chi-square | model average | warnings |
|---:|---|---|---|---|---|
| 8 | ord0->unord0 | `2exp_tmin5_tmax28` | 25.25 / (23 - 3) =  1.26 | A=0.0269015 +/- 0.00637486(0.00309941 ens.) , dm=0.293649 +/- 0.0759123(0.0257888 ens.) , m=0.148241 +/- 0.... | summary.pdf absent |
| 9 | ord0->unord0 | `2exp_tmin5_tmax28` | 24.89 / (23 - 3) =  1.24 | A=0.0193237 +/- 0.00609542(0.00271899 ens.) , dm=0.305651 +/- 0.0815723(0.0258727 ens.) , m=0.14828 +/- 0.0... | summary.pdf absent |
| 10 | ord0->unord0 | `2exp_tmin5_tmax28` | 23.01 / (23 - 3) =  1.15 | A=0.0127956 +/- 0.00568406(0.00195299 ens.) , dm=0.328985 +/- 0.0772339(0.0192326 ens.) , m=0.148364 +/- 0.... | summary.pdf absent |
| 11 | ord0->unord0 | `2exp_tmin5_tmax28` | 23.24 / (23 - 3) =  1.16 | A=0.00951656 +/- 0.00709793(0.00210372 ens.) , dm=0.332044 +/- 0.0864223(0.0190803 ens.) , m=0.148366 +/- 0... | - |
| 12 | ord0->unord0 | `2exp_tmin5_tmax27` | 20.82 / (22 - 3) =  1.10 | A=0.00650807 +/- 0.00504559(0.00141606 ens.) , dm=0.34486 +/- 0.0757912(0.0186547 ens.) , m=0.148401 +/- 0.... | - |
| 13 | ord0->unord0 | `2exp_tmin5_tmax27` | 19.62 / (22 - 3) =  1.03 | A=0.00509739 +/- 0.00583379(0.00167101 ens.) , dm=0.336951 +/- 0.0830143(0.0186705 ens.) , m=0.148376 +/- 0... | summary.pdf absent |
| 14 | ord0->unord0 | `2exp_tmin5_tmax28` | 17.69 / (23 - 3) =  0.88 | A=0.00285261 +/- 0.0027349(0.000809892 ens.) , dm=0.358919 +/- 0.0768459(0.0203614 ens.) , m=0.148499 +/- 0... | summary.pdf absent |
| 15 | ord0->unord0 | `2exp_tmin5_tmax30` | 19.14 / (25 - 3) =  0.87 | A=0.00224751 +/- 0.00322222(0.000952233 ens.) , dm=0.35428 +/- 0.0868214(0.0229147 ens.) , m=0.148473 +/- 0... | summary.pdf absent |

## Evidence paths

- matching: `$HOME/dbs/pion/fits/111_A2M/manual/out/fit_logs/matching.log` (present)
- mass versus t0: `$HOME/dbs/pion/fits/111_A2M/manual/out/fit_plots/m_ord0` (present)

## Review reminders

- Inspect common-axis overlays and effective masses; this summary does not identify a plateau by itself.
- Compare fixed-tmin/varying-tmax fits to determine whether late points constrain the result.
- Inspect per-jackknife matrix and GEVP diagnostics before deleting configurations or operators.
- Interpret Z histograms together with Z(t) plateaus and cross-t0 vector stability.
