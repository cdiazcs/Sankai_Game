"""Sprites cacheados y dibujo de efectos (partículas, destello)."""
import math
import pygame as pg

from . import palette, anim

OUTLINE_PX = 2
PAD = OUTLINE_PX
PERSON_SIZE = (68 + 2 * PAD, 76 + 2 * PAD)
PERSON_ANCHOR = (34 + PAD, 44 + PAD)   # punto (x, y) del personaje dentro del sprite


def _person_body(c):
    """Mismo dibujo que tenía Renderer.person(), opaco y desplazado PAD px."""
    s = pg.Surface(PERSON_SIZE, pg.SRCALPHA)
    o = PAD
    pg.draw.polygon(s, (*c, 255), [(34+o, 21+o), (13+o, 47+o), (23+o, 61+o), (45+o, 61+o), (55+o, 47+o)])
    pg.draw.polygon(s, (240, 194, 92, 255), [(20+o, 45+o), (34+o, 36+o), (48+o, 45+o), (34+o, 53+o)], 3)
    pg.draw.circle(s, (207, 154, 111, 255), (34+o, 17+o), 12)
    pg.draw.arc(s, (34, 26, 34, 255), (22+o, 3+o, 24, 26), 0, math.pi, 8)
    pg.draw.rect(s, (235, 186, 71, 255), (22+o, 14+o, 24, 4))
    pg.draw.line(s, (250, 231, 167, 255), (48+o, 36+o), (58+o, 12+o), 4)
    return s


def build_person(c, ghost=False):
    body = _person_body(c)
    silhouette = pg.mask.from_surface(body, 1).to_surface(
        setcolor=(*palette.OUTLINE, 255), unsetcolor=(0, 0, 0, 0))
    figure = pg.Surface(PERSON_SIZE, pg.SRCALPHA)
    for dx in (-OUTLINE_PX, 0, OUTLINE_PX):
        for dy in (-OUTLINE_PX, 0, OUTLINE_PX):
            if dx or dy:
                figure.blit(silhouette, (dx, dy))
    figure.blit(body, (0, 0))
    if ghost:
        figure.fill((255, 255, 255, 115), special_flags=pg.BLEND_RGBA_MULT)

    sprite = pg.Surface(PERSON_SIZE, pg.SRCALPHA)
    pg.draw.ellipse(sprite, (0, 0, 0, 80), (12 + PAD, 54 + PAD, 44, 13))   # sombra en el suelo
    sprite.blit(figure, (0, 0))
    return sprite


FOOT_Y = 61 + PAD          # base del cuerpo: pivote de la escala (los pies no se mueven)
SCALE_STEP = .01           # 1 % ≈ 0.8 px en 80 px de alto: la respiración (±3 %) no salta
MAX_SCALED = 96            # máximo de sprites escalados en caché


class PersonCache:
    """Sprites de personaje por (color, fantasma) y versiones escaladas con tamaño acotado.

    Las escalas se limitan a [SCALE_MIN, SCALE_MAX] y se cuantizan, así que hay un
    número finito de claves; además, al superar MAX_SCALED se descartan las más antiguas.
    """

    def __init__(self, step=SCALE_STEP, limit=MAX_SCALED):
        self.step = step
        self.limit = limit
        self.base = {}
        self.scaled = {}

    def __len__(self):
        return len(self.base) + len(self.scaled)

    def _base(self, c, ghost):
        key = (tuple(c), ghost)
        if key not in self.base:
            self.base[key] = build_person(c, ghost)
        return self.base[key]

    def get(self, c, ghost=False, sx=1., sy=1.):
        """Devuelve (sprite, qsx, qsy) con la escala realmente usada."""
        qx = anim.quantize_scale(anim.clamp_scale(sx), self.step)
        qy = anim.quantize_scale(anim.clamp_scale(sy), self.step)
        base = self._base(c, ghost)
        if qx == 1. and qy == 1.:
            return base, 1., 1.
        key = (tuple(c), ghost, qx, qy)
        sprite = self.scaled.get(key)
        if sprite is None:
            w, h = base.get_size()
            sprite = pg.transform.smoothscale(base, (max(1, round(w * qx)), max(1, round(h * qy))))
            self.scaled[key] = sprite
            while len(self.scaled) > self.limit:
                del self.scaled[next(iter(self.scaled))]   # la más antigua
        return sprite, qx, qy


def person_topleft(x, y, sx, sy):
    """Esquina del sprite escalado para que (x, y) y los pies queden en su sitio."""
    ax, ay = PERSON_ANCHOR
    return int(x - ax * sx), int(y + (FOOT_Y - ay) - FOOT_Y * sy)


class FXView:
    """Dibuja el estado de sankai.graphics.fx.FX. Reutiliza sus Surfaces."""

    def __init__(self, size):
        self.layer = pg.Surface(size, pg.SRCALPHA)
        self.red = pg.Surface(size)
        self.red.fill((200, 20, 30))
        self.white = pg.Surface(size)
        self.white.fill(palette.SPIRIT_WHITE)

    def particles(self, surface, system):
        if not len(system):
            return
        self.layer.fill((0, 0, 0, 0))
        for p in system:
            pg.draw.circle(self.layer, (*p.color, p.alpha), (int(p.x), int(p.y)), max(1, int(p.size)))
        surface.blit(self.layer, (0, 0))

    def flash(self, surface, alpha, white=False):
        if alpha <= 0:
            return
        layer = self.white if white else self.red
        layer.set_alpha(alpha)
        surface.blit(layer, (0, 0))
