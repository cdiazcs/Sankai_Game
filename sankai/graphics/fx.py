"""Feedback visual: detección de eventos comparando estados del modelo,
destello de daño y temblor de pantalla. Sin pygame.

Solo LEE el objeto Game; nunca lo modifica.
"""
import random

from . import palette
from .particles import ParticleSystem

FLASH_TIME = .3       # s que tarda en desaparecer el destello rojo
FLASH_ALPHA = 120     # opacidad inicial del destello
SHAKE_TIME = .2       # s de temblor
SHAKE_AMPLITUDE = 6   # px
DUST_RATE = 120.      # partículas de polvo por segundo durante el dash

SPARK_WHITE = (255, 244, 214)
DUST = (156, 138, 108)


def shake_offset(rng, amplitude):
    """Desplazamiento entero en [-amplitude, amplitude] en cada eje."""
    a = int(amplitude)
    return rng.randint(-a, a), rng.randint(-a, a)


class ScreenFX:
    def __init__(self, seed=99):
        self.rng = random.Random(seed)
        self.flash = 0.
        self.shake = 0.
        self.offset = (0, 0)

    def hit(self):
        self.flash = FLASH_TIME
        self.shake = SHAKE_TIME

    def update(self, dt):
        self.flash = max(0., self.flash - dt)
        self.shake = max(0., self.shake - dt)
        self.offset = shake_offset(self.rng, SHAKE_AMPLITUDE) if self.shake > 0 else (0, 0)

    def flash_alpha(self):
        return int(FLASH_ALPHA * self.flash / FLASH_TIME)


class ImpactTracker:
    """Compara el estado anterior del juego con el actual y devuelve eventos.

    Eventos: ('boss_hit', x, y, level, golpes), ('enemy_down', x, y),
             ('dash', x, y), ('hurt', x, y)
    """

    def __init__(self):
        self.key = None

    def _snapshot(self, g):
        self.key = (id(g), g.level)
        self.stage_time = g.stage_time
        self.hp = g.hp
        self.boss = (id(g.boss), g.boss.hp) if g.boss else None
        self.enemies = {id(e): (e.x, e.y) for e in g.enemies}

    def observe(self, g):
        # Nuevo juego, nuevo nivel o nivel reiniciado: solo se toma la foto
        if self.key != (id(g), g.level) or g.stage_time < self.stage_time or g.hp > self.hp:
            self._snapshot(g)
            return []
        events = []
        if g.hp < self.hp:
            events.append(('hurt', g.x, g.y))
        if g.boss and self.boss and self.boss[0] == id(g.boss) and g.boss.hp < self.boss[1]:
            events.append(('boss_hit', g.boss.x, g.boss.y, g.boss.level, self.boss[1] - g.boss.hp))
        alive = {id(e) for e in g.enemies}
        for eid, (x, y) in self.enemies.items():
            if eid not in alive and -20 < x:
                events.append(('enemy_down', x, y))
        if g.state == 'play' and g.player_state == 'dash':
            events.append(('dash', g.x, g.y))
        self._snapshot(g)
        return events


class FX:
    """Une rastreador, partículas y efectos de pantalla. Llamar frame() una vez por cuadro."""

    def __init__(self, seed=1234):
        self.particles = ParticleSystem(seed=seed)
        self.screen = ScreenFX(seed + 1)
        self.tracker = ImpactTracker()
        self._dust = 0.

    def frame(self, g, dt):
        for ev in self.tracker.observe(g):
            self.apply(ev, dt)
        self.particles.update(dt)
        self.screen.update(dt)

    def apply(self, ev, dt):
        p = self.particles
        kind = ev[0]
        if kind == 'hurt':
            _, x, y = ev
            self.screen.hit()
            p.burst(x, y, palette.SAYRI, 10, speed=(80, 200), life=(.2, .4), drag=2.)
        elif kind == 'boss_hit':
            _, x, y, level, hits = ev
            n = 8 * min(hits, 3)
            p.burst(x, y, palette.BOSS_COLORS.get(level, SPARK_WHITE), n,
                    speed=(140, 320), life=(.2, .45), size=(2, 3.5), drag=3.)
            p.burst(x, y, SPARK_WHITE, n // 2, speed=(200, 380), life=(.12, .25), size=(1.5, 2.5))
        elif kind == 'enemy_down':
            _, x, y = ev
            p.burst(x, y, SPARK_WHITE, 14, speed=(60, 160), life=(.3, .55), size=(3, 5), drag=2.)
            p.burst(x, y, palette.HUD_GOLD, 10, speed=(160, 260), life=(.2, .35), size=(2, 3))
        elif kind == 'dash':
            _, x, y = ev
            self._dust += DUST_RATE * dt
            n = int(self._dust)
            self._dust -= n
            # Bajo los pies: Renderer.person dibuja la sombra ~16 px bajo (x, y)
            p.burst(x, y + 16, DUST, n, speed=(20, 70), life=(.25, .45), size=(2, 4),
                    angle=-1.5708, spread=3.2, drag=4.)
