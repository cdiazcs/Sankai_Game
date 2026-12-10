import unittest
from types import SimpleNamespace

from sankai.graphics import boss_fx
from sankai.graphics.fx import FX


def game(level=3, hp=40, phase=1, x=700., y=300.):
    boss = SimpleNamespace(x=x, y=y, hp=hp, max_hp=40, phase=phase, level=level)
    return SimpleNamespace(level=level, boss=boss)


class Telegraph(unittest.TestCase):
    def test_range(self):
        values = [boss_fx.telegraph_alpha(i / 240) for i in range(2400)]
        self.assertTrue(all(40 <= v <= 140 for v in values))
        self.assertEqual(min(values), 40)
        self.assertEqual(max(values), 140)

    def test_period(self):
        for t in (.1, .33, 2.07):
            self.assertEqual(boss_fx.telegraph_alpha(t), boss_fx.telegraph_alpha(t + .5))

    def test_columns_only_meteors_above_player(self):
        shots = [SimpleNamespace(kind=3, x=100., y=50.), SimpleNamespace(kind=3, x=200., y=400.),
                 SimpleNamespace(kind=0, x=300., y=50.)]
        self.assertEqual(boss_fx.meteor_columns(shots, 310.), [(100., 50.)])


class PhaseMix(unittest.TestCase):
    def test_goes_0_to_1_and_stays(self):
        self.assertEqual(boss_fx.phase_mix(0.), 0.)
        self.assertEqual(boss_fx.phase_mix(.5), 1.)
        self.assertEqual(boss_fx.phase_mix(3.), 1.)
        self.assertEqual(boss_fx.phase_mix(-1.), 0.)
        values = [boss_fx.phase_mix(i / 100) for i in range(80)]
        self.assertTrue(all(b >= a for a, b in zip(values, values[1:])))
        self.assertTrue(all(0. <= v <= 1. for v in values))


class Watch(unittest.TestCase):
    def test_phase_change_once(self):
        w, g = boss_fx.BossWatch(), game()
        self.assertEqual(w.observe(g), [])
        g.boss.hp, g.boss.phase = 19, 2
        self.assertEqual(w.observe(g), ['phase_change'])
        g.boss.hp = 15
        self.assertEqual(w.observe(g), [])
        self.assertEqual(w.observe(g), [])
        self.assertEqual(w.last_hit, (700., 300.))

    def test_defeated_once(self):
        w, g = boss_fx.BossWatch(), game(hp=3, phase=2)
        w.observe(g)
        g.boss.hp = 0
        self.assertEqual(w.observe(g), ['defeated'])
        g.boss.hp = -2                # la onda de Nina puede seguir bajándolo
        self.assertEqual(w.observe(g), [])

    def test_reset_on_level_or_boss_change(self):
        w, g = boss_fx.BossWatch(), game(level=1, hp=20)
        w.observe(g)
        g2 = game(level=2, hp=25)     # nivel y jefe nuevos: no emite nada
        self.assertEqual(w.observe(g2), [])
        g2.boss.phase = 2
        self.assertEqual(w.observe(g2), ['phase_change'])
        # Un jefe ya derrotado al empezar a observar no emite 'defeated'
        w3 = boss_fx.BossWatch()
        self.assertEqual(w3.observe(game(hp=0, phase=2)), [])

    def test_no_boss(self):
        w = boss_fx.BossWatch()
        self.assertEqual(w.observe(SimpleNamespace(level=0, boss=None)), [])


class FXIntegration(unittest.TestCase):
    def fake(self, **kw):
        g = SimpleNamespace(level=3, stage_time=1., hp=5, state='play', player_state='idle',
                            x=150., y=310., boss=game().boss, enemies=[], domain=0.)
        g.__dict__.update(kw)
        return g

    def test_phase_blend_and_flash(self):
        f, g = FX(), self.fake()
        f.frame(g, 1 / 60)
        g.boss.hp, g.boss.phase = 19, 2
        f.frame(g, 1 / 60)
        self.assertGreater(f.screen.flash_alpha(), 120)        # más intenso que un golpe normal
        self.assertLess(f.boss_mix(g.boss), 1.)
        for _ in range(40):
            f.frame(g, 1 / 60)
        self.assertEqual(f.boss_mix(g.boss), 1.)

    def test_defeat_four_bursts(self):
        f, g = FX(), self.fake()
        f.frame(g, 1 / 60)
        g.boss.hp, g.state = 0, 'win'
        f.frame(g, 1 / 60)
        self.assertGreater(f.screen.white_alpha(), 0)
        self.assertEqual(len(f.pending), 3)                    # la primera explota ya
        for _ in range(40):                                    # 0.67 s
            f.frame(g, 1 / 60)
        self.assertEqual(f.pending, [])


if __name__ == '__main__':
    unittest.main()
