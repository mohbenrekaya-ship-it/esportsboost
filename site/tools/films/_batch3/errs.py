#!/usr/bin/env python3
"""Print the errors and warnings from a film's most recent check report.

The CLI prints findings interleaved with sixty-odd info lines; this pulls out the
ones that fail the build, with the covering element named — which is the field
that actually says WHY a text_occluded fired."""
import glob, json, os, sys

for name in sys.argv[1:]:
    rs = sorted(glob.glob(os.path.join(name, '.hyperframes/artifacts/checks/*.json')),
                key=os.path.getmtime)
    if not rs:
        print(name, ': no report'); continue
    d = json.load(open(rs[-1]))

    def walk(o):
        if isinstance(o, dict):
            if o.get('severity') in ('error', 'warning'):
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)

    found = list(walk(d))
    print('=== %s : %d ===' % (name, len(found)))
    for e in found:
        print('  [%s] %-18s %-38s cover=%-22s t=%s' % (
            e.get('severity', '?')[0].upper(), e.get('code'), (e.get('selector') or '')[:38],
            (e.get('containerSelector') or '-')[:22], (e.get('times') or [e.get('time')])[:3]))
        if e.get('text'):
            print('      text:', repr(e['text'])[:90])
        if e.get('message') and not e.get('text'):
            print('      ', e['message'][:150])
