import random
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from random_style_word_puller import build_report, document_weight, load_documents, wrap_field


class RandomStyleWordPullerTests(unittest.TestCase):
    def test_reads_all_hoppers_except_no_pull_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for hopper in ("Lyrics_Hopper", "Genre_Hopper", "Tooling_Hopper"):
                folder = root / hopper
                folder.mkdir()
                (folder / "ordinary.txt").write_text(
                    "ordinary prose with no style or genre keyword", encoding="utf-8"
                )
            (root / "Tooling_Hopper" / "source.py").write_text(
                "def source_code(): return 'odd fragment'", encoding="utf-8"
            )
            (root / "Tooling_Hopper" / "malformed.json").write_text(
                "{broken: 'malformed fragment'", encoding="utf-8"
            )
            (root / "Tooling_Hopper" / "numeric.json").write_text(
                '{"values": [1, 2, 3]}', encoding="utf-8"
            )
            (root / "Tooling_Hopper" / "field_recording.wav").write_bytes(b"\\xff\\xfe\\x00")
            excluded = root / "NO-PULL_REF_HOPPER"
            excluded.mkdir()
            (excluded / "ordinary.txt").write_text("reference material", encoding="utf-8")
            docs, _ = load_documents(root)
            self.assertEqual(
                {doc.path.split("/")[0] for doc in docs},
                {"Lyrics_Hopper", "Genre_Hopper", "Tooling_Hopper"},
            )
            paths = {doc.path for doc in docs}
            self.assertIn("Tooling_Hopper/source.py", paths)
            self.assertIn("Tooling_Hopper/malformed.json", paths)
            self.assertIn("Tooling_Hopper/numeric.json", paths)
            self.assertIn("Tooling_Hopper/field_recording.wav", paths)

    def test_genre_and_everynoise_content_receive_heavy_weight(self):
        from random_style_word_puller import Document
        ordinary = Document("Lyrics_Hopper/a.txt", "words", ())
        genre = Document("Genre_Hopper/a.txt", "words", ())
        noise = Document("Genre_Hopper/EveryNoise/a.txt", "words", ())
        self.assertEqual(document_weight(ordinary), 1)
        self.assertEqual(document_weight(genre), 8)
        self.assertEqual(document_weight(noise), 16)

    def test_samples_collapse_all_source_line_breaks_and_whitespace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles.txt").write_text("Styles\nfrom\tseveral  lines", encoding="utf-8")
            docs, _ = load_documents(root)
            from random_style_word_puller import sample_document
            sample = sample_document(docs[0], random.Random(2))
            self.assertNotIn("\n", sample)
            self.assertNotIn("\r", sample)

    def test_cli_output_folder_contains_only_the_generation(self):
        from unittest.mock import patch
        import sys
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "all.txt").write_text("all readable words stay eligible", encoding="utf-8")
            out = root / "generations"
            with patch.object(sys, "argv", [
                "random_style_word_puller.py", "--corpus", str(corpus),
                "--out", str(out), "--max-chars", "20",
            ]):
                from random_style_word_puller import main
                main()
            self.assertEqual({p.name for p in out.iterdir()}, {"styles.txt"})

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
