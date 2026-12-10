import unittest
from types import SimpleNamespace

from sankai.model import Game
from sankai.ui import endscreen


class Cause(unittest.TestCase):
    def test_hp_zero(self):
        g = SimpleNamespace(hp=0, elapsed=40., state='lose')
        self.assertEqual(endscreen.defeat_cause(g), 'LA SOMBRA DEL OLVIDO PREVALECE: te quedaste sin fuerzas')
        self.assertEqual(endscreen.headline(g), ('LA SOMBRA DEL OLVIDO PREVALECE', 'te quedaste sin fuerzas'))

    def test_time_out(self):
        g = SimpleNamespace(hp=3, elapsed=270., state='lose')
        self.assertEqual(endscreen.defeat_cause(g), 'SE ACABÓ EL TIEMPO')
        self.assertEqual(endscreen.headline(g), ('SE ACABÓ EL TIEMPO', ''))

    def test_real_model_both_cases(self):
        g = Game(); g.state = 'play'; g.enemies = []
        g.hp, g.inv = 1, 0.
        g.damage()
        self.assertEqual(g.state, 'lose')
        self.assertTrue(endscreen.defeat_cause(g).startswith('LA SOMBRA'))
        g = Game(); g.state = 'play'; g.enemies = []
        g.elapsed = 269.99
        g.update(1 / 60)
        self.assertEqual(g.state, 'lose')
        self.assertEqual(endscreen.defeat_cause(g), 'SE ACABÓ EL TIEMPO')

    def test_victory(self):
        g = SimpleNamespace(hp=4, elapsed=100., state='win')
        self.assertEqual(endscreen.headline(g), ('EL EQUILIBRIO HA REGRESADO', ''))


class Format(unittest.TestCase):
    def test_mm_ss(self):
        self.assertEqual(endscreen.mm_ss(0), '00:00')
        self.assertEqual(endscreen.mm_ss(59.99), '00:59')
        self.assertEqual(endscreen.mm_ss(60), '01:00')
        self.assertEqual(endscreen.mm_ss(125.4), '02:05')
        self.assertEqual(endscreen.mm_ss(-3), '00:00')

    def test_final_time_capped(self):
        self.assertEqual(endscreen.final_time(SimpleNamespace(elapsed=300.)), '04:30')

    def test_stats(self):
        g = SimpleNamespace(seals=2, score=1300, elapsed=75.2)
        self.assertEqual(endscreen.stats(g), [('SELLOS', '2/3'), ('PUNTUACIÓN', '1300'), ('TIEMPO', '01:15')])

    def test_blink_range(self):
        self.assertTrue(all(0. <= endscreen.blink(t / 10) <= 1. for t in range(200)))


if __name__ == '__main__':
    unittest.main()
