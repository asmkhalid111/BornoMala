# M10 display rules on human-written Bangla reviews

**Status** Prepared for a hosted Colab CPU run.

## Evaluation

Test whether the two lighter suggestion display rules retain their benefits on naturally written Bangla. Use the same frozen subset of 5,762 Bengali-script reviews and 57,217 next-word targets from the [archived review comparison](REVIEW_COMPARISON.md#hosted-colab-result). EComReviews-BD was collected from Daraz Bangladesh. The [pinned Zenodo record](https://zenodo.org/records/22733565) provides the original workbook and provenance. The [dataset audit](ECOMREVIEWS_AUDIT.md) documents the language, contact-pattern, and training-overlap screens. These reviews provide a distinct domain from the AI-authored pilot. Independently written personal messages and manual judgments of natural continuations remain pending.

The run checks the frozen review fingerprint, confirms zero exact normalized overlap with the rebuilt informal model training rows, and verifies the model's training and ARPA fingerprints. It uses the news-plus-informal model and requires the always-show results to reproduce the archived 5,434 hits and the previous counts for every review.

| Rule | Show suggestions when |
|---|---|
| Always show | A position is eligible for scoring |
| Known last word | The most recent word is in the model vocabulary |
| Observed context | The full context or the last word has an explicit ordinary-word continuation in the model |

For each rule, record coverage, hits among shown positions, hits across all positions, and exact-reference hits and misses hidden. Suppressed exact-reference misses can include other natural continuations. Compare the extra misses hidden by the observed-context rule with any additional hits lost relative to the vocabulary rule.

## Run in Colab

Open the [CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_review_abstention.ipynb), select CPU, and run the code cell. The cell prints the full Git revision. Set `REVISION` to the exact commit SHA when replaying a run. After completion, download the two files from the printed directory.

| File | Contents |
|---|---|
| `review-abstention-metrics.json` | Model fingerprints, benchmark fingerprint, environment, and policy totals |
| `review-abstention-paired-counts.json.gz` | Numeric results for each review and policy |

The workbook and normalized text stay in the temporary Colab runtime. Use the [writing prompts](BENCHMARK_WRITING_PROMPTS.md) and [collection setup](BENCHMARK_COLLECTION.md) for the independent everyday-message benchmark.
