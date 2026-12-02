# M10 informal data qualification

News only, MASSIVE commands, and substitutions were evaluated at `339cb78274ffb873934cad929000f12d0c279584`. The mixed-script probe yielded 4, 5, and 6 top-three hits out of 79. The test had 16 authored sentences. This audit checks a larger candidate corpus before using it to train a predictor.

## Candidate and provenance

Use the published files from [BanglaTLit at 22cacba](https://huggingface.co/datasets/aplycaebous/BanglaTLit/tree/22cacbaac72bf6ee828f9d6be1e28bfd7a84843f), listed as MIT, and cite [Fahim et al. (2024)](https://aclanthology.org/2024.findings-emnlp.859/). The Bengali text is back-transliterated from informal Roman-script Bangla. It is a proxy for everyday typing. Latin words may be English, names, abbreviations, or residual romanization. Text-bearing fields are downloaded to Colab temporarily; the audit exports aggregate counts and hashes.

BanglaMix is a separate candidate. Its authors' [repository](https://github.com/smahmuddz/BanglaMix) says the public release does not redistribute original comment text and points to a rehydration workflow. This audit uses BanglaTLit only. Review upstream text rights before distributing training-derived models or examples.

## How to use the result

- Check the count of unique eligible rows after removing exact normalized overlaps with published validation and test rows and the project's earlier authored probes. The simple contact-pattern and length checks limit the audit sample and cannot guarantee de-identification.
- Use the mixed-script count to decide if manual annotation of a representative sample is worthwhile. Before a mixed-script benchmark, verify whether Latin words are intentional English and keep source or writer groups apart where source metadata makes that possible.
- Preserve a larger independent evaluation source before selecting a model. The official validation and test files help detect leakage within this corpus and do not supply independent real-chat evidence.

[Open the CPU audit notebook](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_informal_corpus_audit.ipynb) and download `corpus-audit.json` after the cell completes.
