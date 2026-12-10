"""Dibujo de la transformación del Retorno de los Apus (técnica F)."""
from math import tau, cos, sin
import pygame as pg

from ..geometry import transform
from . import palette, spirit

PLAY_TOP = 98            # debajo de la banda superior del HUD (render.py)
PLAY_BOTTOM_MARGIN = 37  # franja inferior de controles (render.py)


class SpiritView:
    def __init__(self, size):
        self.w, self.h = size
        self.tint = pg.Surface(size)
        self.symbol = spirit.chacana()
        self.top = PLAY_TOP
        self.bottom = self.h - PLAY_BOTTOM_MARGIN
        self.strips = spirit.strip_count(self.bottom - self.top)
        self.last_strips = 0   # franjas usadas en el último cuadro (para el humo / F1)

    def draw_world(self, surface, g):
        """Tinte, círculo, onda y chacanas. Llamar solo si g.domain > 0."""
        d = g.domain
        env = spirit.envelope(d)
        p = spirit.progress(d)
        t = spirit.since(d)
        x, y = g.x, g.y

        a = spirit.tint_intensity(d)
        if a > 0:
            self.tint.fill(spirit.mix(palette.LEVEL_BG[g.level], palette.SPIRIT_VIOLET, env))
            self.tint.set_alpha(int(255 * a))
            surface.blit(self.tint, (0, 0))

        r = spirit.symbol_radius(p)
        pg.draw.circle(surface, palette.SPIRIT_GOLD, (int(x), int(y)), int(r), 2)

        if t < spirit.WAVE_TIME:
            wp = spirit.wave_progress(d)
            wr = int(spirit.wave_radius(wp))
            if wr >= 2:
                pg.draw.circle(surface, spirit.mix(palette.SPIRIT_WHITE, palette.SPIRIT_GOLD, wp),
                               (int(x), int(y)), wr, max(1, int(7 * (1 - wp))))

        fill = spirit.mix(palette.SPIRIT_VIOLET, palette.SPIRIT_GOLD, .35)
        for i in range(spirit.SYMBOL_COUNT):
            orbit = t * .9 + i * tau / spirit.SYMBOL_COUNT
            cx, cy = x + cos(orbit) * r, y + sin(orbit) * r
            pts = transform(self.symbol, cx, cy, -t * 1.6 + i)
            pg.draw.polygon(surface, fill, pts)
            pg.draw.polygon(surface, palette.SPIRIT_GOLD, pts, 2)
            hole = max(2, int(spirit.SYMBOL_SIZE * spirit.SYMBOL_HOLE))
            pg.draw.circle(surface, palette.SPIRIT_VIOLET, (int(cx), int(cy)), hole)
            pg.draw.circle(surface, palette.SPIRIT_GOLD, (int(cx), int(cy)), hole, 2)

    def blit(self, screen, canvas, g, offset):
        """Copia canvas a screen con el temblor y, si F está activa, distorsión por franjas."""
        ox, oy = offset
        screen.blit(canvas, offset)
        amp = spirit.distortion_amplitude(g.domain) if g.domain > 0 else 0.
        if amp < .5:
            self.last_strips = 0
            return
        offs = spirit.strip_offsets(spirit.since(g.domain), self.strips, amp)
        sh = spirit.STRIP_HEIGHT
        for i, dx in enumerate(offs):
            y = self.top + i * sh
            screen.blit(canvas, (ox + round(dx), oy + y), (0, y, self.w, min(sh, self.bottom - y)))
        self.last_strips = len(offs)
