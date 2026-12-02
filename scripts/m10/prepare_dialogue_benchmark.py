"""Freeze a Bengali dialogue proxy and report overlap without exporting text."""

import argparse
from collections import Counter
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

from audit_informal_corpus import BENGALI_LETTER, CONTACT_PATTERN, TRAIN_SHA256, inspect
from kenlm_pilot import digest, tokens, write_json


DATASET_REVISION = "27ea717c9e5ff2b930890415817698a93bd82ea8"
ARCHIVE_SHA256 = "15240a30ff33169da50ceaf46d096dcb15df0f68c44d23691c92a69746feb55a"
TEST_MEMBER = PurePosixPath("dailydialogue_bn/test.jsonl")
LATIN = re.compile(r"[a-z]", re.ASCII)


def prepare_dialogues(archive_path):
    if digest(archive_path) != ARCHIVE_SHA256:
        raise ValueError("Dialogue archive does not match the publisher's SHA-256.")
    counts = Counter()
    seen = set()
    records = []
    with tarfile.open(archive_path, "r:bz2") as archive:
        members = [m for m in archive.getmembers()
                   if m.isfile() and PurePosixPath(m.name) == TEST_MEMBER]
        if len(members) != 1:
            raise ValueError("Expected exactly one publisher test JSONL file.")
        with io.TextIOWrapper(archive.extractfile(members[0]), encoding="utf-8") as source:
            for dialogue_id, line in enumerate(source, 1):
                counts["dialogues_in_source"] += 1
                turns = json.loads(line)["source"]
                if not isinstance(turns, list) or not all(isinstance(turn, str) for turn in turns):
                    raise ValueError(f"Invalid turn list in dialogue {dialogue_id}.")
                for turn_id, raw in enumerate(turns, 1):
                    counts["source_turns"] += 1
                    if CONTACT_PATTERN.search(raw):
                        counts["contact_like_turns_excluded"] += 1
                        continue
                    text = tokens(raw)
                    if not 3 <= len(text.split()) <= 32 or not BENGALI_LETTER.search(text):
                        counts["short_long_or_non_bengali_turns_excluded"] += 1
                        continue
                    if LATIN.search(text):
                        counts["latin_script_turns_excluded"] += 1
                        continue
                    if text in seen:
                        counts["duplicate_normalized_turns_excluded"] += 1
                        continue
                    seen.add(text)
                    records.append({"dialogue_id": dialogue_id, "turn_id": turn_id, "text": text})
    if not records:
        raise ValueError("No eligible turns found.")
    return records, dict(counts)


def write_frozen_set(records, path):
    with path.open("wb") as output:
        for row in records:
            output.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogue-archive", required=True, type=Path)
    parser.add_argument("--banglatlit-train", required=True, type=Path)
    parser.add_argument("--frozen-turns", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("Use a full source commit SHA.")
    records, counts = prepare_dialogues(args.dialogue_archive)
    if digest(args.banglatlit_train) != TRAIN_SHA256:
        raise ValueError("BanglaTLit training file checksum mismatch.")
    _, informal = inspect(args.banglatlit_train)
    texts = {row["text"] for row in records}
    write_frozen_set(records, args.frozen_turns)
    report = {
        "protocol": "m10-dialogue-proxy-v1",
        "git_commit": args.revision,
        "dataset_revision": DATASET_REVISION,
        "archive_sha256": ARCHIVE_SHA256,
        "frozen_turns_sha256": digest(args.frozen_turns),
        "dialogues_retained": len({row["dialogue_id"] for row in records}),
        "turns_retained": len(records),
        "next_word_targets": sum(len(row["text"].split()) - 1 for row in records),
        "exact_overlap_banglatlit_train": len(texts & informal),
        "banglatlit_train_sha256": TRAIN_SHA256,
        "filter_counts": counts,
    }
    write_json(args.report, report)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
