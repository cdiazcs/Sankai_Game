import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pygame as pg

from sankai.audio.sfx import Sfx, VOLUME as SFX_VOLUME
from sankai.ui import intro_audio
from unittest import mock
from sankai.ui.intro_audio import IntroAudio, INTRO_OGG
from sankai.ui.intro_panel import CLIP_LENGTH, FPS, FRAME_COUNT, clip_position, frame_index

ROOT = Path(__file__).resolve().parents[1]
HAS_OGG = INTRO_OGG.is_file()


class Clock:
    def __init__(self):
        self.t = 0.

    def __call__(self):
        return self.t


def tone_wav(folder, seconds=.5):
    """WAV de prueba (silencio) por si falta intro.ogg: misma interfaz de pg.mixer.Sound."""
    import wave
    path = Path(folder) / 'tone.wav'
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(b'\x00\x00' * int(22050 * seconds))
    return path


class TestIntroAudio(unittest.TestCase):
    def setUp(self):
        pg.mixer.pre_init(22050, -16, 1, 256)
        pg.init()
        self.tmp = tempfile.TemporaryDirectory()
        self.path = INTRO_OGG if HAS_OGG else tone_wav(self.tmp.name)

    def tearDown(self):
        pg.quit()
        self.tmp.cleanup()

    def make(self, **kw):
        clock = Clock()
        a = IntroAudio(path=self.path, enabled=True, clock=clock, **kw)
        return a, clock

    def test_nothing_loaded_on_creation(self):
        a, _ = self.make()
        self.assertFalse(a.loaded)
        self.assertFalse(a.ok)

    def test_disabled_flag_keeps_silence(self):
        # Con enabled=False (PROVENANCE_CONFIRMED = False) la intro no suena
        a = IntroAudio(path=self.path, enabled=False, clock=Clock())
        self.assertFalse(a.start())
        self.assertFalse(a.active)

    def test_enabled_by_default(self):
        self.assertTrue(intro_audio.PROVENANCE_CONFIRMED)
        self.assertTrue(IntroAudio(path=self.path, clock=Clock()).enabled)

    def test_start_and_stop_change_active(self):
        a, clock = self.make()
        self.assertFalse(a.active)
        self.assertTrue(a.start())
        self.assertTrue(a.active)
        clock.t = .1
        a.stop()
        self.assertFalse(a.active)

    def test_stop_twice_does_not_fail_and_never_repeats(self):
        a, _ = self.make()
        a.start()
        a.stop()
        a.stop()
        self.assertFalse(a.start())          # tras cortarse, la intro no vuelve a sonar
        self.assertFalse(a.active)

    def test_loops_from_panel_position_with_injected_time(self):
        a, clock = self.make()
        clock.t = 23.4                       # el recuadro está en el segundo 3.4 del clip
        with mock.patch.object(pg.mixer.music, 'play') as play:
            self.assertTrue(a.start())
        play.assert_called_once()
        self.assertEqual(play.call_args.kwargs['loops'], -1)                 # bucle infinito
        self.assertAlmostEqual(play.call_args.kwargs['start'], 3.4, places=6)
        self.assertEqual(frame_index(23.4), int(3.4 * FPS))                  # mismo segundo en el video

    def test_panel_and_audio_share_clip_position(self):
        for t in (0., 0.5, 9.99, 10., 13.37, 1234.5):
            self.assertEqual(frame_index(t), int(round(clip_position(t) * FPS, 6)) % FRAME_COUNT, t)

    @unittest.skipUnless(HAS_OGG, 'sin assets/intro/intro.ogg')
    def test_audio_lasts_exactly_the_clip(self):
        # Si duraran distinto, cada vuelta del bucle acumularía desfase
        self.assertAlmostEqual(pg.mixer.Sound(str(INTRO_OGG)).get_length(), CLIP_LENGTH, places=3)

    def test_missing_file_is_silent(self):
        a = IntroAudio(path=Path(self.tmp.name) / 'no_existe.ogg', enabled=True, clock=Clock())
        self.assertFalse(a.start())
        self.assertFalse(a.active)
        a.stop()
        a.set_muted(True)

    def test_mute_silences_intro_without_touching_sfx_volume(self):
        sfx = Sfx()
        a, _ = self.make()
        a.start()
        before = {k: s.get_volume() for k, s in sfx.sounds.items()}
        self.assertAlmostEqual(pg.mixer.music.get_volume(), intro_audio.VOLUME, places=2)
        a.set_muted(sfx.toggle_mute())
        self.assertTrue(a.muted)
        self.assertTrue(a.active)                       # sigue en curso, en silencio
        self.assertEqual(pg.mixer.music.get_volume(), 0.)
        self.assertEqual({k: s.get_volume() for k, s in sfx.sounds.items()}, before)
        self.assertTrue(all(abs(v - SFX_VOLUME) < .01 for v in before.values()))
        a.set_muted(sfx.toggle_mute())
        self.assertAlmostEqual(pg.mixer.music.get_volume(), intro_audio.VOLUME, places=2)

    def test_no_audio_device_does_not_raise(self):
        code = ('import pygame as pg; pg.init();'
                'from sankai.ui.intro_audio import IntroAudio;'
                f'a = IntroAudio(path=r"{self.path}", enabled=True);'
                'print(a.start(), a.active); a.stop(); a.set_muted(True)')
        env = dict(os.environ, SDL_AUDIODRIVER='noexiste', SDL_VIDEODRIVER='dummy')
        out = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env,
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('False False', out.stdout)


