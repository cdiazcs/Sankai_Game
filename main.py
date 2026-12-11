import sys
import time
try:
    import pygame as pg
except ImportError:
    sys.exit('Instala Pygame: python -m pip install -r requirements.txt')
from sankai.model import Game,W,H,LIMIT
from sankai import difficulty
from sankai.render import Renderer
from sankai.ui import display
from sankai.audio.sfx import Sfx
from sankai.ui.intro_screen import IntroScreen
from sankai.graphics.prologue import Prologue

def main():
    pg.mixer.pre_init(22050,-16,1,256); pg.init(); sfx=Sfx(); size=display.window_size(display.start_scale(*pg.display.get_desktop_sizes()[0],W,H),W,H); full=False
    screen=pg.display.set_mode(size);pg.display.set_caption('SANKAI | El despertar de los Apus');clock=pg.time.Clock();g=Game();g.state='menu';r=Renderer(screen);acc=0;pending=[];running=True;started=None;intro=IntroScreen();prologue=None
    while running:
        dt=min(clock.tick(60)/1000,.1);intro.update(dt)
        if prologue is not None and not prologue.done:prologue.update(dt)
        for e in pg.event.get():
            if e.type==pg.QUIT:running=False
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE:running=False
                elif e.key==pg.K_F1:g.debug=not g.debug
                elif e.key==pg.K_m:intro.set_muted(sfx.toggle_mute())
                elif e.key==pg.K_F11:
                    full=not full; screen=pg.display.set_mode((0,0),pg.FULLSCREEN) if full else pg.display.set_mode(size); r.set_window(screen)
                elif e.key==pg.K_RETURN and not intro.done:intro.finish()
                elif e.key==pg.K_RETURN and prologue is not None and not prologue.done:prologue.press()
                elif e.key==pg.K_RETURN and g.state=='menu' and prologue is None:prologue=Prologue()
                elif e.key==pg.K_RETURN and g.state!='play':g.reset();acc=0;pending=[];started=time.monotonic()
                elif e.key in (pg.K_LEFT,pg.K_RIGHT) and g.state=='menu' and intro.done and prologue is None:g.difficulty=difficulty.cycle(g.difficulty,1 if e.key==pg.K_RIGHT else -1)
                elif g.state=='play':
                    mapping={pg.K_q:0,pg.K_e:1,pg.K_r:2,pg.K_f:3,pg.K_SPACE:'dash'}
                    if e.key in mapping:pending.append(mapping[e.key])
        if prologue is not None and prologue.done and g.state=='menu':g.reset();acc=0;pending=[];started=time.monotonic()
        keys=pg.key.get_pressed();move=(int(keys[pg.K_d] or keys[pg.K_RIGHT])-int(keys[pg.K_a] or keys[pg.K_LEFT]),int(keys[pg.K_s] or keys[pg.K_DOWN])-int(keys[pg.K_w] or keys[pg.K_UP]))
        acc+=dt
        while acc>=1/60:
            actions=pending[:];pending.clear()
            if keys[pg.K_j]:actions.append(4)
            g.update(1/60,move,actions);acc-=1/60
        sfx.observe(g)
        if g.state=='play' and started is not None:
            g.elapsed=max(g.elapsed,time.monotonic()-started)
            if g.elapsed>=LIMIT:g.state='lose'
        r.draw(g,clock.get_fps(),prologue=prologue,intro=intro);pg.display.flip()
    pg.quit()
if __name__=='__main__':main()
