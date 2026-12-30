"""Check the bounds against the existing alarm logic, without inference."""

import unittest
from itertools import product

from alarm import streaks
from persistence import Bounds, bounds, measure_clips, reports
from review import load


class PersistenceTests(unittest.TestCase):
    def test_all_short_orders(self):
        # Exhaustive Boolean rule checks only. No generated study observations.
        for n in range(9):
            for k in range(1, n + 3):
                groups = {}
                for bits in product((False, True), repeat=n):
                    flags = list(streaks(bits, persist=k))
                    starts = sum(
                        on and (i == 0 or not flags[i - 1])
                        for i, on in enumerate(flags)
                    )
                    groups.setdefault(sum(bits), []).append((sum(flags), starts))
                for hits, rows in groups.items():
                    frames, episodes = zip(*rows)
                    expected = Bounds(
                        (min(frames), max(frames)), (min(episodes), max(episodes))
                    )
                    self.assertEqual(bounds(n, hits, k), expected, (n, hits, k))

    def test_selected_counts(self):
        rows = list(reports(load(), 3))
        self.assertEqual(len(rows), 6)
        self.assertIn(("43", "PolypGen", 180, 4275, Bounds((0, 178), (0, 60))), rows)
        self.assertIn(("43", "HyperKvasir", 85, 2947, Bounds((0, 83), (0, 28))), rows)

    def test_one_frame_rule(self):
        for _, _, hits, _, result in reports(load(), 1):
            self.assertEqual(result.alarm_frames, (hits, hits))

    def test_reset_between_clips(self):
        self.assertEqual(measure_clips([[True, True], [True]], 3)["episodes"], 0)
        self.assertEqual(measure_clips([[True, True, True]], 3)["episodes"], 1)

    def test_episode_boundaries(self):
        result = measure_clips([[True, True, True, False, True, True], [True, True]], 2)
        self.assertEqual(
            result,
            {
                "clips": 2,
                "frames": 8,
                "qualifying": 7,
                "alarm_frames": 4,
                "episodes": 3,
            },
        )

    def test_invalid_hit(self):
        with self.assertRaises(ValueError):
            measure_clips([[False, None]], 1)

    def test_invalid_counts(self):
        for n, h in [(2, 3), (2, -1), (True, 1), (2, 1.5)]:
            with self.assertRaises(ValueError):
                bounds(n, h, 2)

    def test_invalid_persistence(self):
        for k in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                bounds(5, 2, k)
            with self.assertRaises(ValueError):
                measure_clips([], k)
