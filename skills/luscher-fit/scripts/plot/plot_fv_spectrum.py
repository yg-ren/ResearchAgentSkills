#!/usr/bin/env python3
"""Finite-volume spectrum for an elastic pi-pi P wave.

One panel per lattice irrep: x = L/a_s, y = a_t E_CM.
Layers:
  * thin teal curves   -- noninteracting pi-pi levels versus L
  * thick orange curves -- interacting levels from the saved K-matrix fit
  * points with errors  -- measured levels at the physical volume
  * dashed thresholds   -- pi-pi and K Kbar; gray region above K Kbar

The interacting curves are computed by the native
`get_finite_volume_spectrum_for_E_vs_L`; the free levels by
`make_non_interacting`.  Their two XML inputs are hand-edited files in
./ini/fv_spectrum_inputs/ (nonint_scan.ini.xml and get_FV_E_vs_L.ini.xml).
This script only runs those existing binaries, reads their text output and
draws with matplotlib.  It does not fit, does not regenerate splines, and
does not modify any fit or spectrum file.

Usage:
    python3 plot_fv_spectrum.py [--force] [--output PATH]

By default the staged XML inputs and native output are reused from
./fit_amp/fv_spectrum_work; --force regenerates them.  The figure is written
to ./fit_out/fv_spectrum/fv_spectrum.{pdf,png}.
"""
from pathlib import Path
import argparse
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

HERE = Path(__file__).resolve().parent          # amplitude/plot
ROOT = HERE.parents[1]                          # rho

# ---- physics inputs -------------------------------------------------------
FIT_XML = ROOT / 'amplitude/K_matrix/Kmat.out.xml'
ECM_XML = ROOT / 'spectrum/Ecm_data.xml'
HADRONS = ROOT / 'amplitude/hadrons.xml'
SPLINES = ROOT.parent / 'LuscherF/splines.data.xml'
LF = Path(os.environ.get('LF', '.')).expanduser().resolve()

# ---- plotting choices -----------------------------------------------------
E_MIN, E_MAX = 0.10, 0.21         # y axis
XLIM = (19.5, 28.5)
IRREP_RANK = {'A1': 0, 'A2': 1, 'B1': 2, 'B2': 3, 'E2': 4, 'T1m': 5}
IRREP_TEX = {
    'A1': r'A_1', 'A2': r'A_2', 'B1': r'B_1', 'B2': r'B_2',
    'E2': r'E_2', 'T1m': r'T_1^-', 'T1p': r'T_1^+',
}
# Names requested from make_non_interacting / get_FV... (their canonical
# 100/110/200 ordering is converted internally to 001/011/002).
NATIVE_IRREPS = [
    '000_T1m', '100_A1', '110_A1', '111_A1', '200_A1',
    '100_E2', '110_B1', '110_B2', '111_E2', '200_E2',
]
XI = 3.5                           # must match the splines / lattice
WORK = HERE / 'fit_amp/fv_spectrum_work'
INPUTS = HERE / 'ini/fv_spectrum_inputs'
NONINT_INI = INPUTS / 'nonint_scan.ini.xml'
MODEL_INI = INPUTS / 'get_FV_E_vs_L.ini.xml'
NONINT_XML = WORK / 'nonint_scan.data.xml'
DEFAULT_OUTPUT = HERE / 'fit_out/fv_spectrum/fv_spectrum.pdf'

TEAL = '#1f7a8c'
ORANGE = '#e07b00'
DARKRED = '#8b1a1a'
GRAY = '0.92'


def die(message):
    print('error: ' + message, file=sys.stderr)
    raise SystemExit(1)


def run_native(command, cwd, log_name):
    cwd = Path(cwd)
    command = [str(x) for x in command]
    env = dict(os.environ, OMP_NUM_THREADS='8', OPENBLAS_NUM_THREADS='1')
    with (cwd / log_name).open('w') as log:
        result = subprocess.run(command, cwd=cwd, stdout=log,
                                stderr=subprocess.STDOUT, env=env)
    if result.returncode:
        die('%s failed with exit %d; see %s' % (Path(command[0]).name,
                                               result.returncode, cwd / log_name))
    return cwd / log_name


def canonical_d(d_string):
    """Match 100/110/200 style labels to the 001/011/002 data convention."""
    return ''.join(sorted(d_string.replace(' ', '')))


def read_hadrons(path):
    masses = {}
    for element in ET.parse(str(path)).getroot().findall('elem'):
        masses[element.findtext('name')] = float(element.findtext('mass'))
    return masses


def read_fit(path):
    minimum = ET.parse(str(path)).getroot().find('Minimum')
    if minimum.findtext('IsValid') != 'true':
        die('fit minimum in %s is not valid' % path)
    return {
        'chisq': float(minimum.findtext('chisq')),
        'dof': int(minimum.findtext('nDoF')),
        'n_data': int(minimum.findtext('nData')),
        'params': {e.findtext('Key'): float(e.findtext('Val/value'))
                   for e in minimum.findall('MinimumParams/GlobalParams/VALUES/elem')},
    }


