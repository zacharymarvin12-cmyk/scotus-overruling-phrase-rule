#!/usr/bin/env python3
"""Path-rebase the FROZEN score_full.py (sha256 66137ae6...) without editing it.

The frozen script hard-codes B='/workspace/lab/projects/m3_13/' and writes its two outputs into B+'full/'.
This helper reads the bundled, hash-verified original, applies exactly three literal string replacements
(each asserted to occur exactly once), and writes the result to <out>/score_full.rebased.py plus a unified diff.
No logic is changed: only (1) the root directory (taken from env M313_BUNDLE_ROOT) and (2),(3) the two output
destinations (taken from env M313_OUT_DIR, a fresh directory) so the frozen reference files are never overwritten.
usage: rebase_score_full.py <frozen score_full.py> <out_dir>
"""
import sys, os, hashlib, difflib
src_path, out_dir = sys.argv[1], sys.argv[2]
EXPECT_SHA = '66137ae62509bfb148f17899eb87af6f7349ae6d288d50590245e922e1a4c3f7'
raw = open(src_path, 'rb').read()
assert hashlib.sha256(raw).hexdigest() == EXPECT_SHA, 'frozen score_full.py hash mismatch'
src = raw.decode('utf-8')
REPL = [
  ("B='/workspace/lab/projects/m3_13/'; F=B+'full/'; PD=B+'pilot/'",
   "import os as _os; B=_os.environ['M313_BUNDLE_ROOT'].rstrip('/')+'/m3_13/'; F=B+'full/'; PD=B+'pilot/'; OUT=_os.environ['M313_OUT_DIR'].rstrip('/')+'/'"),
  ("open(F+'results_full.json','w')", "open(OUT+'results_full.json','w')"),
  ("open(F+'pair_scores_full.tsv','w',newline='')", "open(OUT+'pair_scores_full.tsv','w',newline='')"),
]
new = src
for a, b in REPL:
    assert new.count(a) == 1, ('pattern count != 1', a, new.count(a))
    new = new.replace(a, b)
assert '/workspace/' not in new.split('"""',2)[2].replace("/workspace/lab/cpu2.lock",""), 'residual absolute path in code'
os.makedirs(out_dir, exist_ok=True)
dst = os.path.join(out_dir, 'score_full.rebased.py')
open(dst, 'w', encoding='utf-8', newline='').write(new)
diff = ''.join(difflib.unified_diff(src.splitlines(True), new.splitlines(True), 'score_full.py (frozen)', 'score_full.rebased.py'))
open(os.path.join(out_dir, 'score_full.rebase.diff'), 'w').write(diff)
print('rebased -> %s sha256=%s (3 replacements)' % (dst, hashlib.sha256(new.encode()).hexdigest()))
