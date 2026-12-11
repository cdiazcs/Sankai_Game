"""Sprites de pixel art en el mundo: Sayri, el eco de Killa y los jefes. Solo lee g.

El escalado es siempre por vecino más cercano (pg.transform.scale) para que los
píxeles se vean nítidos. La animación de anim.py (respiración, rebote al correr,
estiramiento al atacar) se aplica sobre el cuadro elegido.
"""
import pygame as pg

from . import anim, pixel_sprites as ps

SAYRI_SCALE = 2            # 16x24 -> 32x48 px en el lienzo de 960x600
BOSS_SCALE = {1: 4, 2: 4, 3: 4}   # Illapa y Nina 64x96 (área de impacto: radio 50); la Sombra 128x128
FOOT_DY = 17               # los pies quedan 17 px bajo (x, y), igual que el dibujo anterior
WALK_FPS = 8.              # 4 cuadros -> 2 ciclos de paso por segundo
IDLE_FPS = 2.
BOSS_FPS = 3.
CAST_TIME = .3             # s que el jefe 1 muestra el cuadro de ataque tras disparar
BOSS_RESET = {1: (1.5, 1.0)}   # model.py: attack_timer del jefe 1 en fase 1 y 2
ECHO_ALPHA = 150
SCALE_STEP = .05
MAX_CACHED = 96


def available():
    """True si están todos los sprites; si no, render.py usa el dibujo anterior."""
    return all(n in ps.SPRITES for n in ('sayri', 'killa', 'illapa', 'nina', 'sombra'))


def sayri_frame(state, t, cool4, history):
    """(animación, índice) de Sayri según el estado del modelo."""
    if state == 'attack' and cool4 > 0:
        return 'attack', 0
    if state == 'dash':
        return 'dash', 0
    if anim.is_moving(history):
        return 'walk', int(t * WALK_FPS) % 4
    return 'idle', int(t * IDLE_FPS) % 2


def boss_frame(level, phase, attack_timer, t):
    """(animación, índice) del jefe. El 2 dispara sin pausa: alterna quieto y ataque."""
    if level == 1:
        reset = BOSS_RESET[1][0 if phase == 1 else 1]
        return ('cast', 0) if attack_timer > reset - CAST_TIME else ('idle', int(t * BOSS_FPS) % 2)
    if level == 2:
        return ('cast', 0) if int(t * 4) % 2 else ('idle', 0)
    return 'idle', int(t * BOSS_FPS) % 2


BOSS_SPRITE = {1: 'illapa', 2: 'nina', 3: 'sombra'}


class PixelView:
    """Dibuja los sprites de pixel art con una caché acotada de versiones escaladas."""
    def __init__(self, limit=MAX_CACHED):
        self.limit = limit
        self._cache = {}
        self._shadows = {}

    def image(self, grid, scale, rage=False, flip=False, sx=1., sy=1.):
        qx = anim.quantize_scale(anim.clamp_scale(sx), SCALE_STEP)
        qy = anim.quantize_scale(anim.clamp_scale(sy), SCALE_STEP)
        key = (id(grid), scale, rage, flip, qx, qy)
        img = self._cache.get(key)
        if img is None:
            img = ps.surface(grid, scale, rage)
            if flip:
                img = pg.transform.flip(img, True, False)
            if qx != 1. or qy != 1.:
                w, h = img.get_size()
                img = pg.transform.scale(img, (max(1, round(w * qx)), max(1, round(h * qy))))
            self._cache[key] = img
            while len(self._cache) > self.limit:
                del self._cache[next(iter(self._cache))]
        return img

    def _blit(self, s, img, rect, alpha):
        if alpha >= 255:
            s.blit(img, rect)
        else:
            img.set_alpha(alpha)
            s.blit(img, rect)
            img.set_alpha(255)

    def _shadow(self, s, x, foot_y, w):
        sh = self._shadows.get(w)
        if sh is None:
            sh = pg.Surface((w, w // 3), pg.SRCALPHA)
            pg.draw.ellipse(sh, (0, 0, 0, 80), sh.get_rect())
            self._shadows[w] = sh
        s.blit(sh, sh.get_rect(center=(int(x), int(foot_y))))

    def figure(self, s, grid, x, y, scale=SAYRI_SCALE, flip=False, sx=1., sy=1., alpha=255, shadow=True):
        """Dibuja un personaje con los pies en (x, y + FOOT_DY). Devuelve su rect."""
        img = self.image(grid, scale, flip=flip, sx=sx, sy=sy)
        foot = y + FOOT_DY
        if shadow:
            self._shadow(s, x, foot, 16 * scale + 8)
        rect = img.get_rect(midbottom=(int(x), int(foot)))
        self._blit(s, img, rect, alpha)
        return rect

    def draw_sayri(self, s, g):
        flip = g.facing[0] < 0
        if g.player_state == 'dash':
            dash = ps.SAYRI['dash'][0]
            for (hx, hy), a in anim.dash_trail(g.history):
                self.figure(s, dash, hx, hy, flip=flip, alpha=a, shadow=False)
        name, i = sayri_frame(g.player_state, g.stage_time, g.cool[4], g.history)
        sx, sy, dx, dy = anim.pose(g.player_state, g.stage_time, g.cool[4], g.facing, g.history)
        if g.inv <= 0 or int(g.inv * 12) % 2 == 0:
            return self.figure(s, ps.SAYRI[name][i], g.x + dx, g.y + dy, flip=flip, sx=sx, sy=sy)

    def draw_echo(self, s, x, y, t):
        """Eco de Killa (técnica R): su sprite, semitransparente."""
        grid = ps.KILLA['idle'][int(t * IDLE_FPS) % 2]
        return self.figure(s, grid, x, y, alpha=ECHO_ALPHA)

    def draw_boss(self, s, b, t, rage_mix=0.):
        """Jefe centrado en (b.x, b.y). En el nivel 3, rage_mix (0..1) funde hacia la paleta de rabia."""
        name, i = boss_frame(b.level, getattr(b, 'phase', 1), getattr(b, 'attack_timer', 0.), t)
        grid = ps.SPRITES[BOSS_SPRITE[b.level]][name][i]
        scale = BOSS_SCALE[b.level]
        center = (int(b.x), int(b.y + 3 * (t * 3 % 2 > 1)))   # leve flotación de 3 px
        if b.level == 3 and rage_mix > 0:
            k = min(1., rage_mix)
            if k < 1:
                img = self.image(grid, scale)
                self._blit(s, img, img.get_rect(center=center), round(255 * (1 - k)))
            img = self.image(grid, scale, rage=True)
            self._blit(s, img, img.get_rect(center=center), round(255 * k))
            return img.get_rect(center=center)
        img = self.image(grid, scale)
        rect = img.get_rect(center=center)
        s.blit(img, rect)
        return rect
