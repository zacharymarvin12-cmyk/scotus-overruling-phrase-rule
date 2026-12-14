# RESULTS_M3_13 — Phrase-rule citator (R1, R2, Lab R3) vs an open local LLM at detecting SCOTUS overrulings on the Congress.gov table

> **Critic Stage-2 review: ACCEPT-WITH-FIXES; the registered GO stands (terminal = recorded = GO, 0 flags).** Review `reviews/CR_M3_13_STAGE2_20261213.md` sha256 55a402989c16c335f4b3f3a99d6788373c8fe4fd468c20f6cf84ccf2392bde7e. Wording and disclosure fixes F1-F7 are applied in this version; no scoring, decide() or LLM re-run. Nothing here is public, and no one outside the lab has been contacted.

**Safe headline (Critic §6, verbatim):** "On the Congress.gov list of SCOTUS overrulings through 2014 (220 of 221 with CAP text), the pre-registered R1 phrase rule, as implemented with unaudited linkage/span defects that can only lower recall, flagged the overruling in 122/220 (55.5%, 95% Wilson 48.8% to 61.9%) of majority-opinion texts at a raw 10.0% (7.8% to 12.7%) rate on same-opinion co-cited negatives, and recalled more than the one 7B open-LLM prompt tested (36.8% at 4.4% FPR); the registered GO means point estimate <= 0.75 for this implementation, not that phrase rules in general are insufficient."

**Scope of every recall statement below (F1):** registered R1 implementation, majority-opinion scope, Congress.gov list through 2014, 220 of 221 rows with CAP text.

Owner: Lab Lead. Written by `full/make_results_md.py` from `full/results_full.json` (no recomputation). Pre-registration: PREREG_M3_13.md 7e00ef83 + AMENDMENTS.md 63186a37 (AM1–AM9). Seed 20261210 on every bootstrap (B = 2000, decision-cluster percentile). All CIs are 95%.

## 1. Executive summary — registered call (Stage-2 reviewed)

- **terminal = `GO`; recorded_call = `GO`; wording flags fired: none (no pilot-sensitive, missingness-sensitive, adjudication-sensitive or match-sensitive flag).**
- Registered wording for this GO: **"recall point estimate <= 0.75 (Wilson upper bound < 0.85)", "LLM-or-manual zone" (point estimate <= 0.70), "under majority-opinion scope"** (AM4, J3). It is a statement about the point estimate of this implementation under the registered scope; it is not "rules insufficient proven" and says nothing about phrase rules in general (F1). The "LLM-or-manual zone" label is a **registered label only; the LLM arm recalled less than the rules (0.368), so this is not a finding that an LLM is adequate**.
- **Estimand (m5):** decision-level recall among Congress-list overruling decisions with CAP text (T = 220 of 221 primary rows; row 46 has no text).
- **R1 recall 122/220 = 0.555 [0.488, 0.619]** (F3: Wilson upper 0.619 < 0.85 and point estimate <= 0.75, so GO). F4 (25 pilot rows excluded): 110/195 = 0.564, same call (GO). Missing-text bounds (row 46 all-miss / all-hit): 0.552 GO / 0.557 GO, same call (GO).
- Gates before the call (AM8.1): coverage T = 220 >= 210 (pass); B0 decision-level 218/220 = 0.991 [0.968, 0.998] (gate >= 0.95, pass; **B0 passing does not prove linkage correctness**: row 169 passed B0 despite a wrong link, and wrong links outside the 25 pilot rows were not audited, F5); unresolved overruled components U = 0/272 (gate <= 10%, pass).
- Other arms, decision level: R2 108/220 = 0.491 [0.426, 0.557]; Lab R3 143/220 = 0.650 [0.585, 0.710]; LLM 81/220 = 0.368 [0.307, 0.434]. R1 FPR (raw, same-opinion co-cited negatives) 0.100 [0.078, 0.127] (104/1035); the 0.10 FPR line is used only for the KILL sub-label, which does not apply to a GO.
- **Full-run negative adjudication (F4):** full-run adjudication is **not required for the call**; it **is required before any adjudicated FPR/precision or "usable first pass" statement** (H10: up to 50 R1-flagged negatives, Scout, blind; Analyst second-codes a seeded 20; AM6.2, no Critic tie-break). The headline FPR is the **raw** R1 FPR (0.100). The corrected lower bound 0.017 is **not** a plausible FPR: it treats every unadjudicated flag as a list omission. 86 of the 104 R1-flagged negatives are unadjudicated; the pilot sample (0 true of 18 flags) is the only adjudicated evidence so far. The registered 50-id draw is recorded in `results_full.json` (ids only; it covers 50 of 86 = 58%, so use a finite-population interval). Nothing has been sent to Scout or Analyst.
- **Open items (disclosed, not fixed; reviewed at Stage-2):** inherited row-169 mislink and 7-pair generic short-name span defect (section 7), 4 zero-span positive pairs in the LLM arm, partial-blindness and row-36 exposure disclosures, AM9 runtime-only change (63 items old config, 1,243 new).

