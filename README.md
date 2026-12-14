# How Often Does a Pre-Registered Phrase Rule Flag Supreme Court Overrulings? A Test on the Congress.gov Overruled-Decisions List, with One 7B Open-LLM Prompt as Comparator

Pre-registered study M3-13, paper dated 13 December 2026 (America/New_York). Public release 14 December 2026. Copyright and authorship: Zachary Marvin. Repository: [https://github.com/zacharymarvin12-cmyk/scotus-overruling-phrase-rule](https://github.com/zacharymarvin12-cmyk/scotus-overruling-phrase-rule).

**Not peer reviewed.** The text was drafted with the lab's AI agents and reviewed in-house by its AI "Critic" agent (an in-house reviewer, not an external one); the author approved this public release.

## Result

On the Congress.gov list of Supreme Court overrulings through 2014 (220 of 221 rows with Caselaw Access Project text), the pre-registered R1 phrase rule flagged the overruling in 122/220 (55.5%, 95% Wilson 48.8% to 61.9%) of majority-opinion texts, at a raw 10.0% (7.8% to 12.7%) rate on same-opinion co-cited negatives, and flagged more than the one 7B open-LLM prompt tested (36.8% at 4.4% false-positive rate). The registered call was **GO**, which means the point estimate is at most 0.75 for this implementation; it does not mean that phrase rules in general are insufficient. The 122/220 is the rate at which R1 flags a decision's text, **not a validated recall**: hit validity was audited only in a 25-row pilot (12 valid, 2 weak and 1 invalid of 15 flagged positive pairs).

## Licences

- **Code** (analysis, tests and reproduction scripts): MIT. See `LICENSE`.
- **Paper text** (`paper/`: PAPER.md, PAPER.tex, PAPER.pdf, CITATIONS.md, references.bib, fig1_recall_fpr.png and the NUMBER_* files): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `LICENSE-paper`.
- **Copyright holder and author:** Zachary Marvin.
- **Data:** third-party data keeps its own terms; they were checked on 14 December 2026 and are quoted in `NOTICE`. The 220 CAP case-text files (`repro-bundle/m3_13/full/texts/`) and the CAP metadata extract (`repro-bundle/m3_13/linkage/cap_meta_us.json`, 75 MB) are shipped: CAP data is CC0 (see NOTICE). The local-LLM answers (`llm_full_results.jsonl`) are shipped hash-pinned; re-running the LLM needs the Qwen2.5-7B-Instruct GGUF and llama.cpp b12438 and about a day of CPU, and is not part of the quick start.

## Read this first: banners inside the frozen files

`paper/PAPER.pdf`, `paper/PAPER.md` and the files under `repro-bundle/` are the reviewed, hash-locked versions and were **not edited** for this release. Their front matter and READMEs still say "INTERNAL PREPRINT DRAFT", "not for public release" and "licence TBD" or "private pre-release". Those lines are historical and are superseded by the author's approval of 14 December 2026 and by `LICENSE`, `LICENSE-paper` and `NOTICE`. They also contain the lab's internal role labels for its AI agents and lab-machine path literals (`/workspace/lab`, `/home/box`).

## What is in this package

| Path | Role |
|---|---|
| `paper/PAPER.pdf` (21 pages), `paper/PAPER.md` and the other files in `paper/` | The paper, citation list (`CITATIONS.md`), number check (`NUMBER_CHECK.md`, `NUMBER_LOCK.tsv`) and the lab's build and check scripts. |
| `repro-bundle/` | The frozen, reviewed reproducibility bundle: pre-registration, amendments, frozen code and tests, hashed inputs and outputs, `reproduce.sh`, pinned `requirements.txt`, `COLDSTART_REPORT.md`. Its own `README.md` is the detailed guide. |
| `scripts/quickstart.sh` | One command: verify checksums, create a venv, install the pinned packages, run the bundle's offline reproduction. |
| `NOTICE`, `LICENSE`, `LICENSE-paper`, `CITATION.cff`, `MANIFEST.md`, `NOT_SHIPPED.tsv`, `SHA256SUMS` | Third-party terms, licences, citation, inventory, the files left out (with hashes), and checksums of every shipped file. |

## Quick start (Linux, stock system Python 3.13; about 1 minute after the pip install)

```bash
git clone https://github.com/zacharymarvin12-cmyk/scotus-overruling-phrase-rule.git && cd scotus-overruling-phrase-rule
./scripts/quickstart.sh
```

`quickstart.sh` runs `sha256sum -c SHA256SUMS`, creates `.venv` (Debian and Ubuntu refuse a system-wide `pip install`, PEP 668), installs the exact versions in `repro-bundle/requirements.txt` with retries, and runs `repro-bundle/reproduce.sh` into `.repro-work/out`. The only network use is the pip download; it makes no calls to the data sources. Expected last lines: `REPRODUCE OK: pair_scores byte-identical, results_full.json 0 mismatches, 0 __pycache__` (that line ends with the elapsed seconds) and `quickstart exit=0`.

## Rebuilding the paper PDF

Not supported from a clone. The lab's `paper/build.sh`, `paper/make_figure.py` and `paper/check_numbers.py` read frozen files from the lab's own tree (`/workspace/lab/...`) and were left unedited because they are hash-locked. For the record: the PDF was built with pandoc 3.14 (https://github.com/jgm/pandoc/releases/tag/3.14) and tectonic 0.17.0 with a fixed `SOURCE_DATE_EPOCH`, and two lab builds were byte-identical on the lab machine. That was not re-run for this release. The shipped `paper/PAPER.pdf` is the reviewed artifact.

## Limitations

Registered GO is about this implementation only (unaudited linkage and span defects can lower recall; a wrong link or span can also create an invalid flag). The false-positive rate is the raw one: 68 of the 104 flagged negatives were adjudicated (all false positives, none a true overruling) and 36 remain uncoded. The LLM arm is one 7B Q4 model, secondary and non-gating, so "rules vs this open LLM" is not "rules vs a frontier LLM". See the paper's Limitations section.

## Citation

See `CITATION.cff`. Zachary Marvin (2026). How Often Does a Pre-Registered Phrase Rule Flag Supreme Court Overrulings? A Test on the Congress.gov Overruled-Decisions List, with One 7B Open-LLM Prompt as Comparator. https://github.com/zacharymarvin12-cmyk/scotus-overruling-phrase-rule
