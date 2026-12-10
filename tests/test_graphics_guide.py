import unittest

from sankai.ui import guide


class GuideDirection(unittest.TestCase):
    def test_unit_vector(self):
        dx, dy = guide.direction_to((0., 0.), (3., 4.))
        self.assertAlmostEqual(dx, .6)
        self.assertAlmostEqual(dy, .8)
        self.assertAlmostEqual(dx * dx + dy * dy, 1.)

    def test_unit_vector_same_point(self):
        self.assertEqual(guide.direction_to((5., 5.), (5., 5.)), (0., 0.))

    def test_arrow_threshold(self):
        self.assertFalse(guide.should_show_arrow((0., 0.), (299., 0.)))
        self.assertTrue(guide.should_show_arrow((0., 0.), (301., 0.)))

    def test_arrow_length(self):
        start, tip, _ = guide.arrow_segment((100., 100.), (100., 600.))
        self.assertAlmostEqual(tip[1] - start[1], guide.ARROW_LENGTH)
        self.assertAlmostEqual(tip[0], 100.)


class Cooldown(unittest.TestCase):
    def test_fraction(self):
        self.assertAlmostEqual(guide.cooldown_fraction(1.5, 3.), .5)
        self.assertEqual(guide.cooldown_fraction(0., 20.), 0.)

    def test_fraction_clamped(self):
        self.assertEqual(guide.cooldown_fraction(5., 1.), 1.)
        self.assertEqual(guide.cooldown_fraction(-1., 1.), 0.)
        self.assertEqual(guide.cooldown_fraction(1., 0.), 0.)

    def test_locked(self):
        self.assertFalse(guide.skill_locked(0, 0, 0))
        self.assertTrue(guide.skill_locked(1, 0, 0))
        self.assertFalse(guide.skill_locked(2, 2, 0))
        self.assertTrue(guide.skill_locked(3, 2, 3))
        self.assertTrue(guide.skill_locked(3, 3, 2))
        self.assertFalse(guide.skill_locked(3, 3, 3))

    def test_pulse_range(self):
        for t in (0., .4, 1.3, 7.9):
            self.assertTrue(0. <= guide.pulse(t) <= 1.)


if __name__ == '__main__':
    unittest.main()
