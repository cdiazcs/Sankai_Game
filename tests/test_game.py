import unittest
from math import pi
from sankai.geometry import reflect,transform,lerp,bezier,norm
from sankai.model import Game,Shot,LIMIT

class Geometry(unittest.TestCase):
    def test_reflection(self):self.assertEqual(reflect((-3,2),(1,0)),(3,2))
    def test_rotation(self):
        x,y=transform([(1,0)],2,3,pi/2,2)[0];self.assertAlmostEqual(x,2);self.assertAlmostEqual(y,5)
    def test_interpolation(self):self.assertEqual(lerp((0,0),(10,20),.5),(5,10))
    def test_bezier(self):self.assertEqual(bezier((0,0),(2,2),(4,0),.5),(2,1))
    def test_normalization(self):self.assertEqual(norm(0,0),(0.,0.))
class Campaign(unittest.TestCase):
    def test_campaign(self):
        g=Game();g.x,g.y=g.target;g.update(1/60,actions=(0,));self.assertEqual(g.level,1)
        g.x,g.y=710,310;g.shots=[Shot(750,310,-100,0)];g.update(1/60,actions=(1,));self.assertTrue(g.gate)
        g.x,g.y=g.target;g.update(1/60);self.assertEqual(g.level,2)
        g.history.extend([(370,310)]*240);g.x,g.y=590,310;g.update(1/60,actions=(2,));self.assertTrue(g.gate)
        g.x,g.y=g.target;g.update(1/60);self.assertEqual(g.seals,3);self.assertEqual(g.level,3)
        g.x,g.y=700,310;g.update(1/60,actions=(0,));self.assertIn(0,g.shield)
        g.shots=[Shot(750,310,-100,0)];g.update(1/60,actions=(1,));self.assertIn(1,g.shield)
        g.history.clear();g.history.extend([(770,310)]*240);g.x,g.y=650,310;g.update(1/60,actions=(2,));self.assertEqual(g.shield,{0,1,2})
        g.update(1/60,actions=(3,));self.assertGreater(g.domain,0)
        for _ in range(12):
            g.shots=[Shot(720,310,460,0,True)];g.update(1/60)
        self.assertEqual(g.state,'win')
    def test_timeout(self):
        g=Game();g.elapsed=LIMIT-.01;g.update(1/60);self.assertEqual(g.state,'lose')
    def test_defeat(self):
        g=Game();g.hp=1;g.damage();self.assertEqual(g.state,'lose')
    def test_locked_skill(self):self.assertFalse(Game().cast(2))
    def test_domain_locked(self):
        g=Game();g.enter(3);self.assertFalse(g.cast(3))
    def test_energy(self):
        g=Game();g.energy=0;self.assertFalse(g.cast(0))
    def test_dash_independent(self):
        g=Game();g.update(1/60,(1,0),('dash',4));self.assertGreater(g.dash,0);self.assertTrue(g.shots)
    def test_reset(self):
        g=Game();g.hp=1;g.enter(3);g.reset();self.assertEqual((g.hp,g.level,g.seals),(5,0,0))
if __name__=='__main__':unittest.main()
