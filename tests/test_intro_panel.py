import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import tempfile
import unittest
import pygame as pg

from sankai.model import Game, W, H
from sankai.render import Renderer
from sankai.graphics import palette
from sankai.ui import display
from sankai.ui.intro_panel import IntroPanel, frame_index, FRAME_COUNT, FPS, RECT, BORDER, FRAMES_DIR

# Textos del menú tal como los dibuja render.py: (texto, centro y, tamaño)
MENU_TEXTS = [
    ('SANKAI', 105, 64),
    ('EL DESPERTAR DE LOS APUS', 165, 27),
    ('Tres voces repitieron una mentira. La Sombra tomó forma.', 230, 20),
    ('Sayri debe recuperar los tres sellos y romper la ilusión.', 266, 20),
    ('Q: Nina · E: Illapa · R: Killa · F: Retorno de los Apus', 302, 20),
    ('WASD: mover · J: atacar · Espacio: esquivar', 338, 20),
    ('Acércate a cada sello cuando esté activado.', 374, 20),
    ('ENTER · COMENZAR', 470, 25),
    ('ESC · Salir', 510, 17),
]


def setUpModule():
    pg.init()
    pg.display.set_mode((W, H))


def tearDownModule():
    pg.quit()


def outer_rect():
    x, y, w, h = RECT
    return pg.Rect(x - BORDER, y - BORDER, w + 2 * BORDER, h + 2 * BORDER)


def menu_renderer(panel=None, t=5.0):
    r = Renderer(pg.display.get_surface())
    r.clock = lambda: t
    if panel is not None:
        r.intro = panel
    g = Game()
    g.state = 'menu'
    return r, g


class TestFrameIndex(unittest.TestCase):
    def test_loop_returns_to_first_frame_after_10s(self):
        self.assertEqual(FRAME_COUNT / FPS, 10)
        self.assertEqual(frame_index(0.), 0)
        self.assertEqual(frame_index(1 / FPS + 1e-9), 1)
        self.assertEqual(frame_index(9.99), FRAME_COUNT - 1)
        self.assertEqual(frame_index(10.), 0)
        self.assertEqual(frame_index(20. + 1 / FPS + 1e-9), 1)

    def test_same_time_same_frame(self):
        panel = IntroPanel()
        for t in (0., 3.7, 9.99, 123.456):
            self.assertEqual(panel.update(t), panel.update(t))
            self.assertEqual(panel.update(t), IntroPanel().update(t))

    def test_no_frames_index_is_zero(self):
        self.assertEqual(frame_index(5., count=0), 0)


class TestIntroPanel(unittest.TestCase):
    def test_nothing_loaded_on_creation(self):
        self.assertIsNone(IntroPanel().frames)

    def test_without_frames_draw_does_not_fail_and_menu_draws(self):
        with tempfile.TemporaryDirectory() as empty:
            panel = IntroPanel(folder=empty)
            surf = pg.Surface((W, H))
            panel.draw(surf, 3.)
            self.assertFalse(panel.has_frames())
            r, g = menu_renderer(panel)
            r.draw(g, 60.)        # el menú se dibuja con el sello de respaldo
            self.assertNotEqual(r.window.get_at((480, 105))[:3], (0, 0, 0))

    def test_rect_inside_screen(self):
        screen = pg.Rect(0, 0, W, H)
        self.assertTrue(screen.contains(outer_rect()))
        # también al escalar la ventana: el recuadro es lógico y escala con todo
        ww, wh = display.window_size(display.SCALE, W, H)
        s = ww / W
        x, y, w, h = outer_rect()
        self.assertTrue(pg.Rect(0, 0, ww, wh).contains(pg.Rect(x * s, y * s, w * s, h * s)))

    def test_rect_does_not_cover_title_or_instructions(self):
        box = outer_rect()
        for text, cy, size in MENU_TEXTS:
            font = pg.font.SysFont('dejavusans', size, bold=size >= 24)   # igual que Renderer.text
            w, h = font.size(text)
            rect = pg.Rect(0, 0, w, h)
            rect.center = (480, cy)
            self.assertFalse(box.colliderect(rect.inflate(16, 0)), text)

    @unittest.skipUnless(any(FRAMES_DIR.glob('frame_*.jpg')), 'sin fotogramas en assets/intro')
    def test_frames_loaded_once_scaled_and_framed(self):
        r, g = menu_renderer()
        r.draw(g, 60.)
        frames = r.intro.frames
        self.assertEqual(len(frames), FRAME_COUNT)
        self.assertEqual(frames[0].get_size(), RECT[2:])
        r.draw(g, 60.)
        self.assertIs(r.intro.frames, frames)          # no se recarga
        x, y = RECT[:2]
        self.assertEqual(r.window.get_at((x - 1, y + 20))[:3], palette.HUD_GOLD)

    @unittest.skipUnless(any(FRAMES_DIR.glob('frame_*.jpg')), 'sin fotogramas en assets/intro')
    def test_same_clock_same_image(self):
        shots = []
        for _ in range(2):
            r, g = menu_renderer(t=4.2)
            r.draw(g, 60.)
            shots.append(pg.image.tobytes(r.window.subsurface(RECT), 'RGB'))
        self.assertEqual(shots[0], shots[1])


if __name__ == '__main__':
    unittest.main()
