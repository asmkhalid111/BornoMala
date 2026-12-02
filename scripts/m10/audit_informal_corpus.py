"""Measure BanglaTLit research data coverage without exporting comment text."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

from kenlm_pilot import digest, tokens, write_json


DATASET_REVISION = "22cacbaac72bf6ee828f9d6be1e28bfd7a84843f"
TRAIN_SHA256 = "b0c8b7bff33b6cb5edb20902b933a6d8a980173370cf2ac05b283ad3ae8f23da"
FILES = ("BanglaTLit_train.csv", "BanglaTLiT_val.csv", "BanglaTLiT_test.csv")
BENGALI_LETTER = re.compile(r"[\u0985-\u09b9\u09ce\u09dc-\u09df\u09f0-\u09f1]")
LATIN_WORD = re.compile(r"[a-z]{2,}(?:'[a-z]+)?\Z")
CONTACT_PATTERN = re.compile(r"https?://|www\.|@\w|(?:\d[ .().-]?){7,}", re.IGNORECASE)


def inspect(path):
    counts = Counter()
    eligible = set()
    csv.field_size_limit(2_000_000)
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if "text_bengali" not in (reader.fieldnames or ()):
            raise ValueError(f"{path.name} is missing the documented text_bengali column.")
        for record in reader:
            counts["input_rows"] += 1
            if None in record or any(value is None for value in record.values()):
                raise ValueError(f"Incomplete CSV row in {path.name}.")
            raw = record["text_bengali"]
            if CONTACT_PATTERN.search(raw):
                counts["excluded_contact_like_rows"] += 1
                continue
            normalized = tokens(raw)
            if not 3 <= len(normalized.split()) <= 32 or not BENGALI_LETTER.search(normalized):
                counts["excluded_length_or_script"] += 1
                continue
            if normalized in eligible:
                counts["normalized_duplicates"] += 1
                continue
            eligible.add(normalized)
    return dict(counts), eligible


def composition(rows):
    mixed = sum(any(LATIN_WORD.fullmatch(word) for word in row.split()) for row in rows)
    return {"rows_with_bengali_and_latin_words": mixed, "rows_without_latin_words": len(rows) - mixed}


def audit(directory, revision):
    if digest(directory / FILES[0]) != TRAIN_SHA256:
        raise ValueError("BanglaTLit training file does not match the published SHA-256.")
    summaries = {}
    data = {}
    for label, filename in zip(("train", "validation", "test"), FILES):
        path = directory / filename
        counts, data[label] = inspect(path)
        summaries[label] = {"file": filename, "sha256": digest(path),
                            "filter_counts": counts, **composition(data[label])}
    # Retain both original exploratory probes as diagnostics, outside training.
    project_probes = {tokens(text)
                      for name in ("pilot_holdout.json", "adaptation_holdout.json")
                      for rows in json.loads(Path(__file__).with_name(name).read_bytes()).values()
                      for text in rows}
    overlaps = {f"{a}_vs_{b}": len(data[a] & data[b])
                for a, b in (("train", "validation"), ("train", "test"), ("validation", "test"))}
    overlaps["train_vs_project_probes"] = len(data["train"] & project_probes)
    clean_train = data["train"] - data["validation"] - data["test"] - project_probes
    return {"git_commit": revision, "dataset_revision": DATASET_REVISION,
            "published_splits": summaries, "exact_normalized_overlaps": overlaps,
            "train_after_reserving_benchmarks": composition(clean_train)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("Use an exact BornoMala commit SHA.")
    report = audit(args.data, args.revision)
    write_json(args.output, report)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