## 2. Decision-level and pair-level recall (primary scope: majority opinion, no dissents/concurrences/head matter)

| arm | decision-level recall (rows with text) | Wilson 95% | pair-level recall (271 positive pairs) | pair-level CI (cluster bootstrap) | "all listed detected" (rows) |
|---|---|---|---|---|---|
| B0 (citation-only null) | 218/220 = 0.991 | [0.968, 0.998] | 267/271 = 0.985 | [0.970, 0.996] | — |
| R1 (primary) | 122/220 = 0.555 | [0.488, 0.619] | 145/271 = 0.535 | [0.465, 0.604] | 119/220 = 0.541 |
| R2 (same sentence) | 108/220 = 0.491 | [0.426, 0.557] | 125/271 = 0.461 | [0.391, 0.530] | 103/220 = 0.468 |
| Lab R3 | 143/220 = 0.650 | [0.585, 0.710] | 169/271 = 0.624 | [0.557, 0.689] | 139/220 = 0.632 |
| R1 cite-only | 38/220 = 0.173 | [0.129, 0.228] | 44/271 = 0.162 | [0.117, 0.210] | — |
| LLM (Qwen2.5-7B-Instruct Q4_K_M) | 81/220 = 0.368 | [0.307, 0.434] | 84/271 = 0.310 | [0.253, 0.372] | 70/220 = 0.318 |

Scope sensitivities for R1 (H3, H4; shown beside the GO per AM4): scope A (all opinions) 144/220 = 0.655 [0.590, 0.714]; scope B (all opinions + head matter) 152/220 = 0.691 [0.627, 0.748]. R2 scope A 129/220 = 0.586 [0.520, 0.649]; Lab R3 scope A 161/220 = 0.732 [0.670, 0.786]. Scope B shows the syllabus artifact.

## 3. False-positive rate on same-opinion co-cited negatives (1,035 negative pairs, 220 decisions; cluster bootstrap over decisions)

| arm | flagged / negatives | FPR (raw) | 95% CI |
|---|---|---|---|
| B0 (citation-only null) | 1035/1035 | 1.000 | [1.000, 1.000] |
| R1 (primary) | 104/1035 | 0.100 | [0.078, 0.127] |
| R2 (same sentence) | 67/1035 | 0.065 | [0.045, 0.088] |
| Lab R3 | 163/1035 | 0.157 | [0.130, 0.187] |
| R1 cite-only | 74/1035 | 0.071 | [0.051, 0.093] |
| LLM (Qwen2.5-7B-Instruct Q4_K_M) | 46/1035 | 0.044 | [0.031, 0.060] |

Every FPR claim is scoped to "same-opinion co-cited negatives" (PREREG D). FPR and recall are **not** a like-for-like pair: negatives always carry a reporter-cite span, while many positives have to be found through different spans (AM4). R1 FPR by negative span type: US-cite 1/16; US-cite+name 96/783; other-cite 5/223; other-cite+name 2/13.

## 4. Adjudication-corrected FPR, both bounds (AM8.2; adjudicated only where the pilot gave codes)

Codes come from Scout's finalised pilot adjudication (bb5701f0) for the 124 pilot-row negatives (Analyst's blind 8 merged by `adjudicate(scout, analyst)`; `analyst=None` elsewhere). Full-run negatives outside the pilot rows are **unadjudicated (None = unresolved, AM8.2)**: dropped in the lower bound, kept in the upper bound. Denominator = all 1,035; nothing is moved into the positives.

