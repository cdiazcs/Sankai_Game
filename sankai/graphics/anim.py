"""Animación procedural de Sayri. Funciones puras, sin pygame."""
from math import sin, pi

BREATH_AMPLITUDE = .03
BREATH_SPEED = 4.          # rad/s
RUN_BOB_PX = 3.            # px
RUN_SPEED = 9.             # rad/s: |sin| da dos rebotes por ciclo, ~2.9 pasos/s
ATTACK_TIME = .4           # s: sankai/model.py, Game.cast(): self.cool[4] = 0.4
ATTACK_STRETCH = .25       # estiramiento máximo en la dirección del ataque
ATTACK_SQUASH = .12        # compresión en el eje perpendicular
ATTACK_LUNGE_PX = 6.       # avance máximo hacia facing
SCALE_MIN, SCALE_MAX = .5, 1.5
MOVE_EPS = .5              # px por paso para considerar que se mueve


def _clamp(x, a, b):
    return a if x < a else b if x > b else x


def breathe(t):
    """Escala vertical en reposo: 1 + 0.03*sin(4t), siempre en [0.97, 1.03]."""
    return 1. + BREATH_AMPLITUDE * sin(BREATH_SPEED * t)


def run_bob(t):
    """Desplazamiento vertical en px, en [-3, 0] (negativo = hacia arriba)."""
    return -RUN_BOB_PX * abs(sin(RUN_SPEED * t))


def attack_progress(cool4):
    """1 justo al atacar, 0 cuando termina el cooldown."""
    return _clamp(cool4 / ATTACK_TIME, 0., 1.)


def attack_stretch(progress):
    """Intensidad del estiramiento en [0, 1]: 0 al inicio, máximo a mitad, 0 al final."""
    p = _clamp(progress, 0., 1.)
    return sin(pi * (1. - p))


def stretch_scale(facing, amount):
    """(sx, sy) estirando en la dirección de facing y comprimiendo en la perpendicular."""
    fx, fy = abs(facing[0]), abs(facing[1])
    a = _clamp(amount, 0., 1.)
    sx = 1. + a * (ATTACK_STRETCH * fx - ATTACK_SQUASH * fy)
    sy = 1. + a * (ATTACK_STRETCH * fy - ATTACK_SQUASH * fx)
    return clamp_scale(sx), clamp_scale(sy)


def lunge(facing, amount):
    a = _clamp(amount, 0., 1.)
    return facing[0] * ATTACK_LUNGE_PX * a, facing[1] * ATTACK_LUNGE_PX * a


def clamp_scale(s):
    return _clamp(s, SCALE_MIN, SCALE_MAX)


def quantize_scale(s, step=.05):
    """Redondea s al múltiplo de step más cercano (clave de caché estable)."""
    return round(round(s / step) * step, 4)


def is_moving(history):
    """True si el último paso de history movió al jugador más de MOVE_EPS px."""
    if len(history) < 2:
        return False
    (x0, y0), (x1, y1) = history[-2], history[-1]
    return abs(x1 - x0) + abs(y1 - y0) > MOVE_EPS


def pose(state, t, cool4, facing, history):
    """Devuelve (sx, sy, dx, dy) para dibujar a Sayri. Solo lee los valores recibidos.

    Nota: el modelo deja player_state en "attack" hasta un dash o un golpe;
    si el cooldown ya terminó se decide entre idle y run por el movimiento.
    """
    if state == 'attack' and cool4 > 0:
        a = attack_stretch(attack_progress(cool4))
        sx, sy = stretch_scale(facing, a)
        dx, dy = lunge(facing, a)
        return sx, sy, dx, dy
    if state == 'attack':
        state = 'run' if is_moving(history) else 'idle'
    if state == 'run':
        return 1., 1., 0., run_bob(t)
    if state == 'idle':
        return 1., breathe(t), 0., 0.
    return 1., 1., 0., 0.      # dash, hurt: forma base


def dash_trail(history, steps=(4, 8, 12), alphas=(140, 95, 55)):
    """Posiciones pasadas de history para el rastro del dash, de la más nueva a la más vieja."""
    out = []
    n = len(history)
    for k, a in zip(steps, alphas):
        if n > k:
            out.append((history[-1 - k], a))
    return out
