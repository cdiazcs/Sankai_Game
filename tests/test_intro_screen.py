import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pygame as pg

from sankai.model import W, H
from sankai.audio.sfx import Sfx, VOLUME as SFX_VOLUME
from sankai.ui import intro_screen
from sankai.ui.intro_screen import IntroScreen, frame_index, FOLDER, FRAME_COUNT, FPS, VIDEO_SIZE

ROOT = Path(__file__).resolve().parents[1]
HAS_FRAMES = any(FOLDER.glob('frame_*.jpg'))
HAS_OGG = (FOLDER / 'intro.ogg').is_file()


def bright(c):
    return sum(c[:3]) > 60


class TestFrameIndex(unittest.TestCase):
    def test_frame_zero_at_start_and_after_10s(self):
        self.assertEqual(FRAME_COUNT / FPS, 10)
        self.assertEqual(frame_index(0.), 0)
        self.assertEqual(frame_index(1 / FPS + 1e-9), 1)
        self.assertEqual(frame_index(9.99), FRAME_COUNT - 1)
        self.assertEqual(frame_index(10.), 0)
        self.assertEqual(frame_index(25.), frame_index(5.))

    def test_injected_time_drives_frame(self):
        s = IntroScreen(audio=False)
        s.update(2.5)
        self.assertEqual(frame_index(s.time()), int(2.5 * FPS))
        s.finish()
        s.update(5.)                                  # terminada, el tiempo ya no avanza
        self.assertEqual(s.time(), 2.5)


