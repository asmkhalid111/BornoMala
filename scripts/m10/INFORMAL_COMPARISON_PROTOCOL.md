# M10 informal Bangla comparison protocol

**Status:** Draft, prepared 2026-12-02 before benchmark collection or training. Decisions and departures from this draft belong in the [research log](RESEARCH_LOG.md).

## Question

Does replacing part of news training with filtered informal Bangla improve whole-word next-word prediction on fresh everyday Bangla text? Keep mixed Bangla–English as a secondary question until we have enough verified examples. The [BanglaTLit audit](CORPUS_AUDIT.md) established training candidates and found exact overlap in the published splits.

## Benchmark first

- Proposed pilot target: 200 everyday Bangla messages and 200 mixed Bangla–English messages from approximately 20 Bangla writers, around 10 messages per category per writer. Treat these as pilot planning targets. If recruitment falls short, record the realized counts and label the results exploratory.
- Ask for newly written text for ordinary situations such as coordinating a visit, updating someone on a task, asking for a file, or sending a reminder. Give scenarios without sample sentences or lists of words to use. In the mixed category, ask participants to write as they normally would when mixing languages. Review whether Latin-script items are intentional English, names, abbreviations, or Romanized Bangla.
- BornoMala is an independent project. An initial comparison can use existing public research datasets without recruiting writers. If we later choose to collect responses, check the intended venue's human-participant requirements and document consent, access, retention, withdrawal, and permitted uses before inviting anyone. Request fictional situations and details. Do not collect private chat histories. Assign writer IDs and keep any benchmark text outside public Git unless it is separately cleared for release.
- Freeze the benchmark before training or tuning. Retain writer IDs for paired analysis. Keep multiple versions and near-duplicate messages together for deduplication, and review exact normalized overlap against every training source. Record the benchmark version, SHA-256, writer counts, sentence counts, and target counts. If future work requires a development set, reserve different writers for it. The earlier authored probes and the news holdout remain diagnostics.
- If the benchmark cannot be assembled, document the blocker. A public informal proxy can support a clearly labeled exploratory run while the independent test is still pending.

## Training and scoring

| Condition | Training data |
|---|---|
| News only | Leipzig news, with the existing source-article split and frozen benchmark exclusions |
| News + informal | Retain a common news portion and replace the rest with eligible BanglaTLit Bengali-script text after applying the audit exclusions |

Start with a budget near the earlier news model's 75,000 training tokens. Aim for one third of the mixed condition's tokens from informal text. Sample deterministically, record actual budget and mixing proportions, and target a token-count difference no larger than 0.5 percent. Keep the KenLM revision, trigram settings, tokenizer, test contexts, and three suggestion slots fixed. Use each model's own vocabulary and count unseen target words as misses.

The primary outcome is **top-three hit rate on fresh everyday Bangla**. Report hit counts and target counts, unseen targets, and performance on targets known to both models. Report the same metrics for mixed text and news as diagnostics. Save paired hit/target counts by sentence and pseudonymous writer ID where consent allows. Estimate a paired 95% interval by resampling writers and use it to distinguish likely improvement from inconclusive data. Record any decision thresholds before scoring. A higher offline score can justify further testing inside BornoMala. Shipping requires separate Windows latency, memory, and typing evidence.

## Run documentation

For each run, save the question and comparison, exact Git commit, corpus references and hashes, exclusion counts, split and budget, model options, seed or deterministic rule, Python and Colab environment versions, elapsed time, aggregate outputs, and limitations. Update the research log with the result even if the hypothesis fails. Keep output formats small and avoid exporting message text in metrics or logs.
