import sys
import time
try:
    import pygame as pg
except ImportError:
    sys.exit('Instala Pygame: python -m pip install -r requirements.txt')
from sankai.model import Game,W,H
from sankai.render import Renderer

def main():
    pg.init(); screen=pg.display.set_mode((W,H));pg.display.set_caption('SANKAI | El despertar de los Apus');clock=pg.time.Clock();g=Game();g.state='menu';r=Renderer(screen);acc=0;pending=[];running=True;started=None
    while running:
        dt=min(clock.tick(60)/1000,.1)
        for e in pg.event.get():
            if e.type==pg.QUIT:running=False
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE:running=False
                elif e.key==pg.K_F1:g.debug=not g.debug
                elif e.key==pg.K_RETURN and g.state!='play':g.reset();acc=0;pending=[];started=time.monotonic()
                elif g.state=='play':
                    mapping={pg.K_q:0,pg.K_e:1,pg.K_r:2,pg.K_f:3,pg.K_SPACE:'dash'}
                    if e.key in mapping:pending.append(mapping[e.key])
        keys=pg.key.get_pressed();move=(int(keys[pg.K_d] or keys[pg.K_RIGHT])-int(keys[pg.K_a] or keys[pg.K_LEFT]),int(keys[pg.K_s] or keys[pg.K_DOWN])-int(keys[pg.K_w] or keys[pg.K_UP]))
        acc+=dt
        while acc>=1/60:
            actions=pending[:];pending.clear()
            if keys[pg.K_j]:actions.append(4)
            g.update(1/60,move,actions);acc-=1/60
        if g.state=='play' and started is not None:
            g.elapsed=max(g.elapsed,time.monotonic()-started)
            if g.elapsed>=270:g.state='lose'
        r.draw(g,clock.get_fps());pg.display.flip()
    pg.quit()
if __name__=='__main__':main()
