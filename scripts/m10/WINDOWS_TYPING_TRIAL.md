# M10 Windows typing trial

Recorded 2026-12-02 (Asia/Dhaka). **Status: Windows sandbox fixture interaction verified.** Research-model integration, timing, and typing outcomes are pending. See the [M10 checkpoint](RESEARCH_LOG.md#m10-checkpoint-and-resumption).

## Research question

Does adding contextual next-word suggestions reduce the keypresses needed to produce accurate Bangla text while keeping typing speed and responsiveness comparable to ordinary BornoMala? The [review benchmark](REVIEW_COMPARISON.md#hosted-colab-result) favors the informal trigram on held-out customer reviews (9.50% versus 5.76% top-three hits). The Windows trial measures the effect of offering those suggestions during typing.

## First implementation checkpoint

Start in the **Windows Tauri sandbox** as an opt-in, offline experiment. The sandbox calls the Rust core through `send_engine_event` in `src-tauri/src/lib.rs`. Review the current Windows code baseline before creating the implementation branch. Keep prediction in a separate Rust module and let the sandbox coordinate presentation, dispatch, and in-memory session context. The core's `ProcessResult.committed_text` is a starting point for review. It can include spaces, punctuation, and passthrough text, so a commit result alone is insufficient to identify an eligible word boundary.

- Reuse the [UX 0.1.0 design baseline](../../docs/design-system-and-usability.md) for a distinct post-commit suggestion surface with up to three complete words. Existing composition candidates keep their normal controls and priority. Write down the focus, keyboard selection, dismissal, theme, and scaling behavior before changing the interface.
- Trigger after a confirmed Bangla word boundary with an empty preedit and the caret at the end of the sandbox line. Keep up to two eligible committed words in memory. Clear or invalidate the context and pending results on edits, caret changes, focus loss, mode changes, or a sentence boundary. A prediction inserts a word only on explicit selection.
- Load and score off the input path. Guard against late results by checking that the request still applies to the current context before display and before insertion. Missing, malformed, or disabled resources leave ordinary typing available.
- Begin with a small original ARPA fixture. Verify top-three ordering, backoff, and ties against the existing Python evaluator on fixed contexts. Then reproduce the study model in Colab using the archived [training recipe](DIALOGUE_COMPARISON.md) and compare the SHA-256 before local use. The `news_plus_informal` ARPA fingerprint is `48d5fa7bc73f1ad7dabda604abee4a90a461808f79954f9b54026d16b5a78824`, recorded in the [archived metrics](evidence/review-comparison-metrics.json). Record the model's training-text hash, artifact hash, byte size, and source commit. Review the training corpus terms before using the trained artifact outside the research environment or distributing it. Keep training text and model files out of the public evidence set while rights are unresolved.
- Test opt-in behavior, stale results, cursor edits, selection and dismissal, unavailable resources, and parity with the existing phonetic, fixed-layout, and dictionary flows. Time matched synthetic replays before running a live sandbox trial. Plan native Windows Text Services Framework (TSF) validation separately after the sandbox passes. A sandbox result covers that application only.

## Predictor fixture checkpoint

The [exporter](export_windows_predictor.py) reuses the Colab evaluator's ranking and exports the best three words for each observed context. The [Rust loader](../../crates/bornomala-core/src/prediction.rs) uses the last two committed words and falls back to a shorter context when needed. Ranking happens during export, so typing needs at most three context table lookups. The original fixture tests the format and lookup using authored Bangla text.

From the repository root, run the ordered fixture comparison and the Rust lookup tests.

~~~powershell
python scripts/m10/test_export_windows_predictor.py
cargo test --locked -p bornomala-core --test prediction_tests
~~~

To reproduce the exported fixture:

~~~powershell
$fixture = 'crates/bornomala-core/tests/fixtures/next-word-fixture'
python scripts/m10/export_windows_predictor.py --arpa "$fixture.arpa" --training-text "$fixture.txt" --output "$fixture.json"
~~~

## Sandbox interaction checkpoint

The experiment starts off each session. In the standalone desktop sandbox, enable **Experimental next-word suggestions**, select Phonetic mode, focus the typing field, and type `ami` followed by Space. The fixture should offer `কাল`, `আজ`, and `আমি` in that order. Press Tab to focus the first suggestion and Enter to insert it, or click a suggestion. Selection appends the word and a space to the committed output and returns focus to the typing field. Escape dismisses the suggestions. Input, caret movement, edits, mode changes, reset, and leaving the typing controls invalidate outstanding suggestions.

The suggestion row uses existing theme colors, Bangla type, and visible focus styling. It wraps across available space. Composition keeps the existing candidate shortcuts. The fixture lookups run in a separate Tauri command using at most two in-memory words. Enabling the experiment clears and pauses the text-bearing Event Inspector stream for typing events. The committed output stays visible in the sandbox for inspection.

While composing, the candidate panel labels **Word completion** and **Spelling correction** using the engine's candidate types. With the experiment on, Space, Enter, and choosing a candidate can trigger a prediction for a committed Bangla word. Enter and candidate selection add a space to that sandbox word. The Font Shaping panel's **+ Insert** button can also start prediction when the typing field has no active composition. **Clear output** empties the committed buffer and resets prediction context while preserving active composition. An in-flight commit from before a clear cannot refill the output.

~~~powershell
npm ci
npm run build
node --test src/sandboxPrediction.test.mjs
cargo test --locked -p bornomala-desktop --lib sandbox_predictions_use_the_bundled_model
~~~

## Typing pilot

Use one build, one Windows laptop, and the same layout and settings in both conditions. The control keeps normal completion and spelling assistance with contextual prediction switched off. The treatment adds contextual prediction. Use authored short Bengali-script message and review prompts with a fixed reference. This copy-typing design gives a clear definition of finished text. Keep practice items separate, pair prompts by genre and length, and rotate both condition order and prompt-set assignment across blocks. Freeze and record the task list and condition order before timed runs. The first owner session assesses feasibility on that setup.

| Measure | Definition |
|---|---|
| Primary: net keypress savings | Physical typing, selection, navigation, and correction keypresses through task completion. Count each physical key press once, including modifier presses. Report totals by condition and the relative reduction from the control. |
| Task time | First typing action to task submission. Report time alongside NFC-normalized exact-match completion and corrections. Preserve failed and incomplete attempts in the record. |
| Suggestion interaction | Number of suggestion displays and explicit selections. Report cancellations or dismissals if the sandbox exposes them. |
| Responsiveness | Report p50 and p95 for both keystroke-to-visible-edit and eligible boundary-to-visible-suggestions. Also report the share of eligible requests shown, invalidated, or dropped, with counts. |
| Resource cost | Model bytes, load time, cold application startup, and process memory with prediction off and on under the same replay. |

Before collecting pilot results, use these **provisional engineering thresholds** for this laptop. Require zero observed text corruption, lost keys, or stale suggestion insertions in the regression scenarios. Treat at least 5% fewer total keypresses, no more than 5% longer total completion time at matched accuracy, p95 suggestion appearance within 100 ms, and no more than 10 ms added p95 keystroke-to-visible-edit time as a reason to continue. Review startup and memory with the measured reference baseline. These thresholds guide the prototype decision. A single session cannot establish population-level effects or release readiness.

Record the commit, model hash, prompt set, condition order, Windows build, hardware, exact commands, metric definitions, and any deviations in the [research log](RESEARCH_LOG.md). Export counts and timings by task ID. Keep typed text and raw key streams out of logs and saved evidence. Independent everyday writing and mixed Bangla–English need further evaluation before making broader claims.
