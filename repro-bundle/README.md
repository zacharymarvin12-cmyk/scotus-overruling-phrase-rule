# M3-13 private reproducibility bundle

**Status: PRIVATE pre-release. Not public. Do not push or share outside the lab without explicit approval.**

- Author / Copyright: **Zachary Marvin** - `Copyright (c) 2026 Zachary Marvin`
- Licence: **TBD (private pre-release reproducibility bundle)**. No licence is granted until one is chosen and the user approves a release.
- Study: M3-13, phrase-rule citator (R1, R2, Lab R3) vs an open local 7B LLM at detecting SCOTUS overrulings on the Congress.gov list (through 2014). Registered call: **GO** (terminal = recorded = GO, 0 flags). Review: `reviews/CR_M3_13_STAGE2_20261213.md` (sha256 `55a402989c16c335f4b3f3a99d6788373c8fe4fd468c20f6cf84ccf2392bde7e`, ACCEPT-WITH-FIXES; the review itself is not bundled).

## 1. One-command reproduction (offline, CPU only, ~1 min)

```bash
# from a fresh directory, with a copy of this bundle:
mkdir -p /tmp/m3_13_coldstart && cp -a /path/to/release_bundle/. /tmp/m3_13_coldstart/ && cd /tmp/m3_13_coldstart
sha256sum -c --quiet SHA256SUMS          # whole-bundle integrity (prints nothing if OK)
PYTHONDONTWRITEBYTECODE=1 PYTHON=/usr/bin/python3 ./reproduce.sh
echo "exit=$?"                           # must be 0
```

`reproduce.sh` (no hardcoded lab paths; works from wherever the bundle sits; makes no network calls):

1. Prints Python and numpy versions (pinned numpy 2.5.5, see `requirements.txt`).
2. `sha256sum -c INPUTS.sha256` (all 260 files under `m3_13/`) and explicitly checks `llm_full_results.jsonl` = `e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f`.
3. Requires a fresh/empty output dir (default `repro_out/` beside the script; pass another path as argument 1).
4. **(a) Rule-arm scoring.** Runs the frozen `score_full.py` (66137ae6) via a path-rebased copy (section 4). It rebuilds all 1,306 pairs from the 220 hashed case texts + linkage, scores B0/R1/R2/R3/R1-cite-only, joins the frozen LLM answers, and writes `pair_scores_full.tsv`. The script then `cmp`s it against the frozen `pair_scores_full.tsv` (sha256 `f146d69009902845de2abeeeb6f5b82577da2956106a34c7e46372b918499e78`): must be byte-identical.
5. **(b) Decision numbers.** The same run calls the frozen `decide_full.py` (2158e4ef) once and writes `results_full.json`. `compare_results.py` compares every leaf value (804 numbers, CIs, tables, ids, flags and the CALL) exactly against the frozen reference `results_full.json` (sha256 `e032738563555455157893530cb27f5235e5414e761a2cca65da8b17a14beda2`), excluding only the two wall-clock fields `generated` and `runtime_seconds`. Must report 0 mismatches.
6. Re-verifies the inputs are unchanged and that there is no `__pycache__`/`.pyc`. Exit 0 only if all of the above pass; any failure prints `REPRODUCE FAIL: ...` and exits 1.

Expected final line: `REPRODUCE OK: pair_scores byte-identical, results_full.json 0 mismatches, 0 __pycache__, <n> s` and the scoring log line `DONE terminal= GO recorded= GO flags= [] R1 122 / 220`.

Registered headline numbers reproduced (decision level, 220 rows with text): R1 122/220 = 0.555 (Wilson 95% 0.488-0.619); R2 108/220; Lab R3 143/220; LLM 81/220; B0 218/220. R1 raw FPR 104/1035 = 0.100. Full tables: `m3_13/RESULTS.md`.

## 2. Environment used for the recorded verification

| item | value |
|---|---|
| OS | Debian GNU/Linux 13 (trixie), x86_64 |
| Kernel | Linux 6.12.115+ #1 SMP PREEMPT_DYNAMIC Thu Dec 3 10:58:39 UTC 2026 |
| CPU | Intel(R) Xeon(R) Processor, 8 vCPU, 1 thread/core (scoring is single-threaded) |
| RAM | 16 GB (peak memory of the scoring run was not measured; it ran comfortably alongside other jobs) |
| Python | stock system `/usr/bin/python3` = CPython 3.13.5 (main, Aug 10 2026, GCC 14.2.0) |
| numpy | 2.5.5 (the only third-party dependency; bundled OpenBLAS 0.3.34) |
| stdlib modules used | json, re, sys, os, csv, hashlib, math, collections, time, unicodedata, difflib (all from Python 3.13.5) |
| shell tools | GNU bash 5.2.37, GNU coreutils sha256sum 9.7, GNU diffutils cmp 3.10 |
| disk | ~100 MB bundle (73 MB is `linkage/cap_meta_us.json`), ~100 MB scratch for the output dir is more than enough |

