# M10 CPU baseline smoke test

The [M10 research log](RESEARCH_LOG.md) indexes every recorded Colab run, its pinned notebook, results, and limitations.

This checkpoint verifies the GitHub-to-Colab handoff and deterministic metrics. The committed fixture contains original examples with fixed train and test splits. Its scores describe the fixture alone.

## Colab

1. [Open the CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_cpu_smoke.ipynb) and run its code cell on a CPU runtime. Python's standard library and Git are sufficient.
2. Save `m10-smoke-metrics.json`. Record the reported commit SHA and metrics SHA-256.
3. In a fresh Colab session, set `REVISION` to the first run's commit, run the cell, and compare the metrics SHA-256. The files should match byte for byte.

The baseline always offers the same three training words. Frequency ties are sorted by Unicode code-point order. The evaluator scores each test token after the first word of its sentence. Out-of-vocabulary targets remain in the denominator. Input is normalized to NFC and split on whitespace. This deliberately simple tokenization is for the environment checkpoint.

## Local replay

From the root of a clean checkout, with the output written to a chosen location:

```powershell
python scripts/m10/frequency_baseline.py --revision (git rev-parse HEAD) --output "$env:TEMP/m10-smoke-metrics.json"
```
