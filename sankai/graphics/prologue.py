"""Prólogo de tres paneles: "Tres personas hacen un tigre". Sin pygame.

Tres voces repiten la misma mentira hasta que se vuelve real: así nace la Sombra.
Uso (desde el bucle principal):
    p = Prologue(); cada cuadro p.update(dt); con Enter p.press(); cuando p.done, empieza la partida.
"""
from dataclasses import dataclass

CHAR_TIME = .04     # s por carácter
HOLD_TIME = 2.0     # s que el texto completo queda en pantalla antes de pasar solo
FADE_TIME = .3      # s de fundido a negro al cerrar


@dataclass(frozen=True)
class Panel:
    voice: str       # clave de color en palette: 'NINA', 'ILLAPA', 'KILLA'
    text: str


PANELS = (
    Panel('NINA', 'En la plaza dicen que hay un Supay.'),
    Panel('ILLAPA', 'Yo también lo oí. Es una sombra enorme.'),
    Panel('KILLA', 'Si tres lo dicen... el Supay ya es real.'),
)


class Prologue:
    """Estado del prólogo: texto que se escribe solo, Enter para completar o avanzar, y fundido final."""
    def __init__(self, panels=PANELS):
        self.panels = tuple(panels)
        self.index = 0
        self.t = 0.            # s desde que empezó el panel actual
        self.full = False      # Enter forzó el texto completo
        self.hold = 0.         # s con el texto completo visible
        self.closing = None    # s de fundido (None = no está cerrando)
        self.done = False

    # --- consulta ---
    @property
    def panel(self):
        return self.panels[self.index]

    def visible_chars(self):
        n = len(self.panel.text)
        return n if self.full else min(n, int(self.t / CHAR_TIME + 1e-9))

    def text(self):
        return self.panel.text[:self.visible_chars()]

    def complete(self):
        return self.visible_chars() >= len(self.panel.text)

    def fade_alpha(self):
        """0..255 durante el fundido a negro del cierre."""
        if self.closing is None:
            return 0
        return int(255 * min(1., self.closing / FADE_TIME))

    # --- control ---
    def press(self):
        """Enter: primero completa el texto; si ya estaba completo, pasa de panel."""
        if self.done or self.closing is not None:
            return
        if not self.complete():
            self.full = True
            self.hold = 0.
        else:
            self._next()

    def update(self, dt):
        if self.done:
            return
        if self.closing is not None:
            self.closing += dt
            if self.closing >= FADE_TIME:
                self.done = True
            return
        self.t += dt
        if self.complete():
            self.hold += dt
            if self.hold >= HOLD_TIME:
                self._next()

    def _next(self):
        if self.index + 1 >= len(self.panels):
            self.closing = 0.
            return
        self.index += 1
        self.t = 0.
        self.full = False
        self.hold = 0.
