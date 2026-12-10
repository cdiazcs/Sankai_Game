import unittest
from collections import deque

from sankai.graphics import anim

TIMES = [i * 0.013 for i in range(2000)]   # ~26 s muestreados


class Breathe(unittest.TestCase):
    def test_range(self):
        for t in TIMES:
            self.assertTrue(.97 - 1e-9 <= anim.breathe(t) <= 1.03 + 1e-9)

    def test_formula(self):
        self.assertAlmostEqual(anim.breathe(0.), 1.)
        self.assertAlmostEqual(anim.breathe(3.14159265 / 8), 1.03)


class RunBob(unittest.TestCase):
    def test_bounded(self):
        values = [anim.run_bob(t) for t in TIMES]
        self.assertGreaterEqual(min(values), -anim.RUN_BOB_PX - 1e-9)
        self.assertLessEqual(max(values), 0.)
        self.assertLessEqual(max(abs(v) for v in values), 3.)

    def test_periodic(self):
        period = 3.14159265358979 / anim.RUN_SPEED
        for t in (0.1, 0.7, 2.3):
            self.assertAlmostEqual(anim.run_bob(t), anim.run_bob(t + period))


class AttackStretch(unittest.TestCase):
    def test_range_including_out_of_range_input(self):
        for p in [-1., -.1, 0., .1, .25, .5, .75, .99, 1., 1.5, 10.]:
            v = anim.attack_stretch(p)
            self.assertTrue(0. <= v <= 1., (p, v))

    def test_returns_to_normal(self):
        self.assertAlmostEqual(anim.attack_stretch(1.), 0.)   # inicio
        self.assertAlmostEqual(anim.attack_stretch(0.), 0.)   # final
        self.assertAlmostEqual(anim.attack_stretch(.5), 1.)   # mitad

    def test_progress_from_cooldown(self):
        self.assertEqual(anim.attack_progress(.4), 1.)
        self.assertEqual(anim.attack_progress(0.), 0.)
        self.assertEqual(anim.attack_progress(9.), 1.)
        self.assertAlmostEqual(anim.attack_progress(.2), .5)

    def test_stretch_follows_facing(self):
        sx, sy = anim.stretch_scale((1., 0.), 1.)
        self.assertGreater(sx, 1.)
        self.assertLess(sy, 1.)
        sx, sy = anim.stretch_scale((0., -1.), 1.)
        self.assertGreater(sy, 1.)
        self.assertLess(sx, 1.)


class Quantize(unittest.TestCase):
    def test_close_values_share_key(self):
        self.assertEqual(anim.quantize_scale(1.001), anim.quantize_scale(.999))
        self.assertEqual(anim.quantize_scale(1.02), 1.)
        self.assertEqual(anim.quantize_scale(1.03), 1.05)

    def test_repeatable(self):
        for s in (.97, 1.0, 1.0300001, 1.12):
            self.assertEqual(anim.quantize_scale(s), anim.quantize_scale(s))
            self.assertEqual(anim.quantize_scale(anim.quantize_scale(s)), anim.quantize_scale(s))

    def test_finite_keys(self):
        keys = {anim.quantize_scale(anim.clamp_scale(s / 1000), .01) for s in range(-5000, 5000)}
        self.assertLessEqual(len(keys), 101)


class Pose(unittest.TestCase):
    def test_states(self):
        h = deque([(0., 0.), (0., 0.)])
        self.assertEqual(anim.pose('dash', 1., 0., (1., 0.), h), (1., 1., 0., 0.))
        sx, sy, dx, dy = anim.pose('idle', .3, 0., (1., 0.), h)
        self.assertEqual((sx, dx, dy), (1., 0., 0.))
        _, _, _, dy = anim.pose('run', .1, 0., (1., 0.), h)
        self.assertLess(dy, 0.)

    def test_stuck_attack_falls_back(self):
        quiet = deque([(5., 5.), (5., 5.)])
        moving = deque([(5., 5.), (9., 5.)])
        self.assertEqual(anim.pose('attack', .3, 0., (1., 0.), quiet), anim.pose('idle', .3, 0., (1., 0.), quiet))
        self.assertEqual(anim.pose('attack', .3, 0., (1., 0.), moving), anim.pose('run', .3, 0., (1., 0.), moving))

    def test_dash_trail(self):
        h = deque((float(i), 0.) for i in range(20))
        trail = anim.dash_trail(h)
        self.assertEqual([p for p, _ in trail], [(15., 0.), (11., 0.), (7., 0.)])
        self.assertEqual(anim.dash_trail(deque([(0., 0.)] * 3)), [])


if __name__ == '__main__':
    unittest.main()
