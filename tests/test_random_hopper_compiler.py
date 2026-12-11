import importlib.util
import tempfile
import unittest
import sys
from pathlib import Path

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

    def test_other_hoppers_are_not_filtered(self):
        hoppers, _ = compiler.load_hoppers(self.corpus)
        self.assertEqual(set(hoppers), {"Lyrics_Hopper", "Research_Hopper"})


if __name__ == "__main__":
    unittest.main()
