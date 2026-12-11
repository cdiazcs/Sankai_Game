import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import unittest
from unittest import mock

import pygame as pg

from sankai import difficulty as diff
from sankai.model import Game, Enemy, LIMIT, W, H

DT = 1 / 60
EXPECTED = {   # vida de Sayri, vida del jefe por nivel, multiplicador de enfriamiento
    'basico': (7, {1: 15, 2: 19, 3: 30}, 1.3),
    'intermedio': (5, {1: 20, 2: 25, 3: 40}, 1.),
    'avanzado': (3, {1: 25, 2: 31, 3: 50}, .75),
}


class Seeded(unittest.TestCase):
    def setUp(self):
        self._rnd = random.getstate()
        random.seed(3)

    def tearDown(self):
        random.setstate(self._rnd)


class TestTable(unittest.TestCase):
    def test_values(self):
        self.assertEqual(diff.LEVELS, ('basico', 'intermedio', 'avanzado'))
        for name, (hp, boss, mult) in EXPECTED.items():
            self.assertEqual(diff.player_hp(name), hp)
            self.assertEqual({lv: diff.boss_hp(name, lv) for lv in (1, 2, 3)}, boss)
            self.assertAlmostEqual(diff.shot_cooldown(name, 2.), 2. * mult)

    def test_time_is_270_in_all(self):
        self.assertEqual(diff.TIME_LIMIT, 270)
        self.assertEqual(LIMIT, diff.TIME_LIMIT)

    def test_cycle_stops_at_the_ends(self):
        self.assertEqual(diff.cycle('intermedio', 1), 'avanzado')
        self.assertEqual(diff.cycle('avanzado', 1), 'avanzado')
        self.assertEqual(diff.cycle('intermedio', -1), 'basico')
        self.assertEqual(diff.cycle('basico', -1), 'basico')

    def test_unknown_difficulty_raises(self):
        with self.assertRaises(ValueError):
            Game(difficulty='imposible')

    def test_no_pygame(self):
        import ast, inspect
        names = {n.names[0].name for n in ast.walk(ast.parse(inspect.getsource(diff)))
                 if isinstance(n, (ast.Import, ast.ImportFrom)) and n.names}
        self.assertFalse(any('pygame' in n for n in names))


class TestGameApplies(Seeded):
    def test_player_and_boss_hp(self):
        for name, (hp, boss, _) in EXPECTED.items():
            g = Game(difficulty=name)
            g.reset()
            self.assertEqual((g.hp, g.max_hp), (hp, hp), name)
            for level in (1, 2, 3):
                g.enter(level)
                self.assertEqual((g.boss.hp, g.boss.max_hp), (boss[level], boss[level]), (name, level))
            g.state = 'lose'
            g.reset()                                   # reintentar conserva la dificultad
            self.assertEqual((g.difficulty, g.hp), (name, hp))

    def test_enemy_shot_cooldowns(self):
        for name, (_, _, mult) in EXPECTED.items():
            g = Game(difficulty=name)
            g.reset()
            g.enemies = [Enemy(g.x + 300, g.y, hp=3, cooldown=0., type=1),
                         Enemy(g.x + 500, g.y, hp=3, cooldown=0., type=2)]
            g.update(DT)
            self.assertAlmostEqual(g.enemies[0].cooldown, 2.5 * mult, places=9, msg=name)
            self.assertAlmostEqual(g.enemies[1].cooldown, 1.8 * mult, places=9, msg=name)

    def test_boss_attack_timers(self):
        bases = {1: (1.5, 1.0), 2: (.2, .1), 3: (1.8, 1.2)}
        for name, (_, _, mult) in EXPECTED.items():
            for level, (p1, p2) in bases.items():
                for phase, base in ((1, p1), (2, p2)):
                    g = Game(difficulty=name)
                    g.reset()
                    g.enter(level)
                    g.boss.attack_timer = 0.
                    if phase == 2:
                        g.boss.hp = g.boss.max_hp // 2 - 1
                    g.update(DT)
                    self.assertAlmostEqual(g.boss.attack_timer, base * mult, places=9,
                                           msg=(name, level, phase))

    def test_time_limit_same_in_all(self):
        for name in diff.LEVELS:
            g = Game(difficulty=name)
            g.reset()
            g.elapsed = LIMIT - .5 * DT
            g.update(DT)
            self.assertEqual(g.state, 'lose', name)

    def test_default_is_unchanged(self):
        g = Game()
        self.assertEqual(g.difficulty, 'intermedio')
        g.reset()
        self.assertEqual((g.hp, g.max_hp), (5, 5))
        for level, hp in ((1, 20), (2, 25), (3, 40)):
            g.enter(level)
            self.assertEqual(g.boss.hp, hp)
        g.enter(0)
        g.enemies = [Enemy(g.x + 300, g.y, hp=3, cooldown=0., type=1)]
        g.update(DT)
        self.assertEqual(g.enemies[0].cooldown, 2.5)    # exactamente igual que antes


