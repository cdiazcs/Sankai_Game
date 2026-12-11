"""Feedback visual: detección de eventos comparando estados del modelo,
destello de daño y temblor de pantalla. Sin pygame.

Solo LEE el objeto Game; nunca lo modifica.
"""
import random

from . import palette, spirit, boss_fx
from .particles import ParticleSystem

FLASH_TIME = .3       # s que tarda en desaparecer el destello rojo
FLASH_ALPHA = 120     # opacidad inicial del destello
SHAKE_TIME = .2       # s de temblor
SHAKE_AMPLITUDE = 6   # px
DUST_RATE = 120.      # partículas de polvo por segundo durante el dash
WHITE_FLASH_TIME = spirit.WHITE_FLASH_TIME   # destello blanco al activar F
WHITE_FLASH_ALPHA = 200
PHASE_FLASH_ALPHA = 190      # cambio de fase del jefe: destello rojo más intenso
PHASE_SHAKE_TIME = .3        # s
DEFEAT_FLASH_TIME = .15      # s: destello blanco corto al derrotar al jefe
DEFEAT_FLASH_ALPHA = 170

SPARK_WHITE = (255, 244, 214)
DUST = (156, 138, 108)


def shake_offset(rng, amplitude):
    """Desplazamiento entero en [-amplitude, amplitude] en cada eje."""
    a = int(amplitude)
    return rng.randint(-a, a), rng.randint(-a, a)


class ScreenFX:
    """Destellos y temblor de pantalla, con su propio generador aleatorio."""
    def __init__(self, seed=99):
        self.rng = random.Random(seed)
        self.flash = 0.
        self.flash_peak = FLASH_ALPHA
        self.white = 0.
        self.white_time = WHITE_FLASH_TIME
        self.white_peak = WHITE_FLASH_ALPHA
        self.shake = 0.
        self.offset = (0, 0)

    def hit(self, alpha=FLASH_ALPHA, shake=SHAKE_TIME):
        """Destello rojo + temblor. Sin argumentos: el golpe normal de la Fase 2."""
        self.flash = FLASH_TIME
        self.flash_peak = alpha
        self.shake = max(self.shake, shake)

    def white_flash(self, duration=WHITE_FLASH_TIME, alpha=WHITE_FLASH_ALPHA):
        self.white = self.white_time = duration
        self.white_peak = alpha

    def spirit_flash(self):
        self.white_flash(WHITE_FLASH_TIME, WHITE_FLASH_ALPHA)

    def update(self, dt):
        self.flash = max(0., self.flash - dt)
        self.white = max(0., self.white - dt)
        self.shake = max(0., self.shake - dt)
        self.offset = shake_offset(self.rng, SHAKE_AMPLITUDE) if self.shake > 0 else (0, 0)

    def flash_alpha(self):
        return int(self.flash_peak * self.flash / FLASH_TIME)

    def white_alpha(self):
        if self.white_time <= 0:
            return 0
        return int(self.white_peak * self.white / self.white_time)


class ImpactTracker:
    """Compara el estado anterior del juego con el actual y devuelve eventos.

    Eventos: ('boss_hit', x, y, level, golpes), ('enemy_down', x, y),
             ('dash', x, y), ('hurt', x, y), ('domain_start', x, y)
    """

    def __init__(self):
        self.key = None

    def _snapshot(self, g):
        self.key = (id(g), g.level)
        self.stage_time = g.stage_time
        self.hp = g.hp
        self.boss = (id(g.boss), g.boss.hp) if g.boss else None
        self.enemies = {id(e): (e.x, e.y) for e in g.enemies}
        self.domain = getattr(g, 'domain', 0.)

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
        if getattr(g, 'domain', 0.) > self.domain:      # F recién activada
            events.append(('domain_start', g.x, g.y))
        self._snapshot(g)
        return events


class FX:
    """Une rastreador, partículas y efectos de pantalla. Llamar frame() una vez por cuadro."""

    def __init__(self, seed=1234):
        self.particles = ParticleSystem(seed=seed)
        self.screen = ScreenFX(seed + 1)
        self.tracker = ImpactTracker()
        self.boss = boss_fx.BossWatch()
        self.pending = []          # explosiones programadas: [segundos_restantes, x, y]
        self.phase_t = None        # s desde el último cambio de fase observado
        self._phase_key = None
        self._dust = 0.

    def frame(self, g, dt):
        """Avanza un cuadro: detecta eventos en g (solo lectura) y actualiza partículas y pantalla."""
        for ev in self.tracker.observe(g):
            self.apply(ev, dt)
        for ev in self.boss.observe(g):
            self.apply_boss(ev, g)
        self._run_pending(dt)
        self.particles.update(dt)
        self.screen.update(dt)
        if self.phase_t is not None:
            self.phase_t += dt

    def boss_mix(self, b):
        """0..1 de SOMBRA a SOMBRA_RAGE para el jefe b (solo lectura)."""
        if b.phase == 1:
            return 0.
        if self.phase_t is None or self._phase_key != self.boss.key:
            return 1.          # ya estaba en fase 2 cuando empezamos a observar
        return boss_fx.phase_mix(self.phase_t)

    def apply_boss(self, ev, g):
        b = g.boss
        if ev == 'phase_change':
            self.phase_t = 0.
            self._phase_key = self.boss.key
            self.screen.hit(alpha=PHASE_FLASH_ALPHA, shake=PHASE_SHAKE_TIME)
            self.particles.burst(b.x, b.y, palette.SPIRIT_GOLD, 40, speed=(120, 300), life=(.4, .8),
                                 size=(2, 4), drag=2., ring=80.)
        elif ev == 'defeated':
            self.screen.white_flash(DEFEAT_FLASH_TIME, DEFEAT_FLASH_ALPHA)
            for delay in boss_fx.DEFEAT_BURSTS:
                self.pending.append([delay, b.x, b.y])

    def _run_pending(self, dt):
        keep = []
        for item in self.pending:
            if item[0] <= 0:
                _, x, y = item
                p = self.particles
                p.burst(x, y, palette.SOMBRA_RAGE, 22, speed=(160, 420), life=(.4, .8), size=(3, 5), drag=1.5)
                p.burst(x, y, palette.SPIRIT_GOLD, 14, speed=(80, 260), life=(.3, .6), size=(2, 4), drag=2.)
                p.burst(x, y, SPARK_WHITE, 8, speed=(240, 480), life=(.15, .3), size=(1.5, 3))
            else:
                item[0] -= dt
                keep.append(item)
        self.pending = keep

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
        elif kind == 'domain_start':
            _, x, y = ev
            self.screen.spirit_flash()
            p.burst(x, y, palette.SPIRIT_GOLD, 36, speed=(180, 420), life=(.4, .8), size=(2, 4), drag=2.5)
        elif kind == 'dash':
            _, x, y = ev
            self._dust += DUST_RATE * dt
            n = int(self._dust)
            self._dust -= n
            # Bajo los pies: Renderer.person dibuja la sombra ~16 px bajo (x, y)
            p.burst(x, y + 16, DUST, n, speed=(20, 70), life=(.25, .45), size=(2, 4),
                    angle=-1.5708, spread=3.2, drag=4.)
