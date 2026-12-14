---
title: "How Often Does a Pre-Registered Phrase Rule Flag Supreme Court Overrulings? A Test on the Congress.gov Overruled-Decisions List, with One 7B Open-LLM Prompt as Comparator"
author: "Zachary Marvin"
date: "13 December 2026 (America/New_York)"
abstract: |
  On the Congress.gov list of SCOTUS overrulings through 2014 (220 of 221 with CAP text), the pre-registered R1 phrase rule, as implemented with unaudited linkage/span defects that can only lower recall, flagged the overruling in 122/220 (55.5%, 95% Wilson 48.8% to 61.9%) of majority-opinion texts at a raw 10.0% (7.8% to 12.7%) rate on same-opinion co-cited negatives, and recalled more than the one 7B open-LLM prompt tested (36.8% at 4.4% FPR); the registered GO means point estimate <= 0.75 for this implementation, not that phrase rules in general are insufficient.

  The 122/220 is the rate at which R1 flags a decision's text, not a validated recall. Hit validity was audited only in the 25-row pilot, where R1 flagged 15 positive pairs: 12 valid hits, 2 weak and 1 invalid, and the pilot's decision-level count would be 11/25 instead of 12/25 if the one row resting on a weak-only hit were dropped. The known linkage and span defects remove or misdirect spans: removal can only lower recall, while a wrong link or wrong span can also create an invalid flag. Outside the pilot, neither the defect rate nor hit validity was audited.

  This internal preprint draft (version 2) reports the full run of pre-registration M3-13 (PREREG 7e00ef83 with amendments AM1 to AM9, 10 to 13 December 2026). The registered gates passed: coverage 220 of 221 rows, citation-only linkage null 218/220 = 0.991, and 0 of 272 overruled components unresolved. The registered call was GO with no wording flags, and the laboratory's Critic reviewed the result (an in-house reviewer, not an external one) and accepted it with wording and disclosure fixes. The false-positive rate stays the raw one. A registered secondary adjudication run after the call (H10) coded 50 of the 86 flagged negatives that had no human code, all as false positives, and a blind second coder agreed on a seeded 20 of the 50 (20/20, Wilson 95% [0.839, 1.000]; Cohen's kappa is degenerate because both coders were constant). With the 18 flags coded in the pilot, 68 of the 104 flagged negatives are coded (0 true overrulings) and 36 are still uncoded, so the registered bounds on the adjudicated rate narrow from 1.74% to 10.05% to 6.57% to 10.05%. Two bounds limit what the GO can mean: if every pilot miss in a row with a flagged defect had been a hit, the pilot would read 17/25 = 0.68 instead of 12/25 = 0.48, and 177/220 = 0.805 of the majority-opinion texts contain any R1 term at all. The paper lists the known limitations, and it is not for public release.
---

**INTERNAL PREPRINT DRAFT. Not for public release, posting, submission, or circulation outside the laboratory.** No external party has reviewed this text. Author and copyright holder: Zachary Marvin. Copyright © 2026 Zachary Marvin. Code licence: TBD (pending user approval); no licence has been chosen or drafted. This is version 2; version 1 is kept unchanged as `PAPER_v1_31ccd743.md` and `.pdf`. The text was drafted with the laboratory's AI agents, and the author's approval of it is pending.

# Introduction

When a court overrules one of its own earlier decisions, every later argument that relies on the old decision is at risk. Lawyers check this with commercial citators such as Shepard's and KeyCite [@zheng2021casehold; @thayer2021overruling], and Demir and Canbaz describe these services as employing teams of legal editors who analyse how later decisions treat a case [@demir2026validate]. A free, open citator would lower that cost, and Free Law Project has begun building one with language models [@flp2025citator]. Before paying for model calls, a builder would like to know how far a plain text rule gets. A rule that looks for words such as "overruled" near the citation of the earlier case costs nothing to run, is easy to audit, and is the natural first baseline.

This paper reports a pre-registered test of that baseline. The question was narrow. On the 221 decisions that the Congress.gov table of overruled Supreme Court decisions lists through 2014 [@congress2026overruled], how often does a fixed rule (R1: an overruling term within 300 characters of a citation of the overruled case) flag the overruling in the text of the overruling opinion, and how often does it fire on other cases cited in the same opinion that were not overruled? The registered decision rule compared the rule's recall with two lines (0.75 and 0.85) fixed before any opinion text was opened. A single 7B open-weight language model, prompted once and run locally at zero cost, served as a secondary, non-gating comparator.

The registered result was GO: the point estimate of R1 recall was at or below 0.75. The registered GO label was deliberately narrowed during the study (AM4) to a statement about the point estimate of this implementation. The laboratory's Critic (an in-house reviewer) accepted the call in a Stage-2 review of the result with wording and disclosure fixes, and supplied the one-sentence claim that opens the abstract. This paper does not go beyond that sentence anywhere. In particular it does not say that phrase rules in general are insufficient. The implementation carries known and unaudited linkage and span defects, which remove or misdirect spans, and hit validity was audited only in a 25-row pilot. Section 5 gives the caveats and two bounds on how much the defects could matter.

The contributions are: (i) a complete, number-checked report of a pre-registered run, including every amendment and every disclosed exposure or defect, and the registered secondary adjudication of flagged negatives; (ii) decision-level and pair-level recall, and false-positive rates on same-opinion co-cited negatives, for four rule variants and one open-LLM prompt, each with a stated interval method; (iii) paired comparisons between the rule and the language model, with a sensitivity table that covers a mid-run runtime change; and (iv) an explicit list of what the data cannot support.

# Related Work

**Citators and the overruling task.** Commercial citators flag negative treatment of cases, and the legal-NLP literature has used the "overruling" task as a benchmark. The Overruling Dataset of 2,400 sentences, labelled by attorneys at Casetext and released through Stanford RegLab, asks whether a single sentence overrules a prior decision [@thayer2021overruling; @zheng2021casehold]. Zheng et al. describe it as the easiest of their three legal benchmark tasks because many overruling sentences use explicit, recognisable language, and they point to Dunn's account of explicit performative forms such as "overrule" and "disapprove" [@zheng2021casehold; @dunn2003overrule]. Our unit differs: we ask whether a rule finds the overruling of a named earlier case anywhere in a full majority opinion, for decisions drawn from an independent list, and we measure false flags on other cases cited in the same opinion. The results are therefore not comparable with sentence-level F1 on a curated sentence set.

**Overruling as a speech act.** Dunn analyses how the Supreme Court overrules, using speech-act theory [@dunn2003overrule]. We read Dunn's article on its opening pages only; what we say about explicit performative forms comes from Zheng et al.'s account of it, which is consistent with term lists built around performative verbs. Courts can also overrule in other words, which our own implicit and anaphoric misses illustrate (Section 5).

**Treatment classification with language models.** Demir and Canbaz benchmark language models on multi-label classification of how a precedent is treated in a later case, using an expert-annotated set of 239 citations, and report that the best model on each schema reached 79.1% accuracy (high-level) and 67.7% (fine-grained) [@demir2026validate]. LegalBench collects 162 legal-reasoning tasks for evaluating language models [@guha2023legalbench]. Neither measures rule recall over a list of known overruling decisions, and their units differ from ours.

