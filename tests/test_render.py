import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import unittest
import pygame as pg

from sankai.model import Game, W, H
from sankai.render import Renderer
from sankai.graphics.prologue import Prologue
from sankai.ui import hud, endscreen

STATES = ('menu', 'play', 'win', 'lose')
LEVELS = (0, 1, 2, 3)


def setUpModule():
    pg.init()
    pg.display.set_mode((W, H))


def tearDownModule():
    pg.quit()


class Clock:
    """Reloj inyectable: el render usa self.clock() para dt y parpadeos."""
    def __init__(self):
        self.t = 0.

    def __call__(self):
        return self.t

    def tick(self, dt=1 / 60):
        self.t += dt


def make_renderer(clock=None, surface=None):
    r = Renderer(surface if surface is not None else pg.display.get_surface())
    r.clock = clock or Clock()
    return r


def make_game(state, level, frames=10):
    """Partida en el nivel pedido con algunos cuadros simulados; luego se fija el estado."""
    g = Game()
    g.state = 'play'
    g.enter(level)
    for _ in range(frames):
        g.update(1 / 60)
    if state == 'lose':
        g.hp = 0
    g.state = state
    return g


def snapshot(g):
    return (g.x, g.y, g.hp, g.score, g.seals, g.elapsed, g.stage_time,
            g.boss.hp if g.boss else None, len(g.shots), len(g.enemies),
            g.state, g.level, g.player_state, g.domain, tuple(g.cool), len(g.effects))


class TextSpy:
    """Registra cada llamada a Renderer.text con su caja horizontal medida con font.size()."""
    def __init__(self, r):
        self.r, self.calls = r, []
        self.orig = r.text
        r.text = self

    def __call__(self, text, x, y, size=20, color=(235, 230, 211), center=False):
        self.orig(text, x, y, size, color, center)
        w = self.r.fonts[size].size(text)[0]
        left = x - w / 2 if center else x
        self.calls.append((text, left, left + w))


class DrawAllStates(unittest.TestCase):
    def test_every_state_and_level(self):
        for state in STATES:
            for level in LEVELS:
                with self.subTest(state=state, level=level):
                    clock = Clock()
                    r, g = make_renderer(clock), make_game(state, level)
                    for _ in range(5):
                        clock.tick()
                        r.draw(g, 60.)

    def test_debug_overlay(self):
        for level in LEVELS:
            with self.subTest(level=level):
                r, g = make_renderer(), make_game('play', level)
                g.debug = True
                r.draw(g, 60.)

    def test_prologue_active_and_finished(self):
        clock = Clock()
        r, g = make_renderer(clock), Game()
        g.state = 'menu'
        p = Prologue()
        for _ in range(3):
            for _ in range(10):
                p.update(1 / 60); clock.tick(); r.draw(g, 60., p)
            p.press(); r.draw(g, 60., p)
            p.press(); r.draw(g, 60., p)
        while not p.done:
            p.update(1 / 60); clock.tick(); r.draw(g, 60., p)
        r.draw(g, 60., p)            # terminado: dibuja el juego normal
        g.reset()
        r.draw(g, 60., None)

    def test_state_transitions_same_renderer(self):
        """Un mismo Renderer atraviesa menú -> juego -> derrota -> reinicio -> victoria."""
        clock = Clock()
        r, g = make_renderer(clock), Game()
        g.state = 'menu'
        r.draw(g, 60.)
        g.reset()
        for level in LEVELS:
            g.enter(level)
            for _ in range(20):
                g.update(1 / 60); clock.tick(); r.draw(g, 60.)
        g.hp, g.inv = 1, 0.
        g.damage()
        for _ in range(10):
            clock.tick(); r.draw(g, 60.)
        g.reset()
        g.enter(3)
        g.boss.hp = 0
        g.state = 'win'
        for _ in range(10):
            clock.tick(); r.draw(g, 60.)


