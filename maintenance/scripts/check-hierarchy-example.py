#!/usr/bin/env python3
"""Read-only checks for the bundled synthetic organizational hierarchy fixture.

Checks data controls and reference arithmetic, not DAX execution or Desktop UI.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import struct
import zlib


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_png(path):
    data = path.read_bytes()
    require(data.startswith(b'\x89PNG\r\n\x1a\n'), f'Not a PNG: {path.name}')
    offset, compressed, dimensions, ended = 8, bytearray(), None, False
    while offset < len(data):
        require(offset + 12 <= len(data), f'Truncated PNG: {path.name}')
        length = struct.unpack('>I', data[offset:offset+4])[0]
        kind = data[offset+4:offset+8]
        value = data[offset+8:offset+8+length]
        crc = data[offset+8+length:offset+12+length]
        require(len(value) == length and len(crc) == 4, f'Truncated chunk: {path.name}')
        require(struct.unpack('>I', crc)[0] == zlib.crc32(kind+value)&0xffffffff,
                f'PNG CRC mismatch: {path.name}')
        if kind == b'IHDR':
            dimensions = struct.unpack('>IIBBBBB', value)
        elif kind == b'IDAT':
            compressed.extend(value)
        elif kind == b'IEND':
            ended = True
        offset += 12 + length
    require(ended and dimensions is not None, f'Incomplete PNG: {path.name}')
    width, height, depth, color, compression, filtering, interlace = dimensions
    require(width > 0 and height > 0 and (depth, color, compression, filtering, interlace) == (8,6,0,0,0),
            f'Expected noninterlaced RGBA PNG: {path.name}')
    pixels = zlib.decompress(compressed)
    require(len(pixels) == height*(1+width*4), f'PNG pixel count mismatch: {path.name}')


def exception_share(exceptions, eligible):
    return (exceptions or 0)/eligible if eligible and eligible > 0 else None


def inspect(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    rows = data['rows']
    ids = [row['id'] for row in rows]
    require(all(isinstance(i,str) and i and not any(c.isspace() for c in i) for i in ids),
            'Assignment IDs must be nonempty strings without whitespace')
    require(len(ids) == len(set(ids)), 'Duplicate assignment ID')
    by_id = {row['id']: row for row in rows}
    require(all(row['kind'] in ('employee','structure','vacancy') for row in rows), 'Unknown record kind')
    employees = [row for row in rows if row['kind'] == 'employee']
    require(all(row['person'] for row in employees), 'Employee assignment missing person ID')
    require(all(row['person'] is None and row['kpi'] is None and row['satisfaction'] is None
                for row in rows if row['kind'] != 'employee'), 'Nonemployee counted as scored person')
    missing = sorted({row['manager'] for row in rows if row['manager'] and row['manager'] not in by_id})
    for row in rows:
        seen, node = set(), row['id']
        while node in by_id:
            require(node not in seen, f'Manager cycle involving {node}')
            seen.add(node)
            node = by_id[node]['manager']
    scored = [row for row in employees if row['kpi'] is not None]
    target = data['target']
    actual = dict(assignments=len(employees),people=len({r['person'] for r in employees}),
                  scored=len(scored),above=sum(r['kpi']>target for r in scored),
                  equal=sum(r['kpi']==target for r in scored),below=sum(r['kpi']<target for r in scored),
                  missing=len(employees)-len(scored),
                  lowSatisfaction=sum(r['satisfaction'] is not None and r['satisfaction']<=data['lowSatisfactionMaximum'] for r in employees),
                  missingManagers=missing,suppliedImages=sum(bool(r['image']) for r in employees),
                  fallbackImages=sum(not r['image'] for r in employees))
    require(actual == data['expected'], f'Control totals differ: {actual}')
    # Endpoint projection deliberately looks up managers, never copies subordinate scores.
    edges = []
    for row in rows:
        if row['manager']:
            manager = by_id.get(row['manager'])
            edges.append(dict(source=row['manager'],target=row['id'],
                              sourceKpi=manager['kpi'] if manager else None,
                              targetKpi=row['kpi'],contextOnlySource=manager is None))
    for name in {data['missingEmployeeImage']} | {r['image'] for r in employees if r['image']}:
        asset = (path.parent/name).resolve()
        require(asset.parent == path.parent.resolve(), 'Image asset escapes fixture directory')
        check_png(asset)
    # Independent reference boundary cases; do not claim these execute DAX.
    require(exception_share(None, 3) == 0, 'Eligible zero-exception share must be zero')
    require(exception_share(0, 0) is None and exception_share(None, None) is None,
            'Missing denominator must stay missing')
    require(exception_share(1, 4) == 0.25, 'Exception share arithmetic failed')
    def guarded_focus(weight, selected, root):
        return None if weight is None else (1 if selected else root)
    require([guarded_focus(w,s,r) for w,s,r in [(None,True,1),(1,True,0),(1,False,0),(0,True,0)]]
            == [None,1,0,1], 'Blank guard must preserve real zero edges')
    return dict(controls=actual,projectedEdges=edges,
                scope='Static fixture and reference arithmetic only; DAX, native legends and Desktop interactions untested')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixture', nargs='?', type=Path,
                        default=Path(__file__).resolve().parents[1]/'fixtures/graph/organizational-hierarchy.json')
    args = parser.parse_args()
    try:
        result = inspect(args.fixture)
    except (ValueError, KeyError, TypeError, OSError, struct.error, zlib.error) as error:
        parser.exit(1, f'FAIL: {error}\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