def read_ecm(path):
    """Measured CM levels: list of dicts with V, d, irrep, level, E, err."""
    root = ET.parse(str(path)).getroot()
    if len(root.findall("Energy_Levels/elem")) != 1:
        die("this figure expects exactly one measured volume")
    block = root.find('Energy_Levels/elem')
    if block is None:
        die('no Energy_Levels in %s' % path)
    rows = []
    for entry in block.find('Val').findall('DATA/elem'):
        key = entry.find('Key')
        rows.append({
            'V': int(float(key.findtext('V'))),
            'd': ''.join(key.findtext('d').split()),
            'irrep': key.findtext('irrep'),
            'level': int(key.findtext('level_num')),
            'E': float(entry.findtext('Val/value')),
            'err': float(entry.findtext('Val/error')),
        })
    return rows


def parse_nonint(path):
    """Curves keyed by (canonical d, irrep); one array per operator/level."""
    curves = {}
    root = ET.parse(str(path)).getroot()
    levels = root.find('NonInteractingLevels')
    if levels is None:
        die('no NonInteractingLevels in %s' % path)
    for element in levels.findall('elem'):
        key = element.find('Key')
        length = float(key.findtext('L')) / XI          # Key/L is xi * L/a_s
        d = canonical_d(key.findtext('d'))
        irrep = key.findtext('irrep')
        for entry in element.findall('Val/elem'):
            energy = float(entry.findtext('First'))
            operator = entry.findtext('Second')
            curves.setdefault((d, irrep, operator), []).append((length, energy))
    out = {}
    for (d, irrep, _operator), points in curves.items():
        points.sort()
        out.setdefault((d, irrep), []).append(np.asarray(points))
    return out


def parse_model(workdir):
    """Curves keyed by (canonical d, irrep); one array per level file."""
    out = {}
    pattern = re.compile(r'^output_d(\d{3})_([A-Za-z0-9]+)\.level(\d+)$')
    for path in sorted(workdir.glob('output_*.level*')):
        match = pattern.match(path.name)
        if not match:
            continue
        d, irrep, _level = match.groups()
        rows = []
        for line in path.read_text().splitlines():
            fields = line.split()
            if len(fields) < 2:
                continue
            try:
                rows.append((float(fields[0]), float(fields[1])))
            except ValueError:
                continue
        if len(rows) < 2:
            continue
        out.setdefault((canonical_d(d), irrep), []).append(np.asarray(rows))
    return out


def prepare(force=False):
    if not FIT_XML.is_file():
        die('missing fit output: %s' % FIT_XML)
    if not ECM_XML.is_file():
        die('missing CM data: %s' % ECM_XML)
    for path in (HADRONS, SPLINES):
        if not path.is_file():
            die('missing input: %s' % path)
    if not os.environ.get("LF"):
        die("set LF to the directory of native executables")
    nonint_bin = LF / 'make_non_interacting'
    model_bin = LF / 'get_finite_volume_spectrum_for_E_vs_L'
    for path in (nonint_bin, model_bin):
        if not path.is_file():
            die('missing native binary: %s' % path)

    for path in (NONINT_INI, MODEL_INI):
        if not path.is_file():
            die('missing hand-written native input: %s' % path)

    model_input = ET.parse(MODEL_INI)
    if float(model_input.findtext("xi")) != XI or float(ET.parse(NONINT_INI).findtext("xi")) != XI:
        die("xi must agree in the script and both scan inputs")
    for name, path in dict(fit_minimum_filename=FIT_XML, hadron_filename=HADRONS,
                           spline_filename=SPLINES, nonint_filename=NONINT_XML).items():
        model_input.find(name).text = str(path)
    WORK.mkdir(parents=True, exist_ok=True)
    run_ini = WORK / "model.run.xml"
    if force or not NONINT_XML.is_file():
        run_native([nonint_bin, str(NONINT_INI), str(HADRONS), NONINT_XML.name],
                   WORK, 'nonint.log')
    if force or not any(WORK.glob('output_*.level*')):
        for old in WORK.glob('output_*.level*'):
            old.unlink()
        model_input.write(run_ini, encoding="utf-8", xml_declaration=True)
        run_native([model_bin, str(run_ini)], WORK, 'model.log')
    return NONINT_XML


def panel_list(levels):
    keys = {(canonical_d(r['d']), r['irrep']) for r in levels}
    return sorted(keys, key=lambda k: (k[0], IRREP_RANK.get(k[1], 99)))


def title_for(d, irrep):
    return r'$[%s]\,%s$' % (d, IRREP_TEX.get(irrep, irrep))


