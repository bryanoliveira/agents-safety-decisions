# What the literature settles, contests and only argues about safety-facing agent decisions

This repository contains the complete reproduction package for the paper. It
includes the pipeline, evidence tables, paper source, generators, verifier, and
supporting data.

The authors' work uses the MIT License. See
`THIRD-PARTY-LICENSES.md` for the terms that apply to third-party content.

## Find decisions, options, and references

The paper uses labels `S1` through `S16` for its selected decisions. The
generated file `paper/aiwild/latex/decision-labels.tex` maps each label to its
`D-####` decision identifier. In the current map, `S9` maps to `D-0501`.

Run the lookup with the mapped decision identifier:

```bash
python3 decision_lookup.py D-0501
```

The command prints every option row for the decision. It also prints the title,
date, DOI, and retrieval source for each supporting work.

The paper merges the option rows that give the same answer and shows only the
leading options. Use this command to inspect all rows, as synthesized, and their
supporting references. Counts show corpus prevalence, not option
efficacy or testing. One work can support multiple option rows.

## Reproduce the paper

The repository tracks `data/`, so a complete clone needs no separate data
download. Run these commands from the repository root:

```bash
export SURVEY_STORE=$PWD/data
python3 search/facts.py --check                     # every shipped fact recomputed from data/
cd paper/aiwild/latex && bash build.sh && cd -
python3 search/verify_paper.py paper/aiwild/latex/main.tex
```

The first check recomputes every number that the paper can quote. The last check
verifies each number in the built PDF by its identifier.

The paper links this repository: https://github.com/bryanoliveira/agents-safety-decisions

---

## What this package contains

A file, fact, or store record is included when this paper's reproduction path
reads it.

The contents are derived, not curated: every fact, decision, cited work and
quotation the manuscript references through its LaTeX macros, the store records
and repository files that each referenced fact's declared `source` resolves to,
and the machinery that turns those inputs into the printed numbers.

`search/*.py` ships whole. `python3 search/facts.py --check F-xxx` builds the
  entire fact table before it compares one entry, so all of it is load-bearing
for a single fact check, and process fact F-714 counts these scripts.

## The data folder

Git tracks the complete `data/` folder. It holds the retrieval records,
screening rows, taxonomy, synthesis nodes, Stage 8 reading records, and targeted
census records that the paper's facts read.

The shipped layout is:

```
<this repository>/
  data/
    anchor-gap/
    broad-manifest.jsonl
    screening5/
    dedup5/
    taxonomy5/
    synthesis-nodes5/
    deep-dives/
    ...
```

Every script resolves the store through the `SURVEY_STORE` environment variable.
In this package, always set it to the `data/` folder above and nothing else needs
configuring:

```bash
export SURVEY_STORE=$PWD/data
```

Treat the shipped `data/` directory as a frozen evidence store. Stage scripts
write their outputs into `$SURVEY_STORE` in place. Before a deliberate stage
rerun, copy `data/` and set `SURVEY_STORE` to the copy.

The frozen `data/anchor-gap/manifest.jsonl` contains 8,192 records. The filter
script alone regenerates only the 8,187 records that survived its filters. The
other five records were restored after the `norm_title` fix. This repair exists
in the frozen artifact, not in `filter_anchor_gap.py`. Therefore a rerun of that
stage cannot reproduce fact F-008 from the script alone.

## What you need

| Requirement | Needed for | Optional? |
|---|---|---|
| Python 3.11+ (standard library only) | every stage, the fact table, the verifier | no |
| LaTeX with `pdflatex`, `bibtex`, `pdftotext`, `pdfinfo` | building and verifying the paper | no |
| A vLLM endpoint serving `Qwen/Qwen3.8-27B-FP8` | re-running the model stages (screening, taxonomy, synthesis) | yes — the outputs of these stages ship in `data/` |
| An embedding endpoint (Ollama-compatible) | `cluster_semantic.py` | yes — same reason |
| Shell access to the vLLM serving host (`SCREEN_LOG_HOST`, `SCREEN_CONTAINER`) | `kv_budget.py` reading the engine's KV-capacity line before a model stage rerun | yes — without it the script uses `/metrics` and labels the figure an upper bound; the concurrencies used and measured are in `evidence/concurrency-calibration.md` |
| An OpenAlex API key in `OPENALEX_KEY` | re-running retrieval | yes — the retrieved records ship |

