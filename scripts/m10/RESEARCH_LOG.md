# BornoMala M10 research log

Recorded 2026-12-02 (Asia/Dhaka) from the project owner's hosted Colab outputs and the experiment code. The study asks whether a compact offline predictor can improve everyday Bangla and mixed Bangla–English typing. The work through this entry is exploratory. Product adoption is evidence-gated in the [M10 roadmap](../../ROADMAP.md#L608).

## Run register

| Run | Question | Pinned Colab revision | Method | Recorded outputs and verification |
|---|---|---|---|---|
| CPU smoke test | Can the same code and inputs reproduce the same result? | [627c188](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/627c1885539379640f0f59c06594eed739ed617b/scripts/m10/colab_cpu_smoke.ipynb) | [Smoke protocol](README.md#colab) | [Metrics](evidence/m10-smoke-metrics.json). Two owner-reported Colab runs matched the local file SHA-256. The fixture result was 5 top-three hits out of 17. |
| First KenLM pilot | Does a trigram beat a global word-frequency baseline? | [f9fbca2](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/f9fbca2cca2f304070df57f4fca0b0bf15103496/scripts/m10/colab_kenlm_pilot.ipynb) | [Pilot protocol](PILOT.md) | [Metrics](evidence/pilot-metrics.json). One completed hosted run. All four prepared split hashes matched the local preparation. |
| Training data comparison | Do short commands and English substitutions help outside news? | [339cb78](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/339cb78274ffb873934cad929000f12d0c279584/scripts/m10/colab_kenlm_adaptation.ipynb) | [Adaptation protocol](ADAPTATION.md) | [Metrics](evidence/adaptation-metrics.json) and [data manifest](evidence/adaptation-manifest.json). One completed hosted run across three conditions. All four test hashes matched across conditions. |
| Informal corpus audit | Is BanglaTLit usable to study informal and mixed-script text? | [dfda1a2](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/dfda1a2d02b8192fd551c64ad5afddce2436c7a0/scripts/m10/colab_informal_corpus_audit.ipynb) | [Audit protocol](CORPUS_AUDIT.md) | [Audit JSON](evidence/corpus-audit.json). One completed hosted run. The training file matched the upstream SHA-256. This run counted and compared rows. |

The pinned link opens the historical notebook. Set its `REVISION` field to the full commit shown in the URL to replay that version. The notebooks download the pinned inputs. This directory contains the aggregate JSON outputs provided by the owner, with hashes for the archived copies. External corpora, excerpts of comments, personal information, and trained model artifacts are outside this evidence set.

## Results and decisions

**First KenLM pilot.** Both models trained on 6,000 Leipzig news sentences and were tested on identical targets. A top-three hit means the actual next word occurs among the model's three suggestions. The evaluator uses the true prior words and counts any out-of-vocabulary target as a miss.

| Test text | Frequency baseline | KenLM |
|---|---:|---:|
| News | 21 / 584 (3.6%) | 104 / 584 (17.8%) |
| Everyday | 1 / 50 (2.0%) | 1 / 50 (2.0%) |
| Mixed script | 0 / 54 (0.0%) | 2 / 54 (3.7%) |

Keep KenLM as a reference. The news score supports modeling context in this domain. Each authored everyday and mixed group contained only 12 sentences.

**Training data comparison.** The three conditions used 6,000 sentences each. They used 74,602 training tokens for news only and 62,374 for each of the two command conditions. The third condition replaced one word in each of 577 command sentences. The command and substitution comparison held token count constant.

| Test text | News only | News + commands | News + commands with English substitutions |
|---|---:|---:|---:|
| News | 104 / 584 (17.8%) | 88 / 584 (15.1%) | 88 / 584 (15.1%) |
| Commands | 23 / 366 (6.3%) | 109 / 366 (29.8%) | 97 / 366 (26.5%) |
| Everyday | 3 / 67 (4.5%) | 2 / 67 (3.0%) | 2 / 67 (3.0%) |
| Mixed script | 4 / 79 (5.1%) | 5 / 79 (6.3%) | 6 / 79 (7.6%) |

The largest gain was on command text, with 86 additional hits over news-only KenLM. English substitutions reduced unseen mixed-script targets from 19 to 11 compared with the plain command model, with one additional correct top-three prediction. Keep both as exploratory results. The 16-sentence mixed-script set is too small to estimate the practical benefit.

**Informal corpus audit.** The published training file contained every one of the 2,313 eligible unique test rows after normalization. It also contained all 1,390 eligible unique validation rows, with seven shared between validation and test. Subtracting those 3,696 distinct rows from 39,510 eligible unique training rows left 35,814 candidates. Of these, 1,214 contained both Bengali and Latin-script tokens. The script classifies scripts, so the Latin tokens can include names, English, or Romanized Bangla. The everyday and mixed-script probes in both model experiments use AI-authored examples. None of the prior authored probes exactly overlapped with the eligible BanglaTLit training rows.

**Decision recorded.** Compare news-only with news plus filtered informal text at comparable token budgets. Freeze a separate everyday evaluation source before training. Use older authored probes for continuity. Check a repeatable sample of Latin-script candidates with Bangla readers before calling them code-switched English examples.

The [informal Bangla comparison protocol](INFORMAL_COMPARISON_PROTOCOL.md) records the proposed independent benchmark, controls, and evidence to capture for the next experiment.

The benchmark preparation checkpoint adds [Bangla writing prompts](BENCHMARK_WRITING_PROMPTS.md) and the [draft collection setup and private export format](BENCHMARK_COLLECTION.md). These are draft materials for optional future writer collection. BornoMala is proceeding as independent research. The next comparison can use a separate public evaluation dataset and should report its limitations as a proxy for everyday typing.

The [public dialogue benchmark protocol](DIALOGUE_BENCHMARK.md) defines the next research comparison. The hosted run at [`73fd2af`](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/73fd2afb10440c6e7c955924caffcfc513544439/scripts/m10/colab_dialogue_benchmark.ipynb) produced the [archived freeze manifest](evidence/dialogue-benchmark-manifest.json). The owner-reported hosted Colab run retained **6,817 unique turns from 993 dialogues**, representing **61,367 next-word targets**. The audit found four exact overlaps with eligible BanglaTLit training rows. Exclude all frozen turns from both training pools before sampling, and record the resulting counts. The frozen-set SHA-256 is `fddb01bc55b663b018a4d2a7a2f42c57692942d08537ab43e9fd591f401af886`. Natural typing remains a separate evaluation question.

The [two-model dialogue comparison](DIALOGUE_COMPARISON.md) completed at `1817ae0`. On the frozen translated-dialogue test, news plus informal training improved top-three accuracy from **7.13% to 8.51%** (+1.38 percentage points, paired 95% interval +1.19 to +1.56) and reduced news accuracy from 17.29% to 14.55%. The totals and uncertainty interval were independently recomputed from the 993 exported dialogue records. See the [metrics](evidence/dialogue-comparison-metrics.json) and [paired counts](evidence/dialogue-paired-counts.json.gz).

The [naturally written text evaluation](NATURAL_TEXT_EVALUATION.md) screened the pinned MixSarc release at `395f2ba`. Of 9,087 rows, 15 failed the contact-pattern screen and the remaining 9,072 failed the combined token-length or Bengali-letter check. Zero rows qualified. The [aggregate audit](evidence/mixsarc-audit.json) is archived. No model was scored.

The [EComReviews-BD audit](ECOMREVIEWS_AUDIT.md) completed in Colab at `aad6bb9`. The reported workbook checksum matches the release, and the audit retained 5,762 Bengali-only reviews (57,217 targets) and 1,673 mixed-script reviews (20,637 targets). One eligible BanglaTLit overlap was excluded. The [aggregate JSON](evidence/ecomreviews-audit.json) records the fingerprints. Manual review is pending for English-language claims about the mixed-script group.

The [customer-review comparison](REVIEW_COMPARISON.md) completed at `bc1e878`. Both model fingerprints and the frozen review fingerprint matched. Informal training raised top-three hit rate from **5.76% to 9.50%** on naturally written Bengali-script customer reviews (+3.73 percentage points, paired 95% interval +3.55 to +3.93). The totals and interval were recomputed from the 5,762 exported review records. See the [metrics](evidence/review-comparison-metrics.json) and [compressed paired counts](evidence/review-paired-counts.json.gz).

## Windows typing trial

The [Windows typing protocol](WINDOWS_TYPING_TRIAL.md) records the implementation checkpoints, model fingerprint, control and treatment, and provisional engineering thresholds.

The first predictor checkpoint exports top-three rankings from the Python evaluator into an offline Rust lookup. The original Bangla test fixture matched the evaluator's exact ordering across 91 contexts under Python 3.14.10. Three targeted Rust tests passed on Windows with Rust 1.100.0 (GNU) and GCC 16.2.0, covering ordered predictions, shorter-context backoff, unknown words, and model validation. The [checkpoint commands](WINDOWS_TYPING_TRIAL.md#predictor-fixture-checkpoint) reproduce these checks.

The Windows core release suite passed all 268 tests when run serially with `cargo +1.100.0-x86_64-pc-windows-gnu test --locked -p bornomala-core --release -- --test-threads=1`. The first parallel release run exceeded two existing dictionary timing gates. Both passed in the serial run. These regressions exercise the core and its existing dictionary benchmarks. The Windows predictor's end-to-end latency still needs measurement in the sandbox.

The [sandbox interaction checkpoint](WINDOWS_TYPING_TRIAL.md#sandbox-interaction-checkpoint) built on Windows with Rust 1.100.0 (GNU) using `cargo build --offline --locked -p bornomala-desktop --features tauri/custom-protocol` and a short target directory path for `windres`. A live WebView2 smoke test exercised the bundled predictor through Tauri IPC. It verified opt-in, the exact ordered suggestions after `ami` and Space, Tab and Enter selection, typing-field focus restoration, caret dismissal, and switching the feature off. `npm run build` and all three session tests passed. A Chrome test with simulated IPC additionally exercised pointer selection, Escape, reset, a delayed stale reply, and model failure.

The standalone desktop Rust test executable compiled but exited with Windows loader status `0xc0000139` before running the test. The live app exercised the same command successfully. Research-model export and verification, native TSF validation, and measurement of typing outcomes remain pending.

The sandbox follow-up clarifies the candidate badges and adds **Clear output**. A Windows WebView2 run verified prediction after Space, Enter, numbered and clicked candidates, and the Font Shaping panel's sample insertion. It verified continued prediction after accepting a next word, the completion and correction labels, clearing during active composition, and regular Enter with prediction off. The frontend build and three session tests passed. This checkpoint still uses the bundled test fixture.

## M10 checkpoint and resumption

Recorded 2026-12-02 (Asia/Dhaka). The [sandbox code revision](https://github.com/asmkhalid111/BornoMala/commit/07edcec35a3fd3c668c4fb84e13482e77e09e11e) is the interaction checkpoint. M10 remains open.

| Area | Checkpoint status |
|---|---|
| Windows sandbox | Verified locally in WebView2 with the six-word fixture. The opt-in next-word row, acceptance and dismissal, candidate labels, and Clear output were exercised. Native TSF integration remains unverified for M10. |
| User feedback | The owner saw suggestions after committing words and found the suggestions weak in everyday typing. The fixture can return generic fallback words for unfamiliar context. This is a qualitative observation about the fixture. |
| Shared model | The trained KenLM candidate reached 9.50% top-three accuracy on held-out Bengali-script reviews versus 5.76% for news-only training. Windows still runs the bundled fixture. [Review comparison](REVIEW_COMPARISON.md#hosted-colab-result) |
| Personalization | Deferred at the owner's request. Revisit opt-in, on-device ranking from explicit suggestion choices and personal dictionary additions after measuring the shared model. A later study should compare personalization on and off using messages typed after the learning period. |

The documentation checkpoint reran the three JavaScript session tests and the Python fixture export check. Both passed. The native interaction results above come from the pinned sandbox code revision.

When work resumes, freeze separate development and evaluation examples of everyday Bangla. Record three baselines:

- **Word completion.** Record how many keystrokes are needed before the intended current word appears among the candidates.
- **Spelling correction.** Record whether the intended correction appears on realistic errors and how often the engine suggests changing intentional spellings.
- **Next-word prediction.** Score the shared KenLM model for top-three matches, vocabulary coverage, and natural continuations on a reviewed sample. If testing a mode that hides weak suggestions, report how often it shows suggestions alongside their accuracy.

Use the [Windows trial protocol](WINDOWS_TYPING_TRIAL.md) for the model export and typing study. After reviewing corpus terms, verify the exported model's ranked outputs against the evaluator, then measure keystrokes, completion time, and latency in the sandbox. Compare context-aware ranking and personalization in later experiments against these baselines.

The [everyday Bangla pilot](EVERYDAY_BANGLA_PILOT.md#hosted-colab-result) completed on Colab CPU at `ba26ff4`. On 40 AI-authored messages and 286 targets, news plus informal reached **6.29%** top-three accuracy (18 hits) versus **4.90%** (14 hits) for news only. The archived model fingerprints and frozen benchmark hash matched, and the per-message counts reproduced the totals. All four net additional hits occurred among targets in both vocabularies. The exported sample contained recurring generic suggestions. The formal naturalness review and independently authored test are pending.

The [suggestion suppression experiment](EVERYDAY_ABSTENTION.md#hosted-colab-result) completed on Colab CPU at `6801ba2`. On the same 286 targets, the observed-context rule for the informal model hid 57 exact-reference misses and kept all 18 hits. The known-last-word rule hid 55 misses and kept the same 18 hits. Requiring full context lost 15 hits. Model fingerprints, benchmark hash, and per-message totals were checked. Independent messages and typing measurements are pending.

The [human-written review experiment](REVIEW_ABSTENTION.md#hosted-colab-result) completed on Colab CPU at `32fdcbd`. It reproduced all archived always-show counts across 5,762 reviews and 57,217 positions. The observed-context rule hid 8,756 misses and 195 hits. The vocabulary rule hid 8,494 misses and 195 hits. Both retained 5,239 exact matches. Independently written personal messages, naturalness judgments, and typing measurements remain pending.

The [independently written message pilot](WRITTEN_MESSAGE_ABSTENTION.md) is prepared for Colab CPU. It compares the same three rules on held-out messages and exports numeric evidence. Syntax and controlled CSV checks passed. No hosted run or message results are recorded yet.

An [AI-authored fixture](written_message_ai_fixture.csv) provides 20 Bangla chat replies for checking the Colab pipeline while independently written messages are pending. All 20 rows passed the input checks before corpus overlap screening. The hosted run is pending. Fixture results belong with pipeline checks and are excluded from the human-written benchmark.

## What remains for the paper

| Evidence | Present status |
|---|---|
| Data lineage and methods | Pinned code, source references, split rules, identifiers and available fingerprints. Independent everyday and verified mixed-language evaluation are pending. Review corpus permissions and privacy before sharing derived models or excerpts. |
| Reproducibility | Smoke test reproduced across environments. Later runs completed once in hosted Colab. Exact CPU, Python and OS/package versions and elapsed time were not captured in the uploaded outputs. |
| Strength of comparison | Exploratory aggregate scores and negative results are preserved. Future runs need paired sentence-level results or aggregates that support uncertainty estimates. Training budgets should be comparable by tokens for the next experiment. |
| Claims about typing | No typing time, suggestion acceptance, p95 latency, or Windows memory evidence yet. These require their own protocol. |

Record each future run's research question, pinned revision, dataset version and hashes, split rule, training budget, model settings, seeds where relevant, environment versions, elapsed time, raw aggregate outputs, and limitations. Record deviations before interpreting the score. The [ACL Rolling Review responsible NLP checklist](https://aclrollingreview.org/static/responsibleNLPresearch.pdf) provides a reference for what to report in an eventual NLP submission.

## Archived JSON checksums

| File | SHA-256 |
|---|---|
| [adaptation-manifest.json](evidence/adaptation-manifest.json) | `f71ca45e438335b36b7cd578b296ccdc315b08c1baeb52e051e1f5b4de73f954` |
| [adaptation-metrics.json](evidence/adaptation-metrics.json) | `8d345aee2360582485c30dedb57ed13d2f44904e84d4957ef3c15b8b69eb4155` |
| [corpus-audit.json](evidence/corpus-audit.json) | `1f1eb4d97b6c89fbec3cab4b5ae34d626bfde2b04d74374188e2446794c6dcfc` |
| [m10-smoke-metrics.json](evidence/m10-smoke-metrics.json) | `0f0d135d58879641bd6f534927d9fa08bff1e4bff0fbbf3c01d07b54abf37a3f` |
| [pilot-metrics.json](evidence/pilot-metrics.json) | `4ee1ba1cbbcd9792f499781396699719b58bccbfac41e78686617d0e5a133c67` |
| [dialogue-benchmark-manifest.json](evidence/dialogue-benchmark-manifest.json) | `39a99f92eb83472553341e1fdcc83f7cd6c61834b1340e2c50a4247386fdc381` |
| [dialogue-comparison-metrics.json](evidence/dialogue-comparison-metrics.json) | `295c8e24441a2f8eb8a3c46e77c98abefb8fbe87f8912cb3ae5138a52388b598` |
| [dialogue-paired-counts.json.gz](evidence/dialogue-paired-counts.json.gz) | `a9e8da541ba29e2a66dcfb8a99203b793f11db3e761b587a9d145823f5edf01d` |
| [mixsarc-audit.json](evidence/mixsarc-audit.json) | `c094ff06fd18045d298983dff67adb96dc8538a67619dbbda08ae00ceab31e47` |
| [ecomreviews-audit.json](evidence/ecomreviews-audit.json) | `cedeb4620e3311346aa83ae5d0b42c44752c2ec77fc346e78ebee18fd7604f7a` |
| [review-comparison-metrics.json](evidence/review-comparison-metrics.json) | `da4c58cc6977e3ac3ba7c4c13a360664c3e9a8ffd650a10b6b4e60f5f68047c9` |
| [review-paired-counts.json.gz](evidence/review-paired-counts.json.gz) | `4d2f8451ef77657c70e45b7bf95ba92636cc1064888ae1e73c164ec19dde508b` |
