import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import unittest
from unittest import mock
import pygame as pg

import main
from sankai.model import Game, W, H
from sankai.render import Renderer
from sankai.ui import display

DESKTOPS = [(1920, 1080), (1366, 768), (1280, 1024), (2560, 1080), (1536, 960), (800, 600)]


class TestDisplayMath(unittest.TestCase):
    def test_window_size(self):
        self.assertEqual(display.window_size(display.SCALE, W, H), (1440, 900))
        self.assertEqual(display.window_size(1, W, H), (W, H))

    def test_start_scale_fits_desktop(self):
        self.assertEqual(display.start_scale(1920, 1080, W, H), display.SCALE)
        self.assertEqual(display.window_size(display.start_scale(1536, 960, W, H), W, H), (1408, 880))
        for dw, dh in DESKTOPS:
            ww, wh = display.window_size(display.start_scale(dw, dh, W, H), W, H)
            self.assertLessEqual(ww, dw)
            self.assertLessEqual(wh, dh - display.TITLE_MARGIN)

    def test_letterbox_keeps_ratio_and_centers(self):
        for sw, sh in DESKTOPS:
            x, y, w, h = display.letterbox(sw, sh, W, H)
            self.assertAlmostEqual(w / h, W / H, delta=W / H * 2 / min(w, h))
            self.assertTrue(w == sw or h == sh)                      # llena un eje
            self.assertLessEqual(abs(x - (sw - x - w)), 1)          # franjas iguales
            self.assertLessEqual(abs(y - (sh - y - h)), 1)
            self.assertTrue(x >= 0 and y >= 0 and x + w <= sw and y + h <= sh)


class TestScaledRender(unittest.TestCase):
    def setUp(self):
        pg.init()
        pg.display.set_mode((W, H))

    def test_scaled_window_with_bars(self):
        window = pg.Surface((1920, 1080))
        r = Renderer(window)
        g = Game()
        g.state = 'menu'
        r.draw(g, 60.)
        x, y, w, h = display.letterbox(1920, 1080, W, H)
        self.assertGreater(x, 0)
        self.assertEqual(window.get_at((x // 2, 540))[:3], (0, 0, 0))         # franja
        self.assertNotEqual(window.get_at((960, y + 105 * h // H))[:3], (0, 0, 0))  # título

    def test_set_window_changes_target(self):
        r = Renderer(pg.Surface((1440, 900)))
        g = Game()
        g.state = 'play'
        r.draw(g, 60.)
        other = pg.Surface((W, H))
        r.set_window(other)
        r.draw(g, 60.)
        self.assertEqual(pg.image.tobytes(other, 'RGB'), pg.image.tobytes(r.frame, 'RGB'))


class FrozenGame(Game):
    """Partida congelada: así cualquier cambio vendría del manejo de F11."""
    made = []

    def __init__(self):
        super().__init__()
        FrozenGame.made.append(self)

    def update(self, *a, **k):
        pass


def state_of(g):
    # elapsed avanza con el reloj real en main.py, por eso no se compara
    return (g.state, g.level, g.x, g.y, g.hp, g.score, g.seals, g.stage_time,
            tuple(g.cool), g.domain, g.player_state, len(g.shots), g.debug)


def key(k):
    return pg.event.Event(pg.KEYDOWN, key=k, mod=0, unicode='', scancode=0)


def to_play():
    """Eventos hasta la partida: Enter (intro → menú), Enter (menú → prólogo),
    6 Enter (completar y pasar los 3 paneles) y ~30 cuadros para el fundido de 0.3 s."""
    return [(None, [key(pg.K_RETURN)])] * 8 + [(None, [])] * 30


def scripted_get(script, game_list, record):
    """event.get falso: antes de entregar cada entrada con etiqueta, guarda record(g)."""
    seen = {}

    def fake_get(*a, **k):
        if not script:
            return [pg.event.Event(pg.QUIT)]
        tag, events = script.pop(0)
        if tag and game_list:
            seen[tag] = record(game_list[-1])
        return events
    return fake_get, seen


class TestF11(unittest.TestCase):
    def test_f11_does_not_change_game(self):
        script = to_play() + [('antes', [key(pg.K_F11)]), ('completa', [key(pg.K_F11)]),
                              ('despues', [pg.event.Event(pg.QUIT)])]
        record = lambda g: (state_of(g), pg.display.get_surface().get_size())
        FrozenGame.made.clear()
        fake_get, seen = scripted_get(script, FrozenGame.made, record)
        with mock.patch.object(main, 'Game', FrozenGame), mock.patch('pygame.event.get', fake_get):
            main.main()
        states = [seen[t][0] for t in ('antes', 'completa', 'despues')]
        self.assertTrue(all(s == states[0] for s in states), states)
        self.assertEqual(states[0][0], 'play')
        self.assertNotEqual(seen['completa'][1], seen['antes'][1])     # F11 sí cambió la ventana
        # El tamaño al volver no se comprueba: con el driver dummy el primer set_mode
        # tras FULLSCREEN conserva el tamaño completo (en Windows real sí vuelve).


class TestSoundKeys(unittest.TestCase):
    def test_m_toggles_mute_without_changing_game_and_q_sounds(self):
        from sankai.audio.sfx import Sfx

        class RecSfx(Sfx):
            made = []

            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.mutes, self.heard = [], []
                RecSfx.made.append(self)

            def toggle_mute(self):
                self.mutes.append(super().toggle_mute())
                return self.mutes[-1]

            def observe(self, g):
                ev = super().observe(g)
                self.heard += ev
                return ev

        script = to_play() + [('m1', [key(pg.K_m)]), ('m2', [key(pg.K_m)]), ('q', [key(pg.K_q)]),
                              (None, []), (None, [pg.event.Event(pg.QUIT)])]
        FrozenGame.made.clear()
        fake_get, seen = scripted_get(script, FrozenGame.made, state_of)

        class StillGame(FrozenGame):
            """Solo procesa acciones (para que Q lance a Nina); sin tiempo ni enemigos."""
            def update(self, dt, move=(0, 0), actions=()):
                for a in actions:
                    if a in (0, 1, 2, 3):
                        self.cast(a)

        RecSfx.made.clear()
        with mock.patch.object(main, 'Game', StillGame), mock.patch.object(main, 'Sfx', RecSfx), \
                mock.patch('pygame.event.get', fake_get):
            main.main()
        s = RecSfx.made[-1]
        self.assertEqual(s.mutes, [True, False])            # M silencia y M vuelve a activar
        self.assertEqual(seen['m1'][0], 'play')
        self.assertEqual(seen['m1'], seen['m2'])            # M no cambia la partida
        self.assertEqual(seen['m2'], seen['q'])
        self.assertIn('nina', s.heard)                      # el evento llega a observe()


if __name__ == '__main__':
    unittest.main()
