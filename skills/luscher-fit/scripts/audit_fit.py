"""Audit native LF minimum, root assignments and correlated residuals."""
from pathlib import Path
import json
import re
import argparse
import xml.etree.ElementTree as ET
import numpy as np



def key(node):
    return (int(node.findtext('V')), ''.join(node.findtext('d').split()),
            node.findtext('irrep'), int(node.findtext('level_num')))


def spectrum(path):
    blocks = ET.parse(path).findall('Energy_Levels/elem')
    if len(blocks) != 1:
        raise ValueError("audit expects exactly one volume block")
    block = blocks[0].find('Val')
    rows = [dict(key=key(entry.find('Key')), **{
        name: float(entry.findtext(f'Val/{name}')) for name in ('value', 'error', 'stat_error')
    }) for entry in block.findall('DATA/elem')]
    index = {row['key']: i for i, row in enumerate(rows)}
    if not rows or len(index) != len(rows):
        raise ValueError("empty spectrum or duplicate level keys")
    correlation = np.full((len(rows), len(rows)), np.nan)
    for entry in block.findall('CORR/elem'):
        first = index[key(entry.find('Key/First'))]
        second = index[key(entry.find('Key/Second'))]
        correlation[first, second] = float(entry.findtext('Val'))
    errors = np.array([row['error'] for row in rows])
    if not np.isfinite(errors).all() or not (errors > 0).all():
        raise ValueError("invalid total error")
    if not (np.isfinite(correlation).all() and np.allclose(correlation, correlation.T)
            and np.allclose(np.diag(correlation), 1)):
        raise ValueError("invalid correlation matrix")
    np.linalg.cholesky(correlation)
    return rows, correlation, correlation * np.outer(errors, errors)



def audit_fit(fit, evaluations, ecm):
    x = ET.parse(fit).getroot()
    m = x.find('Minimum')
    if m is None or m.findtext("IsValid") != "true":
        raise ValueError("invalid minimum")
    if int(m.findtext("nResetDataSV")) != 0:
        raise ValueError("mode resets require an audit using the native SVD prescription")
    values = {}
    for e in m.findall('MinimumParams/GlobalParams/VALUES/elem'):
        values[e.findtext('Key')] = {
            'value': float(e.findtext('Val/value')), 'error': float(e.findtext('Val/error')),
            'fixed': e.findtext('Val/fixed', 'false') == 'true'}
    raw = evaluations.read_text()
    clean, n_ansi = re.subn(r'\x1b\[[0-?]*[ -/]*[@-~]', '', raw)
    evals = ET.fromstring(clean)
    names = [e.text for e in evals.findall('ParamNames/elem')]
    minimum = np.array([values[n]['value'] for n in names])
    scale = np.array([max(values[n]['error'], abs(values[n]['value'])*1e-8, 1e-15) for n in names])
    entries = evals.findall('Evals/elem')
    distances = [np.max(abs(np.fromstring(e.findtext('vars'), sep=' ')-minimum)/scale) for e in entries]
    chosen_index = int(np.argmin(distances))
    chosen = entries[chosen_index]
    rows, corr, cov = spectrum(ecm)
    predictions = {key(e.find('Key')): float(e.findtext('Val')) for e in chosen.findall('.//found_levels/elem')}
    if len(predictions) != len(chosen.findall(".//found_levels/elem")) or set(predictions) != {r["key"] for r in rows}:
        raise ValueError("prediction keys differ from input. Supply the exact fitted set")
    residual = np.array([predictions[r['key']]-r['value'] for r in rows])
    chisq = float(residual @ np.linalg.solve(cov, residual))
    native_chisq = float(m.findtext('chisq'))
    dof = int(m.findtext('nDoF'))
    all_found = [e.text == 'true' for e in chosen.findall('.//all_found')]
    warnings = [e.text for e in chosen.findall('.//warnings') if e.text and e.text.strip()]
    predrows = [{**r, 'predicted': predictions[r['key']], 'residual': float(residual[i]),
                 'marginal_pull': float(residual[i]/r['error'])} for i,r in enumerate(rows)]
    pcorr = {}
    for e in m.findall('MinimumParams/GlobalParams/CORR/elem'):
        pcorr[(e.findtext('Key/First'),e.findtext('Key/Second'))] = float(e.findtext('Val'))
    free = [n for n,v in values.items() if not v['fixed']]
    pr = np.array([[pcorr.get((a,b), pcorr.get((b,a), 1 if a==b else float('nan'))) for b in free] for a in free])
    roots = []
    for b in chosen.findall('found_spectra/elem/Val/elem'):
        local = b.find('Val')
        found = sorted((key(e.find('Key'))[-1],float(e.findtext('Val'))) for e in local.findall('found_levels/elem'))
        if not found or not all(a[1] < b[1] for a, b in zip(found, found[1:])):
            raise ValueError("empty or unordered root assignments")
        unmatched = np.fromstring(local.findtext('unmatched_found_levels','') or '', sep=' ').tolist()
        roots.append({'momentum': ''.join(b.findtext('Key/d').split()), 'irrep': b.findtext('Key/irrep'),
                      'found': found, 'unmatched': unmatched,
                      'unmatched_below_last_fitted_level': [v for v in unmatched if v<found[-1][1]]})
    if dof <= 0 or dof != len(rows) - int(m.findtext("nFreeParams")) or int(m.findtext("nData")) != len(rows):
        raise ValueError("unexpected level count or degrees of freedom")
    if not all_found or not all(all_found):
        raise ValueError("missing roots")
    if not distances[chosen_index] < 1e-7 or not abs(chisq-native_chisq) < 1e-6:
        raise ValueError("minimum evaluation or correlated chi-square mismatch")
    audit = {'valid_minimum': m.findtext('IsValid')=='true', 'chisq': native_chisq,
             'n_data': int(m.findtext('nData')), 'n_free': int(m.findtext('nFreeParams')),
             'dof': dof, 'chisq_per_dof': native_chisq/dof,
             'n_reset_data_modes': int(m.findtext('nResetDataSV')), 'parameters': values,
             'free_parameter_order': free, 'parameter_correlation': pr.tolist(),
             'parameter_correlation_eigenvalues': np.linalg.eigvalsh(pr).tolist(),
             'matching_evaluation_index': chosen_index, 'matching_evaluation_scaled_distance': float(distances[chosen_index]),
             'evaluation_count':len(entries), 'diagnostic_ANSI_sequences_removed_in_memory': n_ansi,
             'reconstructed_chisq': chisq, 'chisq_audit_difference': chisq-native_chisq,
             'all_found': all(all_found), 'root_assignments': roots, 'minimum_warnings': warnings,
             'levels': predrows, 'minuit_log': m.findtext('minuitLog')}
    return audit


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fit", type=Path, help="native fit minimum (*.out.xml)")
    p.add_argument("evaluations", type=Path, help="native search trace (*.chisqs.xml)")
    p.add_argument("ecm", type=Path, help="exact fitted levels in one volume")
    a = p.parse_args()
    print(json.dumps(audit_fit(a.fit, a.evaluations, a.ecm), indent=2, allow_nan=False))
