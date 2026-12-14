#!/usr/bin/env python3
"""Exact comparison of a regenerated results_full.json against the frozen reference results_full.json (sha256 e0327385...).
Every leaf value (all registered numbers, CIs, tables, ids, flags and the decide() CALL) is compared with == after JSON load
(floats compared exactly, no tolerance). Only the two wall-clock fields ('generated' timestamp, 'runtime_seconds') are
excluded because they legitimately differ per run. Exit 0 iff 0 mismatches and identical key structure.
usage: compare_results.py <reference.json> <regenerated.json>
"""
import json, sys
ref = json.load(open(sys.argv[1])); new = json.load(open(sys.argv[2]))
EXCLUDE = {('generated',), ('runtime_seconds',)}
leaves = 0; errors = []
def walk(a, b, path):
    global leaves
    if path in EXCLUDE: return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a: errors.append((path + (k,), 'missing in reference'))
            elif k not in b: errors.append((path + (k,), 'missing in regenerated'))
            else: walk(a[k], b[k], path + (k,))
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): errors.append((path, 'list length %d != %d' % (len(a), len(b)))); return
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, path + (i,))
    else:
        leaves += 1
        if type(a) is not type(b) or a != b: errors.append((path, '%r != %r' % (a, b)))
walk(ref, new, ())
d_ref, d_new = ref['decide'], new['decide']
print('leaf values compared:', leaves, '(excluded wall-clock fields: generated, runtime_seconds)')
print('decide() CALL reference  : terminal=%s recorded=%s flags=%s' % (d_ref['terminal'], d_ref['recorded_call'], d_ref['flags']))
print('decide() CALL regenerated: terminal=%s recorded=%s flags=%s' % (d_new['terminal'], d_new['recorded_call'], d_new['flags']))
print('R1 decision-level recall ref/new:', ref['decision_level']['R1']['k'], '/', ref['decision_level']['R1']['n'], '|', new['decision_level']['R1']['k'], '/', new['decision_level']['R1']['n'])
print('mismatches:', len(errors))
for p, m in errors[:20]: print('  MISMATCH', '/'.join(map(str, p)), m)
sys.exit(0 if not errors else 1)
