"""Score frozen, independently written Bangla messages with fixed display rules."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
from time import perf_counter

from audit_informal_corpus import BENGALI_LETTER, CONTACT_PATTERN, FILES, inspect
from kenlm_dialogue_comparison import ROOT, prepare_comparison, read_news, score, train_model
from kenlm_everyday_abstention import score_policies, summarize_policies
from kenlm_everyday_comparison import BENCHMARK
from kenlm_pilot import digest, tokens, write_json
from kenlm_review_abstention import MODEL, POLICIES
from kenlm_review_comparison import verify_model

REQUIRED_COLUMNS = {"writer_id", "prompt_id", "message_text"}
WRITER_ID = re.compile(r"W[0-9]{3,6}")
PROMPT_ID = re.compile(r"[AB](0[1-9]|10)")
LATIN = re.compile(r"[a-z]", re.IGNORECASE | re.ASCII)


def prepare_messages(path, reserved):
    candidates = {}
    filters = Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        csv_rows = csv.DictReader(source, strict=True)
        columns = csv_rows.fieldnames or []
        if not REQUIRED_COLUMNS.issubset(columns) or len(set(columns)) != len(columns):
            raise ValueError("CSV needs unique writer_id, prompt_id and message_text columns.")
        for row in csv_rows:
            filters["input_rows"] += 1
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row ending at line {csv_rows.line_num}.")
            raw = row["message_text"].strip()
            if not raw:
                filters["blank_rows"] += 1
                continue
            writer, prompt = row["writer_id"].strip(), row["prompt_id"].strip()
            if not WRITER_ID.fullmatch(writer) or not PROMPT_ID.fullmatch(prompt):
                raise ValueError(f"Invalid writer or prompt code at CSV line {csv_rows.line_num}.")
            if row.get("requested_mode", "everyday").strip() != "everyday":
                filters["other_requested_modes"] += 1
                continue
            if row.get("observed_mode", "").strip() not in {"", "everyday"}:
                filters["other_observed_modes"] += 1
                continue
            if CONTACT_PATTERN.search(raw):
                filters["contact_like_rows"] += 1
                continue
            normalized = tokens(raw)
            if LATIN.search(raw) or not BENGALI_LETTER.search(normalized) or len(normalized.split()) < 3:
                filters["unsupported_script_or_short_rows"] += 1
                continue
            key = (writer, prompt)
            if key in candidates:
                raise ValueError(f"Duplicate eligible writer/prompt pair at CSV line {csv_rows.line_num}.")
            candidates[key] = normalized

    seen = set()
    messages = []
    for (writer, prompt), normalized in sorted(candidates.items()):
        if normalized in reserved:
            filters["exact_overlap_rows"] += 1
        elif normalized in seen:
            filters["normalized_duplicates"] += 1
        else:
            seen.add(normalized)
            messages.append({"dialogue_id": f"{writer}-{prompt}", "text": normalized})
    if not messages:
        raise ValueError("No eligible everyday Bangla messages remained after screening.")
    filters["retained_messages"] = len(messages)
    return messages, dict(filters)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("messages", "dialogue-archive", "banglatlit", "leipzig", "lmplz",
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

    archived = json.loads((evidence / "dialogue-comparison-metrics.json").read_bytes())
    dialogues, news_diagnostic, probes, mixes, report = prepare_comparison(args)
    _, informal_pool = inspect(args.banglatlit / FILES[0])
    authored = {tokens(row["text"]) for row in json.loads(BENCHMARK.read_bytes())}
    reserved = ({row["text"] for row in dialogues} | set(news_diagnostic) | informal_pool
                | set(read_news(args.work / "pilot/train.txt")) | authored
                | set().union(*probes.values(), *mixes.values()))
    messages, filters = prepare_messages(args.messages, reserved)
    print(f"Eligible messages: {len(messages):,}. Rebuilding the archived model.", flush=True)
    model, trained = train_model(args.lmplz, mixes[MODEL], args.work, MODEL)
    verify_model(MODEL, trained, archived["training"][MODEL])
    report["training"][MODEL] = trained
    models = {MODEL: model}
    counts = score_policies(messages, models, POLICIES)
    results, targets = summarize_policies(counts, models, POLICIES)
    always = results[MODEL]["always"]
    ordinary = score(messages, models)
    if (always["shown"] != targets
            or any(row["targets"] != ordinary[key]["targets"]
                   or row["models"][MODEL]["always"]["hits"] != ordinary[key][f"{MODEL}_hits"]
                   for key, row in counts.items())):
        raise ValueError("Always-show results differ from the archived ranking implementation.")

    report.update({"input_csv_sha256": digest(args.messages),
                   "model_source_commit": archived["git_commit"], "filters": filters,
                   "writer_count": len({r["dialogue_id"].split("-")[0] for r in messages}),
                   "prompt_count": len({r["dialogue_id"].split("-")[1] for r in messages}),
                   "evaluation_targets": targets, "policies": results,
                   "elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(args.output / "written-message-metrics.json", report)
    # Report anonymous row numbers. The participant-to-row mapping stays with the input.
    paired = {str(index): row for index, row in enumerate(counts.values(), 1)}
    write_json(args.output / "written-message-paired-counts.json", paired)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
