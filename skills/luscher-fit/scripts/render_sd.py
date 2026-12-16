"""Render the saved joint S- and D-wave fit and its parameter uncertainties."""
from io import StringIO
import json
import argparse
from pathlib import Path

import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("directory", type=Path, help="SD curves and validation.json")
p.add_argument("--mpi", required=True, type=float, help="pion mass in temporal lattice units")
args = p.parse_args()
if not np.isfinite(args.mpi) or args.mpi <= 0:
    p.error("--mpi must be positive")
MPI = args.mpi
PHASE_DIR = FIT_DIR = args.directory
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['STIXGeneral'],
    'mathtext.fontset': 'stix',
    'font.size': 12,
    'axes.spines.top': False,
    'axes.spines.right': False,
})

fit = json.loads((FIT_DIR / 'validation.json').read_text())
fig, axes = plt.subplots(1, 2, figsize=(14, 6.6), sharey=True)
axes[1].tick_params(axis='y', labelleft=True)
for ax, wave, ell in zip(axes, ('S', 'D'), (0, 2)):
    curve = (PHASE_DIR / f'amp_pipi_SD.{wave}wave.dat').read_text()
    data = np.loadtxt(StringIO(curve.replace('||', ' ')))
    if data.ndim != 2 or data.shape[1] != 9 or not np.isfinite(data[:, :7]).all():
        raise ValueError(f"invalid {wave}-wave table")
    energy = data[:, 0] / MPI
    phase = np.degrees(data[:, 1])
    phase_error = np.degrees(data[:, 2])
    ax.plot(energy, phase, color='#197b88')
    ax.fill_between(energy, phase - phase_error, phase + phase_error,
                    color='#197b88', alpha=.18)
    ax.axvline(2, color='.65', ls='--', lw=.8)
    ax.axhline(0, color='.6', ls=':', lw=.7)
    ax.set(xlabel=r'$E_{\rm cm}/m_\pi$',
           ylabel=rf'$\delta_{ell}$ (degrees)', title=f'{wave} wave')
    ax.grid(alpha=.15)

fig.suptitle(r'$I=2\;\pi\pi$ joint S- and D-wave effective-range fit', fontsize=17)
fig.text(.5, .91,
         rf'{fit["n_data"]} energies, '
         rf'$\chi^2/\mathrm{{dof}}={fit["chisq"]:.2f}/({fit["n_data"]}-{fit["n_free"]})'
         rf'={fit["chisq_per_dof"]:.2f}$', ha='center')
fig.text(.5, .055,
         'The bands propagate the fit parameter covariance with masses and anisotropy fixed.',
         ha='center', fontsize=11)
fig.subplots_adjust(top=.81, bottom=.17, wspace=.28)
for ext in ('png', 'pdf'):
    fig.savefig(PHASE_DIR / f'phase_shift.{ext}', dpi=200, bbox_inches='tight')
plt.close(fig)
