import json
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

import word_rhyme_pull


class SongShapedLyricsTests(unittest.TestCase):
    def test_whitespace_is_flattened_without_sentence_cleanup(self):
        self.assertEqual(
            word_rhyme_pull.flatten_line("  raw\nline\twith  spacing! "),
            "raw line with spacing!",
        )

    def test_line_length_patterns_are_four_line_patterns(self):
        rng = random.Random(13)
        for _ in range(100):
            name, lengths = word_rhyme_pull.stanza_lengths(rng)
            self.assertTrue(name)
            self.assertEqual(len(lengths), 4)
            self.assertTrue(all(27 <= length <= 64 for length in lengths))

    def test_six_distinct_two_rhyme_schemes_are_available(self):
        self.assertEqual(set(word_rhyme_pull.RHYME_SCHEMES), {
            "ABAB", "AABB", "ABBA", "BAAB", "BABA", "BBAA"
        })
        self.assertEqual(len(set(word_rhyme_pull.RHYME_SCHEMES)), 6)

    def test_full_run_creates_six_stanzas_and_song_arrangement_under_limit(self):
        try:
            import cmudict  # noqa: F401
        except ImportError:
            self.skipTest("cmudict is installed by the GitHub workflow")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            out = root / "out"
            for hopper, text in (
                ("A_Hopper", "light night bright sight day say way play " * 80),
                ("B_Hopper", "night light sight bright say day play way " * 80),
            ):
                folder = corpus / hopper
                folder.mkdir(parents=True)
                (folder / "source.txt").write_text(text, encoding="utf-8")
            with patch.object(sys, "argv", [
                "word_rhyme_pull.py", "--corpus", str(corpus), "--out", str(out),
                "--seed", "20261211", "--stanza-count", "6", "--max-chars", "5000",
            ]):
                word_rhyme_pull.main()
            song = (out / "pulls.txt").read_text(encoding="utf-8")
            manifest = json.loads((out / "pull_manifest.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(song), 5000)
            self.assertEqual(manifest["requested_stanza_count"], 6)
            self.assertEqual(len(manifest["stanzas"]), 6)
            schemes = [stanza["rhyme_scheme"] for stanza in manifest["stanzas"]]
            self.assertTrue(all(len(stanza["lines"]) == 4 for stanza in manifest["stanzas"]))
            self.assertEqual(len(set(schemes)), 6)
            self.assertEqual(set(schemes), set(word_rhyme_pull.RHYME_SCHEMES))
            self.assertNotEqual(
                manifest["section_roles"]["chorus_stanza_number"],
                manifest["section_roles"]["bridge_stanza_number"],
            )
            self.assertEqual(manifest["actual_characters"], len(song))
            self.assertEqual(manifest["section_roles"]["chorus_stanza_number"], min(
                range(1, 7), key=lambda n: manifest["stanzas"][n - 1]["total_characters"]
            ))
            self.assertEqual(manifest["section_roles"]["bridge_stanza_number"], max(
                range(1, 7), key=lambda n: manifest["stanzas"][n - 1]["total_characters"]
            ))
            self.assertIn("[CHORUS]", song)
            self.assertIn("[BRIDGE]", song)


if __name__ == "__main__":
    unittest.main()
