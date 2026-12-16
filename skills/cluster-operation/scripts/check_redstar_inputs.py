#!/usr/bin/env python3
"""Read-only S3T v0 database diagnostics (Python 3.9+, standard library).

Based on superbblas/include/superbblas/storage.h, not the legacy filehash format.
By default checks index/extents and the stored header checksum. --payload also
streams stored block checksums. --at p=106 P=123 limits payload checking to
blocks covering a propagator source/sink time; use t=123 for meson elementals.
A failed checksum localizes damage to a storage block, not necessarily a single
time within that block. Passing does not prove the intended dataset is complete.
"""
import argparse
import json
import math
import os
import struct
import sys
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path


class Invalid(Exception):
    pass


class Unsupported(Exception):
    pass


def integer(x, label, upper=2**53):
    if not math.isfinite(x) or x < 0 or x != int(x) or x > upper:
        raise Invalid('Invalid integer %s=%r' % (label, x))
    return int(x)


def exact(f, n):
    offset = f.tell()
    data = f.read(n)
    if len(data) != n:
        raise Invalid('Short read at byte %d: wanted %d, got %d' % (offset, n, len(data)))
    return data


def crc_region(f, offset, length, chunk_size):
    """SuperbBLAS CRC-of-CRCs, with bounded (8 MiB) read buffers."""
    f.seek(offset)
    remaining = length
    outer = 0
    while remaining:
        sublen = min(remaining, chunk_size or remaining)
        remaining -= sublen
        inner = 0
        while sublen:
            n = min(sublen, 8 * 1024**2)
            inner = zlib.crc32(exact(f, n), inner)
            sublen -= n
        if not chunk_size:
            return inner
        outer = zlib.crc32(struct.pack('<I', inner), outer)
    return outer