Byte-identity of `pair_scores_full.tsv` and exact equality of all floats were verified on the stack above. On a different numpy/BLAS build, bootstrap CIs could in principle differ in the last digits; `reproduce.sh` warns if numpy != 2.5.5.

## 3. Bundle layout and frozen-file inventory

`m3_13/` mirrors the lab tree (`projects/m3_13/`) byte for byte; every file there is a verbatim copy of a frozen file (sha256 in `INPUTS.sha256`, all 260 files). Key files (full sha256):

| file | sha256 | role |
|---|---|---|
| `m3_13/PREREG_M3_13.md` | `7e00ef83514511e829b1bb3bfba6f9257c011bbd1e83af1b37ff97fdd284e844` | Pre-registration (frozen; `PREREG.md`), 7e00ef83 |
| `m3_13/AMENDMENTS.md` | `63186a3728b5ec1bc548e8ac4675f93ca739ee8fadfddedc6a0a5ada3d829283` | Amendments AM1-AM9 (frozen), 63186a37 |
| `m3_13/PHRASE_RULES_M3_13.md` | `6170d8003b51afc4c228f98b4f8c050db8282a4c2ec7738eb8ba882560c03e0e` | Registered phrase-rule definitions, 6170d800 |
| `m3_13/RESULTS.md` | `f609c4d0335d5729970bc9ed1c60e63a115f05f1b0e652061b3786b0a03c5c3c` | Stage-2-reviewed results write-up, f609c4d0 |
| `m3_13/rules/rules_m3_13.py` | `0f4f4b4ddaa47c626dd6677cba8a204c102e6ad70db9286a12a3b7a0677e1fa2` | Frozen rule arms B0/R1/R2/R3 (0f4f4b4d) |
| `m3_13/rules/test_rules_m3_13.py` | `d2e1811fb9c8c67b7ce0bea33b9557ac8dc4ba7d0a2fc3b7cc9eb673a40d5369` | Unit tests for the rules (not run by reproduce.sh) |
| `m3_13/rules/llm_prompt_m3_13.txt` | `176912bbe15355681c9e34eb2537006f5eafbaa50c9a6c6d261976168e692b87` | Frozen LLM prompt (176912bb) |
| `m3_13/rules/yesno.gbnf` | `da661176bba59a1d0a277b4c80fd2a20c84457bb4e58ff20255f61877260a354` | Frozen LLM grammar (da661176) |
| `m3_13/full/score_full.py` | `66137ae62509bfb148f17899eb87af6f7349ae6d288d50590245e922e1a4c3f7` | Frozen scoring driver (66137ae6); calls decide_full.decide() once |
| `m3_13/full/decide_full.py` | `2158e4efc2f9fee55a138082747544ddcfba7db35814fb4a536d7fed8b9bb6ea` | Frozen decision/statistics module (2158e4ef) |
| `m3_13/full/full_pairs.jsonl` | `b8d91b224d4a68565e5401d04b8042172ba59d736f942accf5bb77a4f3306ae0` | Frozen 1,306-pair manifest used by the LLM arm (b8d91b22) |
| `m3_13/full/GATES_FULL.json` | `ba34fc0873fda26243e4e665a52cd9a551ffa70c419c1b17127e2ade86b7e178` | Frozen gate numbers (ba34fc08) |
| `m3_13/full/TEXTS_FULL.sha256` | `000fac60fe589e74523a83b83e10cf907c393ede241d7db9b50a380fb265ac51` | Hashes of the 220 case-text files (000fac60) |
| `m3_13/full/llm_full_results.jsonl` | `e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f` | LLM-arm answers, 1,306 lines (e645e64e) - see section 5 |
| `m3_13/full/results_full.json` | `e032738563555455157893530cb27f5235e5414e761a2cca65da8b17a14beda2` | FROZEN reference registered numbers (e0327385) |
| `m3_13/full/pair_scores_full.tsv` | `f146d69009902845de2abeeeb6f5b82577da2956106a34c7e46372b918499e78` | FROZEN reference per-pair scores (f146d690) |
| `m3_13/full/run_llm_full.py` | `347aabe35f9050fce5c08ee555be64240835ff6dd5926312fe0edb90f228e71f` | Provenance only: script that produced the LLM results (NOT run; needs llama.cpp + GGUF) |
| `m3_13/full/build_full_inputs.py` | `01da0c702761b364f72a2a54ff8aa05d97eec2235507d23399b9da8484831dc4` | Provenance only: built full_pairs.jsonl (NOT run) |
| `m3_13/full/fetch_full.py` | `bf39c3092d5652ec57b509f51026dbb901ae06e9570792e08b7f06fbb6edf49c` | Provenance only: text fetch from static.case.law (NOT run; this bundle makes no network calls) |

