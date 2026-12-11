"""Efectos de sonido generados por código: ondas, ruido y envolventes. Sin archivos externos.

Las funciones de síntesis son puras (solo math/random/array) y se prueban sin pygame.
`SfxWatch` detecta eventos comparando el estado anterior de Game con el actual.
`Sfx` reproduce con pygame.mixer; si no hay dispositivo de audio, queda en silencio.
"""
import math
import random
from array import array

from ..graphics.boss_fx import BossWatch

RATE = 22050          # Hz, mono, 16 bits (ver pre_init en main.py)
VOLUME = 0.3


# ---------- síntesis pura ----------

def samples_for(duration, rate=RATE):
    """Número de muestras para una duración en segundos."""
    return max(1, int(round(duration * rate)))


def envelope(n, attack=.01, release=.1, rate=RATE):
    """Envolvente 0→1→0 de n muestras: subida lineal, meseta y caída lineal. Empieza y termina en 0."""
    if n == 1:
        return [0.]
    a = max(1, min(n - 1, int(attack * rate)))
    r = max(1, min(n - a, int(release * rate)))
    out = []
    for i in range(n):
        if i < a:
            v = i / a
        elif i >= n - r:
            v = (n - 1 - i) / r
        else:
            v = 1.
        out.append(v)
    return out


def tone(f0, duration, wave='sine', f1=None, rate=RATE):
    """Onda 'sine' | 'square' | 'tri' de f0 a f1 Hz (barrido lineal), amplitud 1."""
    n = samples_for(duration, rate)
    f1 = f0 if f1 is None else f1
    out, phase = [], 0.
    for i in range(n):
        f = f0 + (f1 - f0) * i / n
        phase = (phase + f / rate) % 1.
        if wave == 'square':
            v = 1. if phase < .5 else -1.
        elif wave == 'tri':
            v = 4 * abs(phase - .5) - 1
        else:
            v = math.sin(2 * math.pi * phase)
        out.append(v)
    return out


def noise(duration, seed=0, rate=RATE):
    """Ruido blanco en [-1, 1] con generador propio (no el random global)."""
    rng = random.Random(seed)
    return [rng.uniform(-1., 1.) for _ in range(samples_for(duration, rate))]


def mix(*layers):
    """Suma capas (gain, muestras) alineadas al inicio; la longitud es la de la más larga."""
    n = max(len(s) for _, s in layers)
    out = [0.] * n
    for gain, s in layers:
        for i, v in enumerate(s):
            out[i] += gain * v
    return out


def shape(samples, attack=.01, release=.1, gain=1., rate=RATE):
    """Aplica envolvente y ganancia, y recorta a [-1, 1]."""
    env = envelope(len(samples), attack, release, rate)
    return [max(-1., min(1., v * e * gain)) for v, e in zip(samples, env)]


def to_pcm16(samples, channels=1):
    """Muestras float [-1, 1] → bytes PCM de 16 bits con signo (canales intercalados)."""
    data = array('h')
    for v in samples:
        s = int(max(-1., min(1., v)) * 32767)
        data.extend([s] * channels)
    return data.tobytes()


def _seq(*parts):
    """Concatena fragmentos (arpegios)."""
    out = []
    for p in parts:
        out.extend(p)
    return out