**Free Law Project's citator effort.** Free Law Project's May 2025 progress report starts from the Congress.gov list of overruled decisions, reports 149 confirmed overruled opinions in its starting set, builds a balanced evaluation set of about 1,000 records at an overruled to non-overruled ratio of 15:100, and reports that among the many models tested, Claude 3.5 Sonnet was the only one with recall above 90% and F1 above 80% [@flp2025citator]. That is a blog report, not peer reviewed, with a different record set, labelling and metric, so we do not compare numbers with it. Our language-model arm is one small open model with one prompt. It is not FLP's model or pipeline.

**Citation analysis.** Citation networks have been used to measure the importance of Supreme Court precedents [@fowler2007network]. We use citation links only to construct negatives (cases cited in the same opinion) and to anchor spans.

**Data.** The opinion texts come from the Harvard Caselaw Access Project (CAP), a digitisation of more than 6.5 million state and federal decisions whose bulk data the Library Innovation Lab hosts and, since March 2024, has released without restriction on access or use [@cap2024lil; @lil2024transitions].

# Design and Methods

All design elements below were fixed in `PREREG_M3_13.md` and `PHRASE_RULES_M3_13.md` before any opinion text was opened, or were added by the dated amendments in Section 3.2. We describe what was registered, then what was amended. Where a source file records a disagreement or an erratum, we report it in Appendix A instead of resolving it silently. Owner, Scout, Analyst, Engineer and Critic are the laboratory's AI agents in those roles: Owner owns the study and wrote its pre-registration, Scout is a non-owner adjudicator and auditor, Analyst is a second coder, Engineer builds and checks bundles, and Critic is the in-house reviewer.

## Question, population and units

*Population.* "SCOTUS overrulings in U.S. Reports through 2014, as listed by the Congress.gov table", using the Internet Archive snapshot of 22 September 2026 [@congress2026overruled]. The table has 237 rows (years 1830 to 2026); 221 rows have an overruling year of 2014 or earlier, and these form the primary set. The 16 later rows were a secondary analysis, registered only if all 16 texts could be fetched; it was not attempted. In the 221 primary rows there are 264 overruled-year entries, 33 rows list more than one overruled decision, and after linkage there are 272 overruled components.

*Text.* The text source is the CAP U.S. Reports case JSON. The primary text scope is the majority opinion: all opinions whose type contains neither "dissent" nor "concurr", concatenated in order, with the head matter (syllabus and headnotes) excluded. A row whose scoped text is empty counts as missing text. Row 46 (United States v. Dixon, 509 U.S. 688) has no CAP record, so 220 of 221 rows have text.

*Units.* The primary estimand is **decision-level recall**: the share of Congress-list overruling decisions with CAP text for which an arm fires on at least one of the decision's listed overruled cases. **Pair-level recall** counts positive pairs (an overruling decision and one overruled case) over the 271 positive pairs of rows with text. **False-positive rate (FPR)** is the share of negative pairs on which an arm fires.

*Negatives.* For each decision, candidates are the cases that the opinion cites according to CAP's `cites_to` metadata, restricted to the majority-opinion scope, excluding the decision's own listed overruled cases and the decision itself, deduplicated by CAP case id. Up to 5 are drawn without replacement with `numpy.random.default_rng(20261210 + Order)`. This yields 1,035 negative pairs (1,105 would be the maximum). Every FPR in this paper is scoped to "same-opinion co-cited negatives". These are a harder population than random pairs by design, because they are cases the same opinion discusses, so FPR and recall are not a like-for-like pair: negatives always carry a reporter-cite span, while many positives must be found through other spans (AM4).

## Pre-registration and amendments AM1 to AM9

The pre-registration (`PREREG_M3_13.md`, 7e00ef83, Thursday 10 December 2026) and the rule section (`PHRASE_RULES_M3_13.md`, 6170d800) were hashed before any text was opened. Changes after that were append-only entries in `AMENDMENTS.md` (63186a37 at the end of the run). Table 1 summarises each amendment and whether it touched anything that determines a result.

| Amendment | What it did | Changed a term, window, scope, prompt, margin or decision line? |
|--------------|--------------------------------------------------------------|------------------------|
| AM1 | Pilot recall is descriptive only; no pilot-recall PIVOT band; pilot KILL or PIVOT only for linkage, coverage or an incomplete pilot; at most one generic linkage rerun | No |
| AM2 | Linkage audit before the pilot draw (bar 29/30 of a seeded 30 NAME103 rows); registered CITE118 / NAME103 split; "match-sensitive" wording if subset point estimates differ by more than 0.10 | No |
| AM3 | Exposure disclosure and sensitivity H14 (re-compute excluding exposed rows) | No |
| AM4 | GO wording narrowed to the point estimate; sensitivities H13 (R1 without the abandon family), scope A and scope B beside any GO; FPR by span type | No |
| AM5 | LLM resource guard (1 thread, nice 19, memory check) | No |
| AM6 | CourtListener-bulk fallback if coverage is below 210; adjudication rules (Scout codes, Analyst second-codes 20, no Critic tie-break) | No |
| AM7 | The one generic linkage rerun, after the first audit failed its bar; re-audit rule | No (linkage table only) |
| AM8 | Totality of the decision function, FPR label, adjudication bounds, minor reporting fixes m3 to m10 | No (reporting only) |
| AM9 | Runtime-only change to the LLM runner after two low-memory aborts (63 items under the old configuration, 1,243 under the new) | No |

