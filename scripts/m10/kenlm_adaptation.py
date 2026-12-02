"""Compare fixed-size KenLM training mixes on one frozen diagnostic test."""

import argparse
import json
from pathlib import Path

from kenlm_pilot import digest, stable_key, tokens, write_json

MASSIVE_REVISION = "cf8448dca459d700b8a250b270e57f6d1444bf3e"
HOLDOUT = Path(__file__).with_name("adaptation_holdout.json")
CONDITIONS = ("news_only", "news_commands", "news_commands_mixed")
REPLACE = {
    "আবহাওয়া": "weather", "অ্যালার্ম": "alarm", "অনুস্মারক": "reminder",
    "রিমাইন্ডার": "reminder", "ফোন": "phone", "কল": "call", "সময়": "time",
    "বার্তা": "message", "মেসেজ": "message", "ইমেইল": "email", "ইমেল": "email",
    "ক্যালেন্ডার": "calendar", "ছবি": "photo", "ঠিকানা": "address", "গান": "song",
    "ভিডিও": "video", "রেডিও": "radio", "খবর": "news", "মিটিং": "meeting",
    "তালিকা": "list", "সংবাদ": "news", "সঙ্গীত": "music", "স্ক্রিন": "screen",
}
REPLACE = {tokens(word): replacement for word, replacement in REPLACE.items()}


def load_utterances(path):
    from pyarrow.parquet import read_table

    return read_table(path, columns=["utt"]).column("utt").to_pylist()


def rows_from(texts):
    rows = {tokens(text) for text in texts if isinstance(text, str)}
    return {row for row in rows if 2 <= len(row.split()) <= 32}


def first_rows(rows, size):
    if len(rows) < size:
        raise ValueError(f"Need {size} usable rows, found {len(rows)}.")
    return sorted(rows, key=stable_key)[:size]


def mixed_variant(row):
    words = row.split()
    for index, word in enumerate(words):
        if word in REPLACE and any(
            "\u0980" <= char <= "\u09ff"
            for other in words[:index] + words[index + 1:] for char in other
        ):
            words[index] = REPLACE[word]
            return " ".join(words)
    return row


def prepare(pilot, output, train_path, test_path):
    authored = json.loads(HOLDOUT.read_bytes())
    authored = {name: first_rows(rows_from(rows), 16) for name, rows in authored.items()}
    news_test = rows_from((pilot / "news.txt").read_text(encoding="utf-8").splitlines())
    old_probes = {
        row for name in ("everyday", "mixed")
        for row in (pilot / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    }
    test_pool = rows_from(load_utterances(test_path))
    reserved = set().union(news_test, old_probes, *authored.values())
    tests = {
        "news": first_rows(news_test, 48),
        "commands": first_rows(test_pool - reserved, 80),
        **authored,
    }
    if sum(map(len, tests.values())) != len(set().union(*tests.values())):
        raise ValueError("Duplicate normalized sentences across test groups.")
    blocked = reserved | test_pool
    # Keep the same row budget after excluding overlaps with test data.
    news_source = sorted(rows_from((pilot / "train.txt").read_text(
        encoding="utf-8").splitlines()) - blocked, key=stable_key)
    news = news_source[:6000]
    if len(news) < 4200:
        raise ValueError("Not enough eligible news rows for the comparison.")
    news_kept = len(news) - 2000
    all_news = set(news)
    commands = first_rows(rows_from(load_utterances(train_path)) - blocked - all_news, 2000)
    used_variants = set(commands) | all_news | blocked
    augmented = []
    replacements = 0
    for row in commands:
        variant = mixed_variant(row)
        if variant not in used_variants:
            used_variants.add(variant)
            augmented.append(variant)
            replacements += 1
        else:
            augmented.append(row)
    if replacements < 20:
        raise ValueError(f"Only {replacements} eligible substitutions. Check the source data.")

    training = {
        "news_only": news,
        "news_commands": news[:news_kept] + commands,
        "news_commands_mixed": news[:news_kept] + augmented,
    }
    report = {"massive": {"revision": MASSIVE_REVISION, "train_sha256": digest(train_path),
                         "test_sha256": digest(test_path)},
              "authored_sha256": digest(HOLDOUT),
              "leipzig_pilot_manifest_sha256": digest(pilot / "manifest.json"),
              "replaced_command_rows": replacements, "conditions": {}}
    for name, train in training.items():
        directory = output / name
        directory.mkdir(parents=True, exist_ok=True)
        entries = {}
        for group, rows in {"train": train, **tests}.items():
            path = directory / f"{group}.txt"
            path.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
            entries[group] = {"sentences": len(rows),
                              "tokens": sum(len(row.split()) for row in rows),
                              "sha256": digest(path)}
        write_json(directory / "manifest.json", {"splits": entries})
        report["conditions"][name] = entries
    write_json(output / "adaptation-manifest.json", report)
    print(f"Prepared {len(news)} training rows per condition; translated {replacements} command tokens.")


def summarize(output):
    manifest = json.loads((output / "adaptation-manifest.json").read_bytes())
    conditions = {}
    for name in CONDITIONS:
        report = json.loads((output / name / "pilot-metrics.json").read_bytes())
        if report["data"]["splits"] != manifest["conditions"][name]:
            raise ValueError(f"Scored splits differ from recorded data for {name}.")
        conditions[name] = report
    if len({report["git_commit"] for report in conditions.values()}) != 1:
        raise ValueError("The model runs came from different commits.")
    write_json(output / "adaptation-metrics.json", {
        "data": manifest, "models": conditions,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pilot", type=Path)
    parser.add_argument("--massive-train", type=Path)
    parser.add_argument("--massive-test", type=Path)
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    if args.summarize:
        summarize(args.output)
    elif all((args.pilot, args.massive_train, args.massive_test)):
        prepare(args.pilot, args.output, args.massive_train, args.massive_test)
    else:
        parser.error("Provide --pilot, --massive-train, and --massive-test for preparation.")


if __name__ == "__main__":
    main()
