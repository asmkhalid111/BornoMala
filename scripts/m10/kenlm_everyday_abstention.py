"""Check when suppressing KenLM next-word suggestions helps on the everyday pilot."""

import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from kenlm_dialogue_comparison import ROOT
from kenlm_everyday_comparison import BENCHMARK, build_verified_pair
from kenlm_pilot import digest, write_json

POLICIES = ("always", "known_last_word", "observed_context", "observed_full_context")


def policy_decisions(model, history):
    last_word = history[-1:]
    known_last_word = last_word[0] in model.vocab
    observed_full_context = bool(model.explicit.get(history))
    observed_last_word = bool(model.explicit.get(last_word))
    return (True, known_last_word, observed_full_context or observed_last_word,
            observed_full_context)


def score_policies(messages, models, policies=POLICIES):
    selected = [(policy, POLICIES.index(policy)) for policy in policies]
    counts = {}
    for row in messages:
        words = ["<s>", *row["text"].split()]
        model_counts = {name: {policy: Counter(shown=0, hits=0) for policy in policies}
                        for name in models}
        for index in range(2, len(words)):
            history = tuple(words[index - 2:index])
            for name, model in models.items():
                hit = words[index] in model.predict(history)
                decisions = policy_decisions(model, history)
                for policy, decision_index in selected:
                    show = decisions[decision_index]
                    model_counts[name][policy]["shown"] += show
                    model_counts[name][policy]["hits"] += show and hit
        counts[row["dialogue_id"]] = {"targets": len(words) - 2, "models": model_counts}
    return counts


def summarize_policies(counts, models, policies=POLICIES):
    targets = sum(row["targets"] for row in counts.values())
    results = {}
    for name in models:
        baseline_hits = sum(row["models"][name]["always"]["hits"] for row in counts.values())
        results[name] = {}
        for policy in policies:
            shown = sum(row["models"][name][policy]["shown"] for row in counts.values())
            hits = sum(row["models"][name][policy]["hits"] for row in counts.values())
            hidden_hits = baseline_hits - hits
            results[name][policy] = {
                "shown": shown, "hits": hits, "hidden_hits": hidden_hits,
                "hidden_misses": targets - shown - hidden_hits,
                "coverage": shown / targets,
                "hit_rate_when_shown": hits / shown if shown else None,
                "hit_rate_all_targets": hits / targets,
            }
    return results, targets


def verify_baseline(counts, results, targets, models, metrics):
    expected = metrics["evaluation"]
    paired = json.loads((ROOT / "evidence/everyday-paired-counts.json").read_bytes())
    if targets != expected["targets"] or counts.keys() != paired.keys():
        raise ValueError("Evaluation positions differ from the archived everyday pilot.")
    for name in models:
        always = results[name]["always"]
        if always["shown"] != targets or always["hits"] != expected[f"{name}_hits"]:
            raise ValueError(f"Always-show totals differ for {name}.")
        for message_id, row in counts.items():
            previous = paired[message_id]
            if (row["targets"] != previous["targets"]
                    or row["models"][name]["always"]["hits"] != previous[f"{name}_hits"]):
                raise ValueError(f"Always-show baseline differs for {name}, {message_id}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("dialogue-archive", "banglatlit", "leipzig", "lmplz", "work",
                   "output", "environment"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    args.environment = json.loads(args.environment.read_bytes())
    args.corpus_audit = json.loads((ROOT / "evidence/corpus-audit.json").read_bytes())
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()

    metrics = json.loads((ROOT / "evidence/everyday-metrics.json").read_bytes())
    benchmark_hash = digest(BENCHMARK)
    if benchmark_hash != metrics["everyday_benchmark_sha256"]:
        raise ValueError("Everyday pilot benchmark fingerprint differs from the archive.")
    messages, models, report = build_verified_pair(args)
    counts = score_policies(messages["evaluation"], models)
    results, targets = summarize_policies(counts, models)
    verify_baseline(counts, results, targets, models, metrics)
    report.update({"everyday_benchmark_sha256": benchmark_hash,
                   "baseline_run_commit": metrics["git_commit"], "evaluation_targets": targets,
                   "evaluation_messages": len(counts), "policies": results,
                   "elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(args.output / "everyday-abstention-metrics.json", report)
    write_json(args.output / "everyday-abstention-paired-counts.json", counts)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
