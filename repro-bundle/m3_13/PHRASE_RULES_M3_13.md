# PHRASE_RULES_M3_13 — frozen rule section for M3-13 (phrase-rule citator vs LLM, SCOTUS overrulings)
Written Thu 2026-12-10 (ET) by Lab Lead **before any opinion or case text was opened** (no CAP case body, slip opinion, or CourtListener opinion has been read for this project). Source of the term sets and window: scouting/IDEA_M3_REV1_20261210.md (a926c0d0) revision note 3, accepted by reviews/CR_IDEAM3_REV1_20261210.md (76bcac4e) condition (2) "hash the rule section before opening any opinion text".
Binding: no term may be added, removed or edited and the window may not change after this file is hashed. Only the normaliser (N), the citation-span builder (S) and the linkage table may change, and only by a timestamped append-only entry in projects/m3_13/AMENDMENTS.md logged before the affected run.

## Reference implementation (hashed together with this file)
| file | sha256 |
|---|---|
| rules/rules_m3_13.py | 0f4f4b4ddaa47c626dd6677cba8a204c102e6ad70db9286a12a3b7a0677e1fa2 |
| rules/test_rules_m3_13.py (8 synthetic-string tests, 8 pass) | d2e1811fb9c8c67b7ce0bea33b9557ac8dc4ba7d0a2fc3b7cc9eb673a40d5369 |
| rules/llm_prompt_m3_13.txt | 176912bbe15355681c9e34eb2537006f5eafbaa50c9a6c6d261976168e692b87 |
| rules/yesno.gbnf | da661176bba59a1d0a277b4c80fd2a20c84457bb4e58ff20255f61877260a354 |
If the prose below and the code disagree, the **code** governs and the disagreement is logged as an erratum (no silent fix).

## N. Normaliser (applies to opinion text and to nothing else)
1. Unicode NFKC; curly quotes to straight; no-break space to space; soft hyphen removed.
2. Line-break hyphenation joined: `(\w)-[ \t]*\n[ \t]*(\w)` -> `\1\2`. No other de-hyphenation.
3. All whitespace runs collapsed to one space.
Term matching is case-insensitive; short-name spans are case-sensitive.

## S. Citation spans for a cited case C (built from the frozen linkage table, never from the opinion text)
- (a) U.S. cite: `\b{vol}\s*U\.\s*S\.\s*,?\s*{page}\b`.
- (b) Nominative cite where the linkage table gives one (Dall., Cranch, Wheat., Pet., How., Black, Wall.): `\b{vol}\s*{abbr}\.?\s*,?\s*{page}\b`.
- (c) Short name: the first party's distinctive name from the linkage table, whole word, case-sensitive; if the first party is a stop name (United States, State, People, Commonwealth, City, County, Board, Ex parte, In re, Company/Co/Inc/Corp, Town, District, Territory, The) the linkage table gives the second party's name instead; names under 3 characters give no span.
- Id./supra/ibid. back-references are **not** resolved (registered limitation).

## Arms (all on the scoped, normalised text of one overruling decision, per cited case C)
- **B0 citation-only (linkage null):** fires if any span of C occurs anywhere in scope. Expected recall near 1 and FPR = 1 by construction.
- **R1 primary:** a term from T1 = {overrul(e|ed|es|ing), "no longer good law", abandon(ed|s|ing)?, disapprov(e|ed|es|ing)}, word-bounded, case-insensitive, with character gap <= **300** to any span of C (gap 0 if overlapping).
  - Note: REV1 wrote `abandon(ed|s|ing)`; the frozen TRANSLATE card wrote `abandon[ed]` (base form included). This file **includes the base form "abandon"** to match the card and the pattern of the other stems. Flagged for Critic (PREREG §J item 4).
- **R2 strict:** T1 in the **same sentence** as a span of C (sentence segmenter = `sentences()` in the code: split after . ! ? before a capital/quote/bracket, suppressed after a listed abbreviation, a single letter or a number).
- **R3 FLP-STRONG (secondary):** Lab operationalisation of FLP's published STRONG list (FLP triage checklist, ideation/m3/probe/flp/md_experiments_09022026_triage_docs_checklist.md lines 17-22): overrul*, abrogat*, disapprov*, distinguish*, declin* to follow, limit* ... to its/their (own) facts (<= 6 words between), critici[sz]*, call* into question, cast* doubt, no longer good law, not persuasive, reject* the reasoning, inapposite, supersed*, repudiat*, disavow*, undermin*, do/does/did not follow, question* the validity; window 300. FLP's own regex (sample_clreplica.py) was **not** seen; R3 is our reading of their prose list.
- **R1_cite_only (sensitivity):** R1 with spans (a)+(b) only, no short names.

## LLM arm (frozen prompt; secondary comparator)
- Model: Qwen2.5-7B-Instruct, GGUF Q4_K_M, two shards at /workspace/lab/i1_ledger/models/ (sha256 dfce12e3… and 539cf93f…, both equal to the lfs oids on huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF; repo ungated, licence tag apache-2.0, checked 2026-12-10 via the public HF API). Runtime: llama.cpp build b12438 at /workspace/lab/i1_ledger/bin/llama-b12438 (MIT).
- Decoding: temperature 0, top-k 1, seed 20261210, grammar yesno.gbnf (output is exactly "yes" or "no"), n_ctx 4096.
- Input: the prompt in rules/llm_prompt_m3_13.txt. {PASSAGES} = windows of +/-600 characters around each span of C in the scoped normalised text, overlapping windows merged, in text order, numbered, truncated to the first 3,000 characters in total. Same spans as the rule arms, so both arms see the same linkage.
- Decision-level LLM detection = "yes" for >= 1 listed overruled case.

## Units
- Pair = (overruling decision, cited case). Positive pairs = cases the Congress.gov table lists as overruled by that decision. Negative pairs = same-opinion co-cited cases (PREREG §D).
- Decision-level detection (primary) = the arm fires for >= 1 of the row's listed overruled cases.