: Amendments to the pre-registration (summary of `AMENDMENTS.md`). {#tbl:am}

## Linkage

For each of the 221 primary rows the linkage table gives the CAP case id of the overruling decision and, for each overruled decision, its CAP case id, U.S. cite, nominative cite where one exists, and a short name. The table was built from metadata only and frozen before any text was opened. Of the 221 primary rows, 118 carry a reporter cite for the overruled decision (CITE118, matched by cite) and 103 do not (NAME103, matched by name and year); 31 of the NAME103 rows carry a nonstandard cite form that the registered regular expression does not match (AM2).

The first independent audit (a seeded 30 of the NAME103 rows, bar 29/30) failed at 24/30, with 0 wrong links among 169 audited lines; all six failing rows were candidate-list gaps. AM7 applied one generic, blind linkage fix (the single permitted rerun). The re-audit on a fresh seeded 30 NAME103 rows passed at 30/30 fresh rows (62/62 lines), and no linkage KILL followed. Including the ungated re-checks of the six first-audit failures and the 15 changed rows, 106 lines in 46 rows were checked: 103 correct, 3 correct among candidates (Coffey, Barnsdall and Prewitt, lower-confidence tie-breaks) and 0 wrong. Some of these lines rest on weakly independent sources (CourtListener lists derived from CAP). Section 5 records the later-found defects that the audits did not catch.

## Arms

All arms operate on the normalised scoped text of one overruling decision, for one cited case C. Normalisation applies Unicode NFKC, straightens quotes, joins line-break hyphenation, and collapses whitespace. Term matching is case-insensitive.

*Citation spans for C* are built from the frozen linkage table: the U.S. cite, a nominative cite where the table gives one, and a short name (first party's distinctive name, case-sensitive, whole word; the second party if the first is a stop name such as "United States" or a State). Id., supra and ibid. back-references are not resolved.

- **B0, citation-only null.** Fires if any span of C occurs anywhere in scope. Expected recall is near 1 and FPR is 1 by construction; it is the linkage check.
- **R1, primary.** Fires if a term from {`overrul(e|ed|es|ing)`, "no longer good law", `abandon(ed|s|ing)?`, `disapprov(e|ed|es|ing)`}, word-bounded, occurs within 300 characters of any span of C.
- **R2.** The same terms, but in the same sentence as a span of C.
- **Lab R3.** Our operationalisation of the STRONG list in Free Law Project's published triage checklist (a longer term list including `abrogat*`, `distinguish*`, `critici[sz]*` and `supersed*`, window 300). FLP's own regular expression was not seen, so Lab R3 is our reading of their prose list and must not be described as FLP's rule or FLP's recall.
- **R1 cite-only.** R1 with reporter-cite spans only, no short-name spans.
- **LLM arm.** Qwen2.5-7B-Instruct [@qwen2024qwen25], GGUF Q4_K_M (two shards, checked against the Hugging Face file hashes; model card licence tag apache-2.0 [@qwen25gguf]), run with llama.cpp build b12438 (MIT) [@llamacpp]. Decoding: temperature 0, top-k 1, seed 20261210, a grammar restricting output to "yes" or "no", context 4096. The input is a fixed prompt (reproduced in Appendix B) with passages of 600 characters on each side of every span of C, merged where they overlap, in text order, truncated to the first 3,000 characters. The same spans feed the rule arms and the LLM arm, so both inherit the same linkage. Decision-level detection is a "yes" for at least one listed overruled case.

Scope sensitivities (registered): scope A (all opinions, including dissents and concurrences) and scope B (all opinions plus head matter).

## Statistics

Recall intervals are Wilson 95% intervals [@wilson1927]. FPR and pair-level intervals are decision-cluster percentile bootstrap intervals (2,000 resamples, seed 20261210) [@efron1979]. Paired decision-level comparisons use the exact McNemar test [@mcnemar1947] and Newcombe's method-10 paired interval [@newcombe1998paired]. Differences between disjoint subsets use an unpooled two-proportion interval (Newcombe method 10, independent). The registered margin is 0.15, the distance between the lines 0.85 and 0.70.

## Registered decision rule

Checks run in a fixed order and return one terminal label. (1) Coverage: fewer than 210 of 221 rows with text gives INCONCLUSIVE (coverage). (2) Linkage: B0 recall below 0.95 gives KILL (linkage); more than 10% unresolved overruled components also gives KILL (linkage). (3) Recall call on R1 with Wilson interval (L, U) and point estimate p-hat: KILL if L is at least 0.85; GO if U is below 0.85 and p-hat is at most 0.75 (label "LLM-or-manual zone" if p-hat is at most 0.70); INCONCLUSIVE otherwise. (4) The call is recomputed without the 25 pilot rows, and a different call gives INCONCLUSIVE (pilot-sensitive). (5) Missing-text bounds (row 46 counted all-miss and all-hit) can append the wording "missingness-sensitive". Labels never change the terminal label. The registered GO wording (AM4) is: "recall point estimate <= 0.75 (Wilson upper bound < 0.85)", "under majority-opinion scope". Exact-binomial operating characteristics of the recall call at n = 221 were registered in advance: P(GO) is 0.945, 0.723 and 0.479 at true recall 0.70, 0.731 and 0.75.

## Pilot

A 25-row pilot (drawn by seed after the linkage table was hashed; the rows stay in the primary set and are excluded in the F4 check) tested linkage, coverage and throughput. Its recall is descriptive only (AM1): R1 detected 12/25 = 0.48 (Wilson 0.300 to 0.665), coverage was 25/25 and B0 25/25. Scout, a non-owner adjudicator, found two things in the pilot that were not fixed because the one permitted linkage rerun was already spent: a wrong link on row 169 and a generic short-name span defect on 7 positive pairs. Both are inherited by the full run (Section 5). Scout also coded the validity of R1's pilot hits (`PILOT_M3_13.md`, 66f0b15c): R1 flagged 15 of the 31 positive pairs, of which 12 were valid hits, 2 weak and 1 invalid (item 14, Ball: R1 fired on "no longer good law" said of Aguilar, through the Ball cite). The pilot's decision-level count is 11/25 = 0.44 (Wilson 0.267 to 0.629) if the one row that rests on a weak-only hit is not counted. The formal pilot call was "GO (pilot gates passed)", a feasibility call, not a result.

## Secondary adjudication (H10) and second coding (J11)

The pre-registration also registered a secondary, after-the-call adjudication of up to 50 R1-flagged negatives (PREREG section E(ii), hypothesis H10) and a blind second coding of a seeded 20 of them (section J11, AM6.2). The 50 identifiers were fixed in `results_full.json` before any text was opened (seed 20261210, drawn from the 86 R1-flagged negatives that the pilot had not coded). Scout coded each of the 50 against the registered question, "is this a true overruling or abrogation of the cited case by this decision?", reading every R1 trigger window with surrounding context in the hashed CAP text, with codes TRUE_OVERRULING or FALSE_POSITIVE and a verbatim quote. Analyst coded a seeded 20 of the 50 as Coder B, blind to Scout's codes: no J11 sub-seed was registered, so Analyst fixed the rule `numpy.random.default_rng(20261210).choice(50, 20, replace=False)` over the 50 identifiers before opening any text, and logged the hash of the codes before opening Scout's files. Agreement is reported as raw agreement with a Wilson interval, and Cohen's kappa is labelled degenerate when both coders are constant (AM8). Under AM8.2 the adjudication-corrected bounds on the FPR keep the denominator of all 1,035 negatives: the lower bound counts only flags coded as false positives, the upper bound removes only flags coded as true overrulings, and unresolved or uncoded flags are dropped from the lower bound and kept in the upper bound. Adjudication never changes the terminal label. The Critic verified the integrity and arithmetic of the H10 and J11 files (`CR_M3_13_H10_J11_20261213.md`, f20ba50d) but did not code any item independently.

# Results

All numbers below are copied from `RESULTS.md` (f609c4d0) and `results_full.json` (e0327385), except the H10 and J11 numbers in Section 4.4, which are taken from their own hashed files (`audit/H10_FULL_NEG_ADJUDICATION.md` abbe8dc8 and `audit/H10_J11_SECOND_CODING.md` d55f4659) and from the Critic's check of them (`CR_M3_13_H10_J11_20261213.md`, f20ba50d). `RESULTS.md` has not been updated for H10. All numbers are checked by `check_numbers.py` (Appendix C). The scoring step ran on 13 December 2026. Every recall statement is scoped to the registered R1 implementation, the majority-opinion scope, the Congress.gov list through 2014, and 220 of 221 rows with CAP text.

## Gates and the registered call

Coverage passed: T = 220 rows with text, above the floor of 210. The citation-only null B0 detected 218/220 = 0.991 (Wilson 0.968 to 0.998), above the 0.95 line; B0 missed two rows. Unresolved overruled components were 0 of 272, below the 10% limit. The CourtListener-bulk fallback was therefore not triggered (it applies only below 210 rows), and row 46 enters the missing-text bounds. The recall call on R1 is 122/220 = 0.555 with Wilson interval [0.488, 0.619]: the upper bound is below 0.85 and the point estimate is below 0.75, so **terminal = recorded = GO, with no wording flag**. The 25-pilot-row check gave 110/195 = 0.564, also GO. The missing-text bounds gave 0.552 (row 46 as a miss) and 0.557 (as a hit), both GO. The registered "LLM-or-manual zone" label is a registered label only: the language-model arm recalled less than the rules (0.368), so this is not a finding that a language model is adequate.

## Recall

| Arm | Decision-level recall (as scored) | Wilson 95% | Pair-level recall (271 pairs) | Cluster-bootstrap 95% | All listed detected |
|--------------------|-----------------|-------------|-----------------|---------------|------------------|
| B0 (citation-only null) | 218/220 = 0.991 | [0.968, 0.998] | 267/271 = 0.985 | [0.970, 0.996] | n/a |
| R1 (primary) | 122/220 = 0.555 | [0.488, 0.619] | 145/271 = 0.535 | [0.465, 0.604] | 119/220 = 0.541 |
| R2 (same sentence) | 108/220 = 0.491 | [0.426, 0.557] | 125/271 = 0.461 | [0.391, 0.530] | 103/220 = 0.468 |
| Lab R3 | 143/220 = 0.650 | [0.585, 0.710] | 169/271 = 0.624 | [0.557, 0.689] | 139/220 = 0.632 |
| R1 cite-only | 38/220 = 0.173 | [0.129, 0.228] | 44/271 = 0.162 | [0.117, 0.210] | n/a |
| 7B LLM prompt | 81/220 = 0.368 | [0.307, 0.434] | 84/271 = 0.310 | [0.253, 0.372] | 70/220 = 0.318 |

: Recall by arm on the primary scope (majority opinion, rows with CAP text). The counts are the rates at which an arm flags a decision's text as scored; hit validity was audited only in the 25-row pilot (Section 3.7, Limitation 1). {#tbl:recall}

![Decision-level recall (left, Wilson 95% intervals) and raw false-positive rate (right, decision-cluster bootstrap 95% intervals) for the rule arms and the 7B prompt. Dashed and dotted vertical lines in the left panel mark the registered lines 0.75 and 0.85, and the dotted line in the right panel marks 0.10. Drawn from `results_full.json` by `make_figure.py`.](fig1_recall_fpr.png){width=100%}

Scope sensitivities for R1 sit beside the GO as registered: scope A (all opinions) 144/220 = 0.655 [0.590, 0.714] and scope B (all opinions plus head matter) 152/220 = 0.691 [0.627, 0.748]; scope B includes the syllabus artifact. For R2, scope A is 129/220 = 0.586 [0.520, 0.649]; for Lab R3, scope A is 161/220 = 0.732 [0.670, 0.786].

## False-positive rate on same-opinion co-cited negatives

| Arm | Flagged / negatives | Raw FPR | Cluster-bootstrap 95% |
|------------------------------|-------------------------|---------------|------------------------------|
| B0 (citation-only null) | 1035/1035 | 1.000 | [1.000, 1.000] |
| R1 (primary) | 104/1035 | 0.100 | [0.078, 0.127] |
| R2 (same sentence) | 67/1035 | 0.065 | [0.045, 0.088] |
| Lab R3 | 163/1035 | 0.157 | [0.130, 0.187] |
| R1 cite-only | 74/1035 | 0.071 | [0.051, 0.093] |
| 7B LLM prompt | 46/1035 | 0.044 | [0.031, 0.060] |

: Raw false-positive rate by arm, 1,035 negative pairs from 220 decisions. {#tbl:fpr}

The R1 raw FPR by negative span type was 1/16 (U.S. cite), 96/783 (U.S. cite plus name), 5/223 (other cite) and 2/13 (other cite plus name). The 0.10 FPR line is used by the registered rule only for a KILL sub-label, which does not apply to a GO.

## Adjudication bounds on the false-positive rate

Two sets of human codes exist. The first covers the negatives in the 25 pilot rows (124 negative pairs; Scout's adjudication, with Analyst's blind second code on 8), which include 18 R1 flags, all coded false positives. The second is the registered secondary H10 (Section 3.8), run on 13 December 2026 after the call, which coded 50 of the 86 R1 flags that remained. H10 covered R1 flags only, so the rows for the other arms rest on the pilot codes alone. A flag with no human code is unresolved by registered rule (AM8.2): dropped in the lower bound, kept in the upper bound.

| Arm | Raw flagged | Lower bound (FPR, 95% CI) | Upper bound (FPR, 95% CI) | Adjudicated true | Unadjudicated flagged |
|--------|----------|------------------------|------------------------|----------------|------------------|
| R1 (after H10) | 104 | 68 (0.066, [0.048, 0.084]) | 104 (0.100, [0.078, 0.127]) | 0 | 36 |
| R2 | 67 | 12 (0.012, [0.003, 0.024]) | 67 (0.065, [0.045, 0.088]) | 0 | 55 |
| Lab R3 | 163 | 28 (0.027, [0.012, 0.045]) | 162 (0.157, [0.129, 0.187]) | 1 | 134 |
| R1 cite-only | 74 | 14 (0.014, [0.004, 0.025]) | 74 (0.071, [0.051, 0.093]) | 0 | 60 |

: Adjudication-corrected false-positive bounds (AM8.2). The R1 row includes the 50 H10 codes (18 pilot plus 50 coded, all false positives; before H10 the R1 lower bound was 18 with FPR 0.017 [0.007, 0.031] and 86 flags were uncoded). The other rows have pilot codes only. {#tbl:adj}

All 18 R1 flags among the 124 pilot-row negatives were adjudicated false positives. Scout coded all 50 H10 negatives as false positives and found no true overruling and no list omission: the false-positive share is 50/50 (Wilson 95% [92.9%, 100.0%]) and the true-overruling share is 0/50 ([0.0%, 7.1%]). Pooled with the 18 pilot flags, 0 of 68 coded flags are true overrulings (Wilson upper bound 5.3%). The two commonest reasons were that the trigger term referred to another case discussed near the decision's own overruling sentence (23 of 50) and that the passage described an earlier overruling by a different decision (9 of 50); the rest are spread over ten smaller categories. With 68 of 104 flags coded, the deterministic registered bounds on the adjudicated R1 rate are 68/1,035 = 6.57% (lower, cluster bootstrap 4.8% to 8.4%) and 104/1,035 = 10.05% (upper, 7.8% to 12.7%), narrowed from 18/1,035 = 1.74% to 10.05% before H10. The old lower bound of 0.017 was not a plausible FPR, and the new one still counts every uncoded flag as a list omission. Because H10 found no list omission to subtract, it leaves the raw 0.100 [0.078, 0.127] as the headline and does not contradict it. It is not an adjudicated rate for all 104 flags, since 36 flagged negatives are still uncoded. The 50 coded flags are a seeded sample of 86, so a finite-population interval would apply to any statement about the 36. H10 does not change the terminal label (AM8.2).

Analyst, as Coder B, coded the seeded 20 of the 50 without seeing Scout's codes: 20 of 20 false positives, agreement 20/20 = 100% (Wilson 95% [0.839, 1.000]) with 0 disagreements and 0 unresolved. Cohen's kappa is undefined because both coders were constant, and is labelled degenerate (AM8); descriptive AC1 and PABAK are mechanically 1.0. Since the sample contains no true overruling, this agreement says nothing about whether the coders would agree on one. The true-overruling share among Coder B's 20 is 0/20 (Wilson 95% [0.000, 0.161]). One item is a judgment call: 111-NEG-2172945 (Boys Markets) cites the Ninth Circuit judgment 416 F.2d 368, which the decision reverses on direct review, and the two coders and the Critic treated a reversal of a lower-court judgment as not an overruling of precedent. If the coders had disagreed on it, the bounds would be 67/1,035 = 6.47% to 10.05%; if both had coded it a true overruling, 6.47% to 9.95%; the GO call is unchanged either way. H10's own report also computes a pair-level "precision" from the 145 R1-hit positive pairs and the 104 flagged negatives; this paper does not use it, because the negatives are capped at up to 5 per decision by design, so that ratio depends on the sampling ratio and not on prevalence.

H10 is a registered secondary run after the call, by one primary coder (Scout) who had already seen the all-false pilot codes, and a second coder on 20 of the 50. Both coders are laboratory agents working from the same texts, and the Critic checked only integrity and arithmetic. Limitations 4 and 9 give the remaining caveats.

Precision at assumed prevalence, using the raw FPR and the registered formula (recall times prevalence over recall times prevalence plus FPR times one minus prevalence), is illustrative only because 36 flagged negatives are still uncoded and the same-opinion negatives are not a random sample of cited cases: for R1, 0.053, 0.187 and 0.380 at prevalence 0.01, 0.04 and 0.10; for R2, 0.071, 0.240 and 0.457; for Lab R3, 0.040, 0.147 and 0.314; for the 7B prompt, 0.077, 0.257 and 0.479.

## R1 compared with the 7B prompt

On the same 220 rows, R1 detected 122 and the 7B prompt detected 81. The paired table is 58 rows both, 64 only R1, 23 only the prompt and 75 neither; the recall difference is +0.186 (Newcombe paired 95% interval [0.105, 0.264]; exact McNemar p = 1.3e-5). The FPR difference (R1 minus prompt, paired bootstrap) is 0.056 [0.037, 0.077]. The correct reading is that R1 recalled more than this one prompt at a higher false-positive rate (0.100 versus 0.044), which is a trade-off and not dominance.

| Comparison, first minus second | Both | Only first | Only second | Neither | Recall difference | Newcombe paired 95% | Exact McNemar p |
|------------------|--------|---------|---------|--------|------------|-------------------|-----------------|
| R1 vs R2 | 108 | 14 | 0 | 98 | 0.064 | [0.030, 0.097] | 0.00012 |
| R1 vs Lab R3 | 120 | 2 | 23 | 75 | -0.095 | [-0.138, -0.052] | 1.9e-05 |
| R1 vs 7B prompt | 58 | 64 | 23 | 75 | 0.186 | [0.105, 0.264] | 1.3e-05 |
| R1 vs B0 | 122 | 0 | 96 | 2 | -0.436 | [-0.502, -0.369] | 2.5e-29 |

: Paired decision-level comparisons on 220 rows. R1 vs the 7B prompt is the registered secondary, descriptive and non-gating comparison. {#tbl:paired}

Paired FPR differences are R1 minus R2 0.036 [0.021, 0.050] and R1 minus Lab R3 -0.057 [-0.077, -0.039].

*Sensitivity to the mid-run runtime change and the zero-span positives.* The first 63 LLM items ran under the old runner configuration (1 thread, memory-mapped weights) and the remaining 1,243 under the new one (3 threads, weights resident in memory, pause-and-wait memory guard), after two low-memory aborts (AM9). The 63 items are all positive pairs and touch 55 rows; all 1,035 negatives, and so the whole LLM FPR, ran under the new configuration. Model, prompt, grammar, decoding settings and context are unchanged, and a check on 2 unfinished items gave identical answers under both configurations; that check does not cover all 63. Four positive pairs (rows 227, 233, 235 and 236, all 1860s nominative-cite cases with reporters such as Wall. and Pet.) have no span in the scoped text, so the frozen prompt gave the model empty passages; this is a span-construction defect, not model behaviour, and R1 and B0 also score them as misses by construction. Table 6 reproduces the Critic's sensitivity analysis for these two issues.

| R1 vs 7B prompt, paired, decision level | n | R1 / LLM hits | Difference [Newcombe-10] | McNemar p |
|------------------------------------------|------|---------------|------------------------|-------------|
| Registered (all rows) | 220 | 122 / 81 | +0.186 [0.105, 0.264] | 1.3e-5 |
| Drop the 55 rows touched by any old-configuration pair | 165 | 85 / 65 | +0.121 [0.030, 0.209] | 0.014 |
| 4 zero-span pairs counted as LLM hits | 220 | 122 / 85 | +0.168 [0.086, 0.247] | 1.1e-4 |
| Drop rows 227, 233, 235, 236 | 216 | 121 / 81 | +0.185 [0.103, 0.263] | 1.9e-5 |
| Drop only the 4 pairs | 218 | 122 / 81 | +0.188 [0.106, 0.266] | 1.3e-5 |
| Drop both sets of rows | 161 | 84 / 65 | +0.118 [0.025, 0.208] | 0.018 |
| All 63 old-configuration pairs forced LLM-miss | 220 | 122 / 65 | +0.259 [0.176, 0.337] | 4.6e-9 |
| All 63 old-configuration pairs forced LLM-hit (implausible extreme) | 220 | 122 / 120 | +0.009 [-0.070, 0.088] | 0.91 |
| Both adverse extremes together (implausible) | 220 | 122 / 124 | -0.009 [-0.089, 0.071] | 0.91 |

: Sensitivity of the R1 versus 7B-prompt difference, reproduced from the Critic's Stage-2 review (the registered row is also in `RESULTS.md`). {#tbl:am9}

The paired difference is +0.12 to +0.19 under every plausible exclusion or imputation. It fails only under the implausible extreme in which all 63 old-configuration positives would have been "yes": the observed yes-rate on those items was 17 of 63 and the observed rate under the new configuration was 0.32. The comparison remains limited by three facts: the prompt sees only span-anchored passages around the same linked citations, so it inherits the same linkage and span defects; the prompt is one zero-shot prompt on a 7B quantised model; and the configuration-identity check covers 2 of the 63 old-configuration items.

## Subsets and sensitivities

*Cite-matched versus name-matched rows (AM2).* The registered split gives 117 CITE118 rows and 103 NAME103 rows with text (row 46 is a CITE118 row).

| Arm | CITE118 | NAME103 | Difference | Unpooled 95% | Match-sensitive |
|-----------------|------------------|------------------|------------|-------------------|----------------|
| B0 | 117/117 = 1.000 | 101/103 = 0.981 | 0.019 | [-0.015, 0.068] | no |
| R1 | 66/117 = 0.564 | 56/103 = 0.544 | 0.020 | [-0.109, 0.150] | no |
| R2 | 60/117 = 0.513 | 48/103 = 0.466 | 0.047 | [-0.084, 0.176] | no |
| Lab R3 | 79/117 = 0.675 | 64/103 = 0.621 | 0.054 | [-0.071, 0.178] | no |
| 7B LLM prompt | 43/117 = 0.368 | 38/103 = 0.369 | -0.001 | [-0.128, 0.124] | no |

: Recall by registered match type. "Match-sensitive" is a wording label from the 0.10 point-estimate gap; the interval does not change it. {#tbl:split}

The registered flag is for R1: the gap of 0.020 is not match-sensitive, but the interval cannot exclude a gap up to 0.15, since it runs to +0.150, which is above the 0.10 line.

*Other registered sensitivities.* Era (descriptive): R1 recall was 18/42 = 0.429 [0.291, 0.578] for overruling years up to 1937 and 104/178 = 0.584 [0.511, 0.654] for 1938 to 2014 (gap -0.156, unpooled interval [-0.310, 0.011]; no registered flag for the era split). Without the "abandon" family (H13), R1 recall is 119/220 = 0.541 [0.475, 0.606] with FPR 0.092; 3 rows were detected only through "abandon". With the 25 pilot rows excluded (F4), R1 is 110/195 = 0.564 [0.494, 0.632]. With the five owner-exposed rows excluded (H14; rows 33, 36, 65, 75 and 82), R1 is 118/215 = 0.549 [0.482, 0.614] with FPR 0.099 [0.076, 0.123]. Excluding rows with name-only spans (H7) excludes none, because after the AM7 linkage every positive component carries a reporter-cite pattern, so that sensitivity is vacuous. Row 46 (missing text) is covered by the missing-text bounds above. The post-2014 secondary (H12) was not attempted, and the H10 adjudication is reported in Section 4.4.

# Limitations

This section is the honest list. The registered GO is a statement about the point estimate of this implementation, in this scope. Each item below limits how far the numbers can be read.

1. **The implementation carries inherited, unaudited defects, and the GO is conditional on the implementation as built.** Scout found, in the 25 pilot rows only, a wrong link on row 169 (the linkage chose Leeds & Catlin No. 1, 213 U.S. 301, where the table lists No. 2, 213 U.S. 325) and a generic short-name span defect on 7 positive pairs. The span-removal and missed-link defects can only lower recall; wrong-link or wrong-span hits can also create invalid flags (pilot item 14, Ball, is both one of the seven short-name-defect pairs and the one invalid hit). The one permitted linkage rerun was already spent, so neither was fixed. The defect rate in the other 195 rows was not audited. **Hit validity is also unaudited outside the pilot: the 122/220 is the rate at which R1 flags a decision's text, not a validated recall.** In the pilot R1 flagged 15 positive pairs, of which 12 were valid hits, 2 weak and 1 invalid (item 14, Ball: R1 fired on "no longer good law" said of Aguilar, through the Ball cite), and the pilot's decision-level count is 11/25 = 0.44 instead of 12/25 = 0.48 if the one row resting on a weak-only hit is not counted (`PILOT_M3_13.md`, 66f0b15c). Invalid hits would lower validated recall further, so this limits what 0.555 means, not the direction of the GO.
2. **Two bounds on how much the defects could matter** (Critic Stage-2 review and its independent script). (a) 84 of the 122 R1 hits need a short-name span (R1 cite-only hits are 38/220), so a name-span defect hits the mechanism that drives recall. In the pilot, 5 of the 13 R1 row-misses sit in rows with a Scout-flagged defect pair; if all had been hits the pilot would read **17/25 = 0.68** instead of 12/25 = 0.48. (b) A hard ceiling for any window rule with R1's term set: **177/220 = 0.805** of the majority-opinion texts contain any R1 term anywhere (43 of the 98 R1-missed rows contain none). The ceiling is above the 0.75 line, so these data cannot say what the same rule would reach with correct linkage. A seeded audit of R1-missed rows would be needed before any claim about the rule idea itself.
3. **B0 passing does not prove linkage correctness.** Row 169 passed B0 despite a wrong link, because the opinion also cites the wrongly linked case. Wrong links outside the 25 pilot rows were not audited. The linkage audits compared candidate lists with an independent public source using metadata only, and did not read opinion text.
4. **The false-positive rate is raw and only partly adjudicated.** 68 of the 104 R1-flagged negatives carry a human code (18 from the pilot, 50 from the registered secondary H10), all false positives, and 36 are uncoded. The registered bounds on the adjudicated rate are 6.57% and 10.05%; the lower bound still treats every uncoded flag as a list omission and is not a plausible FPR, and the 36 are not covered by the 50-of-86 sample without a finite-population argument. H10 has one primary coder (Scout), who had seen the all-false pilot codes, and a blind second coding of only 20 of the 50 with a degenerate kappa, so the check cannot show that the coders would agree on a true overruling. Both coders are laboratory agents using the same texts, and the Critic verified integrity and arithmetic but did not code independently. The negatives are same-opinion co-cited cases, a harder population than random pairs, and are not like-for-like with the positives. Coding the remaining 36 flags is required before any fully adjudicated FPR or any "usable first pass" statement; the pair-level precision in H10's report is not used here (Section 4.4).
5. **The language-model comparison is one prompt.** The comparator is one small, 4-bit-quantised, zero-shot prompt that sees only span-anchored passages (600 characters either side, at most 3,000 characters in total). It is not FLP's model, not a tuned prompt, and says nothing about larger or hosted models. Its FPR is lower (0.044 versus 0.100), so "R1 recalled more than this prompt" is a trade-off. The registered "LLM-or-manual zone" label is not a finding that a language model is adequate.
6. **Mid-run runtime change (AM9) and zero-span pairs.** 63 of 1,306 items ran under the old configuration; the identity check covers 2 of them. Four positives had empty passages (a span-construction defect). Table 6 shows that the comparison survives every plausible treatment and fails only in an implausible extreme.
7. **Match-sensitivity.** The CITE118 versus NAME103 gap for R1 is 0.020, labelled not match-sensitive, but the interval runs to +0.150 and cannot exclude a gap above the registered 0.10 line (the Critic's review describes the interval as about plus or minus 0.13).
8. **Scope.** Recall is scoped to the Congress.gov list through 2014 (list-construction bias is possible if the list favours explicit overrulings), to majority-opinion text (scope A gives 0.655 and scope B 0.691 for R1), and to CAP text, which is OCR (one pilot miss was coded as OCR). Row 46 has no text. Id., supra and anaphoric references are not resolved, and implicit overrulings are not caught; 6 of the 16 pilot pair-misses were anaphoric. The unit "decision-level" counts a row as detected when any listed overruled case fires.
9. **Disclosures about the process.** The owner saw Free Law Project language-model rationale lines naming four cases (Silverman, Dennis and Yates, Aguilar, Parden) before the rules were written, and sensitivity H14 excludes the five exposed rows; Lab R3 is our reading of FLP's prose list. Scout was not fully blind in the pilot adjudication (it read the headline numbers of the provisional pilot document first), row 36 (Agostini v. Felton) is exposed and every call on it is Scout's, and the two coders' blind agreement was 8/8 in the pilot and 20/20 in H10, with Cohen's kappa undefined both times because both coders were constant. In H10, 33 of the 50 coded negatives involve a row or cited case that Scout had seen earlier in metadata-only audits or among the exposed rows (listed in the H10 report). Analyst's blinding rests on a hash-before-open record in the shared log; the Critic found it intact but could not rule out that Analyst saw the aggregate "50/50 false positive" line, which does not carry per-item codes. Everything was run inside one laboratory by its own agents, with no independent registry and no review by a legal expert outside the study.
10. **Single run.** The frozen rule arms were run for the first time on the full texts in the scoring step, once, and the Critic's scratch re-run of the scoring script reproduced the pair scores byte for byte. No arm was re-tuned after results were seen; the only re-launches were resumptions of the LLM runner under AM9.
11. **Not done.** The post-2014 16-row secondary (H12) was not attempted. The H10 adjudication covers 50 of the 86 flags uncoded after the pilot, so 36 R1 flags are uncoded, and the adjudication bounds of the other three rule arms still rest on the pilot codes alone. No J11 sub-seed was registered, so the choice of the 20 is a documented rule that Analyst fixed before opening any text, not a registered one. The CourtListener-bulk fallback was not needed.

# Reproducibility

All study files live under `/workspace/lab/projects/m3_13/` and are frozen; this paper only reads them (it writes only in `paper/`). SHA-256 digests below were re-computed on the day of writing (13 December 2026) and match `RESULTS.md` section 8.

| Artifact | Path under `/workspace/lab/projects/m3_13/` | SHA-256 (first 16 hex; full digests in `SOURCE_SHA256.txt`) |
|----------------------|------------------------------------------------|------------------------------|
| Pre-registration | `PREREG_M3_13.md` | `7e00ef83514511e8` |
| Rule section | `PHRASE_RULES_M3_13.md` | `6170d8003b51afc4` |
| Rule code | `rules/rules_m3_13.py` | `0f4f4b4ddaa47c62` |
| LLM prompt | `rules/llm_prompt_m3_13.txt` | `176912bbe1535568` |
| Grammar | `rules/yesno.gbnf` | `da661176bba59a1d` |
| Amendments AM1 to AM9 | `AMENDMENTS.md` | `63186a3728b5ec1b` |
| Linkage table | `linkage/LINKAGE_FINAL.json` | `ff08021acbe23319` |
| Full-run manifest | `full/full_pairs.jsonl` | `b8d91b224d4a6856` |
| Gates | `full/GATES_FULL.json` | `ba34fc0873fda262` |
| Text hashes (220 texts) | `full/TEXTS_FULL.sha256` | `000fac60fe589e74` |
| LLM runner | `full/run_llm_full.py` | `347aabe35f9050fc` |
| LLM results | `full/llm_full_results.jsonl` | `e645e64e9019d3b5` |
| Decision function | `full/decide_full.py` | `2158e4efc2f9fee5` |
| Scoring | `full/score_full.py` | `66137ae62509bfb1` |
| Pair scores | `full/pair_scores_full.tsv` | `f146d69009902845` |
| Result data | `full/results_full.json` | `e032738563555455` |
| Result report | `RESULTS.md` | `f609c4d0335d5729` |
| Pilot report | `PILOT_M3_13.md` | `66f0b15cc6922f2c` |
| Critic Stage-2 review | `/workspace/lab/reviews/CR_M3_13_STAGE2_20261213.md` | `55a402989c16c335` |
| Linkage re-audit summary | `audit/SCOUT_REAUDIT_SUMMARY.md` | `099ac2745d2d8e15` |
| H10 adjudication report | `audit/H10_FULL_NEG_ADJUDICATION.md` | `abbe8dc8e7c9f47e` |
| H10 coded table (50 rows) | `audit/H10_FULL_NEG_ADJUDICATION.tsv` | `153d773788db1de4` |
| H10 work manifest (checked from `h10_work/`) | `audit/h10_work/SHA256SUMS` | `f27677b2046aa7d8` |
| J11 Coder B codes (20 rows) | `audit/H10_J11_BLIND_CODER_B.tsv` | `e67f928ed8a3e2fe` |
| J11 second-coding report | `audit/H10_J11_SECOND_CODING.md` | `d55f4659a8bf9f75` |
| Prior-art text of Zheng et al. | `prior_art/m313_2104.08671.txt` | `e96976ec54270d67` |
| Private reproducibility bundle manifest | `release_bundle/SHA256SUMS` | `cfaaca0cb5524f00` |
| Bundle cold-start report | `release_bundle/COLDSTART_REPORT.md` | `79da11e9dac84fa9` |
| Critic review of this paper (v1) | `/workspace/lab/reviews/CR_M3_13_PAPER_20261213.md` | `0ce2b973cc78a74e` |
| Critic review of H10 and J11 | `/workspace/lab/reviews/CR_M3_13_H10_J11_20261213.md` | `f20ba50d9bcbd9ce` |

: Frozen study artifacts and their digests (the Critic's reviews of this paper and of H10 and J11, and the private bundle, are included for provenance). {#tbl:prov}

To check the results, run `sha256sum -c` on each sidecar next to a frozen file (the manifest `audit/h10_work/SHA256SUMS` uses paths relative to `h10_work/` and is checked from there). The Critic's review records that a scratch copy of `score_full.py` writing to a temporary directory reproduced `pair_scores_full.tsv` byte for byte and `results_full.json` except for its time stamp and run time. Texts are fetched from CAP's static bucket [@cap2024lil]; `full/TEXTS_FULL.sha256` pins all 220. The 7B model shards are pinned in `PHRASE_RULES_M3_13.md`.

Engineer also built a private reproducibility bundle, `release_bundle/` (manifest `SHA256SUMS` cfaaca0c, 268 entries; `sha256sum -c` was re-run for this paper and all entries were OK), with a cold-start report (`COLDSTART_REPORT.md`, 79da11e9). The report states that in a fresh directory with stock Python 3.13.5 and numpy 2.5.5, `reproduce.sh` exited 0 in 68.7 s, regenerated `pair_scores_full.tsv` byte for byte (f146d690) and matched all 804 leaf values of `results_full.json` exactly, apart from the two wall-clock fields. We did not repeat that run for this paper. The bundle is private, is not part of any release, and carries no licence (TBD). Two bytecode-cache directories (`rules/__pycache__` and `full/__pycache__`) exist in the frozen tree outside the bundle; they are caches, not study files. Version 1 of this paper is kept frozen as `PAPER_v1_31ccd743.md` and `PAPER_v1_31ccd743.pdf`. This paper's own files are in `/workspace/lab/projects/m3_13/paper/`: `PAPER.md`, `PAPER.pdf`, `CITATIONS.md`, `references.bib`, `check_numbers.py`, `NUMBER_CHECK.md`, `NUMBER_LOCK.tsv`, `SOURCE_SHA256.txt` and `SHA256SUMS`. Build with `build.sh` (pandoc 3.14, tectonic 0.17, a pinned `SOURCE_DATE_EPOCH`), so that two builds are byte-identical. **Licence:** code licence TBD (pending user approval); no licence was chosen or drafted here. The CAP data release terms are those stated by the Library Innovation Lab [@lil2024transitions], and the model card lists apache-2.0 for the model [@qwen25gguf].

# Plain-Language Summary

Courts sometimes overrule their own earlier decisions. We tested a very simple, free rule on a list of U.S. Supreme Court decisions that overruled earlier ones: it looks for words like "overruled" or "no longer good law" within 300 characters of a mention of the earlier case. We wrote down the test before looking at any opinion. On the 220 opinions we could read, the rule found the overruling in 122 (55.5%, with a plausible range of 48.8% to 61.9%). On other cases cited in the same opinions that were not overruled, it fired 10.0% of the time (7.8% to 12.7%), and a person has checked 68 of the 104 false alarms and found every one to be a false alarm (36 are still unchecked). One small open language model, given one prompt, found 36.8% of the overrulings and fired 4.4% of the time on the other cases, so the rule found more overrulings than that one prompt, at the cost of more false alarms. The test's preset GO outcome only says that the rule's score for this implementation was at or below 0.75. It does not mean that rules of this kind cannot work: our own checks show the implementation had matching problems that mostly make it look worse, and 177 of the 220 opinions contain at least one of the rule's words somewhere, so the rule could never find the rest. The 55.5% is how often the rule fires on an overruling opinion, not a verified hit rate: in a small pilot, 12 of its 15 hits were valid, 2 were weak and 1 was wrong. This is an internal draft and is not for release.

# Appendix A. Notes on source files and discrepancies (flagged, not resolved) {-}

These are the differences between the source files that this draft noticed (items 6 and 7 were added in version 2). None of them changes a number in this paper, and no frozen file was edited.

1. **Result-data status string.** `full/results_full.json` still carries the status text "PROVISIONAL - PENDING CRITIC STAGE-2 REVIEW" from before the review; the review has since accepted the call with fixes (`RESULTS.md` header). The file is frozen and its digest is the one the review used.
2. **Result-report digest.** The Critic's review (written 13 December 2026, 09:48 ET) cites `RESULTS.md` at e5039dbe, the version before fixes F1 to F7 were applied. The on-disk file used here is f609c4d0 (the post-fix version, with the pre-fix copy kept as `RESULTS.e5039dbe.md`). The review itself is the file whose digest is 55a40298.
3. **Rounding of the exact McNemar p-value for R1 versus the 7B prompt.** The review states 1.27e-5 and `RESULTS.md` states 1.3e-05 (Table 6 shows 1.3e-5); the JSON value is 1.2653512115621953e-05. They are the same value at different precision.
4. **Description of the match-sensitivity interval.** The review's claim table describes the CITE118 versus NAME103 interval as about plus or minus 0.13; the registered fix F6 and `RESULTS.md` say it runs to +0.150 ("cannot exclude a gap up to 0.15"). The interval is [-0.109, 0.150], a half-width of about 0.13 and an upper end of 0.150; this paper reports both.
5. **Hypothesis wording.** `PREREG_M3_13.md` words the registered hypothesis H as R1 recall at or below 0.75, with a gloss that phrase rules are insufficient as a zero-cost first pass (line 21), and its decision rule labels the outcome "GO (H supported: rules insufficient)" (line 45). The registered label itself therefore said "rules insufficient". AM4 replaced that reading for the GO label with the point-estimate wording, and the Critic's claim sets the limit on what this paper says: the GO means a point estimate at or below 0.75 for this implementation, not that phrase rules in general are insufficient. This paper uses the narrower wording throughout.
6. **Linkage re-audit line count.** `linkage/LINKAGE_FINAL.md` says "FRESH30 30/30, PASS; 106/106 lines correct". `audit/SCOUT_REAUDIT_SUMMARY.md` (099ac274) gives the gated fresh set as 30/30 rows and 62/62 lines correct, and the 106 lines in 46 rows as 103 correct, 3 correct among candidates and 0 wrong. Version 1 of this paper copied the "106/106" phrase; this version follows the summary (Section 3.3).
7. **Typos in the second-coding report.** `audit/H10_J11_SECOND_CODING.md` writes the agreement interval as "[1.000, 0.839]" (bounds reversed) and the true-overruling interval among Coder B's 20 as "[0.000, 0.000]". The Critic's check gives [0.839, 1.000] and [0.000, 0.161]; this paper uses those values. The frozen file was not edited.
8. **Form of the headline claim.** The Critic's review of version 1 offers a longer one-sentence claim that folds the pilot hit-validity qualifier and the H10 result into the Stage-2 sentence. This version keeps the Stage-2 sentence unchanged as the first abstract paragraph, as the lock requires, and carries the qualifier and the H10 result in the two paragraphs that follow it.

# Appendix B. The frozen LLM prompt and grammar {-}

The prompt (`rules/llm_prompt_m3_13.txt`, 176912bb) is used verbatim, with the bracketed fields filled by the frozen manifest:

```
SYSTEM: You are a careful legal research assistant. Answer with exactly one
word: yes or no.
USER: Below are passages from the opinion of the Court in {OVERRULING_NAME},
{OVERRULING_CITE} ({OVERRULING_YEAR}). Each passage surrounds a mention of the
earlier case {CITED_NAME}, {CITED_CITE}.

{PASSAGES}

Question: In this opinion, does the Court overrule {CITED_NAME}, expressly or
in substance, in whole or in part? Answer yes or no.
```

(Line breaks inside the two long lines were added for page layout only; the frozen file has each on one line.)

The grammar (`rules/yesno.gbnf`, da661176) is `root ::= ("yes" | "no")`.

# Appendix C. Number check {-}

`check_numbers.py` maps every numeric token in this file to a source file and line, or to a key in `results_full.json`, or to a checked external page, and recomputes the headline counts and intervals independently from `pair_scores_full.tsv`. Its output is `NUMBER_CHECK.md` and `NUMBER_LOCK.tsv`.

# References {-}
