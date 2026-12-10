"""Recuadro del menú con el clip de intro (10 s, 15 fps, sin sonido) en bucle.

Los fotogramas se cargan la primera vez que se usan, no al importar el módulo.
Si faltan, el panel no dibuja nada y el menú conserva el sello de siempre.
"""
from pathlib import Path

FPS = 15
FRAME_COUNT = 150                       # 10 s a 15 fps
RECT = (752, 248, 192, 108)             # en coordenadas lógicas 960×600, 16:9
BORDER = 2
FRAMES_DIR = Path(__file__).resolve().parents[2] / 'assets' / 'intro'


CLIP_LENGTH = FRAME_COUNT / FPS        # 10.0 s; intro.ogg dura exactamente lo mismo


def clip_position(t):
    """Segundo del clip que corresponde al reloj t. Lo comparten el recuadro y el audio (sincronía)."""
    return max(0., t) % CLIP_LENGTH


def frame_index(t, count=FRAME_COUNT, fps=FPS):
    """Índice del fotograma para el tiempo t (s), en bucle."""
    if count <= 0:
        return 0
    return int(max(0., t) * fps) % count


class IntroPanel:
    """Carga perezosa de los fotogramas, ya escalados al tamaño del recuadro."""

    def __init__(self, folder=FRAMES_DIR, rect=RECT):
        self.folder = Path(folder)
        self.rect = rect
        self.frames = None       # None = aún sin cargar; [] = no hay fotogramas

    def load(self):
        """Carga y escala los fotogramas una sola vez; si fallan, queda vacío."""
        if self.frames is not None:
            return self.frames
        import pygame as pg
        self.frames = []
        size = self.rect[2:]
        for path in sorted(self.folder.glob('frame_*.jpg')):
            try:
                img = pg.transform.smoothscale(pg.image.load(str(path)), size)
            except (pg.error, OSError):
                self.frames = []          # clip incompleto: mejor no mostrarlo a saltos
                break
            self.frames.append(img.convert() if pg.display.get_surface() else img)
        return self.frames

    def has_frames(self):
        return bool(self.load())

    def update(self, now):
        """Índice del fotograma para el reloj `now` (inyectable): mismo tiempo, mismo fotograma."""
        return frame_index(now, len(self.load()))

    def draw(self, surface, now):
        """Dibuja el fotograma actual con marco dorado. Sin fotogramas no hace nada."""
        if not self.has_frames():
            return
        import pygame as pg
        from ..graphics import palette
        x, y, w, h = self.rect
        surface.blit(self.frames[self.update(now)], (x, y))
        pg.draw.rect(surface, palette.HUD_GOLD, (x - BORDER, y - BORDER, w + 2 * BORDER, h + 2 * BORDER), BORDER)
