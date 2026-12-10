# M10 contextual prediction

The [M10 research log](RESEARCH_LOG.md) indexes every recorded Colab run, its pinned notebook, results, and limitations.

Start with the [current checkpoint and resumption criteria](RESEARCH_LOG.md#m10-checkpoint-and-resumption). The [Windows typing protocol](WINDOWS_TYPING_TRIAL.md#sandbox-interaction-checkpoint) describes how to try the experimental suggestion row.

The [everyday Bangla pilot](EVERYDAY_BANGLA_PILOT.md) records the two-model baseline. The [suggestion suppression experiment](EVERYDAY_ABSTENTION.md) compares rules for showing only supported suggestions.

The [human-written review experiment](REVIEW_ABSTENTION.md) tests those display rules on the frozen customer-review benchmark.

The [independently written message pilot](WRITTEN_MESSAGE_ABSTENTION.md) explains how to test those rules on privately written everyday Bangla messages.

## CPU baseline smoke test

This smoke test verifies the GitHub-to-Colab handoff and deterministic metrics. The committed fixture contains original examples with fixed train and test splits. Its scores describe the fixture alone.

### Colab

1. [Open the CPU notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_cpu_smoke.ipynb) and run its code cell on a CPU runtime. Python's standard library and Git are sufficient.
2. Save `m10-smoke-metrics.json`. Record the reported commit SHA and metrics SHA-256.
3. In a fresh Colab session, set `REVISION` to the first run's commit, run the cell, and compare the metrics SHA-256. The files should match byte for byte.

The baseline always offers the same three training words. Frequency ties are sorted by Unicode code-point order. The evaluator scores each test token after the first word of its sentence. Out-of-vocabulary targets remain in the denominator. Input is normalized to NFC and split on whitespace. This deliberately simple tokenization is for the environment checkpoint.

### Local replay

Run from the root of a clean checkout on the project drive (currently `E:`). Keep generated M10 files in the ignored `.m10-local/` directory. Point build outputs, Cargo and npm caches, temporary working files, datasets, and exported models there when running local experiments. Keep approved aggregate evidence in `scripts/m10/evidence/`.

```powershell
$projectRoot = git rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0 -or $projectRoot -notmatch '^E:[/\\]') {
    throw "Open the BornoMala checkout on E: before running the local experiment."
}
$m10Local = Join-Path $projectRoot '.m10-local'
New-Item -ItemType Directory -Path $m10Local -Force | Out-Null
python scripts/m10/frequency_baseline.py --revision (git rev-parse HEAD) --output (Join-Path $m10Local 'm10-smoke-metrics.json')
```
