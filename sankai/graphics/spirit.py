"""Retorno de los Apus (técnica F): matemática de la transformación. Sin pygame.

Todo se deriva de g.domain (solo lectura):
  - sankai/model.py, Game.cast(3): self.domain = 12.
  - Game.update(): self.domain = max(0, self.domain - dt)
"""
from math import sin, cos, pi

DOMAIN_TOTAL = 12.     # s (model.py, cast(3))
WAVE_TIME = 2.         # s: dura lo mismo que el efecto de onda del modelo (effect(3, duration=2.0))
FADE_IN = .5           # s: el tinte llega a su máximo en este tiempo
FADE_OUT = .5          # s: el tinte se retira en el último medio segundo
TINT_MAX = .35         # intensidad máxima del tinte
WHITE_FLASH_TIME = .2  # s
SYMBOL_R0, SYMBOL_R1 = 40., 220.
WAVE_MAX = 300.
SYMBOL_COUNT = 6
SYMBOL_SIZE = 20.      # radio de cada chacana
SYMBOL_HOLE = .26      # radio del hueco central (fracción de SYMBOL_SIZE)

# Distorsión del escenario por franjas.
STRIP_HEIGHT = 12      # px
MAX_STRIPS = 48        # tope: la zona de juego (465 px) usa 39 franjas de 12 px
DISTORT_MAX = 6.       # px de desplazamiento horizontal máximo
STRIP_SPEED = 7.       # rad/s
STRIP_PHASE = .55      # rad entre franjas consecutivas


def _clamp(x, a=0., b=1.):
    return a if x < a else b if x > b else x


def progress(domain, total=DOMAIN_TOTAL):
    """0 recién activada, 1 terminada."""
    if total <= 0:
        return 1.
    return _clamp(1. - domain / total)


def since(domain, total=DOMAIN_TOTAL):
    """Segundos desde la activación."""
    return _clamp(total - domain, 0., total)


def envelope(domain, total=DOMAIN_TOTAL):
    """0..1: sube en FADE_IN s, se mantiene y baja en los últimos FADE_OUT s."""
    if domain <= 0:
        return 0.
    return _clamp(min(since(domain, total) / FADE_IN, domain / FADE_OUT))


def tint_intensity(domain, total=DOMAIN_TOTAL):
    return TINT_MAX * envelope(domain, total)


def mix(c1, c2, t):
    t = _clamp(t)
    return tuple(int(round(_clamp(a + (b - a) * t, 0., 255.))) for a, b in zip(c1, c2))


def symbol_radius(p):
    return SYMBOL_R0 + (SYMBOL_R1 - SYMBOL_R0) * _clamp(p)


def wave_radius(p):
    """Crece de 0 a 300 px en la primera mitad (con salida suave) y se queda ahí."""
    u = _clamp(2. * p)
    return WAVE_MAX * (1. - (1. - u) ** 2)


def wave_progress(domain, total=DOMAIN_TOTAL):
    """Progreso propio del anillo de onda: 0..1 en los primeros WAVE_TIME s."""
    return _clamp(since(domain, total) / WAVE_TIME)


def strip_offsets(t, n, amplitude):
    """n desplazamientos horizontales deterministas en [-amplitude, amplitude]."""
    a = abs(amplitude)
    n = max(0, min(int(n), MAX_STRIPS))
    return [a * sin(t * STRIP_SPEED + i * STRIP_PHASE) for i in range(n)]


def strip_count(height, strip=STRIP_HEIGHT):
    return max(0, min(MAX_STRIPS, -(-int(height) // strip)))


def distortion_amplitude(domain, total=DOMAIN_TOTAL):
    """Fuerte al inicio y cada vez más sutil; 0 cuando domain = 0."""
    return DISTORT_MAX * envelope(domain, total) * (1. - .75 * progress(domain, total))


def chacana(radius=SYMBOL_SIZE, steps=4):
    """Polígono de una chacana (cruz andina escalonada) centrada en (0, 0).

    Construcción clásica: semiancho del brazo = alto del escalón = radius / (steps + 1).
    Cada cuadrante baja `steps` escalones desde el brazo superior hasta el derecho.
    """
    w = d = radius / (steps + 1)
    x, y = w, -radius
    quadrant = [(x, y)]
    for _ in range(steps):
        y += d
        quadrant.append((x, y))
        x += d
        quadrant.append((x, y))
    # el cuadrante termina en (radius, -w); se replica girando 90° cuatro veces
    pts = []
    for k in range(4):
        c, s = cos(k * pi / 2), sin(k * pi / 2)
        pts.extend((round(c * a - s * b, 6), round(s * a + c * b, 6)) for a, b in quadrant)
    return pts