class TestIntroScreen(unittest.TestCase):
    def setUp(self):
        pg.mixer.pre_init(22050, -16, 1, 256)
        pg.init()
        pg.display.set_mode((W, H))
        self.surf = pg.Surface((W, H))
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        pg.quit()
        self.tmp.cleanup()

    def test_nothing_loaded_on_creation(self):
        s = IntroScreen()
        self.assertIsNone(s.blobs)
        self.assertFalse(s.started)

    def test_audio_flag(self):
        self.assertTrue(intro_screen.PROVENANCE_CONFIRMED)    # activado por decisión del equipo
        s = IntroScreen(audio=False)                          # con el interruptor apagado, muda
        s.draw(self.surf)
        self.assertFalse(s.music)

    def test_without_frames_or_audio_draws_black_and_text(self):
        s = IntroScreen(folder=self.tmp.name, audio=True)
        for _ in range(3):
            s.update(1 / 60)
            s.draw(self.surf)
        self.assertFalse(s.music)
        self.assertEqual(self.surf.get_at((W // 2, H // 2))[:3], (0, 0, 0))
        bottom = [self.surf.get_at((x, y)) for x in range(W // 2 - 150, W // 2 + 150) for y in range(H - 25, H - 5)]
        self.assertTrue(any(bright(c) for c in bottom))      # "ENTER · continuar   ESC · salir"
        s.finish()
        s.finish()
        self.assertTrue(s.done)

    @unittest.skipUnless(HAS_FRAMES, 'sin fotogramas en assets/intro')
    def test_video_centered_with_bars(self):
        s = IntroScreen(audio=False)
        s.update(3.)
        s.draw(self.surf)
        self.assertEqual(len(s.blobs), FRAME_COUNT)
        self.assertEqual(s._image.get_size(), VIDEO_SIZE)
        self.assertEqual(self.surf.get_at((W // 2, 10))[:3], (0, 0, 0))            # franja superior
        video = pg.image.tobytes(self.surf.subsurface((0, 30, 960, 540)), 'RGB')
        self.assertGreater(len(set(video[::997])), 10)                            # hay imagen

    @unittest.skipUnless(HAS_FRAMES, 'sin fotogramas en assets/intro')
    def test_same_time_same_image_and_no_global_random(self):
        random.seed(5)
        state = random.getstate()
        shots = []
        for _ in range(2):
            s = IntroScreen(audio=False)
            s.update(4.2)
            s.draw(self.surf)
            shots.append(pg.image.tobytes(self.surf, 'RGB'))
        self.assertEqual(shots[0], shots[1])
        self.assertEqual(random.getstate(), state)

    @unittest.skipUnless(HAS_OGG, 'sin assets/intro/intro.ogg')
    def test_audio_loops_from_zero_and_m_mutes_without_touching_sfx(self):
        from unittest import mock
        sfx = Sfx()
        before = {k: v.get_volume() for k, v in sfx.sounds.items()}
        s = IntroScreen(audio=True)
        with mock.patch.object(pg.mixer.music, 'play', wraps=pg.mixer.music.play) as play:
            s.draw(self.surf)
        self.assertTrue(s.music)
        self.assertEqual(play.call_args.kwargs, {'loops': -1})           # bucle, sin start=
        self.assertAlmostEqual(pg.mixer.music.get_volume(), intro_screen.VOLUME, places=2)
        s.set_muted(sfx.toggle_mute())
        self.assertEqual(pg.mixer.music.get_volume(), 0.)
        self.assertEqual({k: v.get_volume() for k, v in sfx.sounds.items()}, before)
        self.assertTrue(all(abs(v - SFX_VOLUME) < .01 for v in before.values()))
        s.set_muted(sfx.toggle_mute())
        self.assertAlmostEqual(pg.mixer.music.get_volume(), intro_screen.VOLUME, places=2)
        s.finish()
        self.assertFalse(pg.mixer.music.get_busy())

    @unittest.skipUnless(HAS_OGG, 'sin assets/intro/intro.ogg')
    def test_audio_lasts_exactly_the_clip(self):
        self.assertAlmostEqual(pg.mixer.Sound(str(FOLDER / 'intro.ogg')).get_length(), FRAME_COUNT / FPS, places=3)

    def test_no_audio_device_does_not_raise(self):
        code = ('import pygame as pg; pg.init(); s = pg.Surface((960, 600));'
                'from sankai.ui.intro_screen import IntroScreen;'
                'i = IntroScreen(audio=True); i.update(1.); i.draw(s); i.set_muted(True); i.finish();'
                'print("music", i.music)')
        env = dict(os.environ, SDL_AUDIODRIVER='noexiste', SDL_VIDEODRIVER='dummy')
        out = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env,
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('music False', out.stdout)


class TestFlowInMain(unittest.TestCase):
    """main.main() real con teclas inyectadas: intro --Enter--> menú --Enter--> partida."""

    def run_main(self, keys, max_calls=40):
        from unittest import mock
        import main
        from sankai.model import Game

        screens, resets, log = [], [], []

        class Screen(IntroScreen):
            def __init__(self):
                super().__init__()
                screens.append(self)

        class CountingGame(Game):
            def __init__(self):
                self.counting = False
                super().__init__()          # Game.__init__ ya llama a reset(): no se cuenta
                self.counting = True

            def reset(self):
                if self.counting:
                    resets.append(1)
                super().reset()

        games = []

        class Tracked(CountingGame):
            def __init__(self):
                super().__init__()
                games.append(self)

        key = lambda k: pg.event.Event(pg.KEYDOWN, key=k, mod=0, unicode='', scancode=0)
        script = [[]] + [[key(k)] for k in keys] + [[]]
        calls = [0]

        def fake_get(*a, **k):
            calls[0] += 1
            if calls[0] > max_calls:
                raise AssertionError('main.main() no terminó')
            if screens and games:
                log.append((screens[-1].done, games[-1].state, len(resets)))
            if script:
                return script.pop(0)
            return [pg.event.Event(pg.QUIT)] if keys and keys[-1] != pg.K_ESCAPE else []

        with mock.patch.object(main, 'IntroScreen', Screen), mock.patch.object(main, 'Game', Tracked), \
                mock.patch('pygame.event.get', fake_get):
            main.main()
        return screens[-1], log, calls[0]

    def test_enter_goes_intro_menu_game(self):
        intro, log, _ = self.run_main([pg.K_RETURN, pg.K_RETURN])
        self.assertEqual(log[0], (False, 'menu', 0))       # arranca en la intro
        self.assertEqual(log[1], (False, 'menu', 0))
        self.assertEqual(log[2], (True, 'menu', 0))        # 1.er Enter: menú, sin partida
        self.assertEqual(log[3], (True, 'play', 1))        # 2.º Enter: partida, una sola vez
        self.assertEqual(log[-1][2], 1)
        self.assertFalse(intro.music)                      # el audio de la intro se cortó

    def test_esc_exits_from_intro(self):
        intro, log, calls = self.run_main([pg.K_ESCAPE])
        self.assertFalse(intro.done)
        self.assertLess(calls, 10)

    def test_esc_exits_from_menu(self):
        intro, log, calls = self.run_main([pg.K_RETURN, pg.K_ESCAPE])
        self.assertTrue(intro.done)
        self.assertEqual(log[-1][1], 'menu')
        self.assertLess(calls, 10)


if __name__ == '__main__':
    unittest.main()
