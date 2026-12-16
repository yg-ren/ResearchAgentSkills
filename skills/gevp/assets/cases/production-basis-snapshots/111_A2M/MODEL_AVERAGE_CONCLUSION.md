# 111_A2M operator and model-average check

## Conclusion

Keep the current ten-operator `manual` basis. The anomalous model-average
error at `t0=11` is caused by one unidentifiable short-window two-exponential
fit, not by a failed Z component or a GEVP cusp.

## Pathological fit

`2exp_tmin10_tmax22` has

```text
m  = 0.0820305 +/- 0.0902390
dm = 0.0727006 +/- 0.0830038
A  = 0.945533  +/- 0.161620
P  = 0.021593
```

The nominal ground weight is `1-A = 0.0545 +/- 0.1616`; it is unresolved.
The data mostly determine `m+dm = 0.1547`, while the reported lowest `m` has
negligible amplitude. Its 2.16% probability dominates the model-mixture
variance. Removing only this fit gives `m_MA=0.148340(569)`.

## Operator tests

- Every current LOO basis is positive, fixed-rank and cusp-free.
- Full fits of matrix-ranked `drop_3` and `drop_0` degrade the early-time 2exp
  determination and cross-t0 behavior.
- Targeted `drop_1`, chosen because op1 has the smallest ground Z, makes the
  pathological short-window solution the selected `t0=11` fit.
- All ten current operators have successful ground-state Z fits at
  `t0=10,11,12`. Missing state-1 Z fits do not diagnose a ground-state failure.

## XML-only control

An independent `Ntmin=12` run in `../model_avg_ntmin12_test/` excludes the
shortest degenerate windows while preserving every production selected fit.
At `t0=11` it gives

```text
selected m = 0.148555 +/- 0.000184484
model avg  = 0.148346 +/- 0.000575343
```

At `t0=12`, the selected `2exp_tmin5_tmax27` parameters remain exactly
unchanged. `Ntmin=15` also removes the pathology but unnecessarily excludes
the otherwise good `t0=12,tmax=27` candidate.

After review, the validated `Ntmin=12` result was installed as the production
`../manual/`. The superseded `Ntmin=10` result is preserved at
`../manual_ntmin10_pre_model_avg_fix/`.
