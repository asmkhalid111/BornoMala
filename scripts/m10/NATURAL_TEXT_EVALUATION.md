# M10 naturally written text evaluation

**Status:** MixSarc qualification completed. The pinned release yielded no eligible rows for this evaluation.

Use [MixSarc](https://huggingface.co/datasets/ajwad-abrar/MixSarc) as a candidate for a naturally written mixed-script stress test. The authors describe social-media text labeled for humor, sarcasm, offensiveness, and vulgarity. Use the [pinned public copy](https://huggingface.co/datasets/r1f4/MixSarc/commit/16cbe986ca2def0fd23d61887726c0808f13fc7f) for non-commercial research evaluation under the listed CC BY-NC-SA 4.0 license. The labels and domain limit the conclusions we can draw about ordinary keyboard messages. The notebook retains no raw comments and exports counts and digests.

- Apply the existing normalizer, a 3–32 token filter, a Bengali-letter requirement, and the existing contact-pattern exclusion. Merge duplicates by normalized text and retain a flag if any published duplicate has a positive vulgar or offensive label.
- Classify rows using a Latin-script token heuristic. A Latin-script token may be an English word, a name, an abbreviation, or Romanized Bangla. Count unflagged rows without assuming that absence of a label guarantees suitability.
- Look for exact normalized matches against the eligible BanglaTLit training pool and the 6,000-sentence Leipzig source sample for the previous models. These supersets provide conservative exclusions for the two realized training mixes. Exact comparison does not detect all near-duplicates.
- If enough candidates remain, review a deterministic sample for actual Bangla–English switching, record the review rules, and freeze the test before scoring the same two models. A separate candidate for written Bangla is [EComReviews-BD](https://data.mendeley.com/datasets/77dpfy4h9p/1), currently unaudited. Reviews represent consumer writing and call for a domain caveat. Neither public candidate replaces testing ordinary messages.

Open the [CPU audit](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/research/m10-contextual-prediction/scripts/m10/colab_mixsarc_audit.ipynb) and save `mixsarc-audit.json`.

## Hosted Colab result

The [audit run](https://colab.research.google.com/github/asmkhalid111/BornoMala/blob/395f2baa2ade5d7dc68bd830199c9d42d9db4618/scripts/m10/colab_mixsarc_audit.ipynb) read 9,087 rows. It excluded 15 under the contact-pattern screen. All remaining 9,072 failed the combined 3–32-token or Bengali-letter check. The report combines these two reasons, so the counts do not identify how many rows failed each condition. Both script groups are empty. There were no eligible rows to compare against the training pools or to score.

Exclude this MixSarc release from the intended Bengali-script-plus-English benchmark under the current protocol. Keep the negative result with the [aggregate audit](evidence/mixsarc-audit.json). For the next candidate, record separate rejection counts for length and script so a similar result is easier to diagnose.
