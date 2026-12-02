# M10 public dialogue evaluation proxy

**Status:** Benchmark selected and preparation implemented. The full-source Colab manifest must be verified before scoring models.

## Dataset

Use only the published test split of [BUET CSE NLP's DailyDialogue Bengali release](https://huggingface.co/datasets/csebuetnlp/dailydialogue_bn) at revision `27ea717c9e5ff2b930890415817698a93bd82ea8`. Cite Bhattacharjee et al., [BanglaNLG and BanglaT5](https://aclanthology.org/2023.findings-eacl.54/) (2023), and the underlying DailyDialog work as credited by the authors. The release is marked CC BY-NC-SA 4.0. This experiment uses it for non-commercial research evaluation. Keep dialogue text outside Git and publish aggregate outputs. Corpus permissions for other uses are separate from this evaluation.

The release contains dialogue translated from English into Bengali. It is independent of the corpora deliberately selected for KenLM training, subject to the overlap checks. It serves as a conversational proxy. It cannot establish accuracy on natively written informal Bangla, natural Bangla–English switching, or keystroke savings. The prior authored probes and news test remain diagnostics. The participant materials remain available if a later study needs recordings of native typing.

## Freeze rules

1. Check the archive against the publisher SHA-256 `15240a30ff33169da50ceaf46d096dcb15df0f68c44d23691c92a69746feb55a`. Read only `dailydialogue_bn/test.jsonl`, using the list in each record's `source` field.
2. Keep unique normalized Bengali-script turns of 3–32 tokens. Omit any turn with Latin letters or a contact-like pattern. Keep the first occurrence of a duplicate in publisher order. Record dialogue and turn identifiers and fingerprint their canonical JSONL encoding. A turn is its own prediction context and the first word is excluded from scoring.
3. Record exact normalized overlap against the pinned eligible BanglaTLit training rows. Before constructing either model's training sample, exclude **all** frozen turns verbatim from every candidate training corpus, including Leipzig and filtered BanglaTLit. Log the exclusion counts and limitations of exact matching. Keep the evaluation set fixed.
4. In the next run, recreate the benchmark and compare its fingerprint against the archived manifest before scoring. Compare top-three hit rates on the held-out dialogue, report pairs by dialogue ID for uncertainty estimates, and state that the paper's independent benchmark for real informal or mixed-script writing is still open.

Open the [CPU freeze notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_dialogue_benchmark.ipynb). Download `dialogue-benchmark-manifest.json` when the run finishes. This notebook prepares data and checks overlap. It does not build or train KenLM.
