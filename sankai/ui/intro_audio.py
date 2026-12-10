"""Audio de la intro (intro.ogg): suena en bucle mientras se está en el menú, sincronizado con el
recuadro del video, y se corta con Enter/Espacio. Tras cortarse no vuelve a sonar.

Sincronía: el recuadro muestra el fotograma de clip_position(reloj) y el audio arranca en esa
misma posición, con el mismo reloj (time.perf_counter, igual que Renderer.clock). Clip y audio
duran 10.0 s exactos, así que al repetirse siguen alineados.

Usa pg.mixer.music (streaming, canal propio): permite empezar a mitad de archivo y no se mezcla
con los canales de sankai/audio/sfx.py. Se carga la primera vez que se usa, nunca al importar.
Sin mixer o sin archivo queda en silencio (active = False). Volumen propio, separado de sfx.py.
"""
import time
from pathlib import Path

from .intro_panel import clip_position

INTRO_OGG = Path(__file__).resolve().parents[2] / 'assets' / 'intro' / 'intro.ogg'
VOLUME = 0.5

# Activado por decisión del equipo aunque la procedencia y licencia de intro.mp4
# siguen pendientes en docs/RECURSOS.md. Poner False para silenciar la intro.
PROVENANCE_CONFIRMED = True


class IntroAudio:
    def __init__(self, path=INTRO_OGG, volume=VOLUME, enabled=PROVENANCE_CONFIRMED, clock=time.perf_counter):
        self.path = Path(path)
        self.volume = volume
        self.enabled = enabled
        self.clock = clock          # debe ser el mismo reloj que usa el render (sincronía)
        self.loaded = False
        self.ok = False             # archivo cargado en pg.mixer.music
        self.playing = False
        self.played = False         # la intro no se repite tras cortarse
        self.muted = False
        self.start_pos = None       # segundo del clip en que arrancó (para pruebas/diagnóstico)

    def _load(self):
        """Carga intro.ogg en pg.mixer.music una sola vez. Devuelve True si se pudo."""
        if self.loaded:
            return self.ok
        self.loaded = True
        if not self.enabled or not self.path.is_file():
            return False
        try:
            import pygame as pg
            if not pg.mixer.get_init():
                pg.mixer.init()
            pg.mixer.music.load(str(self.path))
            self.ok = True
        except Exception:           # sin dispositivo de audio, sin soporte OGG o archivo dañado
            self.ok = False
        return self.ok

    def start(self):
        """Empieza el bucle en la posición del clip que muestra el recuadro. Solo una vez."""
        if self.played:
            return False
        self.played = True
        if not self._load():
            return False
        try:
            import pygame as pg
            pg.mixer.music.set_volume(0. if self.muted else self.volume)
            self.start_pos = clip_position(self.clock())
            pg.mixer.music.play(loops=-1, start=self.start_pos)
            self.playing = True
        except Exception:
            self.playing = False
        return self.playing

    @property
    def active(self):
        """True mientras suena (en bucle, hasta stop())."""
        if not self.playing:
            return False
        try:
            import pygame as pg
            return bool(pg.mixer.music.get_busy())
        except Exception:
            return False

    def stop(self):
        """Detiene la intro y libera el archivo. Seguro de llamar varias veces o sin audio."""
        if self.playing:
            try:
                import pygame as pg
                pg.mixer.music.stop()
                pg.mixer.music.unload()
            except Exception:
                pass
        self.playing = False

    def set_muted(self, muted):
        """Tecla M: silencia la intro (volumen de music) sin tocar los volúmenes de sfx.py."""
        self.muted = muted
        if self.playing:
            try:
                import pygame as pg
                pg.mixer.music.set_volume(0. if muted else self.volume)
            except Exception:
                pass
