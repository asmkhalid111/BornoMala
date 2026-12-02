"""Train and compare two KenLM trigrams on the frozen dialogue proxy."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from heapq import nsmallest
import json
import os
from pathlib import Path
import platform
from random import Random
import subprocess
import sys
from time import perf_counter

from audit_informal_corpus import FILES, TRAIN_SHA256, inspect
from kenlm_pilot import Arpa, KENLM_REVISION, digest, prepare, stable_key, tokens, write_json
from prepare_dialogue_benchmark import prepare_dialogues, write_frozen_set

ROOT = Path(__file__).resolve().parent
FROZEN_MANIFEST = ROOT / "evidence/dialogue-benchmark-manifest.json"
NEWS_BUDGET = 72_000
INFORMAL_BUDGET = 24_000
K = 3
BOOTSTRAP_DRAWS = 2_000
BOOTSTRAP_SEED = 257
TRAIN_OPTIONS = ["-o", "3", "-S", "256M", "--discount_fallback"]


def read_news(path):
    return path.read_text(encoding="utf-8").splitlines()


def word_count(rows):
    return sum(len(row.split()) for row in rows)


def sample(rows, budget):
    """Take complete rows in deterministic order within a token budget."""
    retained = []
    remaining = budget
    for row in rows:
        size = len(row.split())
        if size <= remaining:
            retained.append(row)
            remaining -= size
            if remaining < 2:
                break
    if remaining > budget * 0.002:
        raise ValueError(f"Could not fill token budget {budget}; {remaining} remain.")
    return retained


def training_rows(news, informal, reserved):
    news_pool = sorted(set(news) - reserved, key=stable_key)
    # Keep a common news pool so the added informal material directly replaces news.
    common = sample(news_pool, NEWS_BUDGET - INFORMAL_BUDGET)
    common_set = set(common)
    baseline_extra = sample((row for row in news_pool if row not in common_set),
                            NEWS_BUDGET - word_count(common))
    candidate_pool = informal - reserved - set(news_pool)
    informal_rows = sample(sorted(candidate_pool, key=stable_key), INFORMAL_BUDGET)
    mixes = {"news_only": common + baseline_extra, "news_plus_informal": common + informal_rows}
    sizes = [word_count(rows) for rows in mixes.values()]
    if abs(sizes[0] - sizes[1]) > NEWS_BUDGET * 0.005:
        raise ValueError("Training budgets differ by more than 0.5 percent.")
    return mixes, common, informal_rows


def vocabulary(rows):
    return set(word for row in rows for word in row.split())


class RankedArpa:
    """Get the exact top words under ARPA backoff using sparse contexts."""

    def __init__(self, arpa, vocab):
        if any((word,) not in arpa.probabilities for word in vocab):
            raise ValueError("KenLM did not retain the full training vocabulary.")
        self.vocab = vocab
        self.explicit = defaultdict(dict)
        for key, score in arpa.probabilities.items():
            if key[-1] in vocab:
                self.explicit[key[:-1]][key[-1]] = Decimal(str(score))
        self.backoff = {key: Decimal(str(score)) for key, score in arpa.backoffs.items()}
        self.unigrams = sorted(
            self.explicit[()].items(), key=lambda pair: (-pair[1], pair[0])
        )
        self.rank = lru_cache(maxsize=8192)(self._rank)

    def _rank(self, history, k):
        if not history:
            return tuple(self.unigrams[:k])
        observed = self.explicit.get(history, {})
        backoff = self.backoff.get(history, 0)
        # At most len(observed) lower-order words are overridden at this order.
        fallback = ((word, score + backoff)
                    for word, score in self.rank(history[1:], k + len(observed))
                    if word not in observed)
        return tuple(nsmallest(k, (*observed.items(), *fallback),
                               key=lambda pair: (-pair[1], pair[0])))

    def predict(self, prior):
        history = tuple(word if word == "<s>" or word in self.vocab else "<unk>" for word in prior)
        return {word for word, _ in self.rank(history, K)}


def score(records, models):
    groups = defaultdict(Counter)
    shared = set.intersection(*(model.vocab for model in models.values()))
    for row in records:
        count = groups[row["dialogue_id"]]
        words = ["<s>", *row["text"].split()]
        for index in range(2, len(words)):
            target = words[index]
            known_to_both = target in shared
            count["targets"] += 1
            count["shared_vocab_targets"] += known_to_both
            for name, model in models.items():
                hit = target in model.predict(words[max(0, index - 2):index])
                count[f"{name}_hits"] += hit
                count[f"{name}_shared_hits"] += hit and known_to_both
                count[f"{name}_out_of_vocabulary"] += target not in model.vocab
    return groups


def summarize(groups):
    totals = Counter()
    for counts in groups.values():
        totals.update(counts)
    report = dict(totals)
    for name in ("news_only", "news_plus_informal"):
        report[f"{name}_hit_rate_at_3"] = totals[f"{name}_hits"] / totals["targets"]
        report[f"{name}_shared_hit_rate_at_3"] = (
            totals[f"{name}_shared_hits"] / totals["shared_vocab_targets"]
            if totals["shared_vocab_targets"] else None
        )
    report["informal_minus_news_percentage_points"] = 100 * (
        totals["news_plus_informal_hits"] - totals["news_only_hits"]
    ) / totals["targets"]
    return report


def bootstrap(groups, unit="dialogue"):
    units = [(c["targets"], c["news_plus_informal_hits"] - c["news_only_hits"])
             for _, c in sorted(groups.items())]
    random = Random(BOOTSTRAP_SEED)
    differences = []
    for _ in range(BOOTSTRAP_DRAWS):
        targets = hits = 0
        for count, change in random.choices(units, k=len(units)):
            targets += count
            hits += change
        differences.append(100 * hits / targets)
    differences.sort()
    return {"unit": unit, "draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED,
            "percentile_95_pp": [differences[int(0.025 * BOOTSTRAP_DRAWS)],
                                  differences[int(0.975 * BOOTSTRAP_DRAWS) - 1]]}


def train_model(lmplz, rows, work, name):
    started = perf_counter()
    train_path = work / f"{name}.txt"
    train_path.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
    arpa_path = work / f"{name}.arpa"
    with train_path.open("rb") as training, arpa_path.open("wb") as arpa:
        completed = subprocess.run([str(lmplz), *TRAIN_OPTIONS], stdin=training, stdout=arpa,
                                   stderr=subprocess.PIPE, check=False, cwd=work)
    log = completed.stderr.decode("utf-8", errors="replace")
    if completed.returncode:
        raise RuntimeError(f"KenLM failed for {name}:\n{log}")
    vocab = vocabulary(rows)
    model = RankedArpa(Arpa(arpa_path), vocab)
    return model, {
        "training_turns": len(rows), "training_tokens": word_count(rows),
        "training_sha256": digest(train_path), "arpa_sha256": digest(arpa_path),
        "vocabulary_size": len(vocab), "train_and_load_seconds": round(perf_counter() - started, 3),
    }


def prepare_comparison(args):
    manifest = json.loads(FROZEN_MANIFEST.read_bytes())
    records, _ = prepare_dialogues(args.dialogue_archive)
    frozen_path = args.work / "frozen-dialogues.jsonl"
    write_frozen_set(records, frozen_path)
    if digest(frozen_path) != manifest["frozen_turns_sha256"]:
        raise ValueError("The recreated dialogue set differs from the archived benchmark.")
    print(f"Verified frozen dialogue fingerprint for {len(records):,} turns.", flush=True)
    if digest(args.banglatlit / FILES[0]) != TRAIN_SHA256:
        raise ValueError("BanglaTLit train file checksum mismatch.")
    for filename in FILES:
        expected = args.corpus_audit["published_splits"]
        entry = next(data for data in expected.values() if data["file"] == filename)
        if digest(args.banglatlit / filename) != entry["sha256"]:
            raise ValueError(f"BanglaTLit file differs from the archived audit: {filename}.")
    _, informal = inspect(args.banglatlit / FILES[0])
    original_benchmark = set()
    for filename in FILES[1:]:
        _, reserved_rows = inspect(args.banglatlit / filename)
        original_benchmark.update(reserved_rows)

    pilot = args.work / "pilot"
    prepare(args.leipzig, pilot)
    news_train = read_news(pilot / "train.txt")
    news_diag = read_news(pilot / "news.txt")
    probes = {}
    for filename in ("pilot_holdout.json", "adaptation_holdout.json"):
        for kind, rows in json.loads((ROOT / filename).read_bytes()).items():
            probes[f"{Path(filename).stem}_{kind}"] = [tokens(row) for row in rows]
    frozen = {row["text"] for row in records}
    reserved = frozen | set(news_diag) | set().union(*probes.values()) | original_benchmark
    mixes, common, informal_rows = training_rows(news_train, informal, reserved)
    for name, rows in mixes.items():
        if set(rows) & reserved:
            raise ValueError(f"Training data overlaps a reserved set: {name}.")
    report = {
        "git_commit": args.revision, "kenlm_revision": KENLM_REVISION,
        "kenlm_training_arguments": TRAIN_OPTIONS, "benchmark_sha256": digest(frozen_path),
        "leipzig_manifest": json.loads((pilot / "manifest.json").read_bytes()),
        "banglatlit_sha256": {filename: digest(args.banglatlit / filename) for filename in FILES},
        "excluded_exact_dialogue_overlaps": {"news": len(set(news_train) & frozen),
                                             "banglatlit": len(informal & frozen)},
        "shared_news_tokens": word_count(common), "informal_tokens": word_count(informal_rows),
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "cpu_count": os.cpu_count(), **args.environment},
        "training": {},
    }
    return records, news_diag, probes, mixes, report


def run(args):
    started = perf_counter()
    records, news_diag, probes, mixes, report = prepare_comparison(args)
    manifest = json.loads(FROZEN_MANIFEST.read_bytes())
    models = {}
    for name, rows in mixes.items():
        print(f"Training {name} on {word_count(rows):,} tokens.", flush=True)
        models[name], report["training"][name] = train_model(args.lmplz, rows, args.work, name)
    print("Scoring the frozen dialogue set and diagnostic examples.", flush=True)
    groups = score(records, models)
    primary = summarize(groups)
    if primary["targets"] != manifest["next_word_targets"] or len(groups) != manifest["dialogues_retained"]:
        raise ValueError("Scored dialogue counts differ from the archived manifest.")
    report["dialogue"] = primary
    report["dialogue"]["paired_interval"] = bootstrap(groups)
    report["diagnostics"] = {
        name: summarize(score(({"dialogue_id": index, "text": text}
                               for index, text in enumerate(rows)), models))
        for name, rows in {"news": news_diag, **probes}.items()
    }
    report["elapsed_seconds"] = round(perf_counter() - started, 3)
    write_json(args.output / "dialogue-comparison-metrics.json", report)
    write_json(args.output / "dialogue-paired-counts.json", dict(sorted(groups.items())))
    print(json.dumps(report["dialogue"], indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("dialogue-archive", "banglatlit", "leipzig", "lmplz", "work", "output", "environment"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    args.environment = json.loads(args.environment.read_bytes())
    args.corpus_audit = json.loads((ROOT / "evidence/corpus-audit.json").read_bytes())
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    run(args)


if __name__ == "__main__":
    main()
