import random
import random
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from random_style_word_puller import build_report, load_documents, wrap_field


class RandomStyleWordPullerTests(unittest.TestCase):
    def test_qualifies_on_filename_or_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles_in_name.txt").write_text("ordinary prose only", encoding="utf-8")
            (root / "qualifies.txt").write_text(
                "A note about genre. Random words elsewhere in this document.",
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            self.assertEqual(
                {doc.path for doc in docs}, {"styles_in_name.txt", "qualifies.txt"}
            )

    def test_json_property_name_does_not_qualify_but_values_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "metadata.json").write_text(
                '{"styles": "not body text", "description": "ordinary text"}',
                encoding="utf-8",
            )
            (root / "value.json").write_text(
                '{"description": "A genre reference in a string value"}',
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            self.assertEqual([doc.path for doc in docs], ["value.json"])

    def test_everynoise_filename_is_included(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "EverynoiseIntro.txt").write_text(
                "Many sounds and artists appear in this index.", encoding="utf-8"
            )
            docs, _ = load_documents(root)
            self.assertEqual(len(docs), 1)
            self.assertIn("EverynoiseIntro.txt", docs[0].path)

    def test_no_pull_reference_area_is_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "NO-PULL_REF_HOPPER"
            folder.mkdir()
            (folder / "styles.txt").write_text("styles genre music", encoding="utf-8")
            docs, _ = load_documents(root)
            self.assertEqual(docs, [])

    def test_samples_collapse_all_source_line_breaks_and_whitespace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles.txt").write_text("Styles\nfrom\tseveral  lines", encoding="utf-8")
            docs, _ = load_documents(root)
            from random_style_word_puller import sample_document
            sample = sample_document(docs[0], random.Random(2))
            self.assertNotIn("\n", sample)
            self.assertNotIn("\r", sample)

    def test_wraps_at_105_characters_without_changing_content(self):
        text = "x" * 220
        wrapped = wrap_field(text, 105)
        self.assertEqual([len(line) for line in wrapped.splitlines()], [105, 105, 10])
        self.assertEqual("".join(wrapped.splitlines()), text)

    def test_output_fills_character_budget_with_one_or_two_word_samples(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles.txt").write_text(
                "Styles and genres are here with many other useful words for sampling.",
                encoding="utf-8",
            )
            docs, _ = load_documents(root)
            output, stats = build_report(docs, 1000, random.Random(9))
            self.assertLessEqual(len(output), 1000)
            self.assertGreaterEqual(len(output), 990)
            self.assertEqual(stats["actual_characters"], len(output))
            self.assertTrue(all(1 <= len(sample.split()) <= 2 for sample in stats["samples"]))


if __name__ == "__main__":
    unittest.main()