class TestMainIntegration(unittest.TestCase):
    """main.main() real con eventos inyectados; la intro se fuerza a enabled=True."""

    def run_main(self, keys):
        from unittest import mock
        import main
        from sankai.model import Game

        path = INTRO_OGG if HAS_OGG else tone_wav(self.tmp.name, seconds=10)
        made, resets, seen = [], [], []

        class Intro(IntroAudio):
            def __init__(self):
                super().__init__(path=path, enabled=True)
                made.append(self)

        class CountingGame(Game):
            def __init__(self):
                self.counting = False
                super().__init__()          # Game.__init__ ya llama a reset(): no se cuenta
                self.counting = True
                self.state = 'menu'

            def reset(self):
                if self.counting:
                    resets.append(1)
                super().reset()

        key = lambda k: pg.event.Event(pg.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
        script = [[]] + [[key(k)] for k in keys] + [[]]

        def fake_get(*a, **k):
            if made:
                intro = made[-1]
                vol = round(pg.mixer.music.get_volume(), 2) if intro.playing else None
                seen.append((intro.active, vol))
            return script.pop(0) if script else [pg.event.Event(pg.QUIT)]

        with mock.patch.object(main, 'IntroAudio', Intro), mock.patch.object(main, 'Game', CountingGame), \
                mock.patch('pygame.event.get', fake_get):
            main.main()
        return made[-1], resets, seen

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_enter_stops_intro_and_starts_game_once(self):
        intro, resets, seen = self.run_main([pg.K_RETURN])
        self.assertTrue(seen[0][0])           # sonaba al arrancar
        self.assertFalse(seen[-1][0])         # Enter la detuvo
        self.assertEqual(len(resets), 1)      # la partida empezó una sola vez
        self.assertFalse(intro.start())       # y no se repite

    def test_space_in_menu_stops_intro_without_starting(self):
        intro, resets, seen = self.run_main([pg.K_SPACE])
        self.assertTrue(seen[0][0])
        self.assertFalse(seen[-1][0])
        self.assertEqual(resets, [])

    def test_m_mutes_intro_inside_main(self):
        intro, resets, seen = self.run_main([pg.K_m])
        self.assertTrue(intro.muted)
        self.assertEqual(seen[0], (True, .5))     # antes de M: suena a su volumen (0.5)
        self.assertEqual(seen[-1], (True, 0.))    # tras M: sigue en curso, silenciada
        self.assertEqual(resets, [])


if __name__ == '__main__':
    unittest.main()