# Recetas: nombre del evento → muestras float. Duraciones cortas para no tapar el juego.
RECIPES = {
    'attack':  lambda r: shape(mix((.6, tone(900, .08, 'square', 500, r)), (.4, noise(.08, 1, r))), .002, .06, .7, r),
    'dash':    lambda r: shape(noise(.18, 2, r), .03, .14, .5, r),
    'nina':    lambda r: shape(mix((.7, tone(140, .45, 'tri', 60, r)), (.5, noise(.45, 3, r))), .01, .35, .9, r),
    'illapa':  lambda r: shape(mix((.6, tone(1600, .3, 'square', 300, r)), (.5, noise(.3, 4, r))), .002, .25, .7, r),
    'killa':   lambda r: shape(mix((.6, tone(660, .4, 'sine', 990, r)), (.4, tone(990, .4, 'sine', 1320, r))), .02, .3, .8, r),
    'retorno': lambda r: shape(mix((.5, tone(110, 1.2, 'tri', 220, r)), (.35, tone(165, 1.2, 'sine', 330, r)),
                                   (.25, tone(220, 1.2, 'sine', 440, r))), .15, .6, .9, r),
    'hurt':    lambda r: shape(mix((.7, tone(220, .2, 'square', 110, r)), (.3, noise(.2, 5, r))), .002, .15, .7, r),
    'seal':    lambda r: shape(_seq(tone(523, .1, 'sine', rate=r), tone(659, .1, 'sine', rate=r),
                                    tone(784, .2, 'sine', rate=r)), .01, .12, .8, r),
    'phase':   lambda r: shape(mix((.7, tone(80, .6, 'square', 50, r)), (.4, noise(.6, 6, r))), .05, .4, .8, r),
    'boss_down': lambda r: shape(mix((.6, noise(1.0, 7, r)), (.6, tone(120, 1.0, 'tri', 30, r))), .005, .8, .9, r),
    'win':     lambda r: shape(_seq(tone(392, .14, 'tri', rate=r), tone(523, .14, 'tri', rate=r),
                                    tone(659, .14, 'tri', rate=r), tone(784, .4, 'tri', rate=r)), .01, .25, .8, r),
    'lose':    lambda r: shape(_seq(tone(392, .2, 'tri', rate=r), tone(330, .2, 'tri', rate=r),
                                    tone(262, .5, 'tri', 196, r)), .01, .35, .8, r),
}

# Índice de g.cool → evento (cast() pone el cooldown al máximo; detectar que sube)
COOL_EVENTS = {0: 'nina', 1: 'illapa', 2: 'killa', 3: 'retorno', 4: 'attack', 5: 'dash'}


# ---------- detección de eventos (pura, solo lee Game) ----------

class SfxWatch:
    """Compara el estado anterior de Game con el actual y devuelve nombres de eventos."""

    def __init__(self):
        self.prev = None
        self.boss = BossWatch()

    def observe(self, g):
        cur = (g.state, getattr(g, 'level', None), getattr(g, 'hp', None),
               getattr(g, 'seals', None), tuple(getattr(g, 'cool', ())))
        prev, self.prev = self.prev, cur
        boss_events = self.boss.observe(g) if hasattr(g, 'boss') else []
        if prev is None:
            return []
        state, level, hp, seals, cool = cur
        pstate, _, php, pseals, pcool = prev
        events = []
        if state == 'play' and pstate == 'play':
            if len(cool) == len(pcool):
                events += [COOL_EVENTS[i] for i in sorted(COOL_EVENTS)
                           if i < len(cool) and cool[i] > pcool[i]]
            if hp is not None and php is not None and hp < php:
                events.append('hurt')
        if seals is not None and pseals is not None and seals > pseals:
            events.append('seal')
        if 'phase_change' in boss_events:
            events.append('phase')
        if 'defeated' in boss_events:
            events.append('boss_down')
        if state != pstate and state in ('win', 'lose'):
            if state == 'lose' and 'hurt' not in events and php is not None and hp is not None and hp < php:
                events.append('hurt')
            events.append(state)
        return events


# ---------- reproducción ----------

class Sfx:
    """Reproduce los efectos. Sin dispositivo de audio, `available` es False y todo es silencioso."""

    def __init__(self, volume=VOLUME):
        self.volume = volume
        self.muted = False
        self.watch = SfxWatch()
        self.sounds = {}
        self.available = False
        try:
            import pygame as pg
            if not pg.mixer.get_init():
                pg.mixer.init()
            rate, _fmt, channels = pg.mixer.get_init()
            for name, recipe in RECIPES.items():
                snd = pg.mixer.Sound(buffer=to_pcm16(recipe(rate), channels))
                snd.set_volume(volume)
                self.sounds[name] = snd
            self.available = True
        except Exception:          # sin tarjeta/driver de audio o mixer no compilado: silencio
            self.sounds = {}

    def toggle_mute(self):
        """Tecla M: alterna silencio; al silenciar corta solo los efectos propios (no la intro)."""
        self.muted = not self.muted
        if self.muted:
            for snd in self.sounds.values():
                snd.stop()
        return self.muted

    def play(self, name):
        """Reproduce un efecto; devuelve False si está en silencio o no hay audio."""
        if self.muted or not self.available or name not in self.sounds:
            return False
        self.sounds[name].play()
        return True

    def observe(self, g):
        """Detecta eventos en g (solo lectura) y los reproduce. Devuelve los eventos."""
        events = self.watch.observe(g)
        for e in events:
            self.play(e)
        return events
