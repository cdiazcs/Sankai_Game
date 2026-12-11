"""Dibujo del prólogo (estado en sankai.graphics.prologue)."""
from types import SimpleNamespace
import pygame as pg

from ..model import W, H
from ..graphics import palette
from . import avatars

BG = (12, 11, 18)
VOICE_X = (300, 480, 660)        # posición de cada voz en la fila
VOICE_Y = 330
TIGER_ALPHA = (45, 90, 150)      # la Sombra se hace más nítida con cada voz
VOICE_NAMES = {'NINA': 'Nina', 'ILLAPA': 'Illapa', 'KILLA': 'Killa'}
AVATAR_SIZE = 128
AVATAR_POS = (28, 396)          # a la izquierda del nombre y del texto de la voz


class PrologueView:
    """Dibuja el prólogo: las tres voces, el texto del panel actual y el avatar de quien habla."""
    def __init__(self, size):
        self.tiger = pg.Surface(size, pg.SRCALPHA)
        self.fade = pg.Surface(size)
        self.fade.fill((0, 0, 0))

    def draw(self, r, p, now):
        """r: Renderer (usa r.s, r.text, r.person y r.draw_boss). p: Prologue."""
        s = r.s
        s.fill(BG)
        idx = p.index

        # La Sombra detrás de las voces (el jefe 3 dibujado en una capa con alfa)
        self.tiger.fill((0, 0, 0, 0))
        screen, r.s = r.s, self.tiger
        try:
            r.draw_boss(SimpleNamespace(x=W / 2, y=205, level=3, phase=1), now)
        finally:
            r.s = screen
        self.tiger.set_alpha(TIGER_ALPHA[min(idx, len(TIGER_ALPHA) - 1)])
        s.blit(self.tiger, (0, 0))

        # Voces: las anteriores quedan atenuadas, la actual completa
        for i in range(idx + 1):
            color = getattr(palette, p.panels[i].voice)
            r.person(VOICE_X[i], VOICE_Y, color, sx=1.4, sy=1.4, alpha=255 if i == idx else 110)

        voice = p.panel.voice
        color = getattr(palette, voice)
        r.text(VOICE_NAMES.get(voice, voice), 480, 420, 18, color, True)
        r.text('«' + p.text() + '»', 480, 460, 26, (238, 232, 214), True)
        self.draw_avatar(s, voice, color)

        # Progreso (3 puntos) y ayuda
        for i in range(len(p.panels)):
            c = palette.HUD_GOLD if i <= idx else (70, 66, 80)
            pg.draw.circle(s, c, (456 + i * 24, 540), 6 if i == idx else 4)
        r.text('ENTER · continuar', W - 20 - 150, H - 34, 16, (150, 146, 160))

        a = p.fade_alpha()
        if a:
            self.fade.set_alpha(a)
            s.blit(self.fade, (0, 0))

    @staticmethod
    def avatar_rect():
        x, y = AVATAR_POS
        return pg.Rect(x - 4, y - 4, AVATAR_SIZE + 8, AVATAR_SIZE + 8)

    def draw_avatar(self, s, voice, color):
        """Avatar de quien habla, en un marco de su color."""
        frame = self.avatar_rect()
        pg.draw.rect(s, palette.OUTLINE, frame, border_radius=12)
        pg.draw.rect(s, color, frame, 2, border_radius=12)
        s.blit(avatars.load(voice.lower(), AVATAR_SIZE), AVATAR_POS)