The model stages ran on a single workstation-class node with unified memory. The
shipped outputs let you skip all of it.

## The pipeline

```mermaid
flowchart TD
  A["<b>1. Retrieval</b><br/>one OpenAlex query<br/><i>search/results/, data/anchor-gap/</i>"] --> B["<b>2. Deduplication</b><br/>to distinct works<br/><i>data/dedup5/</i>"]
  B --> G["<b>3. Abstract screening</b><br/>admission by protocol<br/><i>data/screening5/rows.jsonl</i>"]
  G --> I["<b>4. Taxonomy induction</b><br/>themes and decisions<br/><i>data/taxonomy5/</i>"]
  I --> J["<b>5. Decision synthesis</b><br/>one record per decision node<br/><i>data/synthesis-nodes5/nodes.jsonl</i>"]
  I --> K["<b>6. Full-text deep dives</b><br/>sampled readings, sealed comparison<br/><i>data/deep-dives/</i>"]
  I --> C["<b>7. Targeted census</b><br/>question-driven full-text reads<br/><i>data/deep-dives/targeted/aiwild/</i>"]
  J --> L["<b>8. Fact table</b><br/>every number recomputable by one command<br/><i>evidence/facts.json</i>"]
  K --> L
  C --> L
  L --> M["<b>9. The paper</b><br/><i>paper/aiwild/latex/main.pdf</i>"]
  M --> N["<b>10. Verifier</b><br/>every number traced to a fact<br/><i>search/verify_paper.py</i>"]
```

### The stages, in method order

Set the environment first. `$LLM_ENDPOINT` is a vLLM server speaking the OpenAI
API; `$EMBED_ENDPOINT` is an Ollama-compatible embedding server.

```bash
export SURVEY_STORE=$PWD/data
export SCREEN_BASE=$LLM_ENDPOINT          # e.g. http://localhost:8000
export SCREEN_MANIFEST=$SURVEY_STORE/broad-manifest.jsonl
export SCREEN_OUT=$SURVEY_STORE/screening5
export EMBED_URL=$EMBED_ENDPOINT/api/embed
export OPENALEX_KEY=...                   # only for the retrieval stages
```