| arm | raw k | lower bound k (FPR, 95% CI) | upper bound k (FPR, 95% CI) | adjudicated-true | unadjudicated flagged |
|---|---|---|---|---|---|
| R1 | 104 | 18 (0.017, [0.007, 0.031]) | 104 (0.100, [0.078, 0.127]) | 0 | 86 |
| R2 | 67 | 12 (0.012, [0.003, 0.024]) | 67 (0.065, [0.045, 0.088]) | 0 | 55 |
| Lab R3 | 163 | 28 (0.027, [0.012, 0.045]) | 162 (0.157, [0.129, 0.187]) | 1 | 134 |
| R1 cite only | 74 | 14 (0.014, [0.004, 0.025]) | 74 (0.071, [0.051, 0.093]) | 0 | 60 |

The upper bound equals the raw FPR for R1, R2 and R1 cite-only (no adjudicated-true negative); Lab R3 has one adjudicated-true negative (pilot item 51, a correct overruling of Leeds & Catlin No. 2 drawn as a negative through the row-169 mislink). The lower bound is wide because 86 of 104 R1-flagged negatives have no code. LLM-flagged negatives (46) were not adjudicated; the LLM FPR is raw only.
KILL sub-label (raw FPR governs, AM8.2): **not applicable** (call is GO). `adjudication-sensitive` did not fire (it is only assessed under KILL).
Full-run adjudication is not required for the call and is required before any adjudicated FPR/precision or "usable first pass" statement. The raw FPR is the headline; the 0.017 lower bound is not a plausible FPR (it treats every unadjudicated flag as a list omission).


## 5. Paired comparisons at decision level (same 220 rows; exact McNemar, Newcombe method 10 paired CI) and FPR differences (paired cluster bootstrap)

| comparison (first - second) | both | only first | only second | neither | recall difference | Newcombe paired 95% CI | exact McNemar p |
|---|---|---|---|---|---|---|---|
| R1 vs R2 | 108 | 14 | 0 | 98 | 0.064 | [0.030, 0.097] | 0.00012 |
| R1 vs Lab R3 | 120 | 2 | 23 | 75 | -0.095 | [-0.138, -0.052] | 1.9e-05 |
| R1 vs LLM | 58 | 64 | 23 | 75 | 0.186 | [0.105, 0.264] | 1.3e-05 |
| R1 vs B0 | 122 | 0 | 96 | 2 | -0.436 | [-0.502, -0.369] | 2.5e-29 |

R1 vs LLM is the registered secondary comparison (descriptive, non-gating); word it "R1 recalled more than this LLM prompt", never "beats the LLM". R1 vs R2/Lab R3/B0 are descriptive additions.

| FPR difference (paired by negative pair, decision-cluster bootstrap, seed 20261210, B 2000) | difference | 95% CI |
|---|---|---|
| R1 minus LLM | 0.056 | [0.037, 0.077] |
| R1 minus R2 | 0.036 | [0.021, 0.050] |
| R1 minus Lab R3 | -0.057 | [-0.077, -0.039] |

Precision at stated prevalences (PREREG E.i; R x pi / (R x pi + FPR x (1 - pi)); raw FPR): R1: pi=0.01: 0.053, pi=0.04: 0.187, pi=0.1: 0.380; R2: pi=0.01: 0.071, pi=0.04: 0.240, pi=0.1: 0.457; Lab_R3: pi=0.01: 0.040, pi=0.04: 0.147, pi=0.1: 0.314; LLM: pi=0.01: 0.077, pi=0.04: 0.257, pi=0.1: 0.479. Adjudicated precision (H10) on full-run negatives has not been run (needs Scout); on the 124 pilot-row negatives all 18 R1 flags were adjudicated false positives.

**R1 vs LLM: sensitivity to the AM9 runtime split and the zero-span positives (Critic Stage-2 §3, reproduced here from the review; decision level).**

