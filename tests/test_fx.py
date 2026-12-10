import random
import unittest
from types import SimpleNamespace

from sankai.graphics.particles import Particle, ParticleSystem, MAX_PARTICLES
from sankai.graphics import fx


class Particles(unittest.TestCase):
    def test_life_decreases_until_removed(self):
        ps = ParticleSystem()
        ps.add(Particle(0., 0., 10., 0., .5, .5, (255, 0, 0)))
        ps.update(.2)
        self.assertEqual(len(ps), 1)
        p = next(iter(ps))
        self.assertAlmostEqual(p.life, .3)
        self.assertAlmostEqual(p.x, 2.)
        self.assertEqual(p.alpha, int(255 * .3 / .5))
        ps.update(.31)
        self.assertEqual(len(ps), 0)

    def test_alpha_drops_with_life(self):
        p = Particle(0., 0., 0., 0., 1., 1., (0, 0, 0))
        a0 = p.alpha
        p.life = .25
        self.assertEqual(a0, 255)
        self.assertLess(p.alpha, a0)

    def test_limit_200(self):
        ps = ParticleSystem()
        ps.burst(0., 0., (1, 2, 3), 150)
        ps.burst(5., 5., (4, 5, 6), 150)
        self.assertEqual(MAX_PARTICLES, 200)
        self.assertEqual(len(ps), 200)
        # Se conservan las más nuevas
        self.assertEqual(ps.items[-1].color, (4, 5, 6))

    def test_burst_does_not_touch_global_random(self):
        random.seed(42)
        expected = random.random()
        random.seed(42)
        ParticleSystem().burst(0., 0., (1, 1, 1), 50)
        self.assertEqual(random.random(), expected)


class Shake(unittest.TestCase):
    def test_deterministic_with_seed(self):
        a = [fx.shake_offset(random.Random(7), 6) for _ in range(1)]
        r1, r2 = random.Random(7), random.Random(7)
        s1 = [fx.shake_offset(r1, 6) for _ in range(50)]
        s2 = [fx.shake_offset(r2, 6) for _ in range(50)]
        self.assertEqual(s1, s2)
        self.assertEqual(a[0], s1[0])

    def test_within_amplitude(self):
        r = random.Random(3)
        for _ in range(500):
            dx, dy = fx.shake_offset(r, fx.SHAKE_AMPLITUDE)
            self.assertLessEqual(abs(dx), fx.SHAKE_AMPLITUDE)
            self.assertLessEqual(abs(dy), fx.SHAKE_AMPLITUDE)

    def test_hit_timers(self):
        s = fx.ScreenFX(seed=1)
        s.hit()
        self.assertEqual(s.flash_alpha(), fx.FLASH_ALPHA)
        s.update(.1)
        self.assertNotEqual(s.offset, None)
        s.update(.15)                 # 0.25 s: temblor terminado, destello no
        self.assertEqual(s.offset, (0, 0))
        self.assertGreater(s.flash_alpha(), 0)
        s.update(.1)                  # 0.35 s: todo terminado
        self.assertEqual(s.flash_alpha(), 0)


def fake_game(**kw):
    g = SimpleNamespace(level=1, stage_time=1., hp=5, state='play', player_state='idle',
                        x=100., y=200., boss=None, enemies=[])
    g.__dict__.update(kw)
    return g


class Tracker(unittest.TestCase):
    def test_hurt_detected(self):
        t = fx.ImpactTracker()
        g = fake_game()
        self.assertEqual(t.observe(g), [])
        g.hp, g.stage_time = 4, 1.1
        self.assertEqual(t.observe(g), [('hurt', 100., 200.)])

    def test_enemy_down_and_boss_hit(self):
        t = fx.ImpactTracker()
        e = SimpleNamespace(x=300., y=300.)
        boss = SimpleNamespace(x=800., y=300., hp=20, level=1)
        g = fake_game(enemies=[e], boss=boss)
        t.observe(g)
        g.enemies, boss.hp, g.stage_time = [], 18, 1.1
        ev = t.observe(g)
        self.assertIn(('enemy_down', 300., 300.), ev)
        self.assertIn(('boss_hit', 800., 300., 1, 2), ev)

    def test_level_change_emits_nothing(self):
        t = fx.ImpactTracker()
        g = fake_game(enemies=[SimpleNamespace(x=300., y=300.)])
        t.observe(g)
        g.level, g.enemies, g.stage_time = 2, [], 0.
        self.assertEqual(t.observe(g), [])

    def test_dash_dust(self):
        f = fx.FX()
        g = fake_game()
        f.frame(g, 1 / 60)
        g.player_state = 'dash'
        for _ in range(15):          # 0.25 s de dash
            g.stage_time += 1 / 60
            f.frame(g, 1 / 60)
        self.assertGreater(len(f.particles), 0)


if __name__ == '__main__':
    unittest.main()
