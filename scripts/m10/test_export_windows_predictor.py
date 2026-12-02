"""Check the fixture and backoff used by the offline prediction export."""

from itertools import product
import json
from pathlib import Path
import unittest

from export_windows_predictor import export_model
from kenlm_dialogue_comparison import K, RankedArpa
from kenlm_pilot import Arpa

FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "crates/bornomala-core/tests/fixtures/next-word-fixture"
)


class ExportWindowsPredictorTest(unittest.TestCase):
    def test_fixture_and_ordered_predictions_match_reference(self):
        arpa_path = FIXTURE.with_suffix(".arpa")
        exported = export_model(arpa_path, FIXTURE.with_suffix(".txt"))
        saved = FIXTURE.with_suffix(".json").read_text(encoding="utf-8")
        self.assertEqual(
            saved, json.dumps(exported, ensure_ascii=False, separators=(",", ":")) + "\n"
        )

        reference = RankedArpa(Arpa(arpa_path), set(exported["vocabulary"]))
        possible_tokens = [*exported["vocabulary"], "<s>", "<unk>", "unseen-word"]
        predictions = exported["predictions"]
        for size in range(3):
            for context in product(possible_tokens, repeat=size):
                with self.subTest(context=context):
                    mapped = tuple(
                        word if word == "<s>" or word in reference.vocab else "<unk>"
                        for word in context
                    )
                    expected = [word for word, _ in reference.rank(mapped, K)]
                    suffixes = (" ".join(mapped[index:]) for index in range(size + 1))
                    actual = next(predictions[key] for key in suffixes if key in predictions)
                    self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
