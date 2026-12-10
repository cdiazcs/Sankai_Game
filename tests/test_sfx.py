import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import random
import unittest
from unittest import mock

from sankai.model import Game
from sankai.audio import sfx
from sankai.audio.sfx import (RATE, RECIPES, SfxWatch, Sfx, envelope, mix, noise, samples_for,
                              shape, to_pcm16, tone)


class TestSynthesis(unittest.TestCase):
    def test_samples_in_range(self):
        for wave in ('sine', 'square', 'tri'):
            s = tone(440, .1, wave, 880)
            self.assertTrue(all(-1. <= v <= 1. for v in s), wave)
        self.assertTrue(all(-1. <= v <= 1. for v in noise(.1, 3)))
        for name, recipe in RECIPES.items():
            s = recipe(RATE)
            self.assertTrue(all(-1. <= v <= 1. for v in s), name)
            self.assertGreater(max(abs(v) for v in s), .05, name)     # no es silencio

    def test_duration(self):
        self.assertEqual(len(tone(440, .25)), samples_for(.25))
        self.assertEqual(samples_for(.25), RATE // 4)
        self.assertEqual(len(noise(.5)), RATE // 2)
        self.assertEqual(len(mix((1., tone(440, .1)), (1., noise(.3)))), samples_for(.3))
        self.assertEqual(len(to_pcm16([0.] * 100, channels=2)), 100 * 2 * 2)
        for name, recipe in RECIPES.items():
            self.assertLessEqual(len(recipe(RATE)) / RATE, 1.3, name)   # efectos cortos

    def test_envelope_starts_and_ends_at_zero(self):
        for n in (2, 50, 2205, 22050):
            env = envelope(n, .01, .1)
            self.assertEqual(len(env), n)
            self.assertEqual(env[0], 0.)
            self.assertEqual(env[-1], 0.)
            self.assertTrue(all(0. <= v <= 1. for v in env))
        for name, recipe in RECIPES.items():
            s = recipe(RATE)
            self.assertEqual(s[0], 0., name)
            self.assertEqual(s[-1], 0., name)

    def test_noise_is_deterministic_and_does_not_touch_global_random(self):
        random.seed(123)
        before = random.getstate()
        a = noise(.05, seed=9)
        for recipe in RECIPES.values():
            recipe(RATE)
        self.assertEqual(random.getstate(), before)
        self.assertEqual(a, noise(.05, seed=9))

    def test_pcm16_clips(self):
        data = to_pcm16([2., -2., 0.])
        self.assertEqual(len(data), 6)
        self.assertEqual(shape([5.] * 10, gain=1.)[5], 1.)


def play_game():
    g = Game()
    g.reset()
    return g


class TestWatch(unittest.TestCase):
    def test_attack_and_dash_detected_from_state(self):
        g = play_game()
        w = SfxWatch()
        w.observe(g)
        g.update(1 / 60, actions=[4])
        self.assertIn('attack', w.observe(g))
        self.assertEqual(w.observe(g), [])                # sin cambios, sin eventos
        g.update(1 / 60, actions=['dash'])
        self.assertIn('dash', w.observe(g))

    def test_held_attack_repeats(self):
        g = play_game()
        w = SfxWatch()
        w.observe(g)
        count = 0
        for _ in range(60):                               # J mantenida 1 s
            g.update(1 / 60, actions=[4])
            count += w.observe(g).count('attack')
        self.assertGreaterEqual(count, 2)

    def test_nina_hurt_seal(self):
        g = play_game()
        w = SfxWatch()
        w.observe(g)
        g.update(1 / 60, actions=[0])
        self.assertIn('nina', w.observe(g))
        g.inv = g.dash = 0
        g.damage()
        self.assertIn('hurt', w.observe(g))
        g.finish_level()
        self.assertIn('seal', w.observe(g))

    def test_win_lose_and_boss(self):
        g = play_game()
        w = SfxWatch()
        g.enter(3)
        w.observe(g)
        g.boss.phase = 2
        self.assertIn('phase', w.observe(g))
        g.boss.hp = 0
        self.assertIn('boss_down', w.observe(g))
        g.finish_level()
        self.assertIn('win', w.observe(g))
        g2 = play_game()
        w2 = SfxWatch()
        w2.observe(g2)
        g2.inv = g2.dash = 0
        g2.hp = 1
        w2.observe(g2)
        g2.damage()
        self.assertEqual(w2.observe(g2), ['hurt', 'lose'])

    def test_watch_does_not_modify_game(self):
        g = play_game()
        before = dict(vars(g))
        w = SfxWatch()
        for _ in range(3):
            w.observe(g)
        self.assertEqual({k: v for k, v in vars(g).items()}, before)

    def test_menu_to_play_is_silent(self):
        g = Game()
        g.state = 'menu'
        w = SfxWatch()
        w.observe(g)
        g.reset()
        self.assertEqual(w.observe(g), [])


class TestSfxPlayback(unittest.TestCase):
    def setUp(self):
        import pygame as pg
        pg.mixer.pre_init(RATE, -16, 1, 256)
        pg.init()

    def tearDown(self):
        import pygame as pg
        pg.quit()

    def test_dummy_audio_builds_all_sounds(self):
        s = Sfx()
        self.assertTrue(s.available)
        self.assertEqual(set(s.sounds), set(RECIPES))
        self.assertAlmostEqual(s.sounds['attack'].get_volume(), sfx.VOLUME, places=2)
        self.assertTrue(s.play('seal'))

    def test_m_toggles_mute(self):
        s = Sfx()
        self.assertFalse(s.muted)
        self.assertTrue(s.toggle_mute())
        self.assertFalse(s.play('attack'))
        self.assertFalse(s.toggle_mute())
        self.assertTrue(s.play('attack'))

    def test_no_audio_device_is_silent(self):
        import pygame as pg
        pg.mixer.quit()
        with mock.patch.object(pg.mixer, 'init', side_effect=pg.error('No available audio device')):
            s = Sfx()
        self.assertFalse(s.available)
        self.assertFalse(s.play('attack'))
        s.toggle_mute()
        s.toggle_mute()
        g = play_game()
        s.observe(g)
        g.update(1 / 60, actions=[4])
        self.assertEqual(s.observe(g), ['attack'])        # detecta, pero no suena ni falla


if __name__ == '__main__':
    unittest.main()
