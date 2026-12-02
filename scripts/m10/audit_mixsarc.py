"""Screen a pinned MixSarc release for a mixed-script evaluation."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

from audit_informal_corpus import BENGALI_LETTER, CONTACT_PATTERN, LATIN_WORD, TRAIN_SHA256, inspect
from kenlm_pilot import digest, prepare, tokens, write_json


REVISION = "16cbe986ca2def0fd23d61887726c0808f13fc7f"


def audit(csv_path, informal, news, commit):
    counts = Counter()
    distinct = {}
    source = csv_path.open(encoding="utf-8-sig", newline="")
    with source:
        reader = csv.DictReader(source, strict=True)
        fields = {name.strip().lower(): name for name in (reader.fieldnames or ())}
        if not {"sentence", "offensive", "vulgar"} <= fields.keys():
            raise ValueError("MixSarc file is missing its documented text or label fields.")
        for row in reader:
            counts["source_rows"] += 1
            raw = row[fields["sentence"]]
            if raw is None:
                raise ValueError("CSV contains a row without a sentence field.")
            if CONTACT_PATTERN.search(raw):
                counts["contact_like_rows_excluded"] += 1
                continue
            text = tokens(raw)
            if not 3 <= len(text.split()) <= 32 or not BENGALI_LETTER.search(text):
                counts["length_or_bengali_script_rows_excluded"] += 1
                continue
            labels = [row[fields[label]] for label in ("offensive", "vulgar")]
            if any(label not in ("0", "1") for label in labels):
                raise ValueError("Expected binary offensive and vulgar tags.")
            if text in distinct:
                counts["normalized_duplicate_rows"] += 1
            distinct[text] = distinct.get(text, False) or "1" in labels

    groups = {"bengali_without_latin_words": Counter(), "bengali_with_latin_words": Counter()}
    for text, flagged in distinct.items():
        mixed = any(LATIN_WORD.fullmatch(word) for word in text.split())
        group = groups["bengali_with_latin_words" if mixed else "bengali_without_latin_words"]
        group["unique_rows"] += 1
        in_informal = text in informal
        in_news = text in news
        group["exact_overlap_banglatlit"] += in_informal
        group["exact_overlap_leipzig_sample"] += in_news
        group["exact_overlap_either"] += in_informal or in_news
        if not (in_informal or in_news):
            group["rows_after_exact_overlap_exclusions"] += 1
            group["unflagged_rows_after_exact_overlap_exclusions"] += not flagged
            group["possible_next_word_targets"] += len(text.split()) - 1
    return {"git_commit": commit, "mixsarc_revision": REVISION, "mixsarc_sha256": digest(csv_path),
            "filter_counts": dict(counts), "script_groups": {k: dict(v) for k, v in groups.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("mixsarc", "banglatlit", "leipzig", "work", "output"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("Use a full BornoMala commit SHA.")
    if digest(args.banglatlit) != TRAIN_SHA256:
        raise ValueError("BanglaTLit train file checksum mismatch.")
    _, informal = inspect(args.banglatlit)
    prepare(args.leipzig, args.work)
    news_path = args.work / "train.txt"
    report = audit(args.mixsarc, informal, set(news_path.read_text(encoding="utf-8").splitlines()),
                   args.revision)
    report["banglatlit_train_sha256"] = TRAIN_SHA256
    report["leipzig_sample_sha256"] = digest(news_path)
    write_json(args.output, report)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
