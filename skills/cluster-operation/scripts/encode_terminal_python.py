#!/usr/bin/env python3
"""Encode an inspected Python file as one tcsh-safe terminal command.

Validates Python syntax without executing it. Refuses commands over 3500 chars;
split larger transfers into separate chunks instead of relying on paste length.
"""
import argparse
import base64
from pathlib import Path
import zlib


def encode(source):
    compile(source, '<terminal transfer>', 'exec')
    payload = base64.b64encode(zlib.compress(source)).decode('ascii')
    command = 'python3 -c \'import base64,zlib;exec(zlib.decompress(base64.b64decode("' + payload + '")))\''
    if len(command) > 3500:
        raise ValueError('Encoded command is %d characters; maximum is 3500. Split the transfer.' % len(command))
    return command


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('--output', type=Path, help='New output command file; refuses overwrite')
    a = p.parse_args()
    try:
        command = encode(a.source.read_bytes())
        if a.output:
            with a.output.open('x') as f: f.write(command+'\n')
            print('Wrote %d-character command to %s' % (len(command),a.output))
        else: print(command)
    except (OSError,SyntaxError,ValueError) as e: p.exit(1,str(e)+'\n')


if __name__=='__main__': main()