def plot(levels, fit_info, masses, nonint, model, output, ncols=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    ppi = 2 * masses['pi']
    kk = 2 * masses['kaon']
    panels = panel_list(levels)
    ncols = ncols or (5 if len(panels) <= 10 else 4)
    nrows = int(np.ceil(len(panels) / ncols))

    fig, axes = plt.subplots(nrows, ncols, figsize=(3.0 * ncols, 3.3 * nrows),
                             sharex=True, sharey=True, squeeze=False)
    axes = axes.ravel()

    for ax, (d, irrep) in zip(axes, panels):
        ax.axhspan(kk, E_MAX, color=GRAY, zorder=0)
        ax.axhline(ppi, color=TEAL, ls='--', lw=1.1, zorder=1)
        ax.axhline(kk, color=DARKRED, ls='--', lw=1.1, zorder=1)

        for curve in nonint.get((d, irrep), []):
            if len(curve) > 1:
                ax.plot(curve[:, 0], curve[:, 1], color=TEAL, ls="--", lw=1.2, zorder=3)
        for curve in model.get((d, irrep), []):
            if len(curve) > 1:
                ax.plot(curve[:, 0], curve[:, 1], color=ORANGE, lw=1.4, zorder=2)

        selected = [r for r in levels
                    if canonical_d(r['d']) == d and r['irrep'] == irrep]
        for row in selected:
            color = '0.45' if row['E'] > kk else 'black'
            ax.errorbar([row['V']], [row['E']], yerr=[row['err']], fmt='o',
                        ms=4.0, mfc='white', mec=color, ecolor=color,
                        elinewidth=1.1, capsize=2.2, zorder=5)

        ax.set_title(title_for(d, irrep), fontsize=10, pad=8)
        ax.set_xlim(*XLIM)
        ax.set_ylim(E_MIN, E_MAX)
        ax.tick_params(labelsize=8, width=0.8)
        ax.grid(axis='y', color='0.9', lw=0.6, zorder=0)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    for ax in axes[len(panels):]:
        ax.set_visible(False)

    handles = [
        Line2D([], [], color=TEAL, ls="--", lw=1.2, label=r'noninteracting $\pi\pi$'),
        Line2D([], [], color=ORANGE, lw=1.4, label='K-matrix fit'),
        Line2D([], [], color='black', marker='o', mfc='white', lw=0,
               ms=4.0, label='lattice'),
    ]
    axes[0].legend(handles=handles, fontsize=7.5, frameon=False, loc='best')
    axes[0].text(0.98, ppi + 0.002, r'$\pi\pi$', color=TEAL, fontsize=9,
                 ha='right', va='bottom', transform=axes[0].get_yaxis_transform())
    axes[len(panels) - 1].text(1.02, kk + 0.002, r'$K\bar K$', color=DARKRED,
                               fontsize=9, ha='left', va='bottom',
                               transform=axes[len(panels) - 1].get_yaxis_transform())

    fig.supxlabel(r'$L/a_s$', fontsize=11)
    fig.supylabel(r'$a_t E_{\mathrm{CM}}$', fontsize=11)
    fig.suptitle(r'$I=1\ \pi\pi$ K-matrix — finite-volume spectrum',
                 fontsize=13, y=0.995)
    fig.text(0.5, 0.945,
             r'%d levels, $L/a_s=%d$, $a_t m_\pi=%.5f$, $\xi=%.3f$; '
             r'$\chi^2/\mathrm{dof}=%.2f/%d=%.2f$'
             % (fit_info['n_data'], levels[0]['V'], masses['pi'], XI,
                fit_info['chisq'], fit_info['dof'],
                fit_info['chisq'] / fit_info['dof']),
             ha='center', fontsize=9, color='0.3')

    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=0.5, h_pad=1.0)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(output), dpi=200)
    fig.savefig(str(output.with_suffix('.png')), dpi=200)
    plt.close(fig)
    print('wrote %s and %s' % (output, output.with_suffix('.png')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true',
                        help='regenerate the native noninteracting/model output')
    parser.add_argument('--ncols', type=int, default=None,
                        help='panel columns; default 5 for <=10 panels, 4 otherwise')
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT,
                        help='output PDF (default: %(default)s)')
    args = parser.parse_args()

    nonint_xml = prepare(force=args.force)
    levels = read_ecm(ECM_XML)
    fit_info = read_fit(FIT_XML)
    masses = read_hadrons(HADRONS)
    nonint = parse_nonint(nonint_xml)
    model = parse_model(WORK)
    if len(levels) != fit_info['n_data']:
        die('expected the exact fitted set of CM levels')
    if not panels_have_data(model, levels):
        die('missing model levels for one or more measured irreps; see %s' % (WORK / 'model.log'))
    plot(levels, fit_info, masses, nonint, model, args.output, args.ncols)


def panels_have_data(model, levels):
    keys = {(canonical_d(r['d']), r['irrep']) for r in levels}
    return bool(keys) and keys.issubset(model)


if __name__ == '__main__':
    main()
