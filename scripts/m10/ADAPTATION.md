# M10 training data experiment

The pilot news-trained model struggled on the authored everyday and mixed-script probes. This experiment changes the training data and keeps the KenLM order, evaluator and test sentences fixed across three conditions.

| Condition | Training data |
|---|---|
| News only | Up to 6,000 Leipzig news rows from the pilot after overlap checks |
| News + commands | Replace 2,000 news rows with 2,000 short `bn-BD` MASSIVE training commands |
| News + commands + mixed | Use the second condition and change one eligible Bengali token to an English equivalent in some commands |

All three conditions use an equal number of sentences. The first two can have different token totals. The last two have identical token totals by construction. Every condition records the training and test sentence counts, token counts and fingerprints. The scorer ranks over each model's training vocabulary and reports out-of-vocabulary targets as misses. KenLM uses a fixed trigram configuration and fixed source revision with discount fallback enabled for every condition.

## Data and interpretation

- **Leipzig** uses the same pinned Bengali News 2020 archive and source-article split as the [pilot](PILOT.md).
- **MASSIVE** uses the public `bn-BD` train and test Parquet files from [Amazon Science's pinned release](https://huggingface.co/datasets/AmazonScience/massive/tree/cf8448dca459d700b8a250b270e57f6d1444bf3e/bn-BD), published under CC BY 4.0. Cite FitzGerald et al., *MASSIVE*, [arXiv:2204.08582](https://arxiv.org/abs/2204.08582). The examples are localized voice-assistant commands. The experiment extracts the utterances, normalizes them, and derives a training variant with explicit English substitutions.
- **Test sets** use the same 48 news sentences, 80 distinct MASSIVE official test utterances, and 16 newly authored examples each for everyday Bangla and mixed script. The authored sets provide exploratory typing scenarios. Exact normalized overlaps with the test pools and earlier authored probes are removed from training. Near-duplicates and repeated command templates can remain.
- **Limits** include small authored test sets, a word-substitution scheme, and no naturally typed data or human typing measurements. A small improvement is a reason to test with better data, not a production acceptance result. External corpus downloads, prepared text and model weights stay outside Git.

Run [the CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_adaptation.ipynb). Download `adaptation-metrics.json` from the folder printed at the end.
