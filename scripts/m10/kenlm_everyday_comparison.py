"""Compare the archived M10 KenLM pair on original everyday Bangla messages."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from audit_informal_corpus import BENGALI_LETTER
from kenlm_dialogue_comparison import K, ROOT, prepare_comparison, score, summarize, train_model
from kenlm_pilot import digest, tokens, write_json
from kenlm_review_comparison import verify_model

BENCHMARK = ROOT / "everyday_bangla_pilot.json"


def normalize_benchmark(rows):
    messages = {"development": [], "evaluation": []}
    seen_ids = set()
    seen_texts = set()
    for row in rows:
        message_id = row["id"]
        normalized = tokens(row["text"])
        words = normalized.split()
        if (message_id in seen_ids or normalized in seen_texts or len(words) < 3
                or any(not BENGALI_LETTER.search(word) for word in words)):
            raise ValueError(f"Invalid or repeated benchmark message: {message_id}.")
        seen_ids.add(message_id)
        seen_texts.add(normalized)
        messages[row["split"]].append({"dialogue_id": message_id, "text": normalized})
    if any(not split for split in messages.values()):
        raise ValueError("The benchmark requires both development and evaluation messages.")
    return messages


def check_overlap(messages, blocked_rows):
    for split in messages.values():
        for row in split:
            if row["text"] in blocked_rows:
                raise ValueError(f"Exact normalized overlap for {row['dialogue_id']}.")


def review_example(row, index, models):
    words = row["text"].split()
    history = (["<s>"] + words[:index])[-2:]
    suggestions = {}
    for name, model in models.items():
        mapped = tuple(word if word == "<s>" or word in model.vocab else "<unk>"
                       for word in history)
        suggestions[name] = [word for word, _ in model.rank(mapped, K)]
    return {"id": row["dialogue_id"], "prefix": " ".join(words[:index]),
            "reference_next_word": words[index], "suggestions": suggestions}


def build_verified_pair(args):
    messages = normalize_benchmark(json.loads(BENCHMARK.read_bytes()))
    dialogues, news_diagnostic, probes, mixes, report = prepare_comparison(args)
    blocked_rows = ({row["text"] for row in dialogues} | set(news_diagnostic)
                    | set().union(*mixes.values(), *probes.values()))
    check_overlap(messages, blocked_rows)
    archived = json.loads((ROOT / "evidence/dialogue-comparison-metrics.json").read_bytes())
    models = {}
    for name, training in mixes.items():
        print(f"Rebuilding and fingerprinting {name}.", flush=True)
        models[name], built = train_model(args.lmplz, training, args.work, name)
        verify_model(name, built, archived["training"][name])
        report["training"][name] = built
    report["model_source_commit"] = archived["git_commit"]
    return messages, models, report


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

    messages, models, report = build_verified_pair(args)

    evaluation = messages["evaluation"]
    counts = score(evaluation, models)
    results = summarize(counts)
    expected_targets = sum(len(row["text"].split()) - 1 for row in evaluation)
    if len(counts) != len(evaluation) or results["targets"] != expected_targets:
        raise ValueError("Scored evaluation coverage differs from the frozen messages.")
    report.update({"everyday_benchmark_sha256": digest(BENCHMARK),
                   "development_messages": len(messages["development"]),
                   "evaluation_messages": len(evaluation),
                   "evaluation": results,
                   "elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(args.output / "everyday-metrics.json", report)
    write_json(args.output / "everyday-paired-counts.json", counts)
    samples = [review_example(row, len(row["text"].split()) // 2, models)
               for row in evaluation[::4]]
    write_json(args.output / "everyday-suggestion-review.json", {
        "development_example": review_example(messages["development"][0], 4, models),
        "evaluation_sample": samples,
    })
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
