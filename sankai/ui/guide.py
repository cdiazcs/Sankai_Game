"""Lógica pura de la guía hacia la meta y de la barra de habilidades.

No importa pygame para poder probarse sin ventana.
"""
from math import sin

from ..geometry import norm, distance, clamp

ARROW_MIN_DISTANCE = 300.  # px: por debajo de esto la meta ya es evidente
ARROW_LENGTH = 60.         # px
ARROW_OFFSET = 34.         # px: la flecha empieza fuera del cuerpo del jugador

# Duraciones máximas de cooldown de Q, E, R, F.
# Copiadas de sankai/model.py, Game.cast(): self.cool[k] = [1.0, 1.0, 3., 20., .3][k]
COOLDOWN_MAX = (1.0, 1.0, 3.0, 20.0)


def direction_to(origin, target):
    """Vector unitario de origin hacia target ((0, 0) si coinciden)."""
    return norm(target[0] - origin[0], target[1] - origin[1])


def should_show_arrow(origin, target, threshold=ARROW_MIN_DISTANCE):
    """La flecha solo aparece si la meta está a más de `threshold` px."""
    return distance(origin, target) > threshold


def arrow_segment(origin, target, length=ARROW_LENGTH, offset=ARROW_OFFSET):
    """Puntos (inicio, punta) de la flecha y su dirección unitaria."""
    dx, dy = direction_to(origin, target)
    x, y = origin
    start = (x + dx * offset, y + dy * offset)
    tip = (x + dx * (offset + length), y + dy * (offset + length))
    return start, tip, (dx, dy)


def pulse(stage_time, speed=4.):
    """Fase del latido en [0, 1] a partir de sin(stage_time)."""
    return (sin(stage_time * speed) + 1) / 2


def cooldown_fraction(remaining, maximum):
    """Fracción de cooldown pendiente, limitada a [0, 1]. 1 = recién usada."""
    if maximum <= 0:
        return 0.
    return clamp(remaining / maximum, 0., 1.)


def skill_locked(k, level, shields):
    """Mismas condiciones de bloqueo que Game.cast() (sin contar energía ni cooldown)."""
    if k < 3:
        return k > level
    return level != 3 or shields < 3
