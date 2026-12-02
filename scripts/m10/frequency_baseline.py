"""Run the dependency-free M10 environment smoke test."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata


def tokenize(text):
    return unicodedata.normalize("NFC", text).split()


def evaluate(fixture, k):
    train = [tokenize(sentence) for sentence in fixture["train"]]
    test = [tokenize(sentence) for sentence in fixture["test"]]
    if not train or not test or any(len(row) < 2 for row in train + test):
        raise ValueError("Both splits need sentences of at least two tokens.")
    if set(map(tuple, train)) & set(map(tuple, test)):
        raise ValueError("Training and test share a normalized sentence.")

    counts = Counter(word for sentence in train for word in sentence)
    predictions = sorted(counts, key=lambda word: (-counts[word], word))[:k]
    targets = [word for sentence in test for word in sentence[1:]]
    hits = sum(word in predictions for word in targets)
    return {
        "train_sentences": len(train),
        "test_sentences": len(test),
        "train_vocabulary": len(counts),
        "evaluated_targets": len(targets),
        "out_of_vocabulary_targets": sum(word not in counts for word in targets),
        "predictions": predictions,
        "hits_at_k": hits,
        "hit_rate_at_k": hits / len(targets),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True, help="Exact checkout commit SHA")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("--revision must be a 40-character lowercase Git commit SHA")

    source = Path(__file__).with_name("smoke-fixture.json").read_bytes()
    fixture = json.loads(source)
    report = {
        "purpose": "environment smoke test",
        "git_commit": args.revision,
        "fixture_version": fixture["version"],
        "fixture_sha256": hashlib.sha256(source).hexdigest(),
        "k": 3,
        "metrics": evaluate(fixture, k=3),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(
        (json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    )
    print(json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