| R1 vs LLM paired, decision level | n | R1 / LLM | diff [Newcombe-10] | McNemar p |
|---|---|---|---|---|
| registered (all rows) | 220 | 122 / 81 | +0.186 [0.105, 0.264] | 1.3e-5 |
| drop the 55 rows touched by any old-config pair | 165 | 85 / 65 | +0.121 [0.030, 0.209] | 0.014 |
| 4 zero-span pairs counted as LLM hits | 220 | 122 / 85 | +0.168 [0.086, 0.247] | 1.1e-4 |
| drop rows 227, 233, 235, 236 | 216 | 121 / 81 | +0.185 [0.103, 0.263] | 1.9e-5 |
| drop only the 4 pairs | 218 | 122 / 81 | +0.188 [0.106, 0.266] | 1.3e-5 |
| drop both sets of rows | 161 | 84 / 65 | +0.118 [0.025, 0.208] | 0.018 |
| all 63 old-config pairs forced LLM-miss | 220 | 122 / 65 | +0.259 [0.176, 0.337] | 4.6e-9 |
| **all 63 old-config pairs forced LLM-hit (implausible extreme)** | 220 | 122 / 120 | **+0.009 [-0.070, 0.088]** | 0.91 |
| both adverse extremes together (implausible) | 220 | 122 / 124 | -0.009 [-0.089, 0.071] | 0.91 |

"R1 recalled more than this LLM prompt": the paired difference is +0.12 to +0.19 under every plausible exclusion or imputation above. The comparison is **not dominance**: the LLM arm sees only span-anchored passages around the same linked citations, so it inherits the same linkage/span defects; 4 positive pairs had empty passages (1860s nominative-cite cases, see §7); the LLM FPR is 0.044 against R1's 0.100, so the recall difference is a trade-off against false positives; the AM9 identity check covers only 2 of the 63 old-config items. The difference fails only under the implausible extreme in which all 63 old-config positives would have been LLM "yes" (observed 17/63; observed new-config rate 0.32). Critic Stage-2 §3.

## 6. Subsets and sensitivities (H1–H14; none can change the call except F4)

**CITE118 vs NAME103 (AM2, m9; registered regex split, 117 and 103 rows with text; unpooled two-proportion CI, Newcombe independent).** `match-sensitive` is a wording label from the 0.10 point-estimate gap; the CI does not change it.

| arm | CITE118 | NAME103 | difference | unpooled 95% CI | match-sensitive |
|---|---|---|---|---|---|
| B0 | 117/117 = 1.000 | 101/103 = 0.981 | 0.019 | [-0.015, 0.068] | False |
| R1 | 66/117 = 0.564 | 56/103 = 0.544 | 0.020 | [-0.109, 0.150] | False |
| R2 | 60/117 = 0.513 | 48/103 = 0.466 | 0.047 | [-0.084, 0.176] | False |
| R3 | 79/117 = 0.675 | 64/103 = 0.621 | 0.054 | [-0.071, 0.178] | False |
| LLM | 43/117 = 0.368 | 38/103 = 0.369 | -0.001 | [-0.128, 0.124] | False |

The registered flag is for R1 (primary): gap 0.020, **not match-sensitive** (CI cannot exclude a gap up to 0.15: the CI runs to +0.150, so a gap above the 0.10 line is not excluded).

**Era split (H6, descriptive).** Overruling year <= 1937 / 1938–2014: R1 18/42 = 0.429 [0.291, 0.578] / 104/178 = 0.584 [0.511, 0.654]; B0 40/42 = 0.952 [0.842, 0.987] / 178/178 = 1.000 [0.979, 1.000]; R2 14/42 = 0.333 [0.210, 0.484] / 94/178 = 0.528 [0.455, 0.600]; Lab R3 20/42 = 0.476 [0.334, 0.623] / 123/178 = 0.691 [0.620, 0.754]; LLM 16/42 = 0.381 [0.250, 0.532] / 65/178 = 0.365 [0.298, 0.438]. R1 era gap -0.156, unpooled CI [-0.310, 0.011] (gap > 0.10; no registered flag for the era split).

