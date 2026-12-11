import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import tempfile
import unittest
from unittest import mock

import pygame as pg

from sankai.model import Game, W, H, GOALS
from sankai.graphics import palette
from sankai.ui import avatars, hud

SCREEN = pg.Rect(0, 0, W, H)


def setUpModule():
    pg.init()
    pg.display.set_mode((W, H))
    hud.reset_fonts()     # otras pruebas cierran pygame: sus Font cacheadas ya no valen (Fase 7)


def tearDownModule():
    pg.quit()


def clear_caches():
    avatars.clear_cache()
    hud._shaded.clear()
    hud._seal_icons.clear()


def text_rect(text, x, y, size, center=False):
    """Rectángulo del texto tal como lo dibuja Renderer.text (dejavusans, negrita si size >= 24)."""
    w, h = pg.font.SysFont('dejavusans', size, bold=size >= 24).size(text)
    r = pg.Rect(x, y, w, h)
    if center:
        r.center = (x, y)
    return r


# Posiciones del HUD superior con el cambio propuesto en render.py (todo 46 px a la derecha)
def top_hud_rects(g):
    rects = {
        'meta': max((text_rect(t, 66, 48, 17) for t in GOALS), key=lambda r: r.right),
        'vida': text_rect('VIDA', 66, 75, 16),
        'corazones': pg.Rect(116, 78, 25 * (g.max_hp - 1) + 20, 12),
        'energia': text_rect('ENERGIA', 266, 75, 16),
        'barra_energia': pg.Rect(336, 78, 150, 12),
        'puntos': text_rect('PUNTOS 99999', 790, 75, 16),
        'titulo': max((text_rect('SANKAI  /  ' + n, 20, 10, 26) for n in
                       ('El santuario olvidado', 'La tormenta de Illapa', 'El retorno de los Apus',
                        'La Sombra del Olvido')), key=lambda r: r.right),
    }
    return rects


def play_game(level=0):
    g = Game()
    g.state = 'play'
    g.enter(level)
    return g


class TestSkillAvatars(unittest.TestCase):
    def test_inside_screen_above_cards_and_separate(self):
        rects = [hud.skill_avatar_rect(k) for k in range(4)]
        for k, r in enumerate(rects):
            self.assertTrue(SCREEN.contains(r), k)
            self.assertEqual(r.size, (40, 40))
            self.assertLessEqual(r.bottom, hud.BAR_Y)                 # no tapa letra ni nombre
            for other in rects[k + 1:]:
                self.assertFalse(r.colliderect(other))
        self.assertTrue(hud.SKILL_AREA.contains(rects[0].union(hud.BAR_RECT)))

    def test_avatar_dims_with_cooldown_and_lock(self):
        clear_caches()
        g = play_game(3)
        g.shield = {0, 1, 2}
        g.cool = [0., 0.5, 0., 0., 0., 0.]
        self.assertEqual(hud.skill_avatar_state(0, g), 'ready')
        self.assertEqual(hud.skill_avatar_state(1, g), 'cooldown')
        g0 = play_game(0)
        self.assertEqual(hud.skill_avatar_state(2, g0), 'locked')      # Killa aún no en nivel 0

        def brightness(g, k):
            surf = pg.Surface((W, H))
            g.x, g.y = 100, 100                                         # jugador lejos de la barra
            hud.draw_skill_bar(surf, g)
            r = hud.skill_avatar_rect(k)
            px = [surf.get_at((x, y)) for x in range(r.left + 8, r.right - 8, 3)
                  for y in range(r.top + 8, r.bottom - 8, 3)]
            return sum(sum(c[:3]) for c in px)

        ready = brightness(g, 0)
        g.cool = [0.5, 0., 0., 0., 0., 0.]
        cooling = brightness(g, 0)
        self.assertLess(cooling, ready * .7)

    def test_skill_letters_and_names_still_drawn(self):
        surf = pg.Surface((W, H))
        g = play_game(3)
        g.x, g.y = 100, 100
        hud.draw_skill_bar(surf, g)
        for k in range(4):
            x = hud.BAR_X + k * (hud.CARD_W + hud.CARD_GAP)
            name = pg.Rect(x + 4, hud.BAR_Y + hud.CARD_H - 16, hud.CARD_W - 8, 14)
            # > 200: también vale el gris de una tarjeta bloqueada (90, 90, 96); el fondo suma ~80
            self.assertTrue(any(sum(surf.get_at((px, py))[:3]) > 200
                                for px in range(name.left, name.right) for py in range(name.top, name.bottom)), k)


