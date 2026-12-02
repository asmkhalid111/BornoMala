"""Prepare article-disjoint pilot data and compare frequency with KenLM."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import file_digest, sha256
from heapq import nsmallest
import io
import json
from pathlib import Path
import re
import tarfile
import unicodedata

CORPUS = "ben_news_2020_300K"
ARCHIVE_SHA = "7624300acee975a4344510bdacb000dd63c6709aa76ef3e922805c031bc22b49"
KENLM_REVISION = "4cb443e60b7bf2c0ddf3c745378f76cb59e254e5"
TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)?|[\u0980-\u09ff\u200c\u200d]+|[0-9]+")
HOLDOUT = Path(__file__).with_name("pilot_holdout.json")
SPLIT_SIZES = {"train": 6000, "news": 48, "everyday": 12, "mixed": 12}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    path.write_bytes((json.dumps(data, sort_keys=True, indent=2) + "\n").encode())


def tokens(text):
    return " ".join(TOKEN.findall(unicodedata.normalize("NFC", text.lower())))


def stable_key(text):
    return sha256(text.encode()).digest(), text


def archive_rows(archive, suffix):
    with io.TextIOWrapper(archive.extractfile(f"{CORPUS}/{CORPUS}-{suffix}.txt"),
                          encoding="utf-8") as stream:
        for line in stream:
            yield line.rstrip("\r\n").split("\t", 1)


def prepare(archive_path, output):
    if digest(archive_path) != ARCHIVE_SHA:
        raise ValueError("Leipzig archive checksum mismatch.")
    authored = {name: [tokens(text) for text in rows]
                for name, rows in json.loads(HOLDOUT.read_bytes()).items()}
    authored_rows = [row for rows in authored.values() for row in rows]
    if len(set(authored_rows)) != len(authored_rows) or any(
        len(row.split()) < 2 for row in authored_rows
    ):
        raise ValueError("Authored holdout has a duplicate or short row.")

    partitions = {"train": set(), "news": set()}
    with tarfile.open(archive_path, "r:gz") as archive:
        groups = defaultdict(set)
        for source, sentence_id in archive_rows(archive, "inv_so"):
            bucket = int.from_bytes(stable_key(f"m10-v1:{source}")[0], "big") % 5
            groups[sentence_id].add("news" if bucket == 0 else "train")
        for sentence_id, sentence in archive_rows(archive, "sentences"):
            tags = groups.get(sentence_id)
            if tags is None or len(tags) != 1:
                continue
            row = tokens(sentence)
            if 2 <= len(row.split()) <= 32:
                partitions[next(iter(tags))].add(row)

    authored_set = set(authored_rows)
    train_pool = partitions["train"] - partitions["news"] - authored_set
    news_pool = partitions["news"] - authored_set
    splits = {
        "train": sorted(train_pool, key=stable_key)[:SPLIT_SIZES["train"]],
        "news": sorted(news_pool, key=stable_key)[:SPLIT_SIZES["news"]],
        **authored,
    }
    if {name: len(rows) for name, rows in splits.items()} != SPLIT_SIZES:
        raise ValueError("Unexpected split sizes.")
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"archive_sha256": ARCHIVE_SHA, "authored_sha256": digest(HOLDOUT), "splits": {}}
    for name, rows in splits.items():
        path = output / f"{name}.txt"
        path.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
        manifest["splits"][name] = {"sentences": len(rows), "sha256": digest(path)}
    write_json(output / "manifest.json", manifest)


class Arpa:
    """Rank observed whole words with ARPA backoff log probabilities."""

    def __init__(self, path):
        self.probabilities = {}
        self.backoffs = {}
        order = 0
        with path.open(encoding="utf-8") as stream:
            for raw in stream:
                line = raw.strip()
                section = re.fullmatch(r"\\([123])-grams:", line)
                if section:
                    order = int(section.group(1))
                elif line == "\\end\\":
                    break
                elif order and line:
                    fields = line.split()
                    if len(fields) not in (order + 1, order + 2):
                        raise ValueError(f"Invalid {order}-gram row.")
                    key = tuple(fields[1:order + 1])
                    self.probabilities[key] = float(fields[0])
                    if len(fields) == order + 2:
                        self.backoffs[key] = float(fields[-1])
        required = (("<s>",), ("</s>",), ("<unk>",))
        if any(key not in self.probabilities for key in required) or not any(
            len(key) == 3 for key in self.probabilities
        ):
            raise ValueError("Expected a complete trigram ARPA table.")

    def score(self, history, word):
        score = 0.0
        while history:
            exact = self.probabilities.get(history + (word,))
            if exact is not None:
                return score + exact
            score += self.backoffs.get(history, 0.0)
            history = history[1:]
        return score + self.probabilities[(word,)]


def evaluate(output, arpa, revision):
    manifest = json.loads((output / "manifest.json").read_bytes())
    splits = {}
    for name, entry in manifest["splits"].items():
        path = output / f"{name}.txt"
        if digest(path) != entry["sha256"]:
            raise ValueError(f"Split checksum mismatch for {name}.")
        splits[name] = [row.split() for row in path.read_text(encoding="utf-8").splitlines()]
    counts = Counter(word for row in splits.pop("train") for word in row)
    frequency = nsmallest(3, counts, key=lambda word: (-counts[word], word))
    model = Arpa(arpa)
    if any((word,) not in model.probabilities for word in counts):
        raise ValueError("ARPA vocabulary does not cover the shared training vocabulary.")

    @lru_cache(maxsize=None)
    def predict(history):
        return nsmallest(3, counts, key=lambda word: (-model.score(history, word), word))

    results = {}
    for name, rows in splits.items():
        targets = misses = freq_hits = kenlm_hits = 0
        for row in rows:
            context = ["<s>"]
            for index, word in enumerate(row):
                if index:
                    targets += 1
                    misses += word not in counts
                    freq_hits += word in frequency
                    kenlm_hits += word in predict(tuple(context[-2:]))
                context.append(word if word in counts else "<unk>")
        results[name] = {
            "targets": targets, "out_of_vocabulary_targets": misses,
            "frequency_hits_at_3": freq_hits, "kenlm_hits_at_3": kenlm_hits,
            "frequency_hit_rate_at_3": freq_hits / targets, "kenlm_hit_rate_at_3": kenlm_hits / targets,
        }
    report = {"git_commit": revision, "kenlm_revision": KENLM_REVISION,
              "arpa_sha256": digest(arpa), "data": manifest, "results": results,
              "frequency_predictions": frequency, "vocabulary_size": len(counts)}
    write_json(output / "pilot-metrics.json", report)
    print(json.dumps(results, sort_keys=True, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", type=Path)
    mode.add_argument("--arpa", type=Path)
    parser.add_argument("--revision")
    args = parser.parse_args()
    if args.archive:
        prepare(args.archive, args.output)
    else:
        if not re.fullmatch(r"[0-9a-f]{40}", args.revision or ""):
            parser.error("Scoring requires --revision with the exact BornoMala commit.")
        evaluate(args.output, args.arpa, args.revision)


if __name__ == "__main__":
    main()
