import importlib.util
import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = (
    Path(__file__).parents[1]
    / "SUNO_WORKDESKS"
    / "SUNO_LLM_WORKSHOP_v0.1"
    / "tools"
    / "random_hopper_compiler.py"
)
SPEC = importlib.util.spec_from_file_location("random_hopper_compiler", MODULE_PATH)
compiler = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = compiler
SPEC.loader.exec_module(compiler)


class HopperSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.corpus = Path(self.temp.name)
        for name in ("Lyrics_Hopper", "NO-PULL_REF_HOPPER", "Research_Hopper"):
            folder = self.corpus / name
            folder.mkdir()
            (folder / "sample.txt").write_text(
                f"Eligible sample material from {name}.", encoding="utf-8"
            )
        (self.corpus / "Lyrics_Hopper" / "source.py").write_text(
            "def source_code(): return 'keep this fragment'", encoding="utf-8"
        )
        (self.corpus / "Lyrics_Hopper" / "demo.wav").write_bytes(b"\xff\xfe\x00")

    def tearDown(self):
        self.temp.cleanup()

    def test_no_pull_reference_hopper_is_excluded_by_default(self):
        hoppers, selection = compiler.load_hoppers(self.corpus)
        self.assertIn("Lyrics_Hopper", hoppers)
        self.assertIn("Research_Hopper", hoppers)
        self.assertNotIn("NO-PULL_REF_HOPPER", hoppers)
        self.assertEqual(selection["excluded_hoppers"], ["NO-PULL_REF_HOPPER"])

    def test_no_pull_reference_hopper_can_be_explicitly_included(self):
        hoppers, selection = compiler.load_hoppers(
            self.corpus, include_no_pull=True
        )
        self.assertIn("NO-PULL_REF_HOPPER", hoppers)
        self.assertEqual(selection["excluded_hoppers"], [])

    def test_readable_code_files_are_included_without_extension_filters(self):
        hoppers, _ = compiler.load_hoppers(self.corpus)
        fragments = hoppers["Lyrics_Hopper"]
        self.assertTrue(any("def source_code" in fragment.text for fragment in fragments))
        self.assertTrue(any("demo" in fragment.text for fragment in fragments))

    def test_field_weighting_favors_requested_hoppers_and_everynoise(self):
        lyrics = compiler.Fragment("verse", "Lyrics_Hopper", "Lyrics_Hopper/a.txt")
        genre = compiler.Fragment("genre", "Genre_Hopper", "Genre_Hopper/a.txt")
        noise = compiler.Fragment("noise", "Genre_Hopper", "Genre_Hopper/EveryNoise/a.csv")
        self.assertEqual(compiler.fragment_source_weight(lyrics, True, True), 16)
        self.assertEqual(compiler.fragment_source_weight(genre, True, True), 8)
        self.assertEqual(compiler.fragment_source_weight(noise, True, True), 16)

    def test_each_source_document_contributes_at_most_one_pull_globally(self):
        hoppers = {
            "Lyrics_Hopper": [
                compiler.Fragment("first lyric block", "Lyrics_Hopper", "Lyrics_Hopper/multi.txt"),
                compiler.Fragment("second lyric block", "Lyrics_Hopper", "Lyrics_Hopper/multi.txt"),
                compiler.Fragment("another lyric", "Lyrics_Hopper", "Lyrics_Hopper/other.txt"),
            ],
            "Research_Hopper": [
                compiler.Fragment("research block one", "Research_Hopper", "Research_Hopper/report.txt"),
                compiler.Fragment("research block two", "Research_Hopper", "Research_Hopper/report.txt"),
                compiler.Fragment("notes", "Research_Hopper", "Research_Hopper/notes.txt"),
            ],
        }
        _, lyrics_manifest, _, styles_manifest = compiler.compile_both(
            hoppers, 500, 500, __import__("random").Random(23)
        )
        selected_sources = [
            item["source"] for item in lyrics_manifest + styles_manifest
        ]
        self.assertEqual(len(selected_sources), len(set(selected_sources)))
        self.assertNotIn("Lyrics_Hopper/multi.txt", selected_sources[1:]
                         if selected_sources and selected_sources[0] == "Lyrics_Hopper/multi.txt"
                         else selected_sources[1:])

    def test_combined_output_folder_contains_only_prompts_file(self):
        out = self.corpus / "generations"
        with patch.object(sys, "argv", [
            "random_hopper_compiler.py", "--corpus", str(self.corpus),
            "--out", str(out), "--lyrics-chars", "40", "--styles-chars", "40",
            "--seed", "7",
        ]):
            compiler.main()
        self.assertEqual({path.name for path in out.iterdir()}, {"PROMPTS.txt"})
        prompts = (out / "PROMPTS.txt").read_text(encoding="utf-8")
        self.assertIn("[STYLES]", prompts)
        self.assertIn("[LYRICS]", prompts)

    def test_other_hoppers_are_not_filtered(self):
        hoppers, _ = compiler.load_hoppers(self.corpus)
        self.assertEqual(set(hoppers), {"Lyrics_Hopper", "Research_Hopper"})


if __name__ == "__main__":
    unittest.main()