class TestTopHud(unittest.TestCase):
    def test_portrait_and_seals_inside_and_not_covering_text(self):
        g = play_game()
        rects = top_hud_rects(g)
        portrait = hud.PORTRAIT_RECT.inflate(4, 4)
        seals = [hud.seal_rect(i) for i in range(3)] + [hud.seal_count_rect(3)]
        for r in [portrait] + seals:
            self.assertTrue(SCREEN.contains(r))
            self.assertLessEqual(r.bottom, 98)                          # dentro de la franja del HUD
            for name, t in rects.items():
                self.assertFalse(r.colliderect(t), name)
        for a in range(3):
            for b in range(a + 1, 4):
                self.assertFalse(seals[a].colliderect(seals[b]))

    def test_seal_icons_change_when_collected(self):
        clear_caches()
        surf = pg.Surface((W, H))
        for seals in range(4):
            surf.fill((0, 0, 0))
            hud.draw_seals(surf, seals)
            for i in range(3):
                cx, cy = hud.SEAL_CENTERS[i]
                ring = tuple(surf.get_at((cx + hud.SEAL_R - 1, cy)))[:3]
                want = hud.SEAL_COLORS[i] if i < seals else hud.SEAL_OFF
                self.assertEqual(ring, want, (seals, i))

    def test_portrait_has_gold_frame(self):
        surf = pg.Surface((W, H))
        hud.draw_portrait(surf)
        f = hud.PORTRAIT_RECT.inflate(4, 4)
        self.assertEqual(tuple(surf.get_at((f.centerx, f.top)))[:3], palette.HUD_GOLD)


class TestBossBadge(unittest.TestCase):
    def test_badge_left_of_label_and_bar(self):
        for level, label in ((1, 'JEFE: 20/20'), (2, 'JEFE: 25/25'), (3, 'LA SOMBRA DEL OLVIDO: 40/40')):
            lr = text_rect(label, 480, 112, 18, center=True)
            badge = hud.boss_badge_rect(lr).inflate(8, 8)               # incluye marco y destello
            bar = pg.Rect(hud.BOSS_BAR_X, 125, 200, 10)
            self.assertTrue(SCREEN.contains(badge), level)
            self.assertFalse(badge.colliderect(lr), level)
            self.assertFalse(badge.colliderect(bar), level)
            self.assertGreaterEqual(badge.top, 98)                      # debajo del HUD superior

    def test_flash_is_short(self):
        self.assertEqual(hud.badge_flash(None), 0.)
        self.assertEqual(hud.badge_flash(0.), 1.)
        self.assertGreater(hud.badge_flash(.1), 0.)
        self.assertEqual(hud.badge_flash(hud.BOSS_FLASH), 0.)
        self.assertEqual(hud.badge_flash(5.), 0.)

    def test_flash_changes_badge(self):
        lr = text_rect('LA SOMBRA DEL OLVIDO: 40/40', 480, 112, 18, center=True)
        shots = []
        for flash in (0., 1.):
            surf = pg.Surface((W, H))
            hud.draw_boss_badge(surf, 3, lr, flash)
            shots.append(pg.image.tobytes(surf.subsurface(hud.boss_badge_rect(lr)), 'RGB'))
        self.assertNotEqual(shots[0], shots[1])


