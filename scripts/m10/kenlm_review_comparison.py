"""Replay the archived KenLM pair on frozen Bengali-script reviews."""

import argparse
import gzip
import json
from pathlib import Path
from time import perf_counter

from audit_ecomreviews import review_candidates, review_fingerprint, verify_workbook, workbook_reviews
from audit_informal_corpus import FILES, inspect
from kenlm_dialogue_comparison import (
    ROOT, bootstrap, prepare_comparison, read_news, score, summarize, train_model,
)
from kenlm_pilot import digest, write_json


def frozen_bengali_reviews(workbook, informal, news, audit):
    verify_workbook(workbook)
    if digest(workbook) != audit["workbook_sha256"]:
        raise ValueError("Workbook differs from the archived review audit.")
    _, _, candidates = review_candidates(
        row for _, rows in workbook_reviews(workbook) for row in rows
    )
    retained = sorted(candidates["bengali_only"] - informal - set(news))
    expected = audit["candidate_groups"]["bengali_only"]
    fingerprint = review_fingerprint(retained)
    targets = sum(len(row.split()) - 1 for row in retained)
    if (fingerprint, len(retained), targets) != (
        expected["retained_sha256"], expected["retained"], expected["next_word_targets"]
    ):
        raise ValueError("Bengali-script review benchmark does not match the archived audit.")
    return retained, fingerprint, targets


def verify_model(name, built, previous):
    for key in ("training_sha256", "arpa_sha256", "training_tokens", "vocabulary_size"):
        if built[key] != previous[key]:
            raise ValueError(
                f"Rebuilt {name} differs on {key}: {built[key]} != {previous[key]}. "
                "The review benchmark has not been scored."
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("workbook", "dialogue-archive", "banglatlit", "leipzig", "lmplz", "work",
                   "output", "environment"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    args.environment = json.loads(args.environment.read_bytes())
    args.corpus_audit = json.loads((ROOT / "evidence/corpus-audit.json").read_bytes())
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    old_metrics = json.loads((ROOT / "evidence/dialogue-comparison-metrics.json").read_bytes())
    review_audit = json.loads((ROOT / "evidence/ecomreviews-audit.json").read_bytes())

    _, _, _, mixes, report = prepare_comparison(args)
    _, informal = inspect(args.banglatlit / FILES[0])
    news = read_news(args.work / "pilot/train.txt")
    reviews, fingerprint, targets = frozen_bengali_reviews(args.workbook, informal, news, review_audit)
    print(f"Verified frozen Bengali-script reviews: {len(reviews):,} reviews, {targets:,} targets.",
          flush=True)

    models = {}
    for name, rows in mixes.items():
        print(f"Rebuilding and fingerprinting {name}.", flush=True)
        models[name], built = train_model(args.lmplz, rows, args.work, name)
        verify_model(name, built, old_metrics["training"][name])
        report["training"][name] = built
    print("Both model hashes matched. Scoring the held-out reviews.", flush=True)
    # The scorer uses the grouping ID, here assigned once per sorted review.
    counts = score(({"dialogue_id": i, "text": text} for i, text in enumerate(reviews, 1)), models)
    results = summarize(counts)
    if results["targets"] != targets or len(counts) != len(reviews):
        raise ValueError("Review coverage differs from the frozen target count.")
    results["paired_interval"] = bootstrap(counts, unit="review")
    report.update({"model_source_commit": old_metrics["git_commit"],
                   "review_audit_commit": review_audit["git_commit"],
                   "workbook_sha256": review_audit["workbook_sha256"],
                   "review_benchmark_sha256": fingerprint, "review_count": len(reviews),
                   "reviews": results, "elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(args.output / "review-comparison-metrics.json", report)
    paired = (json.dumps(dict(sorted(counts.items())), separators=(",", ":")) + "\n").encode()
    (args.output / "review-paired-counts.json.gz").write_bytes(gzip.compress(paired, mtime=0))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
