# M10 EComReviews-BD qualification

**Status:** Colab audit prepared. The full-source run is pending.

The [MixSarc audit](NATURAL_TEXT_EVALUATION.md) yielded no eligible rows. The next candidate is [EComReviews-BD on Zenodo](https://zenodo.org/records/22733565), DOI `10.5281/zenodo.22733565`, released under CC BY 4.0. Use the original `Product_Reviews_Main.xlsx` and require the published MD5 `28da92242b495ffd10a9f3137d1c0cca`. The report records its SHA-256 as well. Use this Zenodo record consistently when reproducing the experiment. The authors describe reviews collected from Daraz Bangladesh. Product reviews are naturally written consumer text and serve as a domain-specific test candidate.

## Qualification rules

- Read only the review-text field on identifiable response sheets. The audit records the sheet indices used. Run script classification on nonblank normalized reviews before exclusions to diagnose input composition.
- Count Bengali script alone, Bengali script with Latin letters, Latin alone, and neither. Apply the contact-pattern screen, Bengali-letter requirement, and 3–32-token length filter in that order. Record separate counts at each stage. These filters do not guarantee that a row contains no personal information.
- Deduplicate eligible normalized reviews and exclude exact normalized matches against the eligible BanglaTLit training pool and the pinned 6,000-sentence Leipzig training sample. Both input pools are conservative supersets of the realized training mixes. Record how many rows and targets remain in each group and hash sorted normalized text. Exact matching can miss near-duplicates.
- Latin letters indicate mixed script. The audit also counts rows with a Latin word of at least two letters to guide manual screening. A reviewer still needs to distinguish English from brand names, abbreviations, and Romanized Bengali before calling a subset a Bangla–English test.
- Retain aggregate counts and fingerprints. The temporary workbook remains outside Git. Keep the fixed dialogue benchmark and its results in the research record. A separate follow-up can freeze review evaluation groups and score the two existing training recipes.

[Open the CPU audit](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_ecomreviews_audit.ipynb) and save `ecomreviews-audit.json` after execution.