class TestFallback(unittest.TestCase):
    def test_without_png_hud_draws_with_placeholder(self):
        clear_caches()
        random.seed(11)
        state = random.getstate()
        with tempfile.TemporaryDirectory() as empty:
            real = avatars.load
            with mock.patch.object(avatars, 'load', lambda n, s=128, folder=None: real(n, s, folder=empty)):
                surf = pg.Surface((W, H))
                g = play_game(3)
                g.x, g.y = 100, 100
                hud.draw_skill_bar(surf, g)
                hud.draw_portrait(surf)
                hud.draw_seals(surf, 2)
                hud.draw_boss_badge(surf, 3, text_rect('JEFE: 1/1', 480, 112, 18, center=True), .5)
                # respaldo: círculo del color de Nina en la tarjeta Q
                r = hud.skill_avatar_rect(0)
                self.assertEqual(tuple(surf.get_at((r.left + 8, r.centery)))[:3], palette.NINA)
        self.assertEqual(random.getstate(), state)
        clear_caches()


class TestInRenderer(unittest.TestCase):
    """HUD completo dibujado por Renderer (render.py con el cambio aplicado)."""

    def draw(self, level, seals, setup=None):
        from sankai.render import Renderer
        r = Renderer(pg.display.get_surface())
        r.clock = lambda: 1.0
        g = play_game(level)
        g.seals = seals
        for _ in range(3):
            g.update(1 / 60)
        g.x, g.y = 200, 380
        if setup:
            setup(r, g)
        state = random.getstate()          # g.update (modelo) sí usa random; el render no debe
        r.draw(g, 60.)
        self.assertEqual(random.getstate(), state)
        return r, g

    def test_all_levels_draw_and_seals_light_up(self):
        clear_caches()
        for level in range(4):
            for seals in range(level, min(level + 1, 3) + 1):
                r, g = self.draw(level, seals)
                s = r.window
                for i in range(3):
                    cx, cy = hud.SEAL_CENTERS[i]
                    ring = tuple(s.get_at((cx + hud.SEAL_R - 1, cy)))[:3]
                    self.assertEqual(ring, hud.SEAL_COLORS[i] if i < seals else hud.SEAL_OFF, (level, seals, i))
                f = hud.PORTRAIT_RECT.inflate(4, 4)
                self.assertEqual(tuple(s.get_at((f.centerx, f.top)))[:3], palette.HUD_GOLD)

    def test_boss_badge_shows_each_boss_god(self):
        from sankai.render import Renderer
        for level, god in ((1, 'illapa'), (2, 'nina'), (3, 'sombra')):
            clear_caches()
            calls = []
            real = avatars.load

            def spy(name, size=128, folder=avatars.FOLDER):
                calls.append((name, size))
                return real(name, size, folder)
            with mock.patch.object(avatars, 'load', spy):
                self.draw(level, level)
            self.assertIn((god, hud.BOSS_AVATAR), calls, level)
            self.assertIn(('sayri', hud.PORTRAIT_RECT.w), calls)

    def test_phase_change_flashes_badge(self):
        def flash(r, g):
            r.fx.phase_t = 0.
        r, g = self.draw(3, 3, flash)
        r.fx.phase_t = 0.                     # draw() suma dt; se fija de nuevo para medir
        r.draw(g, 60.)
        badge_on = pg.image.tobytes(r.window.subsurface(self._badge(g)), 'RGB')
        r.fx.phase_t = 1.
        r.draw(g, 60.)
        badge_off = pg.image.tobytes(r.window.subsurface(self._badge(g)), 'RGB')
        self.assertNotEqual(badge_on, badge_off)

    def _badge(self, g):
        from sankai.graphics.boss_fx import boss_title
        label = f'{boss_title(g.level)}: {max(0, g.boss.hp)}/{g.boss.max_hp}'
        return hud.boss_badge_rect(text_rect(label, 480, 112, 18, center=True))

    def test_full_hud_without_png(self):
        clear_caches()
        with tempfile.TemporaryDirectory() as empty:
            real = avatars.load
            with mock.patch.object(avatars, 'load', lambda n, s=128, folder=None: real(n, s, folder=empty)):
                for level in range(4):
                    self.draw(level, min(level, 3))
        clear_caches()


if __name__ == '__main__':
    unittest.main()
