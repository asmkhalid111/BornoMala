"""Validate KenLM suggestion display rules on the frozen customer reviews."""

import argparse
import gzip
import json
from pathlib import Path
from time import perf_counter

from audit_informal_corpus import FILES, inspect
from kenlm_dialogue_comparison import ROOT, prepare_comparison, read_news, train_model
from kenlm_everyday_abstention import score_policies, summarize_policies
from kenlm_pilot import write_json
from kenlm_review_comparison import frozen_bengali_reviews, verify_model

MODEL = "news_plus_informal"
POLICIES = ("always", "known_last_word", "observed_context")


def verify_baseline(counts, paired):
    if counts.keys() != paired.keys():
        raise ValueError("Review identifiers differ from the archived benchmark.")
    for review_id, row in counts.items():
        baseline = row["models"][MODEL]["always"]
        old = paired[review_id]
        if (row["targets"] != old["targets"] or baseline["shown"] != old["targets"]
                or baseline["hits"] != old[f"{MODEL}_hits"]):
            raise ValueError(f"Always-show counts differ for review {review_id}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("workbook", "dialogue-archive", "banglatlit", "leipzig", "lmplz",
                   "work", "output", "environment"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    args.environment = json.loads(args.environment.read_bytes())
    evidence = ROOT / "evidence"
    args.corpus_audit = json.loads((evidence / "corpus-audit.json").read_bytes())
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()

    archived = json.loads((evidence / "review-comparison-metrics.json").read_bytes())
    audit = json.loads((evidence / "ecomreviews-audit.json").read_bytes())
    _, _, _, mixes, report = prepare_comparison(args)
    _, informal = inspect(args.banglatlit / FILES[0])
    news = read_news(args.work / "pilot/train.txt")
    reviews, fingerprint, expected_targets = frozen_bengali_reviews(
        args.workbook, informal, news, audit
    )
    if fingerprint != archived["review_benchmark_sha256"]:
        raise ValueError("Review fingerprint differs from the archived model comparison.")
    if set(reviews).intersection(mixes[MODEL]):
        raise ValueError("Review text overlaps the rebuilt informal model training rows.")

    print(f"Verified frozen review set: {len(reviews):,} reviews.", flush=True)
    model, trained = train_model(args.lmplz, mixes[MODEL], args.work, MODEL)
    verify_model(MODEL, trained, archived["training"][MODEL])
    report["training"][MODEL] = trained
    models = {MODEL: model}
    records = ({"dialogue_id": str(index), "text": text}
               for index, text in enumerate(reviews, 1))
    counts = score_policies(records, models, POLICIES)
    results, targets = summarize_policies(counts, models, POLICIES)
    with gzip.open(evidence / "review-paired-counts.json.gz", "rt", encoding="utf-8") as handle:
        verify_baseline(counts, json.load(handle))
    if targets != expected_targets or results[MODEL]["always"]["hits"] != archived["reviews"][f"{MODEL}_hits"]:
        raise ValueError("Always-show totals differ from the archived review comparison.")

    report.update({"workbook_sha256": audit["workbook_sha256"],
                   "review_audit_commit": audit["git_commit"],
                   "review_benchmark_sha256": fingerprint,
                   "baseline_run_commit": archived["git_commit"],
                   "model_source_commit": archived["model_source_commit"],
                   "evaluation_reviews": len(reviews), "evaluation_targets": targets,
                   "policies": results, "elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(args.output / "review-abstention-metrics.json", report)
    paired = (json.dumps(counts, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (args.output / "review-abstention-paired-counts.json.gz").write_bytes(
        gzip.compress(paired, mtime=0)
    )
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
