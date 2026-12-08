import math,random
import pygame as pg
from .model import W,H,COLORS,NAMES,GOALS
from .geometry import transform,bezier

class Renderer:
    def __init__(self,screen):
        self.s=screen; self.fonts={};self.backgrounds=[self.make_background(i) for i in range(4)]
    def text(self,text,x,y,size=20,color=(235,230,211),center=False):
        if size not in self.fonts:self.fonts[size]=pg.font.SysFont('dejavusans',size,bold=size>=24)
        img=self.fonts[size].render(text,True,color);self.s.blit(img,img.get_rect(center=(x,y)) if center else (x,y))
    def make_background(self,i):
        s=pg.Surface((W,H));pal=[(35,48,44),(24,39,63),(43,30,60),(34,24,37)];base=pal[i];s.fill(base);rng=random.Random(75+i)
        for y in range(100,H,36):
            for x in range(0,W,60):
                xx=x+(30 if y//36%2 else 0);c=tuple(max(0,min(255,v+rng.randint(-8,12))) for v in base);pg.draw.rect(s,c,(xx,y,57,33),border_radius=3)
        for x in range(45,W,85):
            pg.draw.rect(s,(83,78,69),(x,105,40,28));pg.draw.rect(s,(122,108,80),(x,108,40,5));pg.draw.rect(s,(83,78,69),(x,H-40,40,24))
        for r in (70,95,120):pg.draw.circle(s,(92,79,59),(770,310),r,2)
        for j in range(12):
            a=j*math.pi/6;pg.draw.polygon(s,(112,91,62),transform([(0,-7),(6,0),(0,7),(-6,0)],770+math.cos(a)*108,310+math.sin(a)*108,a))
        return s
    def glow(self,x,y,r,c):
        r=int(r);layer=pg.Surface((r*2+2,r*2+2),pg.SRCALPHA)
        for k in range(4,0,-1):pg.draw.circle(layer,(*c,13+6*(4-k)),(r+1,r+1),max(1,r*k//4))
        self.s.blit(layer,(int(x)-r-1,int(y)-r-1))
    def person(self,x,y,c,ghost=False):
        layer=pg.Surface((68,76),pg.SRCALPHA);a=115 if ghost else 255
        pg.draw.ellipse(layer,(0,0,0,80),(12,54,44,13));pg.draw.polygon(layer,(*c,a),[(34,21),(13,47),(23,61),(45,61),(55,47)]);pg.draw.polygon(layer,(240,194,92,a),[(20,45),(34,36),(48,45),(34,53)],3);pg.draw.circle(layer,(207,154,111,a),(34,17),12);pg.draw.arc(layer,(34,26,34,a),(22,3,24,26),0,math.pi,8);pg.draw.rect(layer,(235,186,71,a),(22,14,24,4));pg.draw.line(layer,(250,231,167,a),(48,36),(58,12),4);self.s.blit(layer,(int(x)-34,int(y)-44))
    def tiger(self,x,y,t,weak):
        c=(255,161,75) if weak else (167,111,231);self.glow(x,y,100,c);a=math.sin(t*3)*.035;scale=1+math.sin(t*3)*.04
        def poly(points,color):pg.draw.polygon(self.s,color,transform(points,x,y,a,scale))
        poly([(-65,-25),(-58,-77),(-25,-53),(25,-53),(58,-77),(65,-25),(59,30),(32,58),(0,70),(-32,58),(-59,30)],(176,104,57) if weak else (69,44,100))
        for sign in (-1,1):
            poly([(sign*12,-52),(sign*23,-25),(sign*36,-51)],(30,26,39));poly([(sign*61,-12),(sign*30,3),(sign*58,13)],(30,26,39));poly([(sign*45,-17),(sign*12,-10),(sign*30,5)],c)
        poly([(-28,30),(0,17),(28,30),(16,50),(-16,50)],(220,194,160));poly([(-12,25),(12,25),(0,37)],(30,26,39))
    def draw(self,g,fps):
        self.s.blit(self.backgrounds[g.level],(0,0));tx,ty=g.target
        if g.domain>0:
            tint=pg.Surface((W,H),pg.SRCALPHA);tint.fill((140,65,175,54));self.s.blit(tint,(0,0));pg.draw.circle(self.s,(240,183,81),(480,340),240,3)
        if g.level<3:
            c=(245,210,110) if g.gate else COLORS[g.level];self.glow(tx,ty,65,c);pg.draw.polygon(self.s,c,transform([(0,-30),(23,0),(0,30),(-23,0)],tx,ty,g.stage_time));pg.draw.circle(self.s,(248,230,180),(int(tx),int(ty)),40,2)
        else:self.tiger(tx,ty,g.stage_time,g.domain>0)
        if g.level==2:
            for p in g.plates:pg.draw.circle(self.s,COLORS[2],p,37,3);pg.draw.circle(self.s,(95,62,137),p,27,2)
        for e in g.enemies:self.glow(e.x,e.y,30,(195,89,143));pg.draw.circle(self.s,(131,62,109),(int(e.x),int(e.y)),17);pg.draw.circle(self.s,(255,198,166),(int(e.x),int(e.y)),8,2)
        for b in g.shots:
            c=(115,232,255) if b.friendly else (255,132,76);pg.draw.line(self.s,c,(b.x,b.y),(b.x-b.vx*.035,b.y-b.vy*.035),3);pg.draw.circle(self.s,c,(int(b.x),int(b.y)),5)
        ep=g.echo_position()
        if ep:self.person(*ep,COLORS[2],True)
        if g.inv<=0 or int(g.inv*12)%2==0:self.person(g.x,g.y,(185,59,55))
        if g.guard>0:pg.draw.circle(self.s,COLORS[1],(int(g.x),int(g.y)),65,3)
        for e in g.effects:
            u=1-e.life/e.duration;c=COLORS[e.kind%3];radius=int(12+u*(150 if e.kind==0 else 80));pg.draw.circle(self.s,c,(int(e.x),int(e.y)),radius,max(1,int(5*(1-u))))
            for j in range(14):
                a=j*math.tau/14+u;px=e.x+math.cos(a)*radius;py=e.y+math.sin(a)*radius;pg.draw.circle(self.s,c,(int(px),int(py)),2)
            if e.kind==1:
                for j in range(4):
                    a=j*math.pi/2;pts=[bezier((e.x,e.y),(e.x+math.cos(a+.6)*70,e.y+math.sin(a+.6)*70),(e.x+math.cos(a)*100,e.y+math.sin(a)*100),k/10) for k in range(11)];pg.draw.lines(self.s,c,False,pts,2)
        pg.draw.rect(self.s,(18,20,29),(0,0,W,98));self.text('SANKAI  /  '+NAMES[g.level],20,10,26);self.text(f'{int(g.remaining)//60:02d}:{int(g.remaining)%60:02d}',860,12,30,(245,196,89));self.text(GOALS[g.level],20,48,17);self.text(f'VIDA {g.hp}/5   ENERGIA {int(g.energy)}   SELLOS {g.seals}/3',20,75,16);self.text(f'PUNTOS {g.score}',790,75,16)
        pg.draw.rect(self.s,(17,20,28),(0,H-37,W,37));self.text('WASD mover  |  J ataque  |  ESPACIO esquive  |  Q fuego  E reflejo  R eco  F retorno  |  F1 técnico',12,H-29,15)
        if g.level==3:self.text(f'Protecciones rotas: {len(g.shield)}/3    Jefe: {g.boss_hp}/12    Retorno: {g.domain:.1f}s',480,112,18,center=True)
        if g.debug:
            pg.draw.circle(self.s,(80,255,155),(int(g.x),int(g.y)),17,1);pg.draw.line(self.s,(80,255,155),(g.x,g.y),(g.x+g.facing[0]*70,g.y+g.facing[1]*70),2)
            if len(g.history)>1:pg.draw.lines(self.s,(80,255,155),False,list(g.history),1)
            self.text(f'FPS {fps:.1f} | proyectiles {len(g.shots)} | partículas {len(g.effects)*14} | paso 1/60',20,100,15,(120,255,170))
        if g.state!='play':
            layer=pg.Surface((W,H),pg.SRCALPHA);layer.fill((10,12,20,218));self.s.blit(layer,(0,0));self.text('SANKAI',480,105,64,(245,193,90),True);self.text('EL DESPERTAR DE LOS APUS',480,165,27,center=True)
            if g.state=='menu':
                lines=['Tres voces repitieron una mentira. La Sombra tomó forma.','Sayri debe recuperar los tres sellos y romper la ilusión.','Q: Nina · E: Illapa · R: Killa · F: Retorno de los Apus','WASD: mover · J: atacar · Espacio: esquivar','Acércate a cada sello cuando esté activado.']
            else:lines=['EL EQUILIBRIO HA REGRESADO' if g.state=='win' else 'LA SOMBRA DEL OLVIDO PREVALECE',f'Puntuación: {g.score}  |  Sellos: {g.seals}/3',f'Tiempo: {min(g.elapsed,270):.1f} segundos']
            for i,line in enumerate(lines):self.text(line,480,230+i*36,20,center=True)
            self.text('ENTER · '+('COMENZAR' if g.state=='menu' else 'VOLVER A JUGAR'),480,470,25,(245,193,90),True);self.text('ESC · Salir',480,510,17,center=True)
