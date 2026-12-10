"""Dibujo de la legibilidad del jefe final: telegrafía de meteoros."""
import pygame as pg

from . import palette, boss_fx
from .spirit_view import PLAY_TOP

_KEY = (0, 0, 0)


class BossView:
    def __init__(self, size):
        self.w, self.h = size
        # Capa con colorkey: las columnas se pintan opacas y la capa entera recibe un solo alfa,
        # así dos columnas solapadas no se oscurecen más que una.
        self.layer = pg.Surface(size)
        self.layer.set_colorkey(_KEY)
        self.last_columns = 0   # columnas dibujadas en el último cuadro (humo / depuración)

    def telegraph(self, surface, g):
        """Columna translúcida de 36 px desde la zona de juego hasta g.y por cada meteoro."""
        cols = boss_fx.meteor_columns(g.shots, g.y)
        self.last_columns = len(cols)
        top, bottom = PLAY_TOP, int(g.y)
        if not cols or bottom <= top:
            return
        area = pg.Rect(0, top, self.w, bottom - top + 2)
        self.layer.fill(_KEY, area)
        width = boss_fx.TELEGRAPH_WIDTH
        for x, _ in cols:
            left = int(x) - width // 2
            pg.draw.rect(self.layer, palette.SOMBRA_RAGE, (left, top, width, bottom - top))
            pg.draw.rect(self.layer, palette.SPIRIT_WHITE, (left, bottom - 2, width, 4))  # marca a la altura del jugador
        self.layer.set_alpha(boss_fx.telegraph_alpha(g.stage_time))
        surface.blit(self.layer, area.topleft, area)
