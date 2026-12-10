# M10 display rules on human-written Bangla reviews

**Status** Hosted Colab run completed. Model fingerprints, review fingerprint, and per-review counts were verified.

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

## Hosted Colab result

The owner supplied both output files from revision `32fdcbdc9d850c2198138e93893726c7f0640c2f`. The run reproduced the pinned workbook and review fingerprints and the archived informal model fingerprints. All 5,762 always-show review counts matched the previous run. The policy totals below were independently recomputed from the uploaded paired counts.

| Rule | Shown | Hits kept | Hits hidden | Misses hidden | Hit rate when shown | Hit rate across all positions |
|---|---:|---:|---:|---:|---:|---:|
| Always show | 57,217 | 5,434 | 0 | 0 | 9.50% | 9.50% |
| Known last word | 48,528 | 5,239 | 195 | 8,494 | 10.80% | 9.16% |
| Observed context | 48,266 | 5,239 | 195 | 8,756 | 10.85% | 9.16% |

The observed-context rule displayed 15.64% fewer rows and kept 96.41% of the always-show hits. It suppressed 262 more misses than the vocabulary rule, with the same total hits retained. The fall in all-position hit rate from 9.50% to 9.16% quantifies the trade-off. These results apply to customer reviews and use exact-reference matches. Natural alternative words and the effect on real typing remain to be tested.

| Colab output | SHA-256 |
|---|---|
| [review-abstention-metrics.json](evidence/review-abstention-metrics.json) | `424f1b7f5c964833768da5b634ce6cb9628f75897afe51f25898caceb79b1fc2` |
| [review-abstention-paired-counts.json.gz](evidence/review-abstention-paired-counts.json.gz) | `4e9e01fc20723db10f8baeae8e0f3c6f4cb40690d833347f3e47c429f49e824c` |

The decompressed paired-counts JSON has SHA-256 `4ce930bb828b4e2079838e444849c7a2e7268353a2de47fcbf7082d83da0bcd0`.
