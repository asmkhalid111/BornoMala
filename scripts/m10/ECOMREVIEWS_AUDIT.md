# M10 EComReviews-BD qualification

**Status:** Hosted Colab audit completed. Aggregate evidence is archived.

The [MixSarc audit](NATURAL_TEXT_EVALUATION.md) yielded no eligible rows. The next candidate is [EComReviews-BD on Zenodo](https://zenodo.org/records/22733565), DOI `10.5281/zenodo.22733565`, released under CC BY 4.0. Use the original `Product_Reviews_Main.xlsx` and require the published MD5 `28da92242b495ffd10a9f3137d1c0cca`. The report records its SHA-256 as well. Use this Zenodo record consistently when reproducing the experiment. The authors describe reviews collected from Daraz Bangladesh. Product reviews are naturally written consumer text and serve as a domain-specific test candidate.

## Qualification rules

- Read only the review-text field on identifiable response sheets. The audit records the sheet indices used. Run script classification on nonblank normalized reviews before exclusions to diagnose input composition.
- Count Bengali script alone, Bengali script with Latin letters, Latin alone, and neither. Apply the contact-pattern screen, Bengali-letter requirement, and 3–32-token length filter in that order. Record separate counts at each stage. These filters do not guarantee that a row contains no personal information.
- Deduplicate eligible normalized reviews and exclude exact normalized matches against the eligible BanglaTLit training pool and the pinned 6,000-sentence Leipzig training sample. Both input pools are conservative supersets of the realized training mixes. Record how many rows and targets remain in each group and hash sorted normalized text. Exact matching can miss near-duplicates.
- Latin letters indicate mixed script. The audit also counts rows with a Latin word of at least two letters to guide manual screening. A reviewer still needs to distinguish English from brand names, abbreviations, and Romanized Bengali before calling a subset a Bangla–English test.
- Retain aggregate counts and fingerprints. The temporary workbook remains outside Git. Keep the fixed dialogue benchmark and its results in the research record. A separate follow-up can freeze review evaluation groups and score the two existing training recipes.

[Open the CPU audit](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_ecomreviews_audit.ipynb) and save `ecomreviews-audit.json` after execution.

## Hosted Colab result

The [CPU run](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/aad6bb94a7da9cb63b53f3a45f84bb9ce1057df6/scripts/m10/colab_ecomreviews_audit.ipynb) read 20,685 source rows across 19 worksheets. The reported workbook MD5 matches the publisher's checksum. One exact match in eligible BanglaTLit was excluded from the Bengali-only group. No exact match was found in the Leipzig sample. The audit retained 5,762 Bengali-only reviews (57,217 next-word targets) and 1,673 mixed-script reviews (20,637 targets). Of the mixed-script candidates, 1,637 contain a Latin word of at least two letters.

The Bengali-script-only group can be carried forward as a naturally written review benchmark. The mixed-script group needs a deterministic manual sample to distinguish English words from Romanized Bangla, brands, and other Latin text. Preserve the audited group fingerprints when preparing evaluation sets. The current run measured eligibility and overlap. No model was scored.

[Aggregate audit](evidence/ecomreviews-audit.json)
