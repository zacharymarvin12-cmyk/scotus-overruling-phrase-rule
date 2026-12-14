# NUMBER_CHECK for projects/m3_13/paper/PAPER.md (WR-M3-13-V2, 13 Dec 2026)

- Result: **PASS**; numeric tokens scanned in PAPER.md: 895; mapped: 895; **misses: 0**.
- Mapping classes: AUTO 769, EXTERNAL 14, RULE 112. AUTO = the token string (or its rounded value) was found in a frozen source line or `results_full.json` leaf, with at least one co-occurring token of the same sentence in that line for non-distinctive tokens; RULE = an explicit rule in `rules_paper.py` (sentence pattern + token + anchor line found at run time); EXTERNAL = the number is quoted from a page fetched on 13 Dec 2026 (`cite_check/raw/`), and the pattern was found in that page.
- Masked (not numeric claims): CITE 23, DECADE 1, ENUM 5, FILE 147, HEXID 53, IDENT 295, LIST 19, REF 15; fenced-code lines skipped: 10 (Appendix B prompt and grammar, no numbers beyond placeholders). Masked classes: LIST = ordered-list numbers, REF = Table/Section/Figure/Appendix numbers (checked below), CITE = citation keys, URL, HEXID = digest prefixes (checked below), DECADE = decades such as 1860s, IDENT = identifiers such as R1, AM9, H14, F4, M3-13, b12438, 7B, FILE = backticked file names and commands.
- Lock: `NUMBER_LOCK.tsv` has one row per token with source file, source line and JSON key.
- Source files re-hashed against `SOURCE_SHA256.txt`: 32 files, **0 stale**.
- Digest prefixes quoted in the paper: 53; all resolve to a full digest or a source line: True.
- Backticked spans containing digits: 79; unresolved: none.
- Table/Section/Figure references: 15 mentions scanned (tables in paper: 8; numbered sections: 1, 2, 3, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 4, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 5, 6, 7); problems: none.

## Independent recomputation from `full/pair_scores_full.tsv` and the H10/J11 coded tables (read-only)

Counts, Wilson intervals, Newcombe-10 paired intervals and exact McNemar p-values were recomputed with the formulas in this script and compared with `results_full.json`. Bootstrap intervals (pair-level, FPR, FPR differences) were not recomputed here; the Critic's review records an independent reproduction to 1e-12.