Top-level (bundle-specific, not frozen study files): `README.md`, `requirements.txt`, `reproduce.sh`, `rebase_score_full.py`, `compare_results.py`, `INPUTS.sha256`, `SHA256SUMS` (covers every file in the bundle except itself), `COLDSTART_REPORT.md` + `COLDSTART_REPORT.md.sha256` (ENG-39 cold-start record).

The other 220 `m3_13/full/texts/<row>.json` files are the CAP (Caselaw Access Project) static case-text records for the 220 Congress.gov rows with text (row 46 has no CAP record), each hash-pinned in `TEXTS_FULL.sha256`. They are US court opinions fetched from static.case.law; confirm CAP's current terms/licence before any public release. No credentials, tokens, e-mail addresses or private/non-redistributable data are included (the LLM server log, which has local paths, is deliberately not bundled).

Not bundled (not needed for reproduction): paper draft, audit work dirs, Critic reviews, pilot texts, power scripts, `llm_full_server.log` (sha256 recorded in the lab tree), the GGUF model and llama.cpp binary.

## 4. Why `rebase_score_full.py`

The frozen `score_full.py` hard-codes `B='/workspace/lab/projects/m3_13/'` and writes its outputs into the frozen `full/` directory. Editing it would change its sha256 (66137ae6), so it is **not edited**. `rebase_score_full.py` verifies the sha256 of the bundled original, applies exactly three literal replacements (asserted to occur exactly once each: the root path, and the two output paths) and writes `<out>/score_full.rebased.py` plus `score_full.rebase.diff`. No logic changes; reference files in `m3_13/full/` are never overwritten.

## 5. The local 7B LLM results file (`m3_13/full/llm_full_results.jsonl`, sha256 `e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f`)

- Produced once on the lab box (CPU only, no GPU) by `full/run_llm_full.py`: **Qwen2.5-7B-Instruct, Q4_K_M GGUF**, **llama.cpp b12438** `llama-server`, frozen prompt `rules/llm_prompt_m3_13.txt` (176912bb) + grammar `rules/yesno.gbnf` (da661176), `-c 4096 -np 1`, `/completion` with `n_predict 4`, **temperature 0, top_k 1, seed 20261210**, grammar-constrained yes/no. 1,306 items = 1,306 JSON lines (id, row, kind, answer, parsed, secs, tokens).
- AM9 (runtime-only change, disclosed in `AMENDMENTS.md`): the first 63 items ran with 1 thread + mmap, the remaining 1,243 with 3 threads and no mmap; the inference definition (model, prompt, grammar, decoding) is unchanged.
- The LLM arm is **secondary and non-gating**. Because 7B CPU inference took ~1 min/item (about a day total), the bundle ships this frozen, hash-pinned answers file instead of asking a reader to re-run the LLM. `reproduce.sh` verifies its sha256 (twice: via `INPUTS.sha256` and an explicit check) **before** it is consumed; `score_full.py` additionally asserts all 1,306 ids are present, unique, match the manifest and parse to yes/no. Therefore the decision numbers are reproduced deterministically and offline, **without** re-running the LLM. The LLM answers themselves are an input, not something this bundle regenerates; regenerating them would require the GGUF model, llama.cpp b12438 and about a day of CPU, and llama.cpp output is not guaranteed bit-identical across builds/threads.
- Disclosed limitation (RESULTS.md): a 7B Q4 model, so "rules vs this open LLM" is not "rules vs a frontier LLM".

## 6. Verification record

`COLDSTART_REPORT.md` (+ `.sha256`) records the ENG-39 literal fresh-directory cold-start run of the section 1 command (command, Python binary/version, timing, sha256 comparison, JSON comparison, exit code).
Final integrity: `cd release_bundle && sha256sum -c SHA256SUMS`.
