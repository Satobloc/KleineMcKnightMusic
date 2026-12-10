import random
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from random_style_word_puller import (
    allocate_samples, build_report, load_documents, sample_document,
)


class RandomStyleWordPullerTests(unittest.TestCase):
    def test_qualifies_on_body_terms_not_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles_in_name.txt").write_text("ordinary prose only", encoding="utf-8")
            (root / "qualifies.txt").write_text(
                "A note about styles. The sample may come from anywhere in this document.",
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            self.assertEqual([doc.path for doc in docs], ["qualifies.txt"])

    def test_json_property_name_does_not_qualify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "metadata.json").write_text(
                '{"styles": "not a match in a key", "description": "ordinary text"}',
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            self.assertEqual(docs, [])

    def test_quota_balances_remainder(self):
        quotas = allocate_samples(3, 8, random.Random(4))
        self.assertEqual(sum(quotas), 8)
        self.assertEqual(sorted(quotas), [2, 3, 3])

    def test_samples_are_one_or_two_contiguous_words(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "doc.txt").write_text(
                "Genres appear here. Random words elsewhere in this document.",
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            samples = sample_document(docs[0], 40, random.Random(9))
            self.assertEqual(len(samples), 40)
            self.assertTrue(all(1 <= len(sample.split()) <= 2 for sample in samples))

    def test_report_records_density_and_sample_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "doc.txt").write_text(
                "Genres and styles. More words in this unrelated section.",
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            _, stats = build_report(docs, 7, random.Random(2))
            self.assertEqual(stats["actual_samples"], 7)
            self.assertEqual(stats["documents"][0]["genre_style_term_occurrences"], 2)


if __name__ == "__main__":
    unittest.main()
