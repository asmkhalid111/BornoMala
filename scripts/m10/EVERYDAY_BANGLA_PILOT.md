# M10 everyday Bangla pilot

**Status** Hosted Colab run completed. Model fingerprints, benchmark hash, and paired counts were checked against the archived evidence.

## What this run measures

Compare the archived news-only and news-plus-informal KenLM trigrams on a small set of original, AI-authored Bangla messages. The evaluation contains 40 messages and 286 next-word targets. Two messages cover each of the 20 situations in the [writing prompts](BENCHMARK_WRITING_PROMPTS.md). The eight development messages include the owner's discussion example extended into a complete sentence. Development messages are excluded from evaluation metrics. This pilot reflects the prompts and authorship of these examples. Independently written messages are still needed to measure real conversational performance.

The notebook recreates the archived training sets and checks the training-text and ARPA hashes, token totals, and vocabulary sizes before scoring. The evaluator checks for exact normalized message overlap with the reconstructed training sets, frozen dialogue, news diagnostic, and earlier authored probes. Similar phrasing can remain. The script records the benchmark SHA-256 and the checked-out Git revision.

A top-three hit means the reference next word appears among the model's first three suggestions. Each message supplies the true prior words, and scoring starts after the first word. Report exact hit counts, missing vocabulary counts, and hit rates for targets both models know. Use the separately exported suggestions to review natural alternatives. The script selects a midpoint from every fourth evaluation message and keeps the discussion example separate. The naturalness review still needs a Bangla reader's judgments.

## Run in Colab

Open the [CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_everyday_comparison.ipynb). Use a CPU runtime and run the code cell. The cell prints the full branch revision and file paths. For a repeatable run, set the revision in the code cell to the desired full commit SHA. The experiment downloads the pinned corpora and builds KenLM in the Colab runtime.

Download the three output files from the folder printed in Colab.

| File | Contents |
|---|---|
| `everyday-metrics.json` | Runtime, training fingerprints, benchmark hash, and aggregate metrics |
| `everyday-paired-counts.json` | Per-message counts for both models |
| `everyday-suggestion-review.json` | The development example and ten generated evaluation examples for manual review |

Record the run in the [research log](RESEARCH_LOG.md) after checking the outputs. This stage measures prediction from text. Windows keystroke savings and latency require the separate [typing trial](WINDOWS_TYPING_TRIAL.md).

## Hosted Colab result

The owner supplied the three output files on 2026-12-10 (Asia/Dhaka). The notebook ran at revision `ba26ff456bb0093efd89c18d4731e09bff744f7b` on Colab CPU with Python 3.13.18 and Ubuntu 24.04. Setup took 118.24 seconds. The comparison script took 22.717 seconds. Both training-text and ARPA fingerprints, token counts, and vocabulary sizes match the archived dialogue experiment. The everyday benchmark hash matches the fixture at the recorded revision.

| Measure | News only | News + informal |
|---|---:|---:|
| Top-three matches | 14 / 286 (4.90%) | 18 / 286 (6.29%) |
| Top-three matches on targets in both vocabularies | 14 / 217 (6.45%) | 18 / 217 (8.29%) |
| Reference word missing from the vocabulary | 64 / 286 (22.38%) | 63 / 286 (22.03%) |

The informal model gained four top-three matches, or 1.40 percentage points. It led in four messages, the news model led in one, and 35 tied. All four net extra hits came from targets in both vocabularies. That puts ranking ahead of vocabulary expansion as a question to test on this example set, although missing vocabulary still affected about 22% of targets for each model.

Both models matched the reference on one of the ten exported review positions. Both put `না` first after `আজ আর বের হতে পারব`. The models often offered generic continuations such as `ও` and `করে`, and neither returned the reference `একটা` on the development example. These examples illustrate particular failures. A formal naturalness review remains pending.

The small AI-authored pilot provides a diagnostic comparison. Repeat any promising change on independently authored conversational text. For the next comparison, report the fraction of contexts where suggestions are shown together with the hit rate among shown contexts and the number of correct suggestions lost when suppressing weak predictions.

| Colab output | SHA-256 |
|---|---|
| [everyday-metrics.json](evidence/everyday-metrics.json) | `25f1570f057bc5f257bd261e2fbbaca10582b9559b8befa31b3378c073863028` |
| [everyday-paired-counts.json](evidence/everyday-paired-counts.json) | `bc8e0dd7107bffba2a336790094d3f44f557661d85e180dd13ec290d2cdad08a` |
| [everyday-suggestion-review.json](evidence/everyday-suggestion-review.json) | `d271f1f2939c348eff4b24c9f4f069d59a49351db40ea94586e4856e215fed74` |
