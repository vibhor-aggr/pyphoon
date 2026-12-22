import math
import os
import subprocess
import sys
import unittest

from pyphoon.lib.astro import phasehunt2, phasehunt5, truephase


def neighboring_date(value, direction):
    if hasattr(math, "nextafter"):
        return math.nextafter(value, direction)
    return value + (1e-8 if direction > value else -1e-8)


class PhaseHuntTests(unittest.TestCase):
    def test_true_new_moon_boundaries(self):
        # Model-internal consistency: the boundaries used to choose a lunation
        # must be the same true phase times that it reports.
        for lunation in (1237, 1480, 1524, 1534, 1545, 1550):
            new_moon = truephase(lunation, 0.0)
            for date in (
                neighboring_date(new_moon, -math.inf),
                new_moon,
                neighboring_date(new_moon, math.inf),
            ):
                with self.subTest(lunation=lunation, date=date):
                    expected_k = lunation - 1 if date < new_moon else lunation
                    phases = phasehunt5(date)
                    self.assertEqual(
                        phases,
                        [truephase(expected_k, p) for p in (0, 0.25, 0.5, 0.75)]
                        + [truephase(expected_k + 1, 0)],
                    )
                    self.assertLessEqual(phases[0], date)
                    self.assertLess(date, phases[-1])
                    bracket, which = phasehunt2(date)
                    self.assertLessEqual(bracket[0], date)
                    self.assertLess(date, bracket[1])
                    self.assertEqual(which, [0.75, 0.0] if date < new_moon else [0.0, 0.25])

    def test_ordinary_lunation_midpoints(self):
        for lunation in (0, 1237, 1524, 2473):
            phases = [truephase(lunation, p) for p in (0, 0.25, 0.5, 0.75)]
            phases.append(truephase(lunation + 1, 0))
            for i in range(4):
                date = (phases[i] + phases[i + 1]) / 2
                with self.subTest(lunation=lunation, i=i):
                    self.assertEqual(phasehunt5(date), phases)
                    bracket, _ = phasehunt2(date)
                    self.assertEqual(bracket, phases[i:i + 2])

    def test_cli_phase_timing_near_new_moon(self):
        env = dict(os.environ, TZ="UTC")
        output = subprocess.check_output(
            [sys.executable, "-c", "from pyphoon import main; main()",
             "-l", "en", "-s", "north", "2023-03-21 17:30"],
            env=env,
            text=True,
        )
        self.assertIn("New Moon +", output)
        self.assertIn("First Quarter -", output)
        self.assertIn("0  0:03:15", output)
        self.assertNotIn("0  0:-3:-15", output)


if __name__ == "__main__":
    unittest.main()