def fingerprint(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def inspect(path, payload=False, at=None):
    at = at or {}
    path = Path(path)
    result = {'path': str(path), 'errors': [], 'warnings': [], 'blocks': [],
              'payload_requested': payload, 'selection': at}
    errors, warnings, blocks = result['errors'], result['warnings'], result['blocks']
    before = None
    try:
        with path.open('rb') as f:
            before = os.fstat(f.fileno())
            result.update(bytes=before.st_size, mtime_ns=before.st_mtime_ns)
            first = exact(f, 24)
            if struct.unpack('<i', first[:4])[0] == 314:
                endian = '<'
            elif struct.unpack('>i', first[:4])[0] == 314:
                endian = '>'
            else:
                raise Unsupported('Not an S3T file (could be a valid legacy database)')
            magic, version, dtype, mode, ndim, nmeta = struct.unpack(endian+'6i', first)
            if version != 0 or dtype not in range(6) or mode not in (0, 1, 2):
                raise Unsupported('Unsupported S3T version, value type, or checksum mode')
            if not 1 <= ndim <= 32 or not 0 <= nmeta <= 64 * 1024**2:
                raise Invalid('Unreasonable dimensions or metadata length')
            rawmeta = exact(f, nmeta)
            padding = exact(f, (-nmeta) % 8)
            rawdims = exact(f, 8 * ndim)
            dims = [integer(x, 'dimension') for x in struct.unpack(endian+'d'*ndim, rawdims)]
            if not all(dims):
                raise Invalid('Zero tensor dimension')
            rawcb = exact(f, 8)
            checksum_block = integer(struct.unpack(endian+'d', rawcb)[0], 'checksum block size')
            header_crc = zlib.crc32(first+rawmeta+padding+rawdims+rawcb)
            order, identity = '', ''
            try:
                root = ET.fromstring(rawmeta.rstrip(b'\0'))
                for node in root.iter():
                    if node.tag == 'tensorOrder': order = (node.text or '').strip()
                    if node.tag == 'id': identity = node.text or ''
            except ET.ParseError as exc:
                warnings.append('Cannot decode metadata XML: '+str(exc))
            # ADAT reads dimensions as FastToSlow; file coordinates are SlowToFast.
            labels = list(order[::-1]) if len(order) == ndim and len(set(order)) == ndim else ['axis%d'%i for i in range(ndim)]
            result.update(format='S3T-v0', dtype=dtype, checksum_mode=mode,
                          tensor_order_fast_to_slow=order, database_type=identity,
                          dimensions=dict(zip(labels, dims)), checksum_block_bytes=checksum_block)
            if any(k not in labels or not 0 <= v < dims[labels.index(k)] for k,v in at.items()):
                raise Unsupported('Requested coordinate absent or out of range: '+str(at))
            chunks = integer(struct.unpack(endian+'d', exact(f, 8))[0], 'chunk count', 1000000)
            result['chunks'] = chunks
            itemsize = (4,8,8,16,1,4)[dtype]
            for chunk in range(chunks):
                raw = exact(f, 8)
                header_crc = zlib.crc32(raw, header_crc)
                count = integer(struct.unpack(endian+'d', raw)[0], 'block count', 1000000)
                descriptors = []
                for bi in range(count):
                    raw = exact(f, 16 * ndim)
                    header_crc = zlib.crc32(raw, header_crc)
                    vals = [integer(x, 'coordinate') for x in struct.unpack(endian+'d'*(2*ndim), raw)]
                    start, size = vals[:ndim], vals[ndim:]
                    if any(a >= d or n > d for a,n,d in zip(start,size,dims)):
                        raise Invalid('Block coordinates exceed tensor dimensions')
                    block = {'block':len(blocks), 'chunk':chunk,
                             'from':dict(zip(labels,start)), 'size':dict(zip(labels,size)),
                             'bytes':math.prod(size)*itemsize}
                    blocks.append(block)
                    descriptors.append(block)
                cursor = f.tell()
                for b in descriptors:
                    b['offset'] = cursor
                    cursor += b['bytes']
                    if cursor > before.st_size:
                        available = max(0, before.st_size-b['offset'])
                        missing = available // itemsize
                        coords = {}
                        for axis in reversed(labels):
                            width = b['size'][axis]
                            coords[axis] = (b['from'][axis]+missing % width) % result['dimensions'][axis]
                            missing //= width
                        result['first_missing_element_if_index_intact'] = coords
                        result['required_bytes_at_least'] = cursor
                        b['truncated'] = True
                        raise Invalid('TRUNCATED payload in block %d: from=%s size=%s; expected end byte %d, file has %d' % (b['block'],b['from'],b['size'],cursor,before.st_size))
                for b in descriptors:
                    if mode == 2:
                        b['checksum_offset'] = cursor
                        cursor += 8
                if cursor > before.st_size:
                    raise Invalid('TRUNCATED checksum table after chunk %d' % chunk)
                f.seek(cursor)
            footer_offset = f.tell()
            result['expected_bytes'] = footer_offset + (8 if mode else 0)
            if mode:
                stored = integer(struct.unpack(endian+'d', exact(f, 8))[0], 'footer checksum', 2**32-1)
                if mode == 2:
                    result['header_checksum_ok'] = stored == header_crc
                    if stored != header_crc:
                        errors.append('HEADER_CHECKSUM mismatch: stored=%08x computed=%08x' % (stored,header_crc))
            if result['expected_bytes'] != before.st_size:
                errors.append('FILE_LENGTH mismatch: index expects %d bytes, file has %d' % (result['expected_bytes'],before.st_size))
            if payload:
                if endian != '<':
                    raise Unsupported('Payload checking is implemented only for little-endian files')
                if mode == 1:
                    if at: raise Unsupported('Coordinate filtering cannot verify a global payload checksum')
                    value = crc_region(f, 0, footer_offset, checksum_block)
                    result['global_checksum_ok'] = value == stored
                    if value != stored: errors.append('GLOBAL_CHECKSUM mismatch')
                else:
                    checked = 0
                    for b in blocks:
                        selected = all((v-b['from'][k]) % result['dimensions'][k] < b['size'][k] for k,v in at.items())
                        if not selected or not b['bytes']: continue
                        value = crc_region(f,b['offset'],b['bytes'],checksum_block if mode == 2 else 0)
                        checked += 1
                        if mode == 2:
                            f.seek(b['checksum_offset'])
                            disk = integer(struct.unpack('<d',exact(f,8))[0], 'payload checksum',2**32-1)
                            b['payload_checksum_ok'] = value == disk
                            if value != disk:
                                errors.append('PAYLOAD_CHECKSUM block %d from=%s size=%s stored=%08x computed=%08x' % (b['block'],b['from'],b['size'],disk,value))
                    result['payload_blocks_checked'] = checked
                    if at and not checked: errors.append('NO_COVERAGE: requested time/coordinate is absent')
                    if mode == 0: warnings.append('No stored checksum: readability only, not integrity')
            result['status'] = 'FAIL' if errors else ('PAYLOAD_OK' if payload and mode else 'STRUCTURE_OK')
            if at and result['status'] == 'PAYLOAD_OK': result['status'] = 'SELECTED_PAYLOAD_OK'
            if fingerprint(os.fstat(f.fileno())) != fingerprint(before):
                errors.append('FILE_CHANGED during inspection; results are not a stable snapshot')
    except Unsupported as exc:
        warnings.append(str(exc)); result['status'] = 'UNSUPPORTED'
    except (OSError, Invalid, ValueError, struct.error) as exc:
        errors.append(str(exc)); result['status'] = 'FAIL'
    if before is not None:
        try:
            if fingerprint(path.stat()) != fingerprint(before):
                errors.append('PATH_CHANGED or file modified during inspection')
        except OSError as exc: errors.append('Path disappeared: '+str(exc))
    if errors: result['status'] = 'FAIL'
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('files',nargs='+')
    p.add_argument('--payload',action='store_true',help='stream payload and verify stored checksums')
    p.add_argument('--at',nargs='+',default=[],metavar='AXIS=TIME')
    p.add_argument('--json',help='save detailed report to a NEW file (refuses overwrite)')
    args=p.parse_args()
    try: at={k:int(v) for k,v in (s.split('=',1) for s in args.at)}
    except ValueError: p.error('--at expects AXIS=INTEGER')
    results=[]
    for name in args.files:
        r=inspect(name,args.payload,at); results.append(r)
        print(r['status'],name,flush=True)
        print('  bytes=%s blocks=%d type=%s order=%s' % (r.get('bytes'),len(r['blocks']),r.get('database_type'),r.get('tensor_order_fast_to_slow')),flush=True)
        for msg in r['errors']+r['warnings']: print(' ',msg,flush=True)
    if args.json:
        with open(args.json,'x') as f: json.dump(results,f,indent=2)
    return 1 if any(r['status']=='FAIL' for r in results) else 2 if any(r['status']=='UNSUPPORTED' for r in results) else 0


if __name__=='__main__': sys.exit(main())
