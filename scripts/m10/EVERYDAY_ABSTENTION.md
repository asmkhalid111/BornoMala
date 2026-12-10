# M10 everyday Bangla suggestion suppression

**Status** Prepared for a hosted Colab CPU run.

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
