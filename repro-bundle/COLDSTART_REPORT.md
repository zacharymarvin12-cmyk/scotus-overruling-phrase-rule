# M3-13 release bundle - ENG-39 literal cold-start report

- Date/time: 2026-12-13 10:29:12 EST (UTC-5) start of the run (box clock printed 15:29:12 UTC); private bundle, nothing public, no network calls, $0.
- Bundle under test: `/workspace/lab/projects/m3_13/release_bundle/` (266 files, manifest `SHA256SUMS` as it stood before this report was added: 266 entries, `sha256sum -c` OK).
- Test dir: `/tmp/m3_13_coldstart/` (removed before the run; created fresh; removed again after the run).
- Interpreter: **stock system `/usr/bin/python3` = CPython 3.13.5 (main, Aug 10 2026, GCC 14.2.0)**, numpy 2.5.5; env `PYTHONDONTWRITEBYTECODE=1`; Debian 13, kernel 6.12.115+, 8 vCPU Intel Xeon, 16 GB.

## Exact command (the README section 1 block, with only `/path/to/release_bundle` replaced by the real path)

```bash
mkdir -p /tmp/m3_13_coldstart && cp -a /workspace/lab/projects/m3_13/release_bundle/. /tmp/m3_13_coldstart/ && cd /tmp/m3_13_coldstart
sha256sum -c --quiet SHA256SUMS          # exit 0
PYTHONDONTWRITEBYTECODE=1 PYTHON=/usr/bin/python3 ./reproduce.sh     # exit 0
```

## Result: PASS, exit code 0

| check | result |
|---|---|
| `sha256sum -c SHA256SUMS` in the copy | exit 0 (266/266 OK) |
| `reproduce.sh` exit code | **0** |
| wall time (copy + checks + run) | 68.7 s (script's own timer: 68 s; an earlier dry run in another /tmp dir also took 68 s) |
| input hashes (`INPUTS.sha256`) | 260/260 OK before and after; `llm_full_results.jsonl` = `e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f` |
| scoring run | `DONE terminal= GO recorded= GO flags= [] R1 122 / 220` |
| `pair_scores_full.tsv` regenerated | sha256 `f146d69009902845de2abeeeb6f5b82577da2956106a34c7e46372b918499e78` = frozen reference; `cmp` byte-identical: **YES** |
| `results_full.json` vs frozen reference (`e032738563555455157893530cb27f5235e5414e761a2cca65da8b17a14beda2`) | **804 leaf values compared exactly (floats with ==), 0 mismatches**; CALL reference terminal=GO recorded=GO flags=[], regenerated terminal=GO recorded=GO flags=[]; R1 122/220 in both |
| regenerated `results_full.json` file sha256 | `c044bc6ebe223c760bfc9512732f856506f8534e4f628778ab4864522a9a85a0` (differs from the reference file sha ONLY because of the `generated` timestamp and `runtime_seconds` fields, the two excluded wall-clock fields) |
| `score_full.rebased.py` | sha256 `fd5ae54ccfca79395878d3da6f0609f52995bd91bf6d4d0ab389cde6dd7bd794` (3 literal replacements of the frozen `score_full.py` 66137ae6; diff sha256 `09869b174e5f76eb7e204d22f160bdb54be2da350861a0c080689ab93a092ce1`) |
| `__pycache__` / `*.pyc` in the cold-start copy and in `release_bundle/` | **0** |
| network | none used (scripts import no network modules; run offline by design) |

## Negative controls (run in the cold-start copy after the PASS run, then discarded)

- Changed one regenerated number (R1 k 122 -> 123): `compare_results.py` printed `mismatches: 1` and exited 1.
- Appended a byte to `m3_13/AMENDMENTS.md` in the copy: `reproduce.sh` printed `REPRODUCE FAIL: input hash mismatch` and exited 1 (file restored; copy then deleted).

## Notes

- The frozen tree `projects/m3_13/` (949 files outside `release_bundle/`) was hashed before and after: identical (cmp of the two sorted sha256 lists, sha256 of the list `4f95a8ffcfcd529028d6f26e7ec72e7c273c2006cbb9719994d79d8175304acc`).
- Two pre-existing bytecode directories exist in the frozen tree, created before this task started (15:13-15:16 UTC today; not by this bundle build): `projects/m3_13/rules/__pycache__` and `projects/m3_13/full/__pycache__`. They were left untouched because they are outside `release_bundle/` and the brief forbids touching frozen-tree files. They are NOT in the bundle. Delete them in a separate, approved step if "0 __pycache__ in projects/m3_13/" is required.
- `SHA256SUMS` in the final bundle additionally lists `COLDSTART_REPORT.md` and `COLDSTART_REPORT.md.sha256` (268 entries); the cold-start copy used the 266-entry pre-report manifest, which is identical for every other file.
