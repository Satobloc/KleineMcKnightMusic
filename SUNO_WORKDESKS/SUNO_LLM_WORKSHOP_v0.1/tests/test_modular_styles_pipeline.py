import csv
import random
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from everynoise_style_engine import Genre, PoleWeights
from modular_styles_pipeline import (
    DEFAULT_CSV_PATH, HARD_MAX_CHARS, MODULES, _affixes, _black_hole_compact,
    _paragraphs, _trim_passage, compound_black_hole, enforce_final_ceiling,
    everynoise_only, everynoise_substitution, passage_replacement, run_pipeline,
)


class ModularStylesPipelineTests(unittest.TestCase):
    def test_final_output_is_truncated_only_above_1500_characters(self):
        under, under_truncated = enforce_final_ceiling("x" * 1500)
        over, over_truncated = enforce_final_ceiling("x" * 1700)
        self.assertEqual(len(under), 1500)
        self.assertFalse(under_truncated)
        self.assertEqual(len(over), HARD_MAX_CHARS)
        self.assertTrue(over_truncated)

    def test_pipeline_retries_until_output_enters_target_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "styles.txt").write_text("styles genre ambient pop", encoding="utf-8")
            csv_path = root / "genres.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "genre", "preview_url", "preview_track", "color",
                    "top", "left", "font_size", "run_date"
                ])
                writer.writeheader()
                writer.writerow({"genre": "ambient", "top": "0", "left": "0"})
            import modular_styles_pipeline as pipeline
            original = pipeline.TRANSFORMS["everynoise_only"]
            calls = []
            def staged_transform(current, context, rng):
                calls.append(1)
                return "x" * (1700 if len(calls) == 1 else 800)
            pipeline.TRANSFORMS["everynoise_only"] = staged_transform
            try:
                output, manifest = run_pipeline(
                    corpus, csv_path, seed=11, selected_modules=["everynoise_only"],
                    module_chances={name: 0.0 for name in MODULES}, max_cycles=4,
                )
            finally:
                pipeline.TRANSFORMS["everynoise_only"] = original
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(output), 800)
            self.assertTrue(manifest["retry_policy"]["target_met"])
            self.assertEqual(manifest["retry_policy"]["cycles_run"], 2)

    def test_pipeline_stops_at_cycle_limit_and_keeps_best_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "styles.txt").write_text("styles genre ambient pop", encoding="utf-8")
            csv_path = root / "genres.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "genre", "preview_url", "preview_track", "color",
                    "top", "left", "font_size", "run_date"
                ])
                writer.writeheader()
                writer.writerow({"genre": "ambient", "top": "0", "left": "0"})
            import modular_styles_pipeline as pipeline
            original = pipeline.TRANSFORMS["everynoise_only"]
            calls = []
            def oversized(current, context, rng):
                calls.append(1)
                return "z" * (1700 + len(calls))
            pipeline.TRANSFORMS["everynoise_only"] = oversized
            try:
                output, manifest = run_pipeline(
                    corpus, csv_path, seed=12, selected_modules=["everynoise_only"],
                    module_chances={name: 0.0 for name in MODULES}, max_cycles=3,
                )
            finally:
                pipeline.TRANSFORMS["everynoise_only"] = original
            self.assertEqual(len(calls), 3)
            self.assertEqual(manifest["retry_policy"]["cycles_run"], 3)
            self.assertFalse(manifest["retry_policy"]["target_met"])
            self.assertEqual(len(output), 1701)

    def test_modular_pipeline_default_csv_is_bundled(self):
        self.assertTrue(DEFAULT_CSV_PATH.is_file())

    def test_prefix_and_suffix_learning_use_separate_frequency_pools(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            (corpus / "affixes.txt").write_text("abcdefg abcdefg abcdefg", encoding="utf-8")
            prefixes, suffixes = _affixes(corpus)
            self.assertIn("abc", prefixes)
            self.assertNotIn("abc", suffixes)
            self.assertIn("efg", suffixes)
            self.assertNotIn("efg", prefixes)

    def test_black_hole_compaction_absorbs_adjacent_characters(self):
        source = "outer alpha beta gamma inner"
        compacted = _black_hole_compact(source, random.Random(7))
        self.assertNotEqual(compacted, source)
        self.assertLess(len(compacted), len(source))

    def test_trim_passage_respects_normal_target(self):
        text = ("A sentence with several words. " * 80)
        trimmed, actions = _trim_passage(text, random.Random(9))
        self.assertLessEqual(len(trimmed), 1000)
        self.assertTrue(actions)

    def test_passage_module_appends_only_after_full_everynoise_mutation(self):
        source = "A source passage should never be copied as raw text."
        context = {
            "paragraphs": [("Writing_Voice/source.py", source)],
            "genres": [Genre("dream pop", 0.2, 0.2), Genre("industrial techno", 0.8, 0.8)],
            "poles": PoleWeights(), "proximity": 0.5,
            "substitution_percent": (0.1, 0.5), "events": [],
        }
        existing = "existing styles words stay here"
        result = passage_replacement(existing, context, random.Random(4))
        self.assertTrue(result.startswith(existing + " "))
        infused = result[len(existing) + 1:]
        allowed = {"dream", "pop", "industrial", "techno"}
        self.assertTrue(infused)
        self.assertTrue(set(__import__("re").findall(r"\w+", infused.lower())) <= allowed)
        self.assertNotEqual(infused, source)
        self.assertEqual(context["events"][-1]["source"],
                         "Writing_Voice/source.py")

    def test_everynoise_only_dresses_but_does_not_replace_entire_prompt(self):
        context = {
            "genres": [Genre("dream pop", 0.2, 0.2), Genre("industrial techno", 0.8, 0.8)],
            "poles": PoleWeights(), "proximity": 0.5,
            "substitution_percent": (0.1, 0.5), "events": [],
        }
        original = "one two three four five six seven eight nine ten eleven twelve"
        result = everynoise_only(original, context, random.Random(12))
        original_tokens = set(original.split())
        result_tokens = set(__import__("re").findall(r"\w+", result))
        self.assertNotEqual(result, original)
        self.assertTrue(result_tokens & original_tokens)
        self.assertTrue(context["events"][-1]["noise_mutation"])

    def test_paragraph_sources_include_code_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            corpus = Path(tmp)
            (corpus / "snippet.py").write_text("def odd_source(): return 'keep me'", encoding="utf-8")
            (corpus / "image.png").write_bytes(b"\\xff\\xfe\\x00")
            (corpus / "NO-PULL_REF_HOPPER").mkdir()
            (corpus / "NO-PULL_REF_HOPPER" / "excluded.py").write_text(
                "excluded source", encoding="utf-8"
            )
            paragraphs = _paragraphs(corpus)
            self.assertEqual({source for source, _ in paragraphs}, {"snippet.py", "image.png"})

    def test_substitution_replaces_words_with_single_noise_tokens(self):
        context = {
            "substitution_percent": (1.0, 1.0),
            "genres": [Genre("dream pop", 0.2, 0.2), Genre("industrial techno", 0.8, 0.8)],
            "poles": PoleWeights(), "proximity": 0.5, "events": [],
        }
        result = everynoise_substitution("one two three four", context, random.Random(2))
        self.assertEqual(len(result.split()), 4)
        self.assertNotEqual(result, "one two three four")
        event = context["events"][-1]
        self.assertEqual(event["replaced_words"], 4)
        self.assertEqual(len(event["substitutions"]), 4)
        self.assertEqual(event["substitutions"][0]["original_word"], "one")
        self.assertTrue(all(" " not in item["word"] for item in event["pulls"]))

    def test_compound_black_hole_hollows_and_absorbs_boundary_characters(self):
        context = {"events": []}
        source = "left alpha beta gamma right"
        result = compound_black_hole(source, context, random.Random(5))
        self.assertNotEqual(result, source)
        event = context["events"][-1]
        self.assertEqual(event["module"], "compound_black_hole")
        self.assertTrue(event["transformations"])
        self.assertIn("absorbed_characters", event["transformations"][0])

    def test_explicit_module_runs_in_requested_order_on_main_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "styles.txt").write_text(
                "styles genre dream pop ambient electronic\n\n"
                + ("A long paragraph of musical styles and genres. " * 30),
                encoding="utf-8",
            )
            csv_path = root / "genres.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "genre", "preview_url", "preview_track", "color",
                    "top", "left", "font_size", "run_date"
                ])
                writer.writeheader()
                writer.writerow({"genre": "dream pop", "top": "10px", "left": "10px"})
                writer.writerow({"genre": "industrial techno", "top": "90px", "left": "90px"})
            output, manifest = run_pipeline(
                corpus, csv_path, seed=17, selected_modules=["everynoise_only"],
                order=["everynoise_only"],
                module_chances={name: 0.0 for name in MODULES},
            )
            self.assertTrue(output)
            self.assertEqual(manifest["execution_order"], ["everynoise_only"])
            self.assertEqual(manifest["module_events"][0]["module"], "everynoise_only")
            self.assertLessEqual(len(output), HARD_MAX_CHARS)

    def test_activation_probabilities_are_independent_and_configurable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus"
            corpus.mkdir()
            (corpus / "styles.txt").write_text("styles genre ambient pop", encoding="utf-8")
            csv_path = root / "genres.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "genre", "preview_url", "preview_track", "color",
                    "top", "left", "font_size", "run_date"
                ])
                writer.writeheader()
                writer.writerow({"genre": "ambient", "top": "0", "left": "0"})
            _, manifest = run_pipeline(
                corpus, csv_path, seed=3,
                module_chances={name: 0.0 for name in MODULES},
            )
            self.assertEqual(manifest["eligible_modules"], [])
            self.assertEqual(manifest["execution_trace"], [])
            chances = {name: 0.0 for name in MODULES}
            chances["passage_replacement"] = 1.0
            _, one_module = run_pipeline(corpus, csv_path, seed=3, module_chances=chances)
            self.assertEqual(one_module["eligible_modules"], ["passage_replacement"])


if __name__ == "__main__":
    unittest.main()
