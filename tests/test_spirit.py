import unittest

from sankai.graphics import spirit


class Progress(unittest.TestCase):
    def test_extremes(self):
        self.assertEqual(spirit.progress(12.), 0.)
        self.assertEqual(spirit.progress(0.), 1.)
        self.assertAlmostEqual(spirit.progress(6.), .5)

    def test_out_of_range(self):
        self.assertEqual(spirit.progress(20.), 0.)
        self.assertEqual(spirit.progress(-3.), 1.)
        self.assertEqual(spirit.progress(5., total=0.), 1.)


class Mix(unittest.TestCase):
    def test_extremes_and_middle(self):
        a, b = (0, 100, 255), (255, 0, 55)
        self.assertEqual(spirit.mix(a, b, 0.), a)
        self.assertEqual(spirit.mix(a, b, 1.), b)
        self.assertEqual(spirit.mix(a, b, .5), (128, 50, 155))

    def test_clamped_ints(self):
        for t in (-1., 2.):
            c = spirit.mix((10, 20, 30), (200, 210, 220), t)
            self.assertTrue(all(isinstance(v, int) and 0 <= v <= 255 for v in c))
        self.assertEqual(spirit.mix((10, 20, 30), (200, 210, 220), -1.), (10, 20, 30))


class Radii(unittest.TestCase):
    def test_symbol_radius(self):
        self.assertEqual(spirit.symbol_radius(0.), 40.)
        self.assertEqual(spirit.symbol_radius(1.), 220.)
        self.assertEqual(spirit.symbol_radius(5.), 220.)

    def test_wave_monotonic_and_bounded(self):
        values = [spirit.wave_radius(i / 200) for i in range(-20, 241)]
        self.assertTrue(all(b >= a for a, b in zip(values, values[1:])))
        self.assertTrue(all(0. <= v <= 300. for v in values))
        self.assertEqual(spirit.wave_radius(0.), 0.)
        self.assertEqual(spirit.wave_radius(.5), 300.)
        self.assertEqual(spirit.wave_radius(.9), 300.)


class Strips(unittest.TestCase):
    def test_within_amplitude(self):
        for t in (0., .37, 4.2, 11.9):
            offs = spirit.strip_offsets(t, 39, 6.)
            self.assertEqual(len(offs), 39)
            self.assertTrue(all(-6. <= v <= 6. for v in offs))

    def test_deterministic(self):
        self.assertEqual(spirit.strip_offsets(3.3, 20, 5.), spirit.strip_offsets(3.3, 20, 5.))

    def test_strip_count_bounded(self):
        self.assertEqual(spirit.strip_count(465), 39)
        self.assertEqual(spirit.strip_count(100000), spirit.MAX_STRIPS)
        self.assertEqual(len(spirit.strip_offsets(0., 10 ** 6, 1.)), spirit.MAX_STRIPS)

    def test_no_distortion_when_off(self):
        self.assertEqual(spirit.distortion_amplitude(0.), 0.)
        self.assertEqual(spirit.tint_intensity(0.), 0.)


class Envelope(unittest.TestCase):
    def test_tint_ramp(self):
        self.assertEqual(spirit.tint_intensity(12.), 0.)                  # instante 0
        self.assertAlmostEqual(spirit.tint_intensity(11.75), .175)        # 0.25 s
        self.assertAlmostEqual(spirit.tint_intensity(11.5), .35)          # 0.5 s
        self.assertAlmostEqual(spirit.tint_intensity(6.), .35)            # se mantiene

    def test_chacana_shape(self):
        pts = spirit.chacana(16., steps=4)
        self.assertEqual(len(pts), 4 * (1 + 2 * 4))
        self.assertTrue(all(abs(x) <= 16. + 1e-9 and abs(y) <= 16. + 1e-9 for x, y in pts))
        # El primer cuadrante cierra exactamente en el brazo derecho (radius, -w), w = radius/5
        self.assertAlmostEqual(pts[8][0], 16.)
        self.assertAlmostEqual(pts[8][1], -16. / 5)


if __name__ == '__main__':
    unittest.main()
