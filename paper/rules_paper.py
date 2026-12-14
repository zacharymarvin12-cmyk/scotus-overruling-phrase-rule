"""Explicit mapping rules for tokens in PAPER.md that are not distinctive or are structural.

Each rule = (sentence regex, token or None, source name, anchor regex found in that source at run time, note).
The first matching rule wins. A rule never hard-codes a line number; the line is resolved from the anchor.
Sources prefixed '@' are internal to the paper (dates of writing, structural counts) and carry no study value.
"""
import re
def R(sent_rx, tok, src, anchor, note):
    return (re.compile(sent_rx), tok, src, re.compile(anchor), note)

RULES = [
    R(r"Copyright", "2026", "@PAPER.md", "", "copyright year = year of writing (13 Dec 2026)"),
    R(r"[Rr]ow 46", "46", "RESULTS.md", r"[Rr]ow 46 has no text", "row 46 (United States v. Dixon) has no CAP text"),
    R(r"\b16 (later|texts)", "16", "PREREG_M3_13.md", r"16 rows 2015-2026", "16 rows 2015-2026 (secondary set)"),
    R(r"Up to 5 are drawn", "5", "PREREG_M3_13.md", r"draw 5 by numpy", "up to 5 negatives per decision"),
    R(r"Analyst second-codes 20", "20", "AMENDMENTS.md", r"Analyst codes a seeded 20", "Analyst second-codes a seeded 20 (AM6)"),
    R(r"near 1 and FPR is 1", "1", "PHRASE_RULES_M3_13.md", r"Expected recall near 1 and FPR = 1", "B0 expectation"),
    R(r"600 characters", "600", "PHRASE_RULES_M3_13.md", r"\+/-600 characters", "LLM passage window"),
    R(r"4-bit", "4", "PHRASE_RULES_M3_13.md", r"Q4_K_M", "Q4_K_M quantisation"),
    R(r"apache", "2.0", "PHRASE_RULES_M3_13.md", r"apache-2\.0", "model card licence tag"),
    R(r"method 10|method-10|Newcombe-10|Newcombe method", "10", "RESULTS.md", r"Newcombe method 10", "Newcombe method 10"),
    R(r"Wilson|bootstrap|interval|CI\b|Newcombe|Unpooled|Cluster|intervals", "95%", "RESULTS.md", r"All CIs are 95%", "all intervals are 95%"),
    R(r"25-row pilot|25 pilot rows|the 25 pilot", "25", "PREREG_M3_13.md", r"25 rows drawn from the 221", "25 pilot rows"),
    R(r"blind second code on 8", "8", "RESULTS.md", r"Scout vs Analyst on the 8 blind", "Analyst blind second code on 8 negatives"),
    R(r"through 2014|post-2014|up to 2014|1938 to 2014", "2014", "PREREG_M3_13.md", r"through 2014|overruling year <= 2014", "population ends with overruling year 2014"),
    R(r"row 36", "36", "RESULTS.md", r"Row 36 \(Agostini v\. Felton", "row 36 is exposed"),
]

RULES += [
    R(r"10 to 13 December 2026|10 December 2026", "10", "PREREG_M3_13.md", r"2026-12-10", "PREREG written Thu 2026-12-10"),
    R(r"13 December 2026|10 to 13 December 2026", "13", "results_full.json", r'"generated": "2026-12-13', "run/scoring date 2026-12-13 (results_full.json generated)"),
    R(r"December 2026", "2026", "results_full.json", r'"generated": "2026-12-1', "year of the run (results_full.json generated 2026-12-13)"),
    R(r"22 September 2026", "22", "PREREG_M3_13.md", r"2026-09-22", "Wayback copy of 2026-09-22"),
    R(r"22 September 2026", "2026", "PREREG_M3_13.md", r"2026-09-22", "Wayback copy of 2026-09-22"),
    R(r"LLM resource guard \(1 thread", "1", "AMENDMENTS.md", r"\*\*1 thread\*\*", "AM5: 1 thread"),
    R(r"LLM resource guard \(1 thread", "19", "AMENDMENTS.md", r"nice -n 19", "AM5: nice 19"),
    R(r"All 18 +flags among the 124", "18", "RESULTS.md", r"0 true of 18 flags|18 flags", "all 18 R1 flags in pilot negatives adjudicated false"),
    R(r"Leeds & Catlin No\. 2", "2", "RESULTS.md", r"Leeds & Catlin No\. 2", "Leeds & Catlin No. 2 (213 U.S. 325)"),
    R(r"50-identifier|covering 50", "50", "RESULTS.md", r"covers 50 of 86", "registered 50-id draw covers 50 of the 86 unadjudicated flags"),
    R(r"check on 2 unfinished", "2", "AMENDMENTS.md", r"checked on 2 not-yet-done items", "AM9 identity check on 2 items"),
    R(r"covers 2 of the 63|covers 2 of them", "2", "RESULTS.md", r"identity check covers only 2 of the 63", "identity check covers 2 of 63"),
    R(r"6 of the 16 pilot pair-misses", "6", "PILOT_M3_13.md", r"6 of 16 misses are anaphoric", "6 of 16 pilot pair misses anaphoric"),
    R(r"6 of the 16 pilot pair-misses", "16", "PILOT_M3_13.md", r"6 of 16 misses are anaphoric", "6 of 16 pilot pair misses anaphoric"),
    R(r"16-row secondary", "16", "PREREG_M3_13.md", r"16 rows 2015-2026", "post-2014 16-row secondary"),
    R(r"first 16 hex", "16", "@PAPER.md", "", "length of the digest prefix shown (layout choice)"),
    R(r"more than 10% unresolved", "10%", "AMENDMENTS.md", r"> 0\.10 \(> 27 components\)", "AM8.1 unresolved-components KILL line"),
]

