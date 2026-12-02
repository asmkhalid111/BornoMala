# M10 KenLM customer-review comparison

**Status:** Protocol and notebook prepared. The hosted run is pending.

## Question and fixed inputs

Does the informal-training gain on translated dialogue carry over to naturally written Bengali-script customer reviews?

Rebuild the two KenLM models from the [archived dialogue comparison](DIALOGUE_COMPARISON.md) using the same corpus versions, training sampler, KenLM revision and options. The notebook requires both the training-text and ARPA SHA-256 hashes to match the archived checkpoint before scoring. This rule keeps the comparison about generalization of the same models. It also means a future environment that produces a different ARPA file will stop before scoring.

Use all **5,762 Bengali-script reviews** and **57,217 next-word targets** recorded in the [EComReviews-BD audit](ECOMREVIEWS_AUDIT.md). Recreate the audited review group from the original workbook, check its checksum, exclude exact matches against the previous candidate training pools, and require the same review fingerprint. The mixed-script reviews remain available for a separately reviewed evaluation.

## Scoring and interpretation

Give each model the true preceding words within a review. The first word is not scored. The primary outcome is top-three hit rate on identical targets. Report the difference in percentage points with a paired percentile 95% interval from 2,000 draws resampling whole reviews (seed 257). Report the out-of-vocabulary counts and the hit rate on targets known by both models. The analysis is token-weighted and clusters by review. Dependence between different reviews by the same writer or about the same product is not modeled.

A gain with an interval above zero supports transfer to this review benchmark. Results speak to offline prediction in the product-review domain. Everyday personal messages, mixed Bangla–English, typing speed, and Windows latency remain separate evaluations.

## Run and record

Use the [CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_review_comparison.ipynb). Download `review-comparison-metrics.json` and `review-paired-counts.json.gz` from the printed output folder. The paired file stores counts per review ID without review text. The aggregate file includes the runtime, timings, revisions, and recorded fingerprints.
