"""Legibilidad del jefe final (la Sombra del Olvido). Funciones puras, sin pygame.

Datos del modelo (solo lectura, sankai/model.py):
  - boss.phase pasa de 1 a 2 cuando hp < max_hp * 0.5.
  - Meteoros: Shot kind=3, caen en vertical desde y=0 (vy inicial 350, gravedad 400).
"""
from math import sin, tau

TELEGRAPH_MIN, TELEGRAPH_MAX = 40, 140
TELEGRAPH_PERIOD = .5      # s
TELEGRAPH_WIDTH = 36       # px: el daño depende de la distancia horizontal
METEOR_KIND = 3
PHASE_BLEND = .5           # s de transición SOMBRA -> SOMBRA_RAGE
DEFEAT_BURSTS = (0., .2, .4, .6)   # s: cuatro explosiones escalonadas en 0.6 s
BOSS_TITLE = {3: 'LA SOMBRA DEL OLVIDO'}


def telegraph_alpha(t, period=TELEGRAPH_PERIOD):
    """Pulso entre 40 y 140."""
    mid = (TELEGRAPH_MIN + TELEGRAPH_MAX) / 2
    amp = (TELEGRAPH_MAX - TELEGRAPH_MIN) / 2
    return int(round(mid + amp * sin(tau * t / period)))


def phase_mix(t, duration=PHASE_BLEND):
    """0 en el cambio de fase, 1 tras `duration` s; se queda en 1. Suavizado (smoothstep)."""
    if duration <= 0:
        return 1.
    u = min(1., max(0., t / duration))
    return u * u * (3. - 2. * u)


def meteor_columns(shots, player_y):
    """(x_centro, y_meteoro) de los meteoros que aún no han pasado la altura del jugador."""
    return [(s.x, s.y) for s in shots if s.kind == METEOR_KIND and s.y < player_y]


def boss_title(level):
    return BOSS_TITLE.get(level, 'JEFE')


class BossWatch:
    """Observa g.boss y devuelve eventos: 'phase_change' y 'defeated' (una vez cada uno).

    Se reinicia (sin emitir) cuando cambia id(g.boss) o g.level.
    """

    def __init__(self):
        self.key = None
        self.phase = None
        self.defeated = False
        self.hp = None
        self.last_hit = None   # (x, y) del jefe en el último golpe recibido
        self.pos = None        # última posición conocida del jefe

    def observe(self, g):
        b = g.boss
        if b is None:
            self.key = None
            return []
        key = (id(b), g.level)
        if key != self.key:
            self.key = key
            self.phase = b.phase
            self.defeated = b.hp <= 0
            self.hp = b.hp
            self.last_hit = None
            self.pos = (b.x, b.y)
            return []
        events = []
        self.pos = (b.x, b.y)
        if b.hp < self.hp:
            self.last_hit = (b.x, b.y)
        self.hp = b.hp
        if b.phase != self.phase:
            self.phase = b.phase
            events.append('phase_change')
        if b.hp <= 0 and not self.defeated:
            self.defeated = True
            events.append('defeated')
        return events
