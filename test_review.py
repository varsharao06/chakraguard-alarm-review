"""Saved records and small rule boundary checks. No inference benchmarks."""

import unittest

from alarm import regions, streaks, summarize
from review import FIELDS, count, load


class Records(unittest.TestCase):
    def test_all_counts(self):
        data = load()
        expected = {
            "42": [682, 3711, 194, 80],
            "43": [691, 3812, 180, 85],
            "44": [676, 3731, 152, 27],
        }
        self.assertEqual(set(expected), set(data["per_seed"]))
        for key, row in data["per_seed"].items():
            self.assertEqual(
                [count(row[f], data["frames"][f]) for f in FIELDS], expected[key]
            )

    def test_selected(self):
        data = load()
        self.assertEqual((data["chosen_seed"], data["size"]), (43, 352))
        self.assertEqual(
            [(v["tau"], v["area"]) for v in data["per_seed"].values()],
            [(0.9995, 1), (0.995, 1), (0.9995, 1)],
        )

    def test_inconsistent_rate(self):
        with self.assertRaises(ValueError):
            count(0.8659, 798)


class Decision(unittest.TestCase):
    def test_strict_foreground_inclusive_peak_and_area(self):
        self.assertEqual(regions([[0.5, 0.995]], 0.995, 1), [(1, 0.995, (1, 0, 1, 1))])
        self.assertFalse(regions([[0.994]], 0.995, 1))

    def test_diagonal_neighbors(self):
        self.assertEqual(
            regions([[0.995, 0.0], [0.0, 0.6]], 0.995, 2), [(2, 0.995, (0, 0, 2, 2))]
        )

    def test_separate_components(self):
        self.assertFalse(regions([[0.995, 0.0, 0.6, 0.7]], 0.995, 2))

    def test_invalid_map(self):
        for p in ([], [[float("nan")]], [[1.01]], [[float("inf")]]):
            with self.assertRaises(ValueError):
                regions(p, 0.995, 1)

    def test_streak(self):
        hits = [True, True, True, False, True]
        self.assertEqual(list(streaks(hits, 2)), [False, True, True, False, False])
        self.assertEqual(list(streaks(hits)), hits)

    def test_reset_between_calls(self):
        for _ in range(2):
            self.assertEqual(
                summarize([[[0.995]]], grid="native", persist=2)["alarm_frames"], 0
            )

    def test_grid(self):
        with self.assertRaises(ValueError):
            summarize([[[0.995]]], grid="card")
        self.assertEqual(
            summarize([[[0.995]]], grid="native", seed=42)["alarm_frames"], 0
        )
        self.assertEqual(summarize([[[0.995]]], grid="native")["alarm_frames"], 1)

    def test_bad_settings(self):
        for options in (
            {"grid": "other"},
            {"grid": "card", "seed": 1},
            {"grid": "card", "persist": 0},
        ):
            with self.assertRaises(ValueError):
                summarize([], **options)
