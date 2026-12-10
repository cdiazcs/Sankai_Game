"""Pantallas de victoria y derrota. Las funciones de texto son puras (solo leen g)."""
from math import sin
import pygame as pg

from ..model import LIMIT
from ..graphics import palette
from ..graphics.spirit import mix

DEFEAT_HP = 'LA SOMBRA DEL OLVIDO PREVALECE: te quedaste sin fuerzas'
DEFEAT_TIME = 'SE ACABÓ EL TIEMPO'
VICTORY = 'EL EQUILIBRIO HA REGRESADO'
BLINK_SPEED = 3.        # rad/s
TEXT = (235, 230, 211)
DIM = (90, 84, 70)


def defeat_cause(g):
    """Causa de la derrota a partir de g.hp (sin vida) o, si no, del tiempo."""
    return DEFEAT_HP if g.hp <= 0 else DEFEAT_TIME


def headline(g):
    """(titular, detalle) para la pantalla final."""
    if g.state == 'win':
        return VICTORY, ''
    title, _, detail = defeat_cause(g).partition(': ')
    return title, detail


def mm_ss(seconds):
    s = max(0, int(seconds))
    return f'{s // 60:02d}:{s % 60:02d}'


def final_time(g):
    return mm_ss(min(g.elapsed, LIMIT))


def stats(g):
    return [('SELLOS', f'{g.seals}/3'), ('PUNTUACIÓN', str(g.score)), ('TIEMPO', final_time(g))]


def blink(now):
    """0..1 suave para el aviso de ENTER."""
    return (sin(now * BLINK_SPEED) + 1) / 2


def draw(r, g, now):
    """Dibuja la composición final sobre la capa oscura que ya pone render.py."""
    title, detail = headline(g)
    color = palette.HUD_GOLD if g.state == 'win' else palette.SOMBRA_RAGE
    r.text(title, 480, 232, 30, color, True)
    if detail:
        r.text(detail, 480, 268, 20, TEXT, True)

    for i, (label, value) in enumerate(stats(g)):
        cx = 480 + (i - 1) * 200
        rect = pg.Rect(cx - 85, 305, 170, 92)
        pg.draw.rect(r.s, (24, 26, 38), rect, border_radius=8)
        pg.draw.rect(r.s, mix(DIM, color, .6), rect, 1, border_radius=8)
        r.text(label, cx, 328, 15, (170, 164, 150), True)
        r.text(value, cx, 366, 32, TEXT, True)

    r.text('ENTER para jugar de nuevo', 480, 470, 25, mix(DIM, palette.HUD_GOLD, .35 + .65 * blink(now)), True)
