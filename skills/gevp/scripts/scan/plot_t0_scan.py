#!/usr/bin/env python3
"""Plot native TWOPT masses versus GEVP t0; never run or change fits.

Inputs: --csv TABLE, --manifest CSV (t0,level_dir[,rank]), or --basis-dir
BASIS containing out/t0_*/prin_corrs/ordN. Native extraction shares the
sibling plot_tmin_scan.py parser. Requires Python 3, NumPy and Matplotlib.
Writes a vector PDF, PNG and plotted CSV; never opens a viewer.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

from plot_tmin_scan import native_row, read_csv

FIELDS = ('t0', 'selected_mass', 'selected_error', 'averaged_mass',
          'stat_error', 'total_error', 'weight2')


def integer(value, name, minimum=0):
    number = float(value)
    if not math.isfinite(number) or not number.is_integer() or number < minimum:
        raise ValueError(f'{name} must be an integer >= {minimum}')
    return int(number)


def relative_path(value, parent):
    path = Path(value).expanduser()
    return path.absolute() if path.is_absolute() else (parent / path).absolute()


def native_metadata(t0, directory):
    """Check standard native matching when available; compact copies are explicit."""
    state = re.fullmatch(r'ord(\d+)', directory.name)
    if state is None:
        raise ValueError(f'{directory}: require an explicit ordN directory; no unord fallback')
    result = {'state': int(state[1]), 'mapping_check': 'unavailable'}
    if directory.is_symlink():
        local = re.fullmatch(r'unord(\d+)', directory.resolve().name)
        if local is None:
            raise ValueError(f'{directory}: ordered link does not point to an unordN directory')
        result['local_level'] = int(local[1])
    time_dir = next((p for p in directory.parents if re.fullmatch(r't0_\d+', p.name)), None)
    if time_dir is not None:
        if int(time_dir.name[3:]) != t0:
            raise ValueError(f'manifest t0={t0} disagrees with source {directory}')
        log = time_dir / 'log'
        if log.is_file():
            text = log.read_text()
            reduced = re.search(r'reduced to dim=(\d+)', text)
            if reduced:
                result['rank'] = int(reduced[1])
            elif 'cholesky decomposed Ct0' in text:
                principal = text.split('... performing z fits ...')[0]
                levels = {int(v) for v in re.findall(r'^\s*unord(\d+)\s*\|', principal, re.M)}
                if levels and levels == set(range(max(levels)+1)):
                    result['rank'] = len(levels)
    matching = next((p/'fit_logs/matching.log' for p in directory.parents
                     if (p/'fit_logs/matching.log').is_file()), None)
    if matching is not None:
        text = matching.read_text()
        blocks = dict(re.findall(r'\*\*\* t0 = (\d+) successful fit,(.*?)(?=\*\*\* t0 =|===== END)', text, re.S))
        matches = re.findall(rf'unord\s+(\d+) -> ord\s+{int(state[1])}\s*:', blocks.get(str(t0), ''))
        if len(matches) != 1:
            raise ValueError(f'{matching}: missing/ambiguous ord{state[1]} mapping at t0={t0}')
        local = int(matches[0])
        if 'local_level' in result and result['local_level'] != local:
            raise ValueError(f'{directory}: ordered symlink disagrees with matching.log')
        result.update(local_level=local, mapping_check='native log', matching_log=str(matching))
        ref = re.search(r'^t0_ref\s*=\s*(\d+)', text, re.M)
        if ref:
            result['matching_t0_ref'] = int(ref[1])
    else:
        print(f'warning: t0={t0}: matching.log unavailable; verify physical state identity separately', file=sys.stderr)
    xml = next((p/'ini.xml' for p in directory.parents if (p/'ini.xml').is_file()), None)
    if xml is not None:
        root = ET.parse(xml)
        for tag, key in [('prin_corr_fitting', 'xml_principal_tmin'), ('z_fitting', 'xml_z_tmin')]:
            value = root.findtext(f'fit_t0/{tag}/tmin')
            if value is not None:
                result[key] = integer(value, key)
    return result


def extract(entries, parent):
    rows = []
    for entry in entries:
        if not entry.get('t0') or not entry.get('level_dir'):
            raise ValueError('native manifest requires t0,level_dir in every row')
        t0 = integer(entry['t0'], 't0')
        directory = relative_path(entry['level_dir'], parent)
        row = native_row(str(t0), directory)
        row.pop('allowed_tmin')
        row = {'t0': t0, **row, **native_metadata(t0, directory)}
        if entry.get('rank', '').strip():
            rank = integer(entry['rank'], 'rank', minimum=1)
            if 'rank' in row and row['rank'] != rank:
                raise ValueError(f't0={t0}: manifest rank disagrees with native log')
            row['rank'] = rank
        rows.append(row)
    return rows


def validate(rows):
    seen = set()
    for row in rows:
        for field in FIELDS:
            try:
                row[field] = float(row[field])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f'missing/nonnumeric required column: {field}') from exc
            if not math.isfinite(row[field]):
                raise ValueError(f'{field} must be finite')
        row['t0'] = integer(row['t0'], 't0')
        if row['t0'] in seen:
            raise ValueError(f'duplicate t0={row["t0"]}')
        seen.add(row['t0'])
        if any(row[key] < 0 for key in ('selected_error', 'stat_error', 'total_error')):
            raise ValueError('uncertainties must be nonnegative')
        if row['stat_error'] > row['total_error']*(1+1e-6)+1e-18:
            raise ValueError('statistical error exceeds native total error')
        if not 0 <= row['weight2'] <= 1.00001:
            raise ValueError('weight2 must be a fraction in [0,1] (native print-rounding tolerance allowed)')
        if row.get('rank') not in ('', None):
            row['rank'] = integer(row['rank'], 'rank', minimum=1)
        else:
            row['rank'] = None
        for field in ('matching_t0_ref', 'state', 'attempted2'):
            if row.get(field) not in ('', None):
                row[field] = integer(row[field], field)
        if row.get('attempted2') == 0:
            print(f'warning: t0={row["t0"]}: no 2exp candidate was attempted', file=sys.stderr)
    for field in ('state', 'suite', 'matching_t0_ref'):
        known = {row[field] for row in rows if row.get(field) not in ('', None)}
        if len(known) > 1:
            raise ValueError(f'inconsistent {field} across scan; compare separately')
    historical = [row['t0'] for row in rows if any(
        row.get(key) not in ('', None) and float(row[key]) < 2
        for key in ('xml_principal_tmin', 'xml_z_tmin'))]
    if historical:
        print(f'warning: historical XML tmin<2 at t0={historical}; reproduction only. '
              'New principal and Z fits require tmin>=2.', file=sys.stderr)
    return sorted(rows, key=lambda row: row['t0'])


def draw(rows, reference, args, stem):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    x = np.array([row['t0'] for row in rows])
    step = min(np.diff(x)) if len(x) > 1 else 1
    edges = np.r_[x[0]-step/2, (x[:-1]+x[1:])/2, x[-1]+step/2]
    rank = reference.get('rank')
    changed = [i for i,row in enumerate(rows) if rank is not None and row.get('rank') not in ('',None,rank)]
    if any(row.get('rank') in ('',None) for row in rows):
        print('warning: rank metadata incomplete; unknown ranks cannot be shaded', file=sys.stderr)
    label = None
    if changed:
        reduced = all(rows[i]['rank'] < rank for i in changed)
        numbers = ','.join(str(rows[i]['t0']) for i in changed)
        label = fr'$t_0={numbers}$: ' + ('reduced' if reduced else 'changed') + ' GEVP rank'
    groups = []
    for i in changed:
        if groups and i == groups[-1][-1]+1:
            groups[-1].append(i)
        else:
            groups.append([i])
    plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False})
    fig,(ax,aw)=plt.subplots(2,1,figsize=(11,7.8),sharex=True,
                           gridspec_kw={'height_ratios':[3,1]},layout='constrained')
    mean,error=reference['averaged_mass'],reference['total_error']
    ax.axhspan(mean-error,mean+error,color='#168A8A',alpha=.10,
               label=fr'{args.reference_label} $t_0={reference["t0"]}$ average ± total error')
    ax.axhline(mean,color='#168A8A',lw=1,ls='--')
    for j,group in enumerate(groups):
        ax.axvspan(edges[group[0]],edges[group[-1]+1],color='#BE5435',alpha=.08,label=label if j==0 else None)
    avg=[row['averaged_mass'] for row in rows]
    ax.errorbar(x-.1*step,avg,[row['total_error'] for row in rows],fmt='o',color='#167C80',
                capsize=4,lw=1,ms=6,label='Model average: outer bars = total')
    ax.errorbar(x-.1*step,avg,[row['stat_error'] for row in rows],fmt='none',color='#167C80',
                capsize=0,lw=3,label='Inner thick bars = statistical')
    ax.errorbar(x+.15*step,[row['selected_mass'] for row in rows],[row['selected_error'] for row in rows],
                fmt='s',mfc='white',color='#BE5435',capsize=3,ms=5,label='Selected fit ± statistical error')
    ax.set_ylabel(args.ylabel);ax.set_title(args.title or r'Mass sensitivity to GEVP $t_0$')
    ax.ticklabel_format(useOffset=False,axis='y',style='plain');ax.grid(axis='y',alpha=.25)
    ax.margins(y=.25);ax.legend(fontsize=9,loc='upper left',ncol=2)
    if args.ylim:
        ax.set_ylim(*args.ylim)
    for group in groups:
        aw.axvspan(edges[group[0]],edges[group[-1]+1],color='#BE5435',alpha=.08)
    aw.bar(x,[100*row['weight2'] for row in rows],width=.6*step,color='#167C80')
    aw.set_ylim(0,115);aw.set_yticks([0,50,100]);aw.set_ylabel('2exp weight (%)')
    aw.set_xticks(x);aw.set_xlim(edges[0],edges[-1])
    xlabel=r'GEVP $t_0$; fixed input basis and fit settings'
    if args.matching_t0_ref is not None:
        xlabel+=fr', matching reference $t_{{0,\mathrm{{ref}}}}={args.matching_t0_ref}$'
    aw.set_xlabel(xlabel)
    for row in rows:
        aw.text(row['t0'],100*row['weight2']+2,f"{100*row['weight2']:.1f}",ha='center',fontsize=8)
    fig.savefig(stem.with_suffix('.pdf'))
    fig.savefig(stem.with_suffix('.png'),dpi=args.dpi)
    plt.close(fig)


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    sources=ap.add_mutually_exclusive_group(required=True)
    sources.add_argument('--csv',type=Path,help='saved scan table with documented numeric columns')
    sources.add_argument('--manifest',type=Path,help='CSV t0,level_dir[,rank]; relative to manifest')
    sources.add_argument('--basis-dir',type=Path,help='existing native basis containing out/t0_*')
    ap.add_argument('--state',type=int,default=0,help='ordered state for --basis-dir (default:0)')
    ap.add_argument('--t0-range',nargs=2,type=int,metavar=('MIN','MAX'),help='inclusive range for --basis-dir; require every point')
    ap.add_argument('--reference-t0',required=True,type=int,help='row providing the shaded reference mass band')
    ap.add_argument('--reference-label',default='Production',help='reference-band role (default:Production)')
    ap.add_argument('--matching-t0-ref',type=int,help='matching anchor for axis annotation; distinct from reference-t0')
    ap.add_argument('--title',help='Matplotlib title, optional math text')
    ap.add_argument('--ylabel',default=r'$a_t m$',help='mass/energy axis label')
    ap.add_argument('--output',type=Path,default=Path('mass_vs_t0'),help='output stem, or .pdf/.png path')
    ap.add_argument('--dpi',type=int,default=300,help='PNG resolution (default:300); PDF stays vector')
    ap.add_argument('--ylim',nargs=2,type=float,metavar=('LOW','HIGH'),help='optional mass-axis limits')
    args=ap.parse_args()
    if args.state<0 or args.dpi<=0 or (args.t0_range and (not args.basis_dir or args.t0_range[0]<0 or args.t0_range[0]>args.t0_range[1])):
        ap.error('state and t0 must be nonnegative; dpi positive; t0-range increasing and only for basis-dir')
    if args.ylim and (not all(map(math.isfinite,args.ylim)) or args.ylim[0]>=args.ylim[1]):
        ap.error('ylim must be finite and increasing')
    try:
        input_path=(args.csv or args.manifest or args.basis_dir).expanduser().resolve()
        if args.csv:
            rows=read_csv(input_path)
        elif args.manifest:
            rows=extract(read_csv(input_path),input_path.parent)
        else:
            times=(range(args.t0_range[0],args.t0_range[1]+1) if args.t0_range else
                   sorted(int(m[1]) for p in (input_path/'out').glob('t0_*') if p.is_dir() and (m:=re.fullmatch(r't0_(\d+)',p.name))))
            entries=[dict(t0=str(t),level_dir=f'out/t0_{t}/prin_corrs/ord{args.state}') for t in times]
            if not entries:
                raise ValueError('no t0 directories discovered')
            rows=extract(entries,input_path)
        rows=validate(rows)
        reference=next((row for row in rows if row['t0']==args.reference_t0),None)
        if reference is None:
            raise ValueError('reference-t0 is absent from input')
        anchors={row['matching_t0_ref'] for row in rows if row.get('matching_t0_ref') not in ('',None)}
        if anchors:
            anchor=next(iter(anchors))
            if args.matching_t0_ref is not None and args.matching_t0_ref!=anchor:
                raise ValueError('matching-t0-ref disagrees with native metadata')
            args.matching_t0_ref=anchor
        stem=args.output.expanduser().resolve()
        if stem.suffix.lower() in ('.png','.pdf'):
            stem=stem.with_suffix('')
        elif stem.suffix:
            raise ValueError('output must be a suffix-free stem or PDF/PNG path')
        if stem.with_suffix('.csv')==input_path:
            raise ValueError('refusing to overwrite input CSV/manifest; choose another output stem')
        stem.parent.mkdir(parents=True,exist_ok=True)
        draw(rows,reference,args,stem)
        columns=list(dict.fromkeys(key for row in rows for key in row))
        with stem.with_suffix('.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(rows)
    except (OSError,ValueError,ImportError,ET.ParseError) as exc:
        ap.exit(2,f'error: {exc}\n')
    for suffix in ('.pdf','.png','.csv'):
        print(f'Wrote {stem.with_suffix(suffix)}')


if __name__=='__main__':
    main()
