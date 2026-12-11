"""Correcciones del modelo: onda de Nina, player_state, destello del disparo y daño por onda."""
import random
import unittest

from sankai.model import Game, Shot, Enemy

DT = 1 / 60


def step(g, seconds=DT, move=(0, 0), first=()):
    for i in range(max(1, round(seconds * 60))):
        g.update(DT, move, first if i == 0 else ())


class Seeded(unittest.TestCase):
    """El modelo usa random global para los ataques del jefe: se fija y se restaura."""
    def setUp(self):
        self._rnd = random.getstate()
        random.seed(7)

    def tearDown(self):
        random.setstate(self._rnd)


class TestNinaWave(Seeded):
    def boss_level(self, level, hp):
        g = Game(); g.reset(); g.enter(level)
        g.boss.hp = hp
        step(g)                                   # el jefe 3 se coloca en su trayectoria
        g.x, g.y = g.boss.x, g.boss.y
        return g

    def test_wave_kills_final_boss_and_wins(self):
        g = self.boss_level(3, 1)
        score = g.score
        step(g, .3, first=(0,))
        self.assertEqual(g.state, 'win')
        self.assertEqual(g.score, score + 1000)
        self.assertGreaterEqual(g.boss.hp, 0)

    def test_wave_kills_level1_boss_and_advances(self):
        g = self.boss_level(1, 1)
        step(g, .3, first=(0,))
        self.assertEqual((g.level, g.seals), (2, 1))

    def test_wave_hits_boss_once_per_cast(self):
        g = self.boss_level(3, 40)
        step(g, .05, first=(0,))
        self.assertEqual(g.boss.hp, 39)
        step(g, 1.)                               # la onda dura 0.6 s
        self.assertEqual(g.boss.hp, 39)

    def test_wave_hits_each_enemy_once(self):
        g = Game(); g.reset()
        g.enemies = [Enemy(g.x + 30, g.y, hp=3, type=1), Enemy(g.x - 30, g.y, hp=3, type=1)]
        step(g, .7, first=(0,))
        self.assertEqual([e.hp for e in g.enemies], [2, 2])


class TestShotDamage(Seeded):
    def test_one_shot_removes_one_hp(self):
        g = Game(); g.reset(); g.enter(3)
        g.x, g.y = 150., 310.
        step(g)
        g.shots.append(Shot(g.boss.x, g.boss.y, 0, 0, True, 1.0, 8))
        step(g, 1.)
        self.assertEqual(g.boss.hp, 39)

    def test_hit_spark_is_still_drawn_but_harmless(self):
        g = Game(); g.reset(); g.enter(3)
        step(g)
        g.shots.append(Shot(g.boss.x, g.boss.y, 0, 0, True, 1.0, 8))
        step(g)
        sparks = [e for e in g.effects if e.kind == 0]
        self.assertEqual(len(sparks), 1)
        self.assertFalse(sparks[0].damage)


class TestPlayerState(unittest.TestCase):
    def test_attack_returns_to_idle_and_run(self):
        g = Game(); g.reset()
        step(g, first=(4,))
        self.assertEqual(g.player_state, 'attack')
        step(g, .2)
        self.assertEqual(g.player_state, 'attack')      # sigue durante el enfriamiento (0.4 s)
        step(g, .3)
        self.assertEqual(g.player_state, 'idle')
        step(g, first=(4,))
        step(g, .5, move=(1, 0))
        self.assertEqual(g.player_state, 'run')

    def test_dash_unchanged(self):
        g = Game(); g.reset()
        step(g, first=('dash',))
        self.assertEqual(g.player_state, 'dash')
        step(g, .5)
        self.assertEqual(g.player_state, 'idle')


if __name__ == '__main__':
    unittest.main()
