# M10 everyday Bangla pilot

**Status** Prepared for a hosted Colab CPU run.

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
