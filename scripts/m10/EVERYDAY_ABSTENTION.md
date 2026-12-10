# M10 everyday Bangla suggestion suppression

**Status** Hosted Colab run completed. The model and benchmark fingerprints and the per-message counts were verified.

## Question

How much distracting output can BornoMala hide while preserving useful next-word suggestions? Rebuild both archived KenLM models and score the same 286 targets from 40 original, AI-authored everyday Bangla messages. The notebook verifies the benchmark and model fingerprints and reproduces the previous always-show hit count for each message. The run compares fixed rules without tuning thresholds.

| Rule | When the keyboard would show suggestions |
|---|---|
| Always show | Every scored position |
| Known last word | The most recent typed word belongs to the model vocabulary |
| Observed context | The model has an explicit ordinary-word continuation for the full context or for the last word alone |
| Observed full context | The model has an explicit ordinary-word continuation using the full context, which can include the sentence-start marker at the first scored position |

All rules use the same top-three ranking whenever they show suggestions. An explicit continuation means that an ordinary-word continuation for that context appears in the model's ARPA table. It is a signal that the context was observed, and the suggestions can still contain backed-off words.

Report coverage, the exact-reference hit rate when shown, and the exact-reference hit rate across all targets. Also report hidden hits and hidden misses relative to always showing. A hidden hit is a correct suggestion the rule suppressed. A hidden miss is a suppressed position where none of the top three matched the reference word. Other continuations can still sound natural, so the hidden-miss count is a proxy for reduced distraction.

## Run in Colab

Open the [CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_everyday_abstention.ipynb) and run the code cell. The cell prints the full Git revision. Paste a full commit into its `REVISION` setting when repeating a specific run. Download `everyday-abstention-metrics.json` and `everyday-abstention-paired-counts.json` from the printed output directory. Keep local copies on the project drive.

Use this result to identify which rules merit testing on independently written messages. A keyboard default requires evidence about naturalness and typing effort from later evaluation.

## Hosted Colab result

The owner supplied the two outputs for revision `6801ba2f41dd6ead2dd2141fa009f2b4c5bbc57e`. The checks reproduced the previous always-show totals for every message, matched both model fingerprints and the 286-target benchmark, and recalculated every policy total from the uploaded per-message counts. Colab setup took 107.834 seconds and the comparison script took 21.325 seconds.

| Model | Rule | Shown | Hits kept | Hits hidden | Misses hidden | Hit rate when shown |
|---|---|---:|---:|---:|---:|---:|
| News only | Always show | 286 | 14 | 0 | 0 | 4.90% |
| News only | Known last word | 232 | 14 | 0 | 54 | 6.03% |
| News only | Observed context | 228 | 14 | 0 | 58 | 6.14% |
| News only | Observed full context | 41 | 3 | 11 | 234 | 7.32% |
| News plus informal | Always show | 286 | 18 | 0 | 0 | 6.29% |
| News plus informal | Known last word | 231 | 18 | 0 | 55 | 7.79% |
| News plus informal | Observed context | 229 | 18 | 0 | 57 | 7.86% |
| News plus informal | Observed full context | 52 | 3 | 15 | 219 | 5.77% |

For the informal model, the observed-context rule suppressed 57 of 286 rows (19.93%) and kept all 18 exact-reference hits. Its all-target hit rate was 6.29%. It hid two more misses than the known-last-word rule. The full-context rule lost 15 of 18 hits and yielded an all-target hit rate of 1.05%. Validate the observed-context rule against the simpler vocabulary check on independently written messages before choosing a keyboard default. This pilot measures exact matches. Natural continuations and typing effort still require separate evaluation.

| Colab output | SHA-256 |
|---|---|
| [everyday-abstention-metrics.json](evidence/everyday-abstention-metrics.json) | `406b5b906cc98271aeddce9fba9506b269188d53d700d6c9af1dbd0f61e2cb80` |
| [everyday-abstention-paired-counts.json](evidence/everyday-abstention-paired-counts.json) | `7030ba8469ee137096bc8058eb4a7bd4c971c0b3968ca5de18bdde96369e65e2` |
