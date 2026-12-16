#!/usr/bin/env python3
"""Plot native TWOPT mass-versus-allowed-tmin results without performing fits.

Requires Python 3, NumPy and Matplotlib. Reads either the saved scan CSV or
a CSV manifest with columns allowed_tmin,level_dir. Manifest paths resolve
relative to the manifest. Explicit level directories avoid unord fallbacks.
See the gevp skill's references/local-tools.md for examples and conventions.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path

REQUIRED = (
    'allowed_tmin', 'selected_mass', 'selected_error', 'averaged_mass',
    'total_error', 'stat_error', 'weight2',
)
FIT_ROW = re.compile(
    r'^\s*(\d+)\s+(\S+)\s+(\S+)\s*\|\s*(\S+)\s*\|\s*([^|]+)'
    r'(?:\|\s*P\s*=\s*(\S+))?'
)
FAMILY = re.compile(r'^(?:periodic_)?(\d+)exp_tmin-?\d+_tmax-?\d+$')


def read_csv(path: Path) -> list[dict]:
    with path.open(newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f'{path}: missing CSV header')
        rows = list(reader)
    if not rows:
        raise ValueError(f'{path}: no data rows')
    if any(None in row for row in rows):
        raise ValueError(f'{path}: a row has more fields than its header')
    return rows


def native_row(tmin: str, directory: Path) -> dict:
    selected = []
    candidates = []
    averages = []
    for line in (directory / 'm.vars').read_text().splitlines():
        if line.strip().startswith('-1 '):
            fields = line.split()
            averages.append((float(fields[1]), float(fields[2])))
            continue
        match = FIT_ROW.match(line)
        if not match:
            continue
        index, mass, error, model, quality, weight = match.groups()
        row = dict(selected_fit=model, selected_mass=float(mass),
                   selected_error=float(error), selected_chi2_dof=quality.strip())
        if int(index) == 0:
            selected.append(row)
        else:
            family = FAMILY.fullmatch(model)
            if family is None or weight is None:
                raise ValueError(f'{directory}/m.vars: unsupported candidate {model!r}')
            candidates.append((model, int(family[1]), float(weight)))
    if len(selected) != 1 or len(averages) != 2 or not candidates:
        raise ValueError(
            f'{directory}/m.vars: expected one selected fit, weighted candidates, '
            'and two -1 rows (statistical then total model-average error)'
        )
    if not math.isclose(averages[0][0], averages[1][0], abs_tol=1e-12):
        raise ValueError(f'{directory}/m.vars: model-average means disagree')
    weights = [value for _, _, value in candidates]
    if any(not math.isfinite(value) or value < 0 for value in weights):
        raise ValueError(f'{directory}/m.vars: invalid model weights')
    if not math.isclose(sum(weights), 1.0, abs_tol=1e-4):
        raise ValueError(f'{directory}/m.vars: candidate weights do not sum to one')
    suites = {model.startswith('periodic_') for model, _, _ in candidates}
    if len(suites) != 1:
        raise ValueError(f'{directory}/m.vars: ordinary and periodic candidates mixed')
    result = dict(
        allowed_tmin=tmin, **selected[0], averaged_mass=averages[1][0],
        stat_error=averages[0][1], total_error=averages[1][1],
        n1=sum(family == 1 for _, family, _ in candidates),
        weight1=sum(value for _, family, value in candidates if family == 1),
        n2=sum(family == 2 for _, family, _ in candidates),
        weight2=sum(value for _, family, value in candidates if family == 2),
        effective_candidates=1.0 / sum(value * value for value in weights),
        suite='periodic' if suites.pop() else 'ordinary', source=str(directory),
    )
    log = directory / 'full_log'
    if log.is_file():
        text = log.read_text()
        attempts = set(re.findall(r'^\*\*\*\* (\S+) \*\*\*\*', text, re.M))
        for count in (1, 2):
            result[f'attempted{count}'] = sum(
                bool(m := FAMILY.fullmatch(model)) and int(m[1]) == count
                for model in attempts
            )
        result['driver_stop_count'] = text.count('(best tmin) - 1 is less than tmin')
    return result


def read_manifest(path: Path) -> list[dict]:
    rows = []
    for entry in read_csv(path):
        if not entry.get('allowed_tmin') or not entry.get('level_dir'):
            raise ValueError(f'{path}: manifest needs allowed_tmin,level_dir in every row')
        directory = Path(entry['level_dir']).expanduser()
        if not directory.is_absolute():
            directory = path.parent / directory
        # Do not resolve ordN symlinks away in the recorded source path.
        rows.append(native_row(entry['allowed_tmin'], directory.absolute()))
    return rows


def validate(rows: list[dict]) -> list[dict]:
    seen = set()
    for row in rows:
        for field in REQUIRED:
            try:
                row[field] = float(row[field])
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f'missing or nonnumeric {field!r} in scan row') from error
            if not math.isfinite(row[field]):
                raise ValueError(f'{field} must be finite')
        tmin = row['allowed_tmin']
        if not tmin.is_integer() or tmin < 0 or tmin in seen:
            raise ValueError('allowed_tmin must contain unique nonnegative integers')
        row['allowed_tmin'] = int(tmin)
        seen.add(tmin)
        if any(row[key] < 0 for key in ['selected_error', 'stat_error', 'total_error']):
            raise ValueError(f'tmin={tmin:g}: uncertainties cannot be negative')
        if row['stat_error'] > row['total_error'] + 1e-6 * max(row['total_error'], 1e-12):
            raise ValueError(f'tmin={tmin:g}: statistical error exceeds total error')
        if not 0 <= row['weight2'] <= 1.00001:
            raise ValueError(f'tmin={tmin:g}: weight2 must be a fraction in [0,1]')
        if 'attempted2' in row and str(row['attempted2']).strip() not in ('', 'None'):
            if int(row['attempted2']) == 0:
                print(f'warning: tmin={tmin:g}: search attempted no 2exp candidates; '
                      'the error does not compare both model families', file=sys.stderr)
    return sorted(rows, key=lambda row: row['allowed_tmin'])


def draw(rows: list[dict], reference: dict, args: argparse.Namespace, stem: Path) -> None:
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    x = np.array([row['allowed_tmin'] for row in rows])
    step = min(np.diff(x)) if len(x) > 1 else 1.0
    plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, (ax, aw) = plt.subplots(2, 1, figsize=(10, 7.4), sharex=True,
                                gridspec_kw={'height_ratios': [3, 1]}, layout='constrained')
    mean, error = reference['averaged_mass'], reference['total_error']
    ax.axhspan(mean-error, mean+error, color='#168A8A', alpha=.10,
               label=f'{args.reference_label} average ± native total error')
    ax.axhline(mean, color='#168A8A', lw=1, ls='--')
    avg = [row['averaged_mass'] for row in rows]
    ax.errorbar(x-.1*step, avg, [row['total_error'] for row in rows], fmt='o',
                color='#167C80', ms=6, capsize=4, lw=1,
                label='Model average: outer bars = total')
    ax.errorbar(x-.1*step, avg, [row['stat_error'] for row in rows], fmt='none',
                color='#167C80', capsize=0, lw=3, label='Inner thick bars = statistical')
    ax.errorbar(x+.15*step, [row['selected_mass'] for row in rows],
                [row['selected_error'] for row in rows], fmt='s', mfc='white',
                color='#BE5435', capsize=3, ms=5, label='Selected fit ± statistical error')
    ax.set_ylabel(args.ylabel)
    title = args.title or ('Minimum fit-time sensitivity' +
                          (fr' at $t_0={args.t0}$' if args.t0 is not None else ''))
    ax.set_title(title)
    ax.ticklabel_format(useOffset=False, axis='y', style='plain')
    if args.ylim:
        ax.set_ylim(*args.ylim)
    ax.grid(axis='y', alpha=.25)
    ax.legend(fontsize=9, loc='best', ncol=2)
    aw.bar(x, [100*row['weight2'] for row in rows], width=.6*step, color='#167C80')
    aw.set_ylim(0, 105)
    aw.set_yticks([0, 50, 100])
    aw.set_ylabel('2exp weight (%)')
    aw.set_xticks(x)
    aw.set_xlabel(r'Allowed minimum time in XML ($t_{\min}$); TWOPT still selects its fit window')
    fig.savefig(stem.with_suffix('.pdf'))
    fig.savefig(stem.with_suffix('.png'), dpi=args.dpi)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument('--csv', type=Path, help='scan table with the seven documented numeric columns')
    sources.add_argument('--manifest', type=Path, help='CSV columns allowed_tmin,level_dir; read native m.vars')
    parser.add_argument('--reference-tmin', required=True, type=int, help='scan row used for the reference band')
    parser.add_argument('--reference-label', default='Production', help='reference-band legend prefix')
    parser.add_argument('--t0', type=int, help='title metadata only; does not select fit directories')
    parser.add_argument('--title', help='optional full Matplotlib title (math text supported)')
    parser.add_argument('--ylabel', default=r'$a_t m$', help='mass or energy axis label')
    parser.add_argument('--output', type=Path, default=Path('mass_vs_tmin'), help='output stem, or .pdf/.png name')
    parser.add_argument('--dpi', type=int, default=300, help='PNG resolution; PDF stays vector (default:300)')
    parser.add_argument('--ylim', type=float, nargs=2, metavar=('LOW', 'HIGH'), help='optional common mass-axis limits')
    args = parser.parse_args()
    if args.dpi <= 0 or (args.ylim and (not all(map(math.isfinite, args.ylim)) or args.ylim[0] >= args.ylim[1])):
        parser.error('dpi must be positive and ylim must be finite and increasing')
    try:
        path = (args.csv or args.manifest).expanduser().resolve()
        rows = validate(read_csv(path) if args.csv else read_manifest(path))
        reference = next((row for row in rows if row['allowed_tmin'] == args.reference_tmin), None)
        if reference is None:
            raise ValueError('--reference-tmin is absent from the scan')
        stem = args.output.expanduser().resolve()
        if stem.suffix.lower() in ('.pdf', '.png'):
            stem = stem.with_suffix('')
        elif stem.suffix:
            raise ValueError('--output must be a suffix-free stem or a .pdf/.png path')
        if stem.with_suffix('.csv') == path:
            raise ValueError('choose a different output stem; refusing to overwrite the input CSV')
        stem.parent.mkdir(parents=True, exist_ok=True)
        draw(rows, reference, args, stem)
        fields = list(dict.fromkeys(key for row in rows for key in row))
        with stem.with_suffix('.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(2, f'error: {error}\n')
    for suffix in ('.pdf', '.png', '.csv'):
        print(f'Wrote {stem.with_suffix(suffix)}')


if __name__ == '__main__':
    main()
