import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import subprocess
import sys
import unittest
from unittest import mock

import pygame as pg

from sankai.model import Game, W, H
from sankai.graphics import pixel_sprites as ps, pixel_view as pv
from sankai.ui import hud

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAMES = {    # cuadros pedidos por animación
    'sayri': {'idle': 2, 'walk': 4, 'attack': 1, 'dash': 1},
    'nina': {'idle': 2, 'cast': 1},
    'illapa': {'idle': 2, 'cast': 1},
    'killa': {'idle': 2},
    'sombra': {'idle': 2},
}


def setUpModule():
    pg.init()
    pg.display.set_mode((W, H))
    hud.reset_fonts()     # otras pruebas cierran pygame: sus Font cacheadas ya no valen


def tearDownModule():
    pg.quit()


def colors_of(surf):
    w, h = surf.get_size()
    return {tuple(surf.get_at((x, y))) for x in range(w) for y in range(h)}


def play_game(level):
    g = Game()
    g.reset()
    g.enter(level)
    return g


class TestGrids(unittest.TestCase):
    def test_rectangular_and_in_palette(self):
        for name, anims in ps.SPRITES.items():
            for anim_name, frames in anims.items():
                for i, grid in enumerate(frames):
                    with self.subTest(sprite=name, anim=anim_name, frame=i):
                        self.assertEqual(len({len(r) for r in grid}), 1)
                        self.assertLessEqual({c for r in grid for c in r}, set(ps.CHARS) | {'.'})

    def test_dimensions_and_frame_counts(self):
        expected = {'sayri': (16, 24), 'nina': (16, 24), 'illapa': (16, 24), 'killa': (16, 24),
                    'sombra': (32, 32)}
        self.assertEqual(ps.SIZES, expected)
        for name, (w, h) in expected.items():
            self.assertEqual({a: len(f) for a, f in ps.SPRITES[name].items()}, FRAMES[name])
            for frames in ps.SPRITES[name].values():
                for grid in frames:
                    self.assertEqual((len(grid[0]), len(grid)), (w, h), name)

    def test_frames_of_an_animation_differ(self):
        for name, anims in ps.SPRITES.items():
            for anim_name, frames in anims.items():
                self.assertEqual(len({tuple(f) for f in frames}), len(frames), (name, anim_name))

    def test_nearest_neighbor_keeps_palette_colors(self):
        allowed = {(*c, 255) for c in ps.CHARS.values()}
        img = ps.surface(ps.SAYRI['idle'][0], 4)
        self.assertEqual(img.get_size(), (64, 96))
        opaque = {c for c in colors_of(img) if c[3] > 0}
        self.assertLessEqual(opaque, allowed)    # sin colores intermedios de suavizado

    def test_nothing_loaded_on_import(self):
        code = ('import sys; from sankai.graphics import pixel_sprites as ps, pixel_view; '
                'print(len(ps._cache), "pygame" in sys.modules)')
        env = dict(os.environ, PYGAME_HIDE_SUPPORT_PROMPT='1')
        out = subprocess.run([sys.executable, '-c', code], cwd=ROOT, capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.split()[0], '0')


