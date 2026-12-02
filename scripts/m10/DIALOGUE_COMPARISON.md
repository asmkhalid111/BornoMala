# M10 KenLM informal training comparison

The question is whether replacing a portion of news training with filtered informal Bangla improves next-word prediction on the previously [frozen Bengali dialogue proxy](DIALOGUE_BENCHMARK.md). The primary outcome is top-three hit rate over all 61,367 targets. Naturally typed messages and mixed Bangla–English still need independent evaluation.

| Condition | Target training tokens |
|---|---:|
| News-only KenLM | 72,000 Leipzig news tokens |
| News plus informal KenLM | 48,000 shared Leipzig news tokens and 24,000 filtered BanglaTLit tokens |

The code samples complete normalized lines in SHA-256 order, allowing a small rounding difference. It enforces a total budget difference of at most 0.5 percent. The two conditions share the same common news slice. It excludes exact matches to frozen dialogues, earlier probes, and BanglaTLit validation and test rows from both training pools and reports exact dialogue overlap in the input pools. It also checks the dialogue fingerprint and all three BanglaTLit file hashes before training. Exact matching leaves the possibility of indirect and near-duplicate overlap.

Both models use a pinned KenLM trigram, identical options, their own training vocabulary, and three whole-word suggestions. An unknown target is a miss. The scorer ranks explicit and backed-off candidates without scanning the whole vocabulary at each position. ARPA log probabilities use decimal arithmetic to preserve deterministic vocabulary-order tie breaks under additive backoff. It reports hits/targets and coverage, including the same-target subset known by both models. For the main comparison, report the signed difference in percentage points and a paired percentile 95% interval from 2,000 dialogue-level bootstrap draws with seed 257. Report the news holdout and older authored probes as diagnostics. A positive interval would support a gain on this proxy. An interval crossing zero is inconclusive for this run. Product integration has separate requirements.

Use the [CPU comparison notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_dialogue_comparison.ipynb). Download the two JSON files printed at the end. They record the pinned inputs and outputs, settings, host metadata, elapsed times, aggregate results, and paired counts per dialogue. The temporary data directory contains the dialogue text and models, while the downloadable results contain no dialogue text.
