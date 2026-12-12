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

    def test_six_distinct_two_rhyme_schemes_are_used(self):
        self.assertEqual(
            set(word_rhyme_pull.RHYME_SCHEMES),
            {"ABAB", "AABB", "ABBA", "BBAA", "BAAB", "BABA"},
        )
        self.assertEqual(word_rhyme_pull.RHYME_CLASSES_REQUIRED, 12)

    def test_lyrics_hopper_receives_heavy_selection_weight(self):
        rng = random.Random(7)
        selections = [
            word_rhyme_pull.weighted_hopper_pair(
                ["Lyrics_Hopper", "Genre_Hopper", "Grab_Bag"], rng
            )[0]
            for _ in range(1000)
        ]
        self.assertGreater(selections.count("Lyrics_Hopper"), 700)

    def test_load_docs_reads_code_and_only_excludes_no_pull_hopper(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            source = corpus / "Lyrics_Hopper"
            source.mkdir()
            (source / "snippet.py").write_text("def source_code(): return 'night light'", encoding="utf-8")
            (source / "malformed.json").write_text("{broken: 'night light'", encoding="utf-8")
            (source / "numeric.json").write_text('{"values": [1, 2, 3]}', encoding="utf-8")
            (source / "nightingale.wav").write_bytes(b"\\xff\\xfe\\x00")
            excluded = corpus / "NO-PULL_REF_HOPPER"
            excluded.mkdir()
            (excluded / "reference.py").write_text("def should_not_appear(): pass", encoding="utf-8")
            loaded = word_rhyme_pull.load_docs(corpus)
            self.assertEqual(set(loaded), {"Lyrics_Hopper"})
            paths = [doc["path"] for doc in loaded["Lyrics_Hopper"]]
            self.assertIn("Lyrics_Hopper/snippet.py", paths)
            self.assertIn("Lyrics_Hopper/malformed.json", paths)
            self.assertIn("Lyrics_Hopper/numeric.json", paths)
            self.assertIn("Lyrics_Hopper/nightingale.wav", paths)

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
                ("A_Hopper", "light night bright sight day say way play cat hat dog log blue shoe rain train book look car star tree bee moon soon fire higher cold bold heart start ring sing " * 80),
                ("B_Hopper", "night light sight bright say day play way hat cat log dog shoe blue train rain look book star car bee tree soon moon higher fire bold start heart sing ring cold " * 80),
            ):
                folder = corpus / hopper
                folder.mkdir(parents=True)
                (folder / "source.txt").write_text(text, encoding="utf-8")
            with patch.object(sys, "argv", [
                "word_rhyme_pull.py", "--corpus", str(corpus), "--out", str(out),
                "--manifest-out", str(root / "pull_manifest.json"),
                "--seed", "20261211", "--stanza-count", "6", "--max-chars", "5000",
            ]):
                word_rhyme_pull.main()
            song = (out / "pulls.txt").read_text(encoding="utf-8")
            manifest = json.loads((root / "pull_manifest.json").read_text(encoding="utf-8"))
            self.assertLessEqual(len(song), 5000)
            self.assertEqual(manifest["requested_stanza_count"], 6)
            self.assertEqual(len(manifest["stanzas"]), 6)
            schemes = [stanza["rhyme_scheme"] for stanza in manifest["stanzas"]]
            self.assertTrue(all(len(stanza["lines"]) == 4 for stanza in manifest["stanzas"]))
            self.assertEqual(set(schemes), set(word_rhyme_pull.RHYME_SCHEMES))
            rhyme_pairs = [tuple(next(item["rhyme_phonemes"] for item in stanza["line_trace"] if item["rhyme_slot"] == slot)) for stanza in manifest["stanzas"] for slot in ("A", "B")]
            self.assertEqual(len(set(rhyme_pairs)), 12)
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
