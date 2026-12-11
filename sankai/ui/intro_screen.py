"""Pantalla de intro a pantalla completa: video en bucle (fotogramas JPG) con su audio en bucle.

Flujo: intro --Enter--> menú --Enter--> partida. Enter llama a finish() (lo hace main.py).

- Fotogramas: se leen como bytes JPG la primera vez que se dibuja (~4.5 MB) y se decodifican
  y escalan a 960x540 solo cuando cambia el fotograma (15 veces/s). Tenerlos todos ya escalados
  ocuparía ~311 MB.
- Tiempo: update(dt) lo acumula (inyectable en pruebas). Mientras suena el audio, el fotograma
  sigue la posición del audio (pg.mixer.music.get_pos) para que imagen y sonido no se separen.
- Audio: intro.ogg con pg.mixer.music en bucle (loops=-1) desde el segundo 0, volumen propio.
- Sin fotogramas, sin mixer o sin audio: fondo negro con el texto, sin excepciones.
"""
import io
from pathlib import Path

from ..graphics import palette

FPS = 15
FRAME_COUNT = 150                 # 10 s a 15 fps; intro.ogg dura 10.0 s exactos
VIDEO_SIZE = (960, 540)           # 16:9 centrado en 960x600: franjas de 30 px
VOLUME = 0.5
HINT = 'ENTER · continuar   ESC · salir'
FOLDER = Path(__file__).resolve().parents[2] / 'assets' / 'intro'

# Activado por decisión del equipo aunque la procedencia y licencia de intro.mp4
# siguen pendientes en docs/RECURSOS.md. Poner False para dejar la intro muda.
PROVENANCE_CONFIRMED = True


def frame_index(t, count=FRAME_COUNT, fps=FPS):
    """Fotograma para el tiempo t (s): int(t*15) % 150, en bucle."""
    if count <= 0:
        return 0
    return int(max(0., t) * fps) % count


class IntroScreen:
    """Intro a pantalla completa: video en bucle desde fotogramas JPG y su audio, hasta pulsar Enter."""
    def __init__(self, folder=FOLDER, audio=PROVENANCE_CONFIRMED, volume=VOLUME):
        self.folder = Path(folder)
        self.audio = audio
        self.volume = volume
        self.t = 0.
        self.done = False
        self.muted = False
        self.started = False
        self.music = False        # True mientras pg.mixer.music reproduce la intro
        self.blobs = None         # bytes de cada JPG; None = sin cargar
        self._index = None        # fotograma ya decodificado en self._image
        self._image = None
        self._font = None

    # ---------- tiempo y estado ----------

    def update(self, dt):
        if not self.done:
            self.t += dt

    def time(self):
        """Tiempo del clip: el del audio si suena (sincronía); si no, el acumulado por update()."""
        if self.music:
            try:
                import pygame as pg
                pos = pg.mixer.music.get_pos()
                if pos >= 0:
                    return pos / 1000.
            except Exception:
                pass
        return self.t

    def finish(self):
        """Enter: termina la intro y corta su audio. Seguro de llamar varias veces."""
        self.done = True
        if self.music:
            try:
                import pygame as pg
                pg.mixer.music.stop()
                pg.mixer.music.unload()
            except Exception:
                pass
        self.music = False

    def set_muted(self, muted):
        """Tecla M: silencia la intro (volumen de music), sin tocar sfx.py."""
        self.muted = muted
        if self.music:
            try:
                import pygame as pg
                pg.mixer.music.set_volume(0. if muted else self.volume)
            except Exception:
                pass

    # ---------- carga perezosa ----------

    def _load_frames(self):
        if self.blobs is None:
            try:
                self.blobs = [p.read_bytes() for p in sorted(self.folder.glob('frame_*.jpg'))]
            except OSError:
                self.blobs = []
        return self.blobs

    def _start_audio(self):
        path = self.folder / 'intro.ogg'
        if not self.audio or not path.is_file():
            return
        try:
            import pygame as pg
            if not pg.mixer.get_init():
                pg.mixer.init()
            pg.mixer.music.load(str(path))
            pg.mixer.music.set_volume(0. if self.muted else self.volume)
            pg.mixer.music.play(loops=-1)
            self.music = True
        except Exception:          # sin dispositivo de audio, sin soporte OGG o archivo dañado
            self.music = False

    def start(self):
        """Carga los fotogramas y arranca el audio desde 0. Se llama solo en el primer draw()."""
        if self.started or self.done:
            return
        self.started = True
        self._load_frames()
        self.t = 0.
        self._start_audio()

    # ---------- dibujo ----------

    def _frame(self, i):
        """Superficie 960x540 del fotograma i (decodifica solo si cambió)."""
        if i == self._index:
            return self._image
        import pygame as pg
        try:
            img = pg.image.load(io.BytesIO(self.blobs[i]), 'frame.jpg')
            if pg.display.get_surface():
                img = img.convert()
            if self._image is None:
                self._image = pg.Surface(VIDEO_SIZE)
            pg.transform.smoothscale(img, VIDEO_SIZE, self._image)
            self._index = i
        except (pg.error, ValueError):
            return self._image          # fotograma dañado: se queda el anterior
        return self._image

    def draw(self, surface):
        import pygame as pg
        self.start()
        surface.fill((0, 0, 0))
        w, h = surface.get_size()
        if self.blobs:
            img = self._frame(frame_index(self.time(), len(self.blobs)))
            if img is not None:
                surface.blit(img, ((w - VIDEO_SIZE[0]) // 2, (h - VIDEO_SIZE[1]) // 2))
        if self._font is None:
            self._font = pg.font.SysFont('dejavusans', 15)
        text = self._font.render(HINT, True, palette.SPIRIT_WHITE)
        surface.blit(text, text.get_rect(center=(w // 2, h - 15)))
