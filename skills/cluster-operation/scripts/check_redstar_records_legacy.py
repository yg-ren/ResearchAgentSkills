#!/usr/bin/env python3
"""Read selected propagator/elemental records through the installed ADAT dbutil.
Inputs are opened by dbutil for reading. Extracts go into a NEW output directory.
Use physical XML key times, not the time-window numbers in elemental filenames.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('database')
    p.add_argument('--sink-time', type=int, required=True)
    p.add_argument('--source-time', type=int, help='Propagator source time')
    p.add_argument('--mom', type=int, nargs=3, help='Elemental momentum, e.g. -1 0 -2')
    p.add_argument('--output', required=True, help='New directory; refuses overwrite')
    p.add_argument('--dbutil', default='dbutil')
    p.add_argument('--max-records', type=int, default=16)
    a = p.parse_args()
    if a.max_records < 1: p.error('--max-records must be positive')
    database = Path(a.database).resolve(strict=True)
    output = Path(a.output).absolute()
    output.mkdir(parents=False, exist_ok=False)
    report = {'database':str(database), 'requested_sink_time':a.sink_time,
              'requested_source_time':a.source_time, 'requested_momentum':a.mom,
              'records':[], 'errors':[]}
    initial = database.stat()
    def stamp(s): return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns
    def run(args, cwd, prefix):
        result = subprocess.run([a.dbutil,str(database)]+args,cwd=str(cwd),
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                text=True,timeout=120)
        (cwd/(prefix+'.stdout')).write_text(result.stdout)
        (cwd/(prefix+'.stderr')).write_text(result.stderr)
        return result.returncode
    try:
        keys_path = output/'keys.xml'
        rc = run(['keysxml',str(keys_path)],output,'keys')
        if rc: raise RuntimeError('dbutil keysxml failed with code %s; see keys.stderr'%rc)
        keys = ET.parse(keys_path).getroot()
        selected = []
        for key in keys:
            if key.findtext('t_slice') != str(a.sink_time): continue
            if a.source_time is not None and key.findtext('t_source') != str(a.source_time): continue
            if a.mom is not None and [int(x) for x in key.findtext('mom','').split()] != a.mom: continue
            selected.append(key)
        report['selected_count'] = len(selected)
        if not selected: raise RuntimeError('No matching key: check physical times and filename window')
        if len(selected) > a.max_records: raise RuntimeError('Selection exceeds --max-records; narrow it or increase the limit')
        for i,key in enumerate(selected):
            dest = output/('record_%03d'%i);dest.mkdir()
            requested = ET.Element('Keys');requested.append(key)
            keyfile = dest/'selected.xml'
            ET.ElementTree(requested).write(keyfile,encoding='utf-8',xml_declaration=True)
            rc = run(['get',str(keyfile)],dest,'read')
            files = [{'name':f.name,'bytes':f.stat().st_size} for f in dest.glob('*.dat')]
            report['records'].append({'key':ET.tostring(key,encoding='unicode'),'returncode':rc,'outputs':files})
            if rc or not files: report['errors'].append('Record %s read failed or produced no data; see %s'%(i,dest))
            print('record',i,'returncode',rc,'output_files',len(files),flush=True)
    except (OSError,RuntimeError,ValueError,ET.ParseError,subprocess.TimeoutExpired) as e:
        report['errors'].append(str(e))
    try:
        if stamp(database.stat()) != stamp(initial): report['errors'].append('Input changed during check')
    except OSError as e: report['errors'].append(str(e))
    report['status'] = 'FAIL' if report['errors'] else 'SELECTED_RECORDS_READ_OK'
    (output/'report.json').write_text(json.dumps(report,indent=2))
    print(report['status'],str(output/'report.json'))
    for e in report['errors']: print(e)
    return int(bool(report['errors']))


if __name__=='__main__': raise SystemExit(main())