| item | recomputed | `results_full.json` | match |
|---|---|---|---|
| pairs | 271 POS + 1035 NEG | 271 + 1035 | yes |
| rows with text | 220 | 220 | yes |
| decision-level B0 | 218/220 Wilson [0.9675, 0.9975] | 218/220 [0.9675, 0.9975] | yes |
| decision-level R1 | 122/220 Wilson [0.4885, 0.6187] | 122/220 [0.4885, 0.6187] | yes |
| decision-level R2 | 108/220 Wilson [0.4256, 0.5566] | 108/220 [0.4256, 0.5566] | yes |
| decision-level R3 | 143/220 Wilson [0.5849, 0.7100] | 143/220 [0.5849, 0.71] | yes |
| decision-level R1_cite_only | 38/220 Wilson [0.1285, 0.2282] | 38/220 [0.1285, 0.2282] | yes |
| decision-level LLM | 81/220 Wilson [0.3072, 0.4337] | 81/220 [0.3072, 0.4337] | yes |
| decision-level R1_noabandon | 119/220 Wilson [0.4749, 0.6055] | 119/220 [0.4749, 0.6055] | yes |
| decision-level R1_A | 144/220 Wilson [0.5895, 0.7142] | 144/220 [0.5895, 0.7142] | yes |
| decision-level R1_B | 152/220 Wilson [0.6270, 0.7483] | 152/220 [0.627, 0.7483] | yes |
| decision-level R2_A | 129/220 Wilson [0.5203, 0.6494] | 129/220 [0.5203, 0.6494] | yes |
| decision-level R3_A | 161/220 Wilson [0.6697, 0.7860] | 161/220 [0.6697, 0.786] | yes |
| pair-level B0 | 267/271 | 267/271 | yes |
| pair-level R1 | 145/271 | 145/271 | yes |
| pair-level R2 | 125/271 | 125/271 | yes |
| pair-level Lab_R3 | 169/271 | 169/271 | yes |
| pair-level R1_cite_only | 44/271 | 44/271 | yes |
| pair-level LLM | 84/271 | 84/271 | yes |
| FPR B0 | 1035/1035 | 1035/1035 | yes |
| FPR R1 | 104/1035 | 104/1035 | yes |
| FPR R2 | 67/1035 | 67/1035 | yes |
| FPR Lab_R3 | 163/1035 | 163/1035 | yes |
| FPR R1_cite_only | 74/1035 | 74/1035 | yes |
| FPR LLM | 46/1035 | 46/1035 | yes |
| FPR R1_noabandon | 95/1035 | 95/1035 | yes |
| paired R1_vs_R2 | 108/14/0/98 diff 0.0636 [0.0302, 0.0966] p=0.000122 | 108/14/0/98 diff 0.0636 [0.0302, 0.0966] p=0.000122 | yes |
| paired R1_vs_Lab_R3 | 120/2/23/75 diff -0.0955 [-0.1385, -0.0517] p=1.94e-05 | 120/2/23/75 diff -0.0955 [-0.1385, -0.0517] p=1.94e-05 | yes |
| paired R1_vs_LLM | 58/64/23/75 diff 0.1864 [0.1052, 0.2636] p=1.27e-05 | 58/64/23/75 diff 0.1864 [0.1052, 0.2636] p=1.27e-05 | yes |
| paired R1_vs_B0 | 122/0/96/2 diff -0.4364 [-0.5024, -0.3693] p=2.52e-29 | 122/0/96/2 diff -0.4364 [-0.5024, -0.3693] p=2.52e-29 | yes |
| R1 cite-only row hits (Critic: 38/220) | 38/220 | 38/220 | yes |
| H10 ids == registered draw (50, same order) | 50 | 50 | yes |
| H10 ids are all R1-flagged negatives | 50 | 50 | yes |
| H10 Scout verdicts FP/TRUE | 50/0 | 50/0 | yes |
| H10 FP share Wilson (paper 92.9% to 100.0%) | [0.929, 1.000] | [0.929, 1.000] | yes |
| H10 true share Wilson (paper 0.0% to 7.1%) | [0.000, 0.071] | [0.000, 0.071] | yes |
| pooled 0/68 Wilson upper (paper 5.3%) | 0.0535 | 0.0535 | yes |
| H10 top categories 23 and 9 of 50 | 23, 9, 12 categories | 23, 9, 12 | yes |
| H10 rows with prior exposure (paper: 33 of 50) | 33 | 33 | yes |
| Coder B: 20 rows, all in the 50, all FALSE_POSITIVE | 20, 20, 20 | 20, 20, 20 | yes |
| J11 draw rule reproduces Coder B ids and order | [0, 1, 3, 5, 7, 8, 13, 23, 27, 28, 32, 34, 38, 39, 41, 44, 45, 46, 47, 49] | [0,1,3,5,...,49] | yes |
| J11 agreement 20/20 Wilson (paper [0.839, 1.000]) | 20/20 [0.839, 1.000] | 20/20 [0.839, 1.000] | yes |
| J11 true share among B's 20 (paper [0.000, 0.161]) | [0.000, 0.161] | [0.000, 0.161] | yes |
| bounds before H10 1.74% to 10.05% | 18/1035 = 1.74%, 104/1035 = 10.05% | 1.74% to 10.05% | yes |
| bounds after H10 6.57% to 10.05% | 68/1035 = 6.57%, 104/1035 = 10.05% | 6.57% to 10.05% | yes |
| coders disagree on item 2: 6.47% to 10.05% | 67/1035 = 6.47%, 104/1035 = 10.05% | 6.47% to 10.05% | yes |
| item 2 flipped to true: 6.47% to 9.95% | 67/1035 = 6.47%, 103/1035 = 9.95% | 6.47% to 9.95% | yes |
| coded / uncoded R1 flags after H10 (68 / 36) | 68 / 36 | 68 / 36 | yes |

- AUTO matches with no co-occurring sentence token (distinctive tokens only): 35.

## Critic section 6 claim (verbatim check)

| check | result |
|---|---|
| assignment text == Critic section 6 (CR_M3_13_STAGE2, byte for byte) | yes |
| assignment text == RESULTS.md safe headline (byte for byte) | yes |
| assignment text == PAPER.md abstract first paragraph (byte for byte) | yes |
| claim present in PAPER.tex (whitespace-insensitive) | yes |
| claim present in PAPER.pdf text (whitespace and hyphen-insensitive) | yes |

## Wording scan (phrases that could exceed the claim)

Each hit was read in context; hits that are negations or descriptions of what the paper does *not* claim are acceptable.

- `\bproves?\b`: ...before any claim about the rule idea itself. 3. **B0 passing does not prove linkage correctness.** Row 169 passed B0 despite a wrong link, becaus...
- `phrase rules (are|were) insufficient`: ...istered hypothesis H as R1 recall at or below 0.75, with a gloss that phrase rules are insufficient as a zero-cost first pass (line 21), and its decision rule labels the...
- `usable first pass`: ...maining 36 flags is required before any fully adjudicated FPR or any "usable first pass" statement; the pair-level precision in H10's report is not used here...

## Citation consistency

- Keys cited in PAPER.md: 17; entries in `references.bib`: 17; entries in CITATIONS.md Part A: 17; problems: none.

## Flags (discrepancies in the source files, reported, not resolved)

See Appendix A of PAPER.md. Summary: (1) `results_full.json` still carries status "PROVISIONAL - PENDING CRITIC STAGE-2 REVIEW"; (2) the Critic's review cites RESULTS.md at e5039dbe, on-disk is f609c4d0 (post-F1..F7); (3) McNemar p for R1 vs the 7B prompt is printed 1.27e-5 (review) and 1.3e-05 (RESULTS.md); (4) the review calls the CITE118/NAME103 CI "+-0.13" where RESULTS.md says it runs to +0.150; (5) PREREG words H with the gloss "rules insufficient", which AM4 narrowed.

## Misses

None.
