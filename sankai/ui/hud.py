"""Dibujo del HUD de habilidades y de la guía hacia la meta."""
import math
import pygame as pg

from ..model import W, H
from ..graphics import palette
from . import guide

SKILL_KEYS = ('Q', 'E', 'R', 'F')
SKILL_NAMES = ('Nina', 'Illapa', 'Killa', 'Apus')
# F no tiene divinidad en COLORS: usa el dorado del HUD
SKILL_COLORS = (palette.NINA, palette.ILLAPA, palette.KILLA, palette.HUD_GOLD)

CARD_W, CARD_H, CARD_GAP = 58, 52, 10
BAR_W = CARD_W * 4 + CARD_GAP * 3
BAR_X = (W - BAR_W) // 2
BAR_Y = H - 37 - CARD_H - 6           # justo encima de la franja de controles
BAR_RECT = pg.Rect(BAR_X, BAR_Y, BAR_W, CARD_H)
FADED_ALPHA = 85                      # si el jugador pasa por detrás, la barra se aclara

GUIDE_COLOR = (245, 210, 110)

_fonts = {}


def reset_fonts():
    """Vacía la caché de fuentes. Tras pg.quit() + pg.init() las Font viejas quedan
    inválidas y renderizarlas provoca un access violation; Renderer llama a esto al crearse."""
    _fonts.clear()


def _font(size):
    if size not in _fonts:
        _fonts[size] = pg.font.SysFont('dejavusans', size, bold=True)
    return _fonts[size]


def _blit_text(surface, text, center, size, color):
    img = _font(size).render(text, True, color)
    surface.blit(img, img.get_rect(center=center))


def _dim(color, f=.35):
    return tuple(int(c * f) for c in color)


def draw_skill_bar(surface, g):
    layer = pg.Surface((BAR_W, CARD_H), pg.SRCALPHA)
    for k in range(4):
        x0 = k * (CARD_W + CARD_GAP)
        locked = guide.skill_locked(k, g.level, len(g.shield))
        frac = guide.cooldown_fraction(g.cool[k], guide.COOLDOWN_MAX[k])
        color = SKILL_COLORS[k]
        ready = not locked and frac <= 0

        bg = (22, 24, 34, 215) if not locked else (18, 18, 22, 190)
        pg.draw.rect(layer, bg, (x0, 0, CARD_W, CARD_H), border_radius=6)
        border = color if ready else (_dim(color) if locked else _dim(color, .6))
        pg.draw.rect(layer, border, (x0, 0, CARD_W, CARD_H), 2 if ready else 1, border_radius=6)

        cx, cy, r = x0 + CARD_W // 2, 21, 15
        if locked:
            pg.draw.circle(layer, (60, 60, 66), (cx, cy), r, 2)
            _blit_text(layer, SKILL_KEYS[k], (cx, cy), 15, (90, 90, 96))
        else:
            pg.draw.circle(layer, _dim(color, .3), (cx, cy), r, 3)
            if frac > 0:
                # Anillo que se vacía: el arco restante es la fracción de cooldown pendiente.
                # Dos pasadas con radios distintos para tapar los huecos de pg.draw.arc.
                start = math.pi / 2
                for rr in (r, r - 1):
                    pg.draw.arc(layer, color, (cx - rr, cy - rr, 2 * rr, 2 * rr),
                                start, start + frac * math.tau, 3)
            else:
                pg.draw.circle(layer, color, (cx, cy), r)   # lista: disco relleno
            _blit_text(layer, SKILL_KEYS[k], (cx, cy), 15, (24, 22, 30) if ready else (150, 148, 140))
        _blit_text(layer, SKILL_NAMES[k], (cx, CARD_H - 9), 11,
                   (90, 90, 96) if locked else (210, 205, 190))

    player = pg.Rect(int(g.x) - 34, int(g.y) - 44, 68, 76)  # misma caja que Renderer.person
    if player.colliderect(BAR_RECT):
        layer.set_alpha(FADED_ALPHA)
    surface.blit(layer, BAR_RECT.topleft)


def draw_goal_pulse(surface, g):
    if g.state != 'play':
        return
    tx, ty = g.target
    p = guide.pulse(g.stage_time)
    r = int(50 + 12 * p)
    layer = pg.Surface((r * 2 + 4, r * 2 + 4), pg.SRCALPHA)
    pg.draw.circle(layer, (*GUIDE_COLOR, int(70 + 130 * p)), (r + 2, r + 2), r, 3)
    surface.blit(layer, (int(tx) - r - 2, int(ty) - r - 2))


def draw_goal_arrow(surface, g):
    if g.state != 'play':
        return
    origin = (g.x, g.y)
    if not guide.should_show_arrow(origin, g.target):
        return
    start, tip, (dx, dy) = guide.arrow_segment(origin, g.target)
    pg.draw.line(surface, GUIDE_COLOR, start, tip, 4)
    px, py = -dy, dx
    head = [tip,
            (tip[0] - dx * 14 + px * 9, tip[1] - dy * 14 + py * 9),
            (tip[0] - dx * 14 - px * 9, tip[1] - dy * 14 - py * 9)]
    pg.draw.polygon(surface, GUIDE_COLOR, head)