class TestSayriFrames(unittest.TestCase):
    still = [(150., 310.), (150., 310.)]

    def test_idle_alternates_two_frames(self):
        seen = [pv.sayri_frame('idle', t / 10, 0., self.still) for t in range(10)]
        self.assertEqual({s for s in seen}, {('idle', 0), ('idle', 1)})
        self.assertEqual(pv.sayri_frame('idle', .2, 0., self.still), pv.sayri_frame('idle', .2, 0., self.still))

    def test_walk_cycles_four_frames(self):
        moving = [(146., 310.), (150., 310.)]
        seen = {pv.sayri_frame('run', t / 40, 0., moving) for t in range(40)}
        self.assertEqual(seen, {('walk', i) for i in range(4)})

    def test_attack_and_dash(self):
        self.assertEqual(pv.sayri_frame('attack', 1., .3, self.still), ('attack', 0))
        self.assertEqual(pv.sayri_frame('dash', 1., 0., self.still), ('dash', 0))
        # cooldown terminado: el modelo deja "attack"; vuelve a quieto
        self.assertEqual(pv.sayri_frame('attack', 0., 0., self.still)[0], 'idle')

    def test_drawn_image_changes_when_walking_and_attacking(self):
        view = pv.PixelView()

        def drawn(state, cool4, history):
            g = play_game(0)
            g.player_state, g.cool[4], g.history = state, cool4, type(g.history)(history)
            s = pg.Surface((W, H), pg.SRCALPHA)
            view.draw_sayri(s, g)
            return pg.image.tobytes(s, 'RGBA')

        idle = drawn('idle', 0., self.still)
        self.assertNotEqual(idle, drawn('run', 0., [(146., 310.), (150., 310.)]))
        self.assertNotEqual(idle, drawn('attack', .3, self.still))


class TestBoss(unittest.TestCase):
    def test_sombra_changes_color_in_rage(self):
        grid = ps.SOMBRA['idle'][0]
        normal, rage = colors_of(ps.surface(grid)), colors_of(ps.surface(grid, rage=True))
        self.assertIn((*ps.CHARS['X'], 255), normal)
        self.assertNotIn((*ps.CHARS['X'], 255), rage)
        self.assertIn((*ps.RAGE['X'], 255), rage)
        self.assertIn((*ps.RAGE['V'], 255), rage)

    def test_boss_frames(self):
        self.assertEqual(pv.boss_frame(1, 1, 1.4, 0.), ('cast', 0))      # recién disparó
        self.assertEqual(pv.boss_frame(1, 1, .5, 0.)[0], 'idle')
        self.assertEqual({pv.boss_frame(2, 1, .1, t / 8)[0] for t in range(8)}, {'idle', 'cast'})
        self.assertEqual(pv.boss_frame(3, 2, 1., 0.)[0], 'idle')

    def test_boss_sprite_size(self):
        view = pv.PixelView()
        for level, size in ((1, (64, 96)), (2, (64, 96)), (3, (128, 128))):
            g = play_game(level)
            rect = view.draw_boss(pg.Surface((W, H), pg.SRCALPHA), g.boss, 0.)
            self.assertEqual(rect.size, size, level)


class TestRenderer(unittest.TestCase):
    def renderer(self):
        from sankai.render import Renderer
        return Renderer(pg.display.get_surface())

    def test_world_draws_in_every_level_without_global_random(self):
        r = self.renderer()
        self.assertIsNotNone(r.pixel)
        for level in range(4):
            g = play_game(level)
            g.echo, g.echo_age = [(300., 260.)] * 5, 0.
            for state, cool4 in (('idle', 0.), ('attack', .3), ('dash', 0.)):
                g.player_state, g.cool[4] = state, cool4
                before = random.getstate()
                r.draw(g, 60)
                self.assertEqual(random.getstate(), before, (level, state))
        g = play_game(3)
        g.boss.phase, r.fx.boss_mix = 2, (lambda b: .5)    # mitad de la transición a la rabia
        r.draw(g, 60)

    def test_without_sprites_falls_back_to_old_drawing(self):
        with mock.patch.object(ps, 'SPRITES', {}):
            r = self.renderer()
        self.assertIsNone(r.pixel)
        g = play_game(3)
        g.echo, g.echo_age = [(300., 260.)] * 5, 0.
        with mock.patch.object(r, 'person', wraps=r.person) as person:
            r.draw(g, 60)
        self.assertGreaterEqual(person.call_count, 2)    # eco de Killa y Sayri

    def test_sprites_replace_old_person_drawing(self):
        r = self.renderer()
        g = play_game(1)
        g.echo, g.echo_age = [(300., 260.)] * 5, 0.
        with mock.patch.object(r, 'person') as person:
            r.draw(g, 60)
        person.assert_not_called()


if __name__ == '__main__':
    unittest.main()
