"""Export top-three KenLM next-word predictions for offline Rust lookup."""

import argparse
import json
from pathlib import Path

from kenlm_dialogue_comparison import K, RankedArpa, vocabulary
from kenlm_pilot import Arpa

SPECIAL_TOKENS = {"<s>", "</s>", "<unk>"}


def export_model(arpa_path, training_path):
    arpa = Arpa(arpa_path)
    vocab = vocabulary(training_path.read_text(encoding="utf-8").splitlines())
    unigrams = {key[0] for key in arpa.probabilities if len(key) == 1}
    if not vocab or vocab != unigrams - SPECIAL_TOKENS:
        raise ValueError("Training vocabulary differs from the ARPA word vocabulary.")

    model = RankedArpa(arpa, vocab)
    history_vocab = vocab | {"<s>", "<unk>"}
    predictions = {}
    for context in sorted(model.explicit):
        if any(word not in history_vocab for word in context):
            continue
        # Empty or unseen contexts back off. With no explicit followers, the
        # context adds the same score to every word, preserving their order.
        predictions[" ".join(context)] = [word for word, _ in model.rank(context, K)]
    return {"version": 1, "vocabulary": sorted(vocab), "predictions": predictions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arpa", type=Path, required=True)
    parser.add_argument("--training-text", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    model = export_model(args.arpa, args.training_text)
    payload = json.dumps(model, ensure_ascii=False, separators=(",", ":")) + "\n"
    args.output.write_bytes(payload.encode("utf-8"))


if __name__ == "__main__":
    main()