class PygameRestart(unittest.TestCase):
    def test_new_renderer_after_quit_and_init(self):
        """Regresión: hud._fonts guardaba Font de una sesión cerrada (access violation)."""
        make_renderer().draw(make_game('play', 1), 60.)
        pg.quit()
        pg.init()
        pg.display.set_mode((W, H))
        make_renderer().draw(make_game('play', 1), 60.)


class TextFits(unittest.TestCase):
    def check(self, r, g, prologue=None):
        spy = TextSpy(r)
        r.draw(g, 60., prologue)
        for text, left, right in spy.calls:
            self.assertGreaterEqual(left, 0, f'"{text}" sale por la izquierda ({left:.0f})')
            self.assertLessEqual(right, W, f'"{text}" sale por la derecha ({right:.0f} > {W})')
        return spy.calls

    def test_hud_and_screens_fit(self):
        for state in STATES:
            for level in LEVELS:
                with self.subTest(state=state, level=level):
                    r, g = make_renderer(), make_game(state, level)
                    g.debug = True
                    g.score, g.elapsed = 99999, 269.9     # valores largos
                    self.check(r, g)

    def test_defeat_by_time_fits(self):
        r, g = make_renderer(), make_game('lose', 2)
        g.hp, g.elapsed = 5, 270.
        texts = [t for t, _, _ in self.check(r, g)]
        self.assertIn(endscreen.DEFEAT_TIME, texts)

    def test_prologue_lines_fit(self):
        g = Game()
        g.state = 'menu'
        p = Prologue()
        for _ in range(3):
            p.press()                                   # texto completo (el más ancho)
            self.check(make_renderer(), g, p)
            p.press()

    def test_skill_card_labels_fit(self):
        for name in hud.SKILL_NAMES:
            self.assertLessEqual(hud._font(11).size(name)[0], hud.CARD_W - 4, name)

    def test_end_cards_fit(self):
        r = make_renderer()
        g = make_game('win', 3)
        g.score, g.elapsed = 99999, 270.
        r.draw(g, 60.)
        for label, value in endscreen.stats(g):
            self.assertLessEqual(r.fonts[15].size(label)[0], 170 - 8, label)
            self.assertLessEqual(r.fonts[32].size(value)[0], 170 - 8, value)


class ModelUntouched(unittest.TestCase):
    def test_draw_is_read_only(self):
        for state in STATES:
            for level in LEVELS:
                with self.subTest(state=state, level=level):
                    clock = Clock()
                    r, g = make_renderer(clock), make_game(state, level, frames=30)
                    before = snapshot(g)
                    for _ in range(10):
                        clock.tick(); r.draw(g, 60.)
                    self.assertEqual(snapshot(g), before)

    def test_read_only_with_effects(self):
        """Daño, cambio de fase, F y derrota del jefe: el render solo observa."""
        clock = Clock()
        r, g = make_renderer(clock), make_game('play', 3)
        g.shield = {0, 1, 2}
        g.update(1 / 60, (0, 0), [3])                   # F real
        g.hp, g.inv = 3, 0.
        g.damage()
        g.boss.hp = 15                                   # fuerza la fase 2 en el próximo update
        g.update(1 / 60)
        before = snapshot(g)
        for _ in range(30):
            clock.tick(); r.draw(g, 60.)
        self.assertEqual(snapshot(g), before)


class Determinism(unittest.TestCase):
    def render_bytes(self, frames):
        surf = pg.Surface((W, H))
        clock = Clock()
        r = make_renderer(clock, surf)
        g = make_game('play', 3)
        g.shield = {0, 1, 2}
        for i in range(frames):
            acts = [3] if i == 5 else ([0] if i == 20 else [])
            g.update(1 / 60, (1, 0) if i % 40 < 20 else (0, 1), acts)
            if i == 30:
                g.hp, g.inv = 4, 0.
                g.damage()
            clock.tick()
            r.draw(g, 60.)
        return pg.image.tobytes(surf, 'RGB')

    def test_same_state_same_image(self):
        import random
        random.seed(11); a = self.render_bytes(60)
        random.seed(11); b = self.render_bytes(60)      # el modelo usa random global: misma semilla
        self.assertEqual(a, b)


if __name__ == '__main__':
    unittest.main()
