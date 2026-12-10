import unittest

from sankai.graphics import prologue as pr
from sankai.graphics.prologue import Prologue, Panel


class Typing(unittest.TestCase):
    def test_one_char_every_004(self):
        p = Prologue()
        self.assertEqual(p.visible_chars(), 0)
        p.update(.04)
        self.assertEqual(p.visible_chars(), 1)
        p.update(.04 * 4)
        self.assertEqual(p.visible_chars(), 5)
        self.assertEqual(p.text(), p.panel.text[:5])

    def test_never_exceeds_text(self):
        p = Prologue()
        p.update(.04 * (len(p.panel.text) - 1))
        self.assertLessEqual(p.visible_chars(), len(p.panel.text))
        self.assertEqual(p.index, 0)


class Enter(unittest.TestCase):
    def test_first_enter_completes_second_advances(self):
        p = Prologue()
        p.update(.1)
        p.press()
        self.assertTrue(p.complete())
        self.assertEqual(p.index, 0)
        p.press()
        self.assertEqual(p.index, 1)
        self.assertEqual(p.visible_chars(), 0)

    def test_auto_advance_after_hold(self):
        p = Prologue()
        p.press()                       # texto completo
        p.update(pr.HOLD_TIME - .05)
        self.assertEqual(p.index, 0)
        p.update(.1)
        self.assertEqual(p.index, 1)

    def test_closes_after_last_with_fade(self):
        p = Prologue()
        for _ in range(2):
            p.press(); p.press()
        self.assertEqual(p.index, 2)
        p.press(); p.press()            # completa y cierra el tercero
        self.assertIsNotNone(p.closing)
        self.assertFalse(p.done)
        self.assertEqual(p.fade_alpha(), 0)
        p.update(pr.FADE_TIME / 2)
        self.assertTrue(0 < p.fade_alpha() < 255)
        p.press()                       # Enter durante el fundido no hace nada
        p.update(pr.FADE_TIME / 2 + .01)
        self.assertTrue(p.done)
        self.assertEqual(p.index, 2)

    def test_full_story_length(self):
        """Sin pulsar nada, el prólogo dura unos 10 s."""
        p, t = Prologue(), 0.
        while not p.done and t < 30:
            p.update(1 / 60); t += 1 / 60
        self.assertTrue(p.done)
        self.assertTrue(8. <= t <= 13., t)

    def test_three_voices(self):
        self.assertEqual([x.voice for x in pr.PANELS], ['NINA', 'ILLAPA', 'KILLA'])
        p = Prologue([Panel('NINA', 'ab')])
        p.update(.1)
        p.press()
        self.assertIsNotNone(p.closing)


if __name__ == '__main__':
    unittest.main()
