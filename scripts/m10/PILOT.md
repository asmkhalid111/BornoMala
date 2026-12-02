# M10 first contextual prediction experiment

This CPU pilot compares a global frequency list and a KenLM trigram on identical targets.

- **Training.** 6,000 Leipzig Bengali News 2020 sentences. Attribution, CC BY 4.0, and the archive SHA-256 are recorded in [BornoMala's resource documentation](../../docs/resources-and-licenses.md). This experiment reads the sentence and source-index files and prepares normalized subsets. The raw archive and model stay outside Git.
- **Testing.** 48 Leipzig sentences from different source articles, plus 12 original everyday Bangla and 12 original mixed Bangla–English examples authored for the pilot. The authored examples probe transfer from news to casual text. Keep an independent test set for a later study.
- **Split.** Partition source article IDs by a fixed hash. Omit sentences associated with both partitions or with neither. Exclude exact normalized overlap across partitions and with the authored set before selecting sentence samples by hash. Near-duplicates and shared publishers can remain.
- **Scoring.** Both models see the same training vocabulary and predict up to three choices. For each test sentence, score every word after the first with the true prior words as context. Count unseen target words as misses for both models. Report hit counts, rates, and unseen target counts by test group. KenLM uses modified Kneser–Ney backoff and a pinned upstream revision.
- **Scope.** This uses simple NFC normalization, lowercasing, and word matching. It measures prediction on a small sample. Keyboard usability and Windows latency require separate tests.

Open the [Colab pilot](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_pilot.ipynb) and select a CPU runtime. Download `pilot-metrics.json` from the `m10-kenlm-pilot` folder after execution.
