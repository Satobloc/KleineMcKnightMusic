import csv
import random
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from everynoise_style_engine import DEFAULT_CSV_PATH, Genre, PoleWeights, _weights, load_genres, pull_words


class EveryNoiseStyleEngineTests(unittest.TestCase):
    def test_bundled_csv_default_resolves_inside_repository(self):
        self.assertTrue(DEFAULT_CSV_PATH.is_file())
        self.assertEqual(DEFAULT_CSV_PATH.name, "enao-genres-latest.csv")

    def test_loads_coordinates_and_preserves_source_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "genres.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "genre", "preview_url", "preview_track", "color",
                    "top", "left", "font_size", "run_date"
                ])
                writer.writeheader()
                writer.writerow({"genre": "dream pop", "preview_url": "u", "preview_track": "t",
                                 "color": "rgb(1,2,3)", "top": "10px", "left": "20px",
                                 "font_size": "90%", "run_date": "2023-05-04"})
                writer.writerow({"genre": "industrial techno", "top": "30px", "left": "60px"})
            genres = load_genres(path)
            self.assertEqual((genres[0].x, genres[0].y), (0.0, 0.0))
            self.assertEqual((genres[1].x, genres[1].y), (1.0, 1.0))
            self.assertEqual(genres[0].preview_track, "t")
            self.assertEqual(genres[0].color, "rgb(1,2,3)")

    def test_multiterm_genre_names_emit_single_words(self):
        genres = [Genre("dream pop", 0.5, 0.5)]
        words, trace = pull_words(genres, 20, PoleWeights(), 0.0, random.Random(4))
        self.assertEqual(len(words), 20)
        self.assertTrue(set(words) <= {"dream", "pop"})
        self.assertEqual(len(trace), 20)

    def test_invalid_poles_and_proximity_are_rejected(self):
        with self.assertRaises(ValueError):
            pull_words([Genre("x", 0.5, 0.5)], 1, PoleWeights(atmospheric=1.1), 0, random.Random())
        with self.assertRaises(ValueError):
            pull_words([Genre("x", 0.5, 0.5)], 1, PoleWeights(), 1.1, random.Random())


    def test_opposing_poles_remain_independent(self):
        left = Genre("left", 0.0, 0.5)
        right = Genre("right", 1.0, 0.5)
        neutral = _weights([left, right], PoleWeights(
            atmospheric=0.0, bouncy=0.0, organic=0.0, mechanical=0.0
        ))
        both_x_poles = _weights(
            [left, right],
            PoleWeights(atmospheric=1.0, bouncy=1.0, organic=0.0, mechanical=0.0),
        )
        self.assertGreater(both_x_poles[0], neutral[0])
        self.assertGreater(both_x_poles[1], neutral[1])

    def test_seed_reproduces_output_and_trace(self):
        genres = [Genre("alpha", 0.1, 0.1), Genre("beta", 0.9, 0.9)]
        a = pull_words(genres, 30, PoleWeights(), 1.0, random.Random(42))
        b = pull_words(genres, 30, PoleWeights(), 1.0, random.Random(42))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
