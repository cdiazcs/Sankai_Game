"""Sistema de partículas simple. Sin pygame: se puede probar sin ventana.

Usa su propia instancia de random.Random para no alterar la secuencia del
módulo global random, que el modelo usa en los ataques de los jefes.
"""
import random
from dataclasses import dataclass
from math import tau, cos, sin

MAX_PARTICLES = 200


@dataclass
class Particle:
    """Una partícula: posición, velocidad, vida restante y aspecto."""
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple
    size: float = 3.
    gravity: float = 0.
    drag: float = 0.

    @property
    def alpha(self):
        """Opacidad 0..255, baja linealmente con la vida."""
        if self.max_life <= 0:
            return 0
        return int(255 * max(0., min(1., self.life / self.max_life)))


class ParticleSystem:
    """Partículas con tope de cantidad y aleatoriedad propia (no usa el random global)."""
    def __init__(self, limit=MAX_PARTICLES, seed=1234):
        self.limit = limit
        self.items = []
        self.rng = random.Random(seed)

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)

    def add(self, p):
        self.items.append(p)
        if len(self.items) > self.limit:
            # Se descartan las más antiguas: el impacto nuevo siempre se ve
            del self.items[:len(self.items) - self.limit]

    def burst(self, x, y, color, count, speed=(60., 180.), life=(.25, .5), size=(2., 4.),
              angle=0., spread=tau, gravity=0., drag=0., ring=0.):
        """ring > 0: las partículas nacen sobre un círculo de ese radio, hacia afuera."""
        r = self.rng
        for _ in range(count):
            a = angle + (r.random() - .5) * spread
            v = r.uniform(*speed)
            lf = r.uniform(*life)
            ca, sa = cos(a), sin(a)
            self.add(Particle(x + ca * ring, y + sa * ring, ca * v, sa * v, lf, lf, color,
                              r.uniform(*size), gravity, drag))

    def update(self, dt):
        if dt <= 0:
            return
        alive = []
        for p in self.items:
            p.life -= dt
            if p.life <= 0:
                continue
            k = max(0., 1. - p.drag * dt)
            p.vx *= k
            p.vy = p.vy * k + p.gravity * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            alive.append(p)
        self.items = alive
