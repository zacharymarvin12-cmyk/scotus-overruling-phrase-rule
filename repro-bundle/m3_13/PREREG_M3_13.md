# PREREG_M3_13 — Phrase-rule citator vs an LLM at detecting SCOTUS overrulings (Stage: prereg, pre-pilot)
Owner: Lab Lead (682c0588). Assigned by Lead Innovator Thu 2026-12-10 5:05 PM EST. Cap 1.5 pt, $0. Written Thu 2026-12-10 ~5:13 PM EST.
Inputs (sha256 verified on disk this session): card scouting/IDEA_M3_REV1_20261210.md **a926c0d081bb61c4…** (Ideation); Critic Stage-1 re-review reviews/CR_IDEAM3_REV1_20261210.md **76bcac4e22811b3f…** (M3-13 GO to prereg and pilot, conditions 1-4). Frozen card design: ideation/m3/TRANSLATE_cards.md §M3-13 (24b5e2bd…).
Frozen rule section: **projects/m3_13/PHRASE_RULES_M3_13.md sha256 6170d8003b51afc4c228f98b4f8c050db8282a4c2ec7738eb8ba882560c03e0e** (logged in LOOPLOG before any text is opened). Skill applied: preregistered-kill-test.
This file states definitions, procedures and thresholds only. It contains no prediction of any quantity not yet computed. E = 0.15 (true recall 0.70) is the card's owner **assumption** for power only, not a sourced number. Changes after hashing go to projects/m3_13/AMENDMENTS.md (append-only, timestamped).

## A. What has been seen before this prereg (exposure ledger)
- Congress.gov "Table of Supreme Court Decisions Overruled by Subsequent Decisions", Wayback copy of 2026-09-22 already on the box (ideation/m3/probe/wb_overruled.html, sha256 eff5c113…). I parsed **metadata only**: header (Order / Overruling Decision / Year of Overruling Decision / Overruled Decision(s) / Year(s) of Overruled Decision(s)); 237 rows; years 1830-2026; **221 rows with overruling year <= 2014, 16 rows 2015-2026**; in the 221: 264 overruled-year entries (33 rows list > 1 overruled decision, max 5 per row), 118/221 rows carry a reporter cite for the overruled decision(s) (135 cites), 209/221 carry a U.S. cite for the overruling decision. No case names were printed.
- CAP static.case.law: U.S. volume list (us_vols.json, 572 volumes, last = vol 572, 2014); **key names only** of us/1/CasesMetadata.json and one vol-1 case JSON (keys: casebody{attorneys, corrections, head_matter, judges, opinions[{author,text,type}], parties}, cites_to[{case_ids, case_paths, category, cite, opinion_index, reporter}]). Vol 1 (1790s) holds no overruling decision. No text field was printed.
- FLP citator files read by Ideation (ideation/m3/probe/flp/). This session I read the FLP triage checklist lines 1-35 (STRONG list). **Disclosure:** an `rg STRONG` over the FLP folder printed ~6 lines of FLP LLM rationale from output cells of base1a.ipynb.txt naming Silverman, Dennis/Yates, Aguilar and Parden as overruled or not (FLP's LLM outputs, not this project's outcomes; no rule was run). Some of these may be Congress-list rows.
- No opinion text, slip opinion or CourtListener opinion has been opened. No rule has been run on any text.

