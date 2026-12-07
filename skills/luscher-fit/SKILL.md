---
name: luscher-fit
description: Prepare correlated finite-volume spectra and review Lüscher fits. Use for resample alignment, lab-to-CM conversion, Breit-Wigner or K-matrix comparisons and predicted-level assignments.
---

# From energy levels to a scattering fit

Make a spectrum manifest before choosing an amplitude. For every level, record the ensemble, volume, total momentum, irrep, physical state, extraction method, energy units, resample identities, and statistical and total uncertainty. Choose levels on spectroscopy evidence before looking at the scattering-fit residuals.

1. Align jackknife bins by identity within each correlated ensemble. Check for missing or duplicate bins and verify that each label denotes the same omitted configurations in every input. Recompute correlations for the chosen spectrum whenever a level extraction changes.
2. Transform each aligned lab-frame sample to the centre-of-mass frame with the appropriate volume, anisotropy and units. For a model-averaged energy, retain both the jackknife ensemble and the separately reported total error. Record how within-extraction and between-extraction uncertainties enter the covariance.
3. Supply the measured levels, covariance and channel information to the native finite-volume fitter. For a single-channel elastic comparison, fit a Breit–Wigner form or a specified K-matrix parametrization to the spectrum through the quantization condition. Keep inputs fixed across amplitude comparisons and document the energy region where the model applies.
4. Check the minimizer status, the covariance modes retained, the number of adjustable parameters and the assignment of each predicted energy to a measured level. Reconstruct the correlated residual statistic from the saved predictions using the same covariance treatment as the fitter.
5. Report the correlated fit statistic, fitted parameters with units, the uncertainty convention and any poorly described level. When testing an omission, distinguish refitting the remaining levels from evaluating residuals at parameters held fixed.

### Two files with different jackknife order

Two energy files contain leave-one-bin-out estimates from the same three bins. Values are invented and expressed in lattice units.

| Row in file | Level A bin | Level A | Level B bin | Level B |
| --- | --- | ---: | --- | ---: |
| 1 | b1 | 0.49 | b3 | 0.69 |
| 2 | b2 | 0.50 | b1 | 0.72 |
| 3 | b3 | 0.51 | b2 | 0.69 |

The means are 0.50 and 0.70. Join by bin so the B values paired with A are 0.72, 0.69 and 0.69. Using the delete-one jackknife factor `(N-1)/N` times the sum of paired deviations gives cross-covariance −0.00020. Pairing by row instead gives zero. A complete fit would also require the physical metadata and fitter inputs above.

For an example of determining an elastic scattering amplitude from finite-volume spectra, see [Dudek, Edwards and Thomas, Phys. Rev. D 87 (2013) 034505](https://arxiv.org/abs/1212.0830).