def key(k):
    return [pg.event.Event(pg.KEYDOWN, key=k, mod=0, unicode='', scancode=0)]


ENTER, LEFT, RIGHT = key(pg.K_RETURN), key(pg.K_LEFT), key(pg.K_RIGHT)


class TestMenuArrows(unittest.TestCase):
    """main.main() real con eventos inyectados."""

    def run_main(self, items):
        import main
        games, log = [], []

        class Tracked(Game):
            def __init__(self):
                super().__init__()
                games.append(self)

        script = [[]] + list(items)

        def fake_get(*a, **k):
            if not script:
                return [pg.event.Event(pg.QUIT)]
            item = script.pop(0)
            if callable(item):
                log.append(item(games[-1]))
                return []
            return item

        with mock.patch.object(main, 'Game', Tracked), mock.patch('pygame.event.get', fake_get):
            main.main()
        return log

    def test_arrows_change_difficulty_only_in_menu(self):
        rec = lambda g: (g.state, g.difficulty, g.hp)
        log = self.run_main(
            [RIGHT, rec,                                  # intro: no cambia
             ENTER, RIGHT, rec, RIGHT, rec,               # menú: intermedio -> avanzado (tope)
             LEFT, LEFT, rec,                             # -> básico
             key(pg.K_d), key(pg.K_a), rec,               # WASD no la cambia
             ENTER, RIGHT, rec]                           # prólogo: no cambia
            + [ENTER] * 6 + [[]] * 30
            + [rec, RIGHT, LEFT, rec])                    # partida: no cambia
        self.assertEqual(log[0][1], 'intermedio')
        self.assertEqual([x[1] for x in log[1:5]], ['avanzado', 'avanzado', 'basico', 'basico'])
        self.assertEqual(log[5][1], 'basico')
        self.assertEqual(log[6], ('play', 'basico', 7))   # la partida usa la dificultad elegida
        self.assertEqual(log[7][1], 'basico')


class TestMenuLabel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        pg.display.set_mode((W, H))
        from sankai.ui import hud
        hud.reset_fonts()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def rect(self, text, y, size):
        r = pg.Rect((0, 0), pg.font.SysFont('dejavusans', size, bold=size >= 24).size(text))
        r.center = (480, y)
        return r

    def test_label_between_instructions_and_enter(self):
        from sankai.render import Renderer
        r = Renderer(pg.display.get_surface())
        for name in diff.LEVELS:
            g = Game(difficulty=name)
            g.state = 'menu'
            with mock.patch.object(r, 'text', wraps=r.text) as text:
                r.draw(g, 60)
            texts = [c.args[0] for c in text.call_args_list]
            label = f'<  DIFICULTAD: {diff.LABELS[name]}  >'
            self.assertIn(label, texts)
            lr = self.rect(label, 420, 20)
            self.assertTrue(pg.Rect(0, 0, W, H).contains(lr))
            others = [self.rect(c.args[0], c.args[2], c.args[3] if len(c.args) > 3 else 20)
                      for c in text.call_args_list
                      if c.args[0] != label and c.args[1] == 480 and 200 < c.args[2] < 560]
            self.assertGreaterEqual(len(others), 7)      # 5 líneas, ENTER y ESC
            for o in others:
                self.assertFalse(lr.colliderect(o), (name, o))


if __name__ == '__main__':
    unittest.main()