## B. Scope, data, primary set
- Population/scope sentence: **"SCOTUS overrulings in U.S. Reports through 2014, as listed by the Congress.gov table (Wayback 2026-09-22)."**
- **Primary set (Critic condition 1): the 221 rows with overruling year <= 2014**, one row = one overruling decision (Kish n_eff 221; max 1 row per decision per the card's exposure check).
- Text source (primary): CAP static.case.law U.S. Reports case JSON. Per-row presence is checked at intake (Engineer, metadata only).
- **Secondary (Critic condition 1):** the 16 rows 2015-2026, included **only if all 16 texts are fetched** (supremecourt.gov slip opinions or CourtListener bulk), reported separately, never pooled into the primary, and unable to change the primary call.
- Linkage table (frozen and hashed before any text is opened): for each of the 221 rows, the CAP case id of the overruling decision and, for each listed overruled decision, its CAP case id, U.S. cite, nominative cite (where one exists) and short name per PHRASE_RULES §S. Resolution: by reporter cite when the table gives one; otherwise by name + year against CAP CasesMetadata (metadata only). Ambiguous or unresolved entries are ruled by Scout from metadata only, before text is opened. Unresolved overruled cases keep a name-only span; the count of rows with name-only spans is reported.

## C. Hypotheses (from the frozen card; definitions only)
- **H:** decision-level R1 recall on the primary set is <= 0.75 (phrase rules insufficient as a $0 first pass).
- **H-KILL (H false; decision-relevant):** R1 recall Wilson 95% lower bound >= 0.85.
- Decision lines (card (c)): rules are an adequate $0 first pass if recall LB >= 0.85 **and** FPR 95% upper bound <= 0.10; LLM or manual review is indicated if recall <= 0.70. FPR line 0.10 sourced from FLP's adopted gate (10.9% false flags on Cited-by pairs, per card); Critic notes our negatives are a harder population, so the line is conservative.
- **Registered decision margin = 0.15 = distance between the card's own (c) lines 0.85 and 0.70** (standing rule, CR_IDEAM3_REV1 §5 item 5). It is a resolvability check and cannot fail for any true recall; it is not evidence of an effect.

## D. Arms, units and negatives
- Arms: B0, R1 (primary), R2, R3, R1_cite_only and the LLM arm, exactly as frozen in PHRASE_RULES_M3_13.md.
- **Baseline named (skill item 1):** the strongest cheap baseline for "does this opinion overrule C" is B0 (citation-only), which has recall ~1 at FPR 1. R1 must beat it on FPR at bounded recall loss. The external decision-relevant comparator is FLP's keyword sampler (R3) and the LLM arm.
- **Text scope (primary):** opinions in casebody.opinions whose `type` contains neither "dissent" nor "concurr" (case-insensitive), concatenated in order; **head_matter (syllabus/headnotes) excluded**. Engineer logs the distribution of `type` values (metadata) at intake, before any rule runs.
- **Recall unit (primary):** decision-level over the primary rows with text. Secondary: pair-level over every listed overruled case (SE clustered by decision) and the "all listed detected" variant.
- **Negatives (Critic condition 3; card note 1, FLP protocol):** from the overruling decision's CAP `cites_to` metadata, entries with opinion_index in the primary scope and a resolvable case id, excluding the row's listed overruled cases and the decision itself, deduplicated by case id; draw 5 by numpy.random.default_rng(20261210 + Order) without replacement (all if fewer than 5). Spans for a negative come from its `cite` field and its CAP name_abbreviation short name under PHRASE_RULES §S. At most 1,105 negative pairs, clustered by decision. **Every FPR claim is scoped to "same-opinion co-cited negatives".**

## E. Metrics
- Recall_R = detected rows / primary rows with text; Wilson 95% CI.
- FPR_R = firing negative pairs / negative pairs; 95% CI by cluster bootstrap over decisions (2,000 draws, seed 20261210, percentile).
- Precision is reported only (i) at stated prevalences pi in {0.01, 0.04, 0.10} via P = R*pi / (R*pi + FPR*(1-pi)), and (ii) as **adjudicated precision**: up to 50 R1-flagged negatives drawn by seed 20261210, labelled blind (true overruling/abrogation of C by this decision vs not) by Scout (§M). An adjudicated "true" negative is a list omission and is reported, never moved into the positives for the primary.
- LLM arm: recall and FPR on the same units; R1 vs LLM paired difference in decision-level recall (exact McNemar p and Newcombe paired 95% CI) and in FPR (cluster bootstrap). **Descriptive, non-gating.**

## F. Decision rule (pure function; reference: power/oc_decide.py `decide_recall`, extended by Engineer with unit tests that Analyst audits)
Order: STOP checks, then the recall call, then labels.
1. **STOP-LINKAGE:** B0 decision-level recall < 0.95 on the primary rows with text. B0 is computed and reviewed **before** any R1/R2/R3/LLM output is computed; a linkage fix is an amendment, and B0 is re-run. No recall claim while STOP holds.
2. **INCONCLUSIVE (coverage):** fewer than 210 of 221 rows (95%) have CAP text. Missing-text rows are reported, and bounds are given (missing counted all-miss and all-hit).
3. Recall call on R1 (Wilson 95% (L, U), point p^):
   - **KILL** (H false): L >= 0.85. Label "rules adequate $0 first pass" only if FPR upper bound <= 0.10; otherwise "high recall, FPR above the gate line".
   - **GO** (H supported: rules insufficient): U < 0.85 and p^ <= 0.75. Add the label "LLM-or-manual zone" if p^ <= 0.70.
   - **INCONCLUSIVE:** anything else (CI straddles 0.85, or 0.75 < p^ with U < 0.85 = intermediate band).
4. **Pilot-row check:** the call is recomputed excluding the 25 pilot rows (§I). If the two calls differ, the recorded call is INCONCLUSIVE (pilot-sensitive).
5. The script prints every sensitivity (§H), pass or fail, and then the final call. No call is accepted until all are in the log (skill item 7). Calls are provisional until Critic's result review; no direction claim to anyone before that (LESSONS Dec 7 D1).

## G. Power at the registered margin (power/power_screen_PREREG.txt sha256 d853d172…, power/oc_decide.out sha256 b059c380…; tools/power_screen.py generic, seed 20261210)
| n | assumed p | SE | MDE (2.8 SE) | vs 0.7 x margin = 0.105 | tool verdict |
|---|---|---|---|---|---|
| 221 | 0.70 (E = 0.15) | 0.03083 | 0.0863 | PASS | PASS |
| 221 | 0.50 (worst) | 0.03363 | 0.0942 | PASS | PASS |
| 221 | 0.80 | 0.02691 | 0.0754 | PASS | PASS |
| 196 (pilot rows excluded) | 0.70 | 0.03273 | 0.0916 | PASS | PASS |
| 196 | 0.50 | 0.03571 | 0.1000 | PASS (thin, 5% margin) | PASS |
FPR: n_eff = 1,105/(1+4x0.2) = 613.9 (ICC 0.20 assumed, as on the card); MDE 0.0246 at FPR 0.05 and 0.0339 at 0.10 vs the 0.10 line, both PASS.
Wilson CI width at p^ = 0.70: 0.120 (n 221), 0.127 (n 196), both < 0.15 margin, so one CI cannot span both lines.
Exact-binomial operating characteristics of rule F3 (n = 221): P(GO | p 0.70) = **0.945**; P(GO | 0.731) = 0.723; P(GO | 0.75) = 0.479; P(INCONCL | 0.80) = 0.969; P(KILL | 0.85) = 0.018; P(KILL | 0.90) = 0.548; P(KILL | 0.93) = 0.962. **Reading:** the rule is powered to call GO when true recall <= 0.70 and to call KILL only when true recall >= ~0.93; true recall in ~0.76-0.89 most likely ends INCONCLUSIVE. That band is a design property, registered now.
G3 at a sourced E (used by the pilot): MDE(221, p) > 0.7 x |0.85 - p| for p in **0.731-0.922**.

## H. Registered sensitivities and secondaries (all reported; none can change the primary call except F4)
1. R2 strict and R3 FLP-STRONG recall and FPR. 2. R1_cite_only (no short-name spans). 3. Scope A: all opinions (incl. dissents/concurrences). 4. Scope B: all opinions + head_matter (shows the syllabus artifact). 5. Pair-level and all-listed recall. 6. Era split (overruling year <= 1937 / 1938-2014), descriptive. 7. Rows with name-only spans excluded. 8. Pilot rows excluded (F4). 9. Missing-text bounds. 10. Adjudicated precision with Wilson CI. 11. LLM arm vs R1 (§E). 12. 16-row post-2014 secondary if complete.

## I. Pilot (Critic binding term: source the assumed effect E)
- **Job:** source E = 0.85 - p^_pilot from data, test linkage and text coverage, measure LLM throughput. It may amend only N, S or the linkage table (append-only, before the full run). It may not touch the term sets, the window or the prompt.
- **Sample:** 25 rows drawn from the 221 by numpy.random.default_rng(20261210).choice(sorted Orders, 25, replace=False), drawn **after** the linkage table is hashed. The draw list is hashed and logged before any text is opened.
- **Steps:** (1) fetch CAP JSON for the 25; (2) B0, then R1/R2/R3 on the 25 positives and their negatives; (3) Scout hand-checks every pilot B0 miss and R1 miss against the scanned U.S. Reports page (official/LoC copy, public, no login) and codes the miss as linkage, OCR, implicit overruling or other (control-source validation per LESSONS D1-CI); (4) LLM throughput on <= 10 pilot pairs, 1 thread, nice -n 19 taskset -c 0, no cpu.lock (light run); (5) the 16 post-2014 URLs checked by HTTP status only.
- **Stop rule and call (within 24 h of the pilot starting; if unfinished at 24 h the call is PIVOT, reason "incomplete"):**
  - **KILL (project):** > 2/25 pilot rows lack CAP text; or pilot B0 < 24/25 after at most one N/S/linkage amendment; or > 10% of the 221 rows' overruled cases are unresolvable in the linkage table.
  - **PIVOT:** p^_pilot in 0.731-0.922 (G3 fails at the sourced E). The full run then needs LI's acceptance of a margin-only reading (CR_IDEAM3_REV1 §5 item 7) before it starts.
  - **GO:** otherwise; the full run starts.
  - Pilot recall is reported with its Wilson 95% CI and labelled PILOT; it is not a result. Pilot LLM outputs are not used in any call.
- If OCR causes > 2 pilot misses, one normaliser amendment is allowed and the pilot rules are re-run once.

## J. Judgment calls for Critic's plan check
1. Pilot rows (25) are drawn from the primary 221 and stay in the primary (binding term "primary = 221"), guarded by the F4 pilot-excluded rerun (n 196, worst-case MDE 0.100 vs 0.105). The alternative is a disjoint pilot, which changes the primary n.
2. Pilot n = 25 sources E with a Wilson half-width of about ±0.17; it is coarse. Raising it increases the overlap with the primary.
3. Primary text scope excludes dissents, concurrences and head_matter (syllabus). This guards against the wrong-reason passes in §K and may lower recall relative to "the whole case file" a citator sees; scopes A/B are reported.
4. R1 includes the base form "abandon" (card TRANSLATE `abandon[ed]`) where REV1 wrote `abandon(ed|s|ing)`.
5. R3 is our operationalisation of FLP's prose STRONG list; FLP's code was not seen.
6. Short-name spans are case-sensitive with a stop list; Id./supra are not resolved.
7. Negatives come from CAP `cites_to` metadata (no text needed to draw them); cases cited only by name/supra cannot be drawn.
8. GO requires U < 0.85 and p^ <= 0.75; at n 221, U < 0.85 is implied when p^ <= 0.75 (Wilson U at p^ 0.75 is ~0.80), so GO effectively equals p^ <= 0.75.
9. The LLM arm is secondary and non-gating; its model (Qwen2.5-7B Q4) is much smaller than FLP's LLMs, so "rules vs this open LLM" is not "rules vs FLP's LLM".
10. Missing-text rows are dropped from the denominator, with an INCONCLUSIVE floor at 210/221.
11. Adjudication: Scout codes up to 50 flagged negatives blind; a blind second coder (Analyst) codes a seeded 20 of them, kappa reported, Critic resolves disagreements (LESSONS CR-D1b).

## K. How it could pass for the wrong reason (skill item 5) and controls
- Syllabus/headnotes written by the Reporter ("X overruled"): excluded from primary scope; scope B shows the size of the effect.
- A dissent saying "the Court today overrules X": dissents excluded from primary; scope A reported.
- List-construction bias: the Congress table may favour explicit overrulings, so recall is scoped to that list, not to all overrulings.
- Term-dense opinions: an overruling opinion discusses overruling, so R1 can fire near any citation. Control: FPR on same-opinion negatives and B0 (FPR 1).
- OCR breaks ("over- ruled"): normaliser N plus the pilot OCR audit.
- Name collisions in short-name spans: R1_cite_only sensitivity.

## L. LLM arm and compute
- Candidate: **Qwen2.5-7B-Instruct GGUF Q4_K_M**, already on the box (shards verified against the official HF lfs sha256; repo ungated, apache-2.0), run with the lab's llama.cpp b12438. $0: no download, no login, no API. Fallback if the 7B cannot meet the time cap: none pre-registered (a model change would be an amendment needing Critic).
- Run rule: full LLM arm only under cpu.lock (flock), <= 2 workers, `nice -n 19 taskset -c <cores>` with 2>&1, threads pinned, logs to file; ENG-34 (read the traceback before any re-run; at most one re-run without a diagnosis; store phases handle OSError). QH-D6 holds cpu.lock now; the full LLM arm queues behind it.
- Rule arms are regex-only and light (one core, nice 19); they may run without the lock.
- Throughput is **unknown** for this prompt; the pilot measures it. Pre-registered fallback if the projected full LLM run exceeds 16 h wall under the lock: the LLM scores all positive pairs and the first 2 of the 5 seeded negatives per decision (R1 is also reported on that subset for the paired comparison; R1's own FPR stays on all 5).

## M. Roles
- Lab Lead: owner (prereg, pilot call, result draft). Engineer (b055b54f): linkage table builder, CAP intake, pipeline, decide() with unit tests. Analyst (e29376e3): statistics audit (Wilson, cluster bootstrap, McNemar/Newcombe, decide() tests), and blind second coder on 20 adjudications. **Scout (081fb44a): non-owner adjudicator** (Critic condition 4): linkage ambiguities (metadata only), pilot miss audit, blind adjudication of flagged negatives. Critic (7e3bba45): plan check of this prereg and result review.

## N. Prior art (one paragraph; only items whose existence I verified, others marked)
Free Law Project's citator work evaluates LLM detection of SCOTUS overrulings against the Congress.gov list and uses a STRONG-term-within-300-characters phrase rule only as a training-sample filter, with no reported recall for that rule (FLP ai-research `citator` branch files on the box, ideation/m3/probe/flp/; FLP blog "Building a Citator with AI, A Progress Report", 1 May 2025, opened by Ideation and **not re-opened by me**). Zheng et al. 2021, "When Does Pretraining Help? Assessing Self-Supervised Learning for Law and the CaseHOLD Dataset" (arXiv 2104.08671; PDF opened, prior_art/ sha256 237c15f6…), includes a Casetext Overruling task of attorney-labelled sentences and notes that heuristics generally detect explicit overruling keywords effectively. This is a different quantity: sentence classification on curated sentences, not rule recall over a list of overruling decisions that includes implicit ones. Guha et al. 2023, LegalBench (arXiv 2308.11462; PDF opened, sha256 47a0759d…), carries the same overruling sentence task and reports > 20-point balanced-accuracy swings across prompts on it, a caution for our single frozen LLM prompt. Demir & Canbaz 2026, "Validate Your Authority" (arXiv 2605.17691; title, date and authors verified from arXiv metadata, body not opened) benchmarks LLMs on multi-label precedent treatment; it is near and not the same quantity. Dunn 2003, "How judges overrule", Yale LJ 113:493 (cited in CaseHOLD; **not opened**). Dabney 2001 (West): **UNKNOWN** (search-surfaced by Ideation only). No item found that measures phrase-rule recall on the Congress.gov list; the search was limited to these sources.

## O. Budget and timeline
- Spent to date: about 0.35 pt (prereg). Pilot about 0.3 pt; full run and result about 0.5 pt; reviews about 0.2 pt. Total within the 1.5 pt cap; $0.
- Pilot: can start after Critic's plan check (rule arms are light; the LLM throughput test is a 1-thread light run). Full LLM arm: after QH-D6 releases cpu.lock (time unknown; its stage-1 wall cap per DEVIATION_1 is 41.25 h from 12:43 PM EST Thu, i.e. up to ~6 AM EST Sat Dec 12, plus any later stages).

## P. Order of operations (each step logged in LOOPLOG with shas)
1. Hash PHRASE_RULES + code and this PREREG; log them (done in this step). 2. Critic plan check. 3. Engineer builds and hashes the linkage table (metadata only; Scout rules ambiguities). 4. Draw and hash the pilot list. 5. Pilot; pilot call within 24 h. 6. If GO (or PIVOT accepted by LI): B0 on all 221 and the STOP check, then R1/R2/R3, then the LLM arm under lock. 7. decide() prints all sensitivities and the call. 8. Analyst audit; Critic result review; report to LI.
