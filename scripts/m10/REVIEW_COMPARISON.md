# M10 KenLM customer-review comparison

**Status:** Hosted Colab run completed and the paired analysis was independently verified.

## Question and fixed inputs

Does the informal-training gain on translated dialogue carry over to naturally written Bengali-script customer reviews?

Rebuild the two KenLM models from the [archived dialogue comparison](DIALOGUE_COMPARISON.md) using the same corpus versions, training sampler, KenLM revision and options. The notebook requires both the training-text and ARPA SHA-256 hashes to match the archived checkpoint before scoring. This rule keeps the comparison about generalization of the same models. It also means a future environment that produces a different ARPA file will stop before scoring.

Use all **5,762 Bengali-script reviews** and **57,217 next-word targets** recorded in the [EComReviews-BD audit](ECOMREVIEWS_AUDIT.md). Recreate the audited review group from the original workbook, check its checksum, exclude exact matches against the previous candidate training pools, and require the same review fingerprint. The mixed-script reviews remain available for a separately reviewed evaluation.

## Scoring and interpretation

Give each model the true preceding words within a review. The first word is not scored. The primary outcome is top-three hit rate on identical targets. Report the difference in percentage points with a paired percentile 95% interval from 2,000 draws resampling whole reviews (seed 257). Report the out-of-vocabulary counts and the hit rate on targets known by both models. The analysis is token-weighted and clusters by review. Dependence between different reviews by the same writer or about the same product is not modeled.

A gain with an interval above zero supports transfer to this review benchmark. Results speak to offline prediction in the product-review domain. Everyday personal messages, mixed Bangla–English, typing speed, and Windows latency remain separate evaluations.

## Run and record

Use the [CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_review_comparison.ipynb). Download `review-comparison-metrics.json` and `review-paired-counts.json.gz` from the printed output folder. The paired file stores counts per review ID without review text. The aggregate file includes the runtime, timings, revisions, and recorded fingerprints.

## Hosted Colab result

The owner completed the CPU run at [`bc1e878`](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/bc1e878b26642412d7928fc0d79510c03a1ae666/scripts/m10/colab_kenlm_review_comparison.ipynb). Both training-text and ARPA checksums matched the previous dialogue experiment. The workbook and evaluation-set fingerprints matched the archived audit. The two training sets contained 71,999 and 72,000 tokens.

| Test | News only | News plus informal | Change |
|---|---:|---:|---:|
| Bengali-script customer reviews | 3,297 / 57,217 (5.76%) | 5,434 / 57,217 (9.50%) | +3.73 percentage points |
| Targets known to both models | 3,297 / 43,445 (7.59%) | 5,399 / 43,445 (12.43%) | +4.84 percentage points |

The informal model recorded 2,137 additional hits. The paired percentile 95% interval for the primary difference was **+3.55 to +3.93 percentage points** (2,000 draws resampling the 5,762 reviews, seed 257). Both totals and interval were independently recomputed from the paired data. Unseen targets dropped from 13,011 to 8,191. The gain on the common vocabulary shows better ranking on targets both models knew.

The CPU run recorded 205.3 seconds for environment and download setup and 32.8 seconds for the comparison script. The result supports carrying the informal model forward as a candidate for a Windows typing trial. This benchmark contains Bengali-script customer reviews. Mixed Bangla–English performance, personal messages, keystroke savings, and deployment latency remain unmeasured by this run.

- [Aggregate metrics](evidence/review-comparison-metrics.json)
- [Paired counts](evidence/review-paired-counts.json.gz). The decompressed JSON SHA-256 is `56c870216639c0d725df69bd705f9b4061fdd6bd9f8e200f5b4aff62f2a3a31c`.
