import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import pygame as pg

from sankai.model import Game, W, H
from sankai.render import Renderer
from sankai.graphics import palette
from sankai.graphics.prologue import Prologue, PANELS
from sankai.ui import avatars
from sankai.ui.prologue_view import PrologueView, AVATAR_POS, AVATAR_SIZE

ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = ROOT / 'assets' / 'avatars' / 'svg'
PNG_DIR = ROOT / 'assets' / 'avatars'
SVG_NS = '{http://www.w3.org/2000/svg}'


def setUpModule():
    pg.init()
    pg.display.set_mode((W, H))


def tearDownModule():
    pg.quit()


class TestSvg(unittest.TestCase):
    def test_five_svgs_are_valid_xml(self):
        for name in avatars.NAMES:
            root = ET.parse(SVG_DIR / f'{name}.svg').getroot()
            self.assertEqual(root.tag, SVG_NS + 'svg', name)
            self.assertEqual(root.get('viewBox'), '0 0 256 256', name)
            tags = {e.tag.replace(SVG_NS, '') for e in root.iter()}
            self.assertFalse(tags & {'image', 'text', 'font', 'style'}, name)   # sin imágenes ni texto
            for e in root.iter():
                href = e.get('href') or e.get('{http://www.w3.org/1999/xlink}href') or ''
                self.assertFalse(href.startswith(('data:', 'http')), name)

    def test_no_background_rect(self):
        # Fondo transparente: ningún rectángulo cubre el lienzo entero
        for name in avatars.NAMES:
            for r in ET.parse(SVG_DIR / f'{name}.svg').getroot().iter(SVG_NS + 'rect'):
                self.assertFalse(r.get('width') == '256' and r.get('height') == '256', name)


class TestPng(unittest.TestCase):
    def test_five_pngs_in_both_sizes(self):
        for name in avatars.NAMES:
            for size, path in ((256, PNG_DIR / f'{name}.png'), (128, PNG_DIR / f'{name}_128.png')):
                self.assertTrue(path.is_file(), path)
                img = pg.image.load(str(path))
                self.assertEqual(img.get_size(), (size, size), path)
                self.assertEqual(img.get_at((0, 0)).a, 0, path)               # esquina transparente

    def test_load_uses_cache_and_exact_size(self):
        avatars.clear_cache()
        a = avatars.load('nina', 128)
        self.assertIs(avatars.load('nina', 128), a)
        self.assertEqual(a.get_size(), (128, 128))
        self.assertEqual(avatars.load('killa', 64).get_size(), (64, 64))       # escalado desde 256


class TestFallback(unittest.TestCase):
    def test_missing_file_returns_surface(self):
        avatars.clear_cache()
        with tempfile.TemporaryDirectory() as empty:
            for name in avatars.NAMES + ('desconocido',):
                img = avatars.load(name, 128, folder=empty)
                self.assertIsInstance(img, pg.Surface)
                self.assertEqual(img.get_size(), (128, 128))
            c = avatars.load('illapa', 128, folder=empty).get_at((30, 64))
            self.assertEqual(tuple(c)[:3], palette.ILLAPA)                    # color del personaje
            self.assertEqual(avatars.load('illapa', 128, folder=empty).get_at((0, 0)).a, 0)

    def test_nothing_loaded_on_import(self):
        import importlib
        importlib.reload(avatars)
        self.assertEqual(avatars._cache, {})


class TestPrologueWithAvatars(unittest.TestCase):
    def make(self):
        r = Renderer(pg.display.get_surface())
        r.clock = lambda: 1.0
        g = Game()
        g.state = 'menu'
        return r, g

    def test_prologue_draws_each_panel_with_avatar(self):
        avatars.clear_cache()
        random.seed(3)
        state = random.getstate()
        r, g = self.make()
        p = Prologue()
        for i, panel in enumerate(PANELS):
            if i:
                p.press()                                   # texto ya completo: pasa de panel
            self.assertEqual(p.index, i)
            p.press()                                       # completa el texto del panel
            r.draw(g, 60., prologue=p)
            x, y = AVATAR_POS
            want = avatars.load(panel.voice.lower(), AVATAR_SIZE)
            got = r.window.subsurface((x, y, AVATAR_SIZE, AVATAR_SIZE))
            cx, cy = AVATAR_SIZE // 2, AVATAR_SIZE // 2
            self.assertEqual(tuple(got.get_at((cx, cy)))[:3], tuple(want.get_at((cx, cy)))[:3], panel.voice)
        self.assertEqual(random.getstate(), state)

    def test_avatar_does_not_cover_text_or_voices(self):
        box = PrologueView.avatar_rect()
        self.assertTrue(pg.Rect(0, 0, W, H).contains(box))
        for panel in PANELS:
            font = pg.font.SysFont('dejavusans', 26, bold=True)     # igual que Renderer.text (26 >= 24)
            w, h = font.size('«' + panel.text + '»')
            text = pg.Rect(0, 0, w, h)
            text.center = (480, 460)
            # 40 px de margen por lado: cubre fuentes más anchas que la de este equipo
            self.assertFalse(box.colliderect(text.inflate(80, 0)), panel.text)
        from sankai.ui.prologue_view import VOICE_X, VOICE_Y
        self.assertLess(box.right, VOICE_X[0] - 30)
        self.assertGreater(box.top, VOICE_Y)


if __name__ == '__main__':
    unittest.main()