- **H2 R1 cite-only (no short-name spans):** 38/220 = 0.173 [0.129, 0.228]; FPR 0.071. **H13 R1 without the abandon family:** 119/220 = 0.541 [0.475, 0.606]; 3 rows detected only through "abandon"; FPR 0.092.
- **H7 rows with name-only spans excluded:** 0 rows excluded, because after the AM7 linkage every positive component carries a CAP-derived reporter-cite pattern (name-only positive pairs: 0); R1 recall is unchanged at 122/220 = 0.555 [0.488, 0.619]. The sensitivity is vacuous under this linkage; H2 (cite-only) is the informative variant.
- **H8 / F4 pilot rows excluded (195 rows):** B0 193/195 = 0.990 [0.963, 0.997]; R1 110/195 = 0.564 [0.494, 0.632]; R2 98/195 = 0.503 [0.433, 0.572]; Lab R3 128/195 = 0.656 [0.587, 0.720]; LLM 68/195 = 0.349 [0.285, 0.418]. Pilot rows only (25) R1 12/25 = 0.480 [0.300, 0.665] (matches the pilot run).
- **H14 owner-exposed rows excluded** (rows 33, 36, 65, 75, 82 from audit/EXPOSED_ROWS.tsv): B0 213/215 = 0.991 [0.967, 0.997]; R1 118/215 = 0.549 [0.482, 0.614]; R1 FPR 0.099 [0.076, 0.123].
- **H9 missing-text bounds:** row 46 counted all-miss 0.5520, all-hit 0.5566 (F3 thresholds): same GO call under both, so `missingness-sensitive` did not fire.
- **H12 post-2014 16-row secondary:** not attempted (requires all 16 slip-opinion texts; no fetch was made)

## 7. Disclosures and notes required by AM1–AM9

