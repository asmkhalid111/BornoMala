# M10 KenLM informal training comparison

The question is whether replacing a portion of news training with filtered informal Bangla improves next-word prediction on the previously [frozen Bengali dialogue proxy](DIALOGUE_BENCHMARK.md). The primary outcome is top-three hit rate over all 61,367 targets. Naturally typed messages and mixed Bangla–English still need independent evaluation.

| Condition | Target training tokens |
|---|---:|
| News-only KenLM | 72,000 Leipzig news tokens |
| News plus informal KenLM | 48,000 shared Leipzig news tokens and 24,000 filtered BanglaTLit tokens |

The code samples complete normalized lines in SHA-256 order, allowing a small rounding difference. It enforces a total budget difference of at most 0.5 percent. The two conditions share the same common news slice. It excludes exact matches to frozen dialogues, earlier probes, and BanglaTLit validation and test rows from both training pools and reports exact dialogue overlap in the input pools. It also checks the dialogue fingerprint and all three BanglaTLit file hashes before training. Exact matching leaves the possibility of indirect and near-duplicate overlap.

Both models use a pinned KenLM trigram, identical options, their own training vocabulary, and three whole-word suggestions. An unknown target is a miss. The scorer ranks explicit and backed-off candidates without scanning the whole vocabulary at each position. ARPA log probabilities use decimal arithmetic to preserve deterministic vocabulary-order tie breaks under additive backoff. It reports hits/targets and coverage, including the same-target subset known by both models. For the main comparison, report the signed difference in percentage points and a paired percentile 95% interval from 2,000 dialogue-level bootstrap draws with seed 257. Report the news holdout and older authored probes as diagnostics. A positive interval would support a gain on this proxy. An interval crossing zero is inconclusive for this run. Product integration has separate requirements.

Use the [CPU comparison notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_kenlm_dialogue_comparison.ipynb). Download the two JSON files printed at the end. They record the pinned inputs and outputs, settings, host metadata, elapsed times, aggregate results, and paired counts per dialogue. The temporary data directory contains the dialogue text and models, while the downloadable results contain no dialogue text.

## Hosted Colab result

The owner completed the CPU run at [`1817ae0`](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/1817ae04a6b8e9fdf1835d024611c6e03c65ad82/scripts/m10/colab_kenlm_dialogue_comparison.ipynb). The reported fingerprint matches the frozen benchmark. There were zero exact matches in the candidate Leipzig training pool and four in eligible BanglaTLit. Training excluded exact test turns. The two training sets contained 71,999 and 72,000 tokens.

| Test | News only | News plus informal | Change |
|---|---:|---:|---:|
| Translated dialogue | 4,377 / 61,367 (7.13%) | 5,224 / 61,367 (8.51%) | +1.38 percentage points |
| Dialogue targets known to both models | 4,375 / 51,461 (8.50%) | 5,216 / 51,461 (10.14%) | +1.63 percentage points |
| News diagnostic | 101 / 584 (17.29%) | 85 / 584 (14.55%) | −2.74 percentage points |

The gain on translated dialogue is 847 hits. A paired percentile interval resampling 993 dialogues gives **+1.19 to +1.56 percentage points** (95%, 2,000 draws, seed 257). The reported totals and interval were recomputed from the paired counts. This interval reflects variation across dialogues for the two trained models. Unseen dialogue targets dropped from 8,815 to 8,124. The improvement on targets known to both models supports a ranking gain beyond vocabulary coverage. The news diagnostic lost 16 hits. The four small authored probes gained one hit each and remain exploratory.

The run used Colab CPU, Python 3.13.18, and Ubuntu 24.04. Setup took 193.9 seconds and the experiment script took 24.9 seconds. Keep the informal model as the leading KenLM candidate for conversational evaluation. A separate test on naturally typed material and Windows measurements are required to assess usefulness in BornoMala.

- [Aggregate metrics](evidence/dialogue-comparison-metrics.json)
- [Paired counts, original JSON compressed with gzip](evidence/dialogue-paired-counts.json.gz). The decompressed file SHA-256 is `bbb5e28ddd90ef6874add685efd649084e7c015382e3c731cb527a961d8ac7a4`.
