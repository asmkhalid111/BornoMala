"""Qualify original Bangladeshi customer reviews for held-out evaluation."""

import argparse
from collections import Counter
from hashlib import file_digest, md5, sha256
import json
from pathlib import Path
import re

from audit_informal_corpus import BENGALI_LETTER, CONTACT_PATTERN, LATIN_WORD, TRAIN_SHA256, inspect
from kenlm_pilot import digest, prepare, tokens, write_json


RECORD = "22733565"
WORKBOOK_MD5 = "28da92242b495ffd10a9f3137d1c0cca"
HEADERS = {"review", "reviewtext", "reviews", "customerreview", "customerreviewtext", "reviewcontent"}
LATIN = re.compile(r"[a-z]", re.ASCII)
GROUPS = ("bengali_only", "bengali_and_latin", "latin_only", "neither")


def header_key(cell):
    return re.sub(r"[^a-z]", "", str(cell).strip().lower()) if isinstance(cell, str) else ""


def workbook_reviews(path):
    from openpyxl import load_workbook

    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        for index, sheet in enumerate(book.worksheets, 1):
            rows = sheet.iter_rows(values_only=True)
            for _ in range(10):
                row = next(rows, ())
                matches = [col for col, cell in enumerate(row) if header_key(cell) in HEADERS]
                if len(matches) > 1:
                    raise ValueError(f"Ambiguous review columns in sheet {index}.")
                if matches:
                    column, = matches
                    yield index, (row[column] if len(row) > column else None for row in rows if any(
                        cell is not None for cell in row
                    ))
                    break
    finally:
        book.close()


def script_group(text):
    bn = BENGALI_LETTER.search(text) is not None
    latin = LATIN.search(text) is not None
    if bn and latin:
        return "bengali_and_latin"
    if bn:
        return "bengali_only"
    return "latin_only" if latin else "neither"


def review_candidates(reviews):
    counted = Counter()
    scripts = dict.fromkeys(GROUPS, 0)
    candidates = {"bengali_only": set(), "bengali_and_latin": set()}
    for raw in reviews:
        counted["source_rows"] += 1
        if not isinstance(raw, str) or not raw.strip():
            counted["blank_or_nontext_excluded"] += 1
            continue
        text = tokens(raw)
        group = script_group(text)
        scripts[group] += 1
        if CONTACT_PATTERN.search(raw):
            counted["contact_like_excluded"] += 1
            continue
        if group not in candidates:
            counted["no_bengali_letters_excluded"] += 1
            continue
        if not 3 <= len(text.split()) <= 32:
            counted["length_excluded"] += 1
            continue
        if text in candidates[group]:
            counted["duplicate_normalized_rows_excluded"] += 1
        candidates[group].add(text)

    return counted, scripts, candidates


def review_fingerprint(rows):
    fingerprint = sha256()
    for row in sorted(rows):
        fingerprint.update((row + "\n").encode("utf-8"))
    return fingerprint.hexdigest()


def summarize(reviews, informal, news):
    counted, scripts, candidates = review_candidates(reviews)
    result = {}
    for group, rows in candidates.items():
        retained = rows - informal - news
        result[group] = {
            "unique_before_training_overlap": len(rows),
            "exact_overlap_banglatlit": len(rows & informal),
            "exact_overlap_leipzig_sample": len(rows & news),
            "exact_overlap_either": len(rows) - len(retained),
            "retained": len(retained),
            "next_word_targets": sum(len(row.split()) - 1 for row in retained),
            "retained_sha256": review_fingerprint(retained),
        }
    result["bengali_and_latin"]["retained_with_latin_word_at_least_two_letters"] = sum(
        any(LATIN_WORD.fullmatch(word) for word in row.split())
        for row in candidates["bengali_and_latin"] - informal - news
    )
    return {"filter_counts": dict(counted), "source_script_counts": scripts, "candidate_groups": result}


def verify_workbook(path):
    with path.open("rb") as stream:
        workbook_md5 = file_digest(stream, lambda: md5(usedforsecurity=False)).hexdigest()
    if workbook_md5 != WORKBOOK_MD5:
        raise ValueError("Workbook differs from the checksum published by Zenodo.")
    return workbook_md5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("workbook", "banglatlit", "leipzig", "work", "output"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("Use the full BornoMala commit SHA.")
    workbook_md5 = verify_workbook(args.workbook)
    if digest(args.banglatlit) != TRAIN_SHA256:
        raise ValueError("BanglaTLit training file checksum mismatch.")
    _, informal = inspect(args.banglatlit)
    prepare(args.leipzig, args.work)
    news_path = args.work / "train.txt"
    news = set(news_path.read_text(encoding="utf-8").splitlines())
    sheets = []
    report = summarize((row for index, rows in workbook_reviews(args.workbook)
                        for row in record_sheet(sheets, index, rows)), informal, news)
    if not sheets or not report["filter_counts"].get("source_rows"):
        raise ValueError("No worksheet with a usable review column was found.")
    report.update({"git_commit": args.revision, "zenodo_record": RECORD,
                   "workbook_publisher_md5": workbook_md5, "workbook_sha256": digest(args.workbook),
                   "worksheets_with_review_column": sheets, "banglatlit_train_sha256": TRAIN_SHA256,
                   "leipzig_sample_sha256": digest(news_path)})
    write_json(args.output, report)
    print(json.dumps(report, indent=2, sort_keys=True))


def record_sheet(sheets, index, rows):
    sheets.append(index)
    yield from rows


if __name__ == "__main__":
    main()