- **Row 46 / CourtListener bulk (m6, AM6.1):** United States v. Dixon (509 U.S. 688) has no CAP record. The CL-bulk attempt is triggered only if T < 210; T = 220, so **it was not attempted**. Row 46 has no text and enters the missing-text bounds. It is a CITE118 row. Missingness by era: 0 rows <= 1937, 1 row 1938–2014.
- **Power note (m3, m4).** F3 alone, exact binomial (power/oc_decide.out b059c380, n = 221): P(GO) 0.945 / 0.723 / 0.479 at true p 0.70 / 0.731 / 0.75; F3 + F4 (Analyst audit m3): P(GO) 0.932 / 0.690 / 0.446 at 0.70 / 0.731 / 0.75 and P(KILL) 0.468 / 0.936 at 0.90 / 0.93. KILL needs true recall >= ~0.93 (registered design property); the MDE screen is a resolvability check only. The observed R1 point estimate (0.555) is far below the GO line, so the call is not borderline.
- **FPR n_eff (m7d):** the planning assumption n_eff = 613.9 (ICC 0.20, 5 negatives per decision) is conservative because some decisions have fewer than 5 negatives (1,035 pairs instead of 1,105); the reported FPR CIs are the decision-cluster bootstrap, not the n_eff formula.
- **Inter-rater and blindness (m8; pilot only, no full-run second coding yet):** Scout vs Analyst on the 8 blind R1-flagged pilot negatives: raw agreement 8/8; both coders constant ("not" / FALSE_POSITIVE), so **Cohen's kappa is undefined: "degenerate"** (one-sided 95% upper bound on the disagreement rate 0.312). Scout was **not fully blind**: Scout read the headline numbers in the provisional pilot document before adjudicating. **Row 36 (Agostini v. Felton, items 13–18) is EXPOSED** (owner/FLP exposure, AM3); calls on it are Scout's. Tie-breaks follow AM6.2 (no Critic tie-break; disagreements/unsure are unresolved, both bounds).
- **Inherited linkage/span defects (as registered, no exclusion):** (1) **row 169 mislink** — linkage chose Leeds & Catlin No. 1 (213 U.S. 301) where the table lists No. 2 (213 U.S. 325); B0 cannot see it; (2) a **generic short-name span defect on 7 pilot positive pairs** (items 14, 25, 26, 36, 37, 41, 60). Both were found by Scout in the pilot; AM7 spent the one linkage rerun; neither was fixed. The full run inherits them; the same defects may exist in non-pilot rows and were **not audited** there. They can only lower recall (spans removed or wrong case). Source: PILOT_M3_13.md 66f0b15c; they are not in PREREG/AMENDMENTS.
- **LLM arm zero-span positives:** 4 positive pairs have no span in the scoped text (227-POS-OVERRULED_1, 233-POS-OVERRULED_1, 235-POS-OVERRULED_1, 236-POS-OVERRULED_1); the frozen prompt gave the LLM empty passages for them (B0 missed rows 227 and 233 on this basis; rows 235 and 236 each have another pair with a span). These are kept in the denominators as registered. These four are 1860s nominative-cite cases (`Wall.`, `Pet.`) where the span builder yields nothing, so they are a span-construction defect, not LLM behaviour; R1 and B0 also score them False by construction (no span).
- **AM9 runtime-only change:** the first 63 LLM items ran under the old config (1 thread, mmap); the remaining 1,243 under the new config (3 threads, no mmap, pause-and-wait RAM guard, cores 2–4). Model, frozen prompt 176912bb, grammar da661176, temperature 0, top_k 1, seed 20261210, -c 4096 are unchanged. A 2-item check gave identical answers new vs old; it does not cover all 63. Run log: 13 request errors ("connection refused", logged right after pauses or server restarts), each retried on the same item (decoding is deterministic; no duplicate ids); 30 low-RAM pauses, 6 server stops/restarts; results file has 1,306 unique ids, 0 duplicates, 0 unparsed answers.
- **Exposure / procedure:** `decide_full.py` (2158e4ef) was called once by `score_full.py` after the LLM arm completed; the frozen rule arms were run for the first time on the full texts in this step (B0 only had been computed earlier for the gates). Rules arms reproduce the pilot outputs exactly on the 155 pilot pairs (asserted). Critic's caller notes N1–N4 were followed.
- **Pair-level recall (m5):** positive pairs detected / all positive pairs of rows with text (271; the row-46 component is excluded); CI = decision-cluster percentile bootstrap.
- **Defect bounds (F2; Critic Stage-2 §3 and reviews/m3_13_calc/crit_m3_13_stage2.out):** 84 of the 122 R1 hits need a short-name span (R1 cite-only hits 38/220), so a name-span defect hits the mechanism that drives recall. In the pilot, 5 of the 13 R1 row-misses sit in rows with a Scout-flagged defect pair; if all had been hits the pilot would read **17/25 = 0.68** instead of 12/25 = 0.48 (pilot repair bound). **Term-anywhere ceiling:** 177/220 = 0.805 of the majority-opinion texts contain any R1 term anywhere (43 of the 98 R1-missed rows contain none); this is a hard ceiling for any window rule with R1's term set. The defect rate outside the 25 pilot rows was not audited; **GO is conditional on the implementation as built.** A seeded Scout audit of R1-missed rows would be needed before any claim about the rule idea itself. Both numbers are attributed to Critic's Stage-2 review.
- **Limitations:** R1 and its rule siblings do not resolve Id./supra/anaphora (registered). The LLM is a 7B Q4 model, so "rules vs this open LLM" is not "rules vs FLP's LLM". Recall is scoped to the Congress.gov list (list-construction bias). The GO is a statement about the registered implementation as built, not about phrase rules in general.

## 8. Provenance (sha256)