Stages 1, 1a and 2 query the live OpenAlex index. They cannot recreate the
historical responses, because the index changes. Skip them and use the shipped
merged corpus and anchor-gap pages. Stage 3 also does not recreate the exact
frozen manifest, as [The data folder](#the-data-folder) explains.

| # | Stage | Command | Writes |
|---|---|---|---|
| 1 | Download batches of the one population | `python3 search/run_facets.py` | `search/results/T1-*.json` |
| 1a | Completeness check | `python3 search/verify_complete.py` | `search/results/_summary-*.json` |
| 1b | Merge the 42-row batch | `python3 search/merge_corpus.py` | `search/results/_corpus-*.json.gz` |
| 1c | Fetch remaining unmatched anchor records | `python3 search/fetch_anchor_gap.py count`, then `fetch` | `data/anchor-gap/pages/` |
| 1d | Filter that sweep | `python3 search/filter_anchor_gap.py` | `data/anchor-gap/manifest.jsonl`, `funnel.json` |
| 1e | Assemble the retrieved manifest | `python3 search/build_broad_manifest.py` | `data/broad-manifest.jsonl` |
| 2 | Deduplication | `python3 search/dedup_corpus.py --write` | `data/dedup5/` |
| 3 | Abstract screening | with `SCREEN_MANIFEST` and `SCREEN_OUT` set above: `python3 search/abstract_screening.py calibrate --n 60`, then `run --concurrency N` | `data/screening5/rows.jsonl` |
| 4 | Taxonomy induction | `python3 search/build_taxonomy.py map`, then `canon`, `parent`, `consolidate`, `report` | `data/taxonomy5/` |
| 4a | Depth and granularity | `python3 search/regroup_by_mass.py plan\|apply`; `python3 search/split_umbrella.py propose\|verdict\|apply\|report` | `data/taxonomy5/` |
| 5 | Decision synthesis | `python3 search/synthesize_nodes.py run --concurrency N`, then `report` | `data/synthesis-nodes5/` |
| 6 | Deep-dive sampling | `python3 search/sample_deep_dives.py plan\|sample\|fetch` | `data/deep-dives/sample.json`, `fetch-status.json` |
| 6a | Reading agreement report | `python3 search/stage8_report.py --json` | stdout |
| 7 | Targeted census pools | `python3 search/aiwild_targeted.py` | `data/deep-dives/targeted/aiwild/manifests/` |
| 7a | Census report | `python3 search/aiwild_report.py` | `data/deep-dives/targeted/aiwild/report.md` |
| 8 | The fact table | `python3 search/facts.py --write` (or `--check`) | `evidence/facts.json`, `evidence/decisions.json` |
| 9 | The paper | `cd paper/aiwild/latex && bash build.sh` | `main.pdf` |
| 10 | The gate | `python3 search/verify_paper.py paper/aiwild/latex/main.tex` | stdout, exit 1 on any failure |

Concurrency for the model stages is derived, not guessed:
`python3 search/kv_budget.py <max_tokens>` reads the server's KV capacity and
reports the concurrency that fits.

The reading stages are not scripts. Stage 6 ran under the protocol in
`evidence/stage8-reading-protocol.md`, with the sampling rule fixed beforehand in
`evidence/stage8-sampling-rule.md`. Stage 7, this paper's targeted census, ran
under `evidence/aiwild-census-protocol.md`, which extends that protocol with the
question pools. In both, the reading records, the sealed abstract-level
extractions and the comparison records ship, so the agreement and census figures
re-derive exactly.

### Decoding configuration

Every model stage sends exactly this, plus its own `max_tokens` and a
`response_format` of `{"type": "json_schema", ...}`:

```json
{"chat_template_kwargs": {"enable_thinking": false},
 "temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0}
```

Model `Qwen/Qwen3.8-27B-FP8`, served by vLLM, `max_model_len` 16384, one record
per screening request in a clean context, grammar-constrained JSON output. The
configuration of record is in `pipeline/generation-config.md`.

## What reproduces exactly, and what reproduces in distribution

**Exactly, byte for byte, from the shipped `data/`:**

- `python3 search/facts.py --check` — every fact in the shipped evidence table.
- The paper's generated files: `facts.tex`, `decisions.tex`, `decision-map.tex`,
  `decision-labels.tex`, `census-table.tex`, `safety-decisions.tex`,
  `facets.tex`, `figs/*.tex`, `references.bib`, `foundations.bib`.
  `bash build.sh --check` fails if any of them differs from a fresh generation, and
  the verifier reports that as `STALE`.
- `python3 search/verify_paper.py` — the same verdict on the same PDF.
- Deduplication, the mechanical filters and every counting stage: pure functions
  over the records.

**In distribution, not byte for byte:**

- Every model stage — screening, taxonomy induction, decision synthesis. They are
  sampled at temperature 0.7 (the configuration the model's provider recommends
  for non-thinking mode). Re-running them produces a different but statistically
  comparable corpus. Counts move a little; the structure should not.
- The full-text reading stages, including the census. The readers are commercial
  models and are nondeterministic. These stages are *auditable* rather than
  re-runnable: every sampled text, reading record and comparison record is kept.

**Not reproducible at all:**

- Retrieval against the live OpenAlex index. The index grows, so a query run today
  returns more than the same query returned on 2026-08-27. The retrieved records
  ship for exactly this reason: `search/results/_corpus-2026-08-27.json.gz` holds
  the merged corpus and `data/anchor-gap/pages/` the anchor population's response
  pages. Pin the same publication window (`2017-01-01` to `2026-08-01`) when
  comparing.

## How a number in the paper is traced

No number is typed into the manuscript. The prose can only quote a fact by its
identifier, through a LaTeX macro:

```
\fact{F-120}        ->  the value of fact F-120, at the precision the fact carries
\decision{D-0421}   ->  that decision's question text, from the store
\citeat{D-0421}{W…} ->  a work cited at a decision it is actually placed at
\citeread{W…}       ->  a work cited from a full-text reading
\citefound{key}     ->  a foundational work cited in the framing sections
```

So to trace any number:

1. Find its `\fact{F-xxx}` in `paper/aiwild/latex/sections/*.tex`.
2. Look the id up in `evidence/facts.json`. Each entry carries its `claim`,
   `value`, `denominator`, `unit`, `source` (a store path), `derivation` (how the
   value is computed from that source), `recompute` (the exact command),
   `accounting_unit` and `license`.
3. Run the `recompute` command, e.g. `python3 search/facts.py --check F-120`.

`python3 search/facts.py --list` prints every fact with its accounting unit and
claim.

## Decision and supporting-work lookup

The paper uses `D-####` identifiers for decisions and `W##########` identifiers
for works. Use the packaged lookup command for either type:

```bash
python3 decision_lookup.py D-0501
python3 decision_lookup.py W4401043616
```

`evidence/decisions.json` is a summary index for all 1,141 decisions. Each entry
has the question, status, decision-level counts, and up to five leading options.
It does not contain the complete option list or the supporting-work identifiers.
Where merging same-answer option rows changes a decision, the entry also has a
`merged` field with the same four values after the merge. The paper reports the
merged values. `data/corrections/v1/option-merge/` holds the judged groups.

`data/synthesis-nodes5/nodes.jsonl` contains the complete synthesis node records.
Each `fields.option` row has an option label and its supporting `work_ids`. The
lookup command joins a `D-####` entry to this file by its theme and question.

`data/broad-manifest.jsonl` maps each supporting `W##########` identifier to its
title, date, DOI, and retrieval source. The lookup command prints this metadata.
An option-row count measures corpus prevalence. It does not show comparative
efficacy, and one work can support more than one option row.

The package ships all decision records because the fact checker reads them as one
table. The paper analyzes the safety-facing subset identified in its appendix.

Two rules in the fact table are worth knowing when reading it. `accounting_unit`
records which stage a count belongs to, and a statement that combines two units
with a derivation cue ("of which", "out of", a ratio) is a verifier failure — the
units are different populations. `license` records the reading depth behind the
value, so a claim resting on abstract-level extraction cannot be phrased as a
measured result; the verifier fails that too.

## What is in this repository

| Path | What it is | Why it ships |
|---|---|---|
| `search/*.py` | the pipeline and support scripts | runs the stages; `facts.py --check` needs all of them, and process fact F-714 counts them |
| `search/search-plan-v3.md` | the anchor clause and the facet rows | the instrument of record — `run_facets.py` and `make_facets.py` both read it |
| `search/abstract-screening-plan.md` and `search/third-screening-BRIEF.md` | the admission protocol and screener system message | records the rule and supplies the exact fenced prompt `abstract_screening.py` reads |
| `search/measurements/` | the retrieval count instrument | the measured facet counts and their provenance |
| `search/results/` | the merged corpus, the completeness record and their README | not re-fetchable; `make_bib.py` resolves cited works against the corpus and the fact table reads the completeness record |
| `evidence/facts.json` | the fact table | the only numbers the paper may quote |
| `evidence/decisions.json` | summary index for 1,141 decisions | maps each `D-####` identifier to its question, status, counts, and up to five leading options |
| `data/synthesis-nodes5/nodes.jsonl` | complete synthesis node records | provides every option row and its supporting `W##########` identifiers |
| `data/broad-manifest.jsonl` | work metadata | maps supporting work identifiers to titles, dates, DOIs, and retrieval sources |
| `decision_lookup.py` | decision and work lookup | joins the three records for one identifier |
| `evidence/read-quotes.json` | declared full-text quotations | the one evidence file the paper writer edits |
| `evidence/aiwild-census-protocol.md` | this paper's census protocol | defines the question pools and what each census record's fields mean |
| `evidence/stage8-reading-protocol.md`, `evidence/stage8-sampling-rule.md`, `evidence/stage8-unreachable.md` | the reading protocol the census extends, the sampling rule fixed beforehand, and the works the fetch could not reach | the records do not read without them |
| `evidence/stage5-deduplication.md`, `evidence/stage6-taxonomy.md`, `evidence/screening5-reject-audit.md`, `evidence/concurrency-calibration.md` | stage records and audits | the methodology behind the tables |
| `evidence/process-record.json` | the counts behind the process facts | `facts.py` reads the filed process counts from it |
| `pipeline/generation-config.md` | the decoding configuration of record | supplies two facts the paper quotes and documents the call-site settings |
| `paper/aiwild/latex/` | the manuscript source and its generators | the paper itself |
| `latex/neurips_2026.sty` | the venue style file | `build.sh` copies it into the LaTeX directory |
| `LICENSE`, `THIRD-PARTY-LICENSES.md` | the terms | MIT for everything the authors wrote or generated; the second file lists the third-party content (OpenAlex records, abstracts, quotations, the style file, model outputs) and its terms |

`evidence/README.md` indexes the evidence directory file by file.

The sampled works' publisher PDFs and text extracts require separate access.
Use the open-access locations in `data/deep-dives/sample.json` and the census
manifests to retrieve a source when checking a quotation.