RULES += [
    R(r"passed at 30/30 fresh rows", "30", "SCOUT_REAUDIT_SUMMARY.md", r"30/30 rows correct; 62/62 lines CORRECT", "gated FRESH30: 30/30 rows"),
    R(r"passed at 30/30 fresh rows", "62", "SCOUT_REAUDIT_SUMMARY.md", r"30/30 rows correct; 62/62 lines CORRECT", "gated FRESH30: 62/62 lines"),
    R(r"Including the ungated re-checks", "106", "SCOUT_REAUDIT_SUMMARY.md", r"106 lines, 46 rows", "106 lines in 46 rows"),
    R(r"Including the ungated re-checks", "46", "SCOUT_REAUDIT_SUMMARY.md", r"106 lines, 46 rows", "106 lines in 46 rows"),
    R(r"Including the ungated re-checks", "103", "SCOUT_REAUDIT_SUMMARY.md", r"CORRECT 103 \| CORRECT_AMONG_CANDIDATES 3", "103 CORRECT"),
    R(r"Including the ungated re-checks", "3", "SCOUT_REAUDIT_SUMMARY.md", r"CORRECT 103 \| CORRECT_AMONG_CANDIDATES 3", "3 CORRECT_AMONG_CANDIDATES (Coffey, Barnsdall, Prewitt)"),
    R(r"Including the ungated re-checks", "0", "SCOUT_REAUDIT_SUMMARY.md", r"WRONG 0", "0 WRONG"),
    R(r"Including the ungated re-checks", "15", "SCOUT_REAUDIT_SUMMARY.md", r"CHANGED rows \(15 rows", "15 changed rows"),
]

RULES += [
    R(r"11/25 = 0\.44 \(Wilson", "0.629", "PILOT_M3_13.md", r"0\.267-0\.629", "pilot Scout-validated 11/25 Wilson upper bound"),
    R(r"Scout coded each of the 50", "50", "H10_FULL_NEG_ADJUDICATION.md", r"adjudication of the 50 seeded R1-flagged negatives", "H10 sample size 50"),
    R(r"after +\) \| 104 \| 68", "0.066", "H10_FULL_NEG_ADJUDICATION.md", r"Lower 68/1035 = 6\.6%", "H10 lower bound 6.6% (as a proportion)"),
    R(r"after +\) \| 104 \| 68", "0.048", "H10_FULL_NEG_ADJUDICATION.md", r"cluster bootstrap 95% 4\.8%-8\.4%", "H10 lower-bound bootstrap CI 4.8% (as a proportion)"),
    R(r"after +\) \| 104 \| 68", "0.084", "H10_FULL_NEG_ADJUDICATION.md", r"cluster bootstrap 95% 4\.8%-8\.4%", "H10 lower-bound bootstrap CI 8.4% (as a proportion)"),
    R(r"mechanically 1\.0", "1.0", "H10_J11_SECOND_CODING.md", r"PABAK = 2\*p_o - 1 = 1\.00", "descriptive AC1 and PABAK = 1.00"),
    R(r"36 flagged negatives are still uncoded|remaining 36 flags|36 R1 flags", "36", "H10_J11_SECOND_CODING.md", r"36 of the 86 unadjudicated flagged negatives remain uncoded", "36 flagged negatives still uncoded"),
    R(r"pilot item 14, Ball", "14", "PILOT_M3_13.md", r"\*\*1 HIT_INVALID\*\* \(item 14, Ball", "pilot item 14 (Ball) is the invalid hit"),
    R(r"33 of the 50 coded negatives", "33", "@check_numbers.py", "", "count of exposure rows in H10_FULL_NEG_ADJUDICATION.tsv, recomputed by check_numbers.py (33)"),
    R(r"33 of the 50 coded negatives", "50", "H10_FULL_NEG_ADJUDICATION.md", r"50/50 FALSE_POSITIVE", "H10 sample size 50"),
    R(r"choice of the 20 is a documented rule", "20", "H10_J11_SECOND_CODING.md", r"20 seeded H10 negatives", "J11 seeded 20"),
    R(r"coded table \(50 rows\)", "50", "H10_FULL_NEG_ADJUDICATION.md", r"\(50 rows, 21 columns\)", "H10 table rows"),
    R(r"Coder B codes \(20 rows\)", "20", "H10_J11_SECOND_CODING.md", r"20 seeded H10 negatives", "J11 Coder B table rows"),
    R(r"Version 1 of this paper|version 1 of this paper|Version 1 is|version 1\b", "1", "@PAPER.md", "", "paper version label (version 1 = PAPER_v1_31ccd743)"),
    R(r"\(line 21\)", "21", "PREREG_M3_13.md", r"\*\*H:\*\* decision-level R1 recall.*phrase rules insufficient", "[line] PREREG line number of the H gloss"),
    R(r"\(line 45\)", "45", "PREREG_M3_13.md", r"\*\*GO\*\* \(H supported: rules insufficient\)", "[line] PREREG line number of the GO label"),
]

RULES += [
    R(r"exited 0 in 68\.7 s", "68.7", "COLDSTART_REPORT.md", r"wall time \(copy \+ checks \+ run\) \| 68\.7 s", "cold-start wall time"),
]