| artifact | sha256 |
|---|---|
| PREREG_M3_13.md | 7e00ef83514511e829b1bb3bfba6f9257c011bbd1e83af1b37ff97fdd284e844 |
| PHRASE_RULES_M3_13.md | 6170d8003b51afc4c228f98b4f8c050db8282a4c2ec7738eb8ba882560c03e0e |
| rules/rules_m3_13.py | 0f4f4b4ddaa47c626dd6677cba8a204c102e6ad70db9286a12a3b7a0677e1fa2 |
| rules/llm_prompt_m3_13.txt | 176912bbe15355681c9e34eb2537006f5eafbaa50c9a6c6d261976168e692b87 |
| rules/yesno.gbnf | da661176bba59a1d0a277b4c80fd2a20c84457bb4e58ff20255f61877260a354 |
| AMENDMENTS.md (AM1–AM9) | 63186a3728b5ec1bc548e8ac4675f93ca739ee8fadfddedc6a0a5ada3d829283 |
| linkage/LINKAGE_FINAL.json | ff08021acbe23319aa80d7a1687cb84d860889c5fdde726e8d37a888bfad0c1c |
| full/full_pairs.jsonl | b8d91b224d4a68565e5401d04b8042172ba59d736f942accf5bb77a4f3306ae0 |
| full/GATES_FULL.json | ba34fc0873fda26243e4e665a52cd9a551ffa70c419c1b17127e2ade86b7e178 |
| full/TEXTS_FULL.sha256 | 000fac60fe589e74523a83b83e10cf907c393ede241d7db9b50a380fb265ac51 |
| full/decide_full.py (frozen) | 2158e4efc2f9fee55a138082747544ddcfba7db35814fb4a536d7fed8b9bb6ea |
| full/test_decide_full.py | 38f8d04bfdecba8fbc47fcc99ac78779e89ab91a0c6f31b44522f38fe0d40101 |
| full/run_llm_full.py (AM9 runtime) | 347aabe35f9050fce5c08ee555be64240835ff6dd5926312fe0edb90f228e71f |
| full/llm_full_results.jsonl | e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f |
| full/score_full.py | 66137ae62509bfb148f17899eb87af6f7349ae6d288d50590245e922e1a4c3f7 |
| full/results_full.json | e032738563555455157893530cb27f5235e5414e761a2cca65da8b17a14beda2 |
| full/pair_scores_full.tsv | f146d69009902845de2abeeeb6f5b82577da2956106a34c7e46372b918499e78 |
| full/make_results_md.py | 8d9a1f61d77875763ce03d0b6ef63877de4eca492337cca8d754f81ed5e54056 |
| pilot/SCOUT_ADJUDICATION_PILOT_FILLED.tsv | bb5701f0d6479ccefd417206d4005c79690a6dd883d3fc0ec620ab02a4e2d795 |
| pilot/ANALYST_BLIND_CODES.tsv | d92eac999935da3618f76b98a9974c60e4af301a68c52b66172b664cc1d987f7 |
| PILOT_M3_13.md (final) | 66f0b15cc6922f2cf3437524544fdecf79a39eb4b9d2c8d3b8ef2f9502579578 |
| pilot/pilot_final.json | d7f023a55a11294445bb131b8dfb0e00ea349d187a3f86764832c5d73d0b414c |
| power/oc_decide.out | b059c3801c3cdff56d46b520272c82c6b8514acacf2b111a4c4c317f912c00ec |
| reviews/AUDIT_M3_13_STATS_20261210.md (Analyst) | f775b5699a482978b00c3f8e2865b652548940cd6ee044794e0ed649362c9984 |
| reviews/AUDIT_M3_13_DECIDE_20261211.md (Analyst) | 8c82efec599353642b9f35c97f4b468edd51e0f7adafc133913ded41712b4f5c |
| reviews/CR_M3_13_DECIDE_VERIF_20261211.md (Critic) | cadd551fab2835a88df6ea6a427fd315816bd003568cd6034d91984838b38e53 |
| reviews/CR_M3_13_PREREG_20261210.md (Critic; AM2 cites 9c1b760b, file on disk is now this hash) = 9c1b760b content + Critic addendum 17:58 ET Dec 10 (LI margin-only G3 ruling); verified by stripping the addendum | 2ff202e424038f9e47fa37cfb7956f551f91ab2bcfd88a1a803466af1dbd86f9 |
| reviews/CR_M3_13_STAGE2_20261213.md (Critic Stage-2) | 55a402989c16c335f4b3f3a99d6788373c8fe4fd468c20f6cf84ccf2392bde7e |
| full/llm_full_server.log | e5a9f89ecfa03f905110a043c9d725f286b3a9cb180291da3ead39719ce5eacf |

Mirror: `/cursor/stores/store-c905eca5-8143-4f35-85f9-a41c8da825c2/lab-locks/m3_13/` and `lab-locks/m3_13/full/`. Reproduce: `python3 full/score_full.py` then `python3 full/make_results_md.py` (score_full.py asserts every frozen hash and calls decide() once).
