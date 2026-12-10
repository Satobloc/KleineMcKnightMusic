from __future__ import annotations

import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] /
           "SUNO_WORKDESKS" / "SUNO_LLM_WORKSHOP_v0.1" / "tools")
)
import random_hopper_compiler as compiler


class RandomHopperStyleTriageTests(unittest.TestCase):
    def test_whole_word_matching_is_case_insensitive(self):
        self.assertTrue(compiler.contains_style_terms("Favorite GENRES", ".txt"))
        self.assertTrue(compiler.contains_style_terms('{"note": "new styles"}', ".json"))
        self.assertFalse(compiler.contains_style_terms("stylistic genreless notes", ".txt"))
        self.assertFalse(compiler.contains_style_terms('{"styles_count": 4}', ".json"))

    def test_triage_marks_files_and_preserves_lyrics_eligibility(self):
        with tempfile.TemporaryDirectory() as temp:
            corpus = Path(temp)
            hopper = corpus / "Mixed_Hopper"
            hopper.mkdir()
            (hopper / "genre_notes.txt").write_text(
                "A document about genres and musical traditions.", encoding="utf-8"
            )
            (hopper / "unrelated.txt").write_text(
                "A document about weather and memories.", encoding="utf-8"
            )

            hoppers, report = compiler.load_hoppers(corpus, style_triage=True)
            fragments = hoppers["Mixed_Hopper"]
            by_source = {item.source: item for item in fragments}
            self.assertTrue(by_source["Mixed_Hopper/genre_notes.txt"].style_eligible)
            self.assertFalse(by_source["Mixed_Hopper/unrelated.txt"].style_eligible)
            self.assertEqual(len(report["matched_files"]), 1)
            self.assertEqual(len(report["unmatched_files"]), 1)

    def test_unmatched_file_never_routes_to_styles(self):
        hoppers = {
            "Mixed_Hopper": [
                compiler.Fragment("unmatched lyric material", "Mixed_Hopper",
                                  "Mixed_Hopper/unmatched.txt", False)
            ]
        }
        lyrics, _, styles, style_manifest = compiler.compile_both(
            hoppers, 500, 500, random.Random(7), style_triage=True
        )
        self.assertTrue(lyrics)
        self.assertEqual(styles, "")
        self.assertEqual(style_manifest, [])


if __name__ == "__main__":
    unittest.main()
