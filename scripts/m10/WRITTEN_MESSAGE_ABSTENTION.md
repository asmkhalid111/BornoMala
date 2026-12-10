# M10 independently written Bangla messages

The [customer-review experiment](REVIEW_ABSTENTION.md#hosted-colab-result) found that both display rules hid many missed predictions and some correct predictions. This pilot tests whether the same trade-off holds for familiar chat situations. It uses the same verified news-plus-informal KenLM trigram with the same top-three ranking and display rules. The messages are held out of training.

## Run with an AI-authored fixture

For a quick check of the Colab pipeline, use the [AI-authored CSV fixture](written_message_ai_fixture.csv). It has one original Bangla reply for each of prompts A01–A10 and B01–B10. The `source` column records its provenance, and `W900` is a placeholder code for the fixture. The input SHA-256 is `c6bb8a62da496ff7932c8b1e0522f84d6faa799afb9740db689f2297175075e6`. Use its scores only as a pipeline check. The independent human-written pilot uses the private CSV below.

## Prepare the private CSV

1. Open [the Bangla writing prompts](BENCHMARK_WRITING_PROMPTS.md) and the [blank CSV template](written_message_template.csv).
2. Keep the headers and the writer code `W001` for the project owner's pilot. Add one original reply in `message_text` for each prompt you choose. Use the kind of Bangla you would actually type, with at least three words where natural. Use invented details and leave unused rows blank. Write the replies before viewing any model outputs. Keep old chats and AI-generated replies out of the CSV.
3. Export the completed sheet as UTF-8 CSV. Keep it private. The [collection protocol](BENCHMARK_COLLECTION.md) covers consent, approved hosted processing, and the seven-column export for later work with additional writers.

## Run and read the results

1. Open the [Colab notebook from GitHub](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_written_message_abstention.ipynb#scrollTo=written-run) on a CPU runtime. For a repeatable run, set `REVISION` to the full SHA of the version you intend to evaluate.
2. Run the code cell. Choose the private CSV when asked. The notebook screens the messages and rebuilds and verifies the archived KenLM model. It excludes blank rows, short rows, rows containing Latin letters or recognizable contact details, normalized duplicates, and exact overlaps with known corpora and earlier benchmarks. Blank observed-mode fields are accepted. Exact matching cannot establish authorship or rule out similar paraphrases.
3. Download `written-message-metrics.json` and `written-message-paired-counts.json`. The metrics record model and input fingerprints, environment, exclusions, and results. Paired counts use numeric message keys and contain no prompts, writer codes, or message text.

| Rule | When the three suggestions are shown |
|---|---|
| Always show | At every evaluated position |
| Known last word | When the last committed word is in the model vocabulary |
| Observed context | When the latest two-token history occurs in the training model, including the start marker where relevant |

Every position after the first word is eligible for scoring. A hit means the word the writer actually typed is among the top three suggestions. Compare coverage, hit rate when shown, hits across all targets, and the number of hits and misses hidden. A valid alternative word can count as an exact-match miss. This pilot measures how the rules trade off visibility and exact matches. A single writer's results describe that pilot. Later evaluation needs independently written examples from several writers, naturalness judgments, and a typing trial for keystrokes and latency.

**Status** — Runner and notebook syntax checked. CSV validation and filtering were exercised with controlled inputs. The hosted Colab run and message corpus are pending.
