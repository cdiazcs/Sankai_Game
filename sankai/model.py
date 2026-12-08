from dataclasses import dataclass
from math import hypot,cos,sin,pi
from collections import deque
from .geometry import norm,reflect,clamp,lerp

W,H=960,600
LIMIT=270
COLORS=[(247,112,54),(84,194,255),(187,143,255)]
NAMES=['El santuario olvidado','La tormenta de Illapa','El retorno de los Apus','La Sombra del Olvido']
GOALS=['Nina: usa Q cerca del sello de piedra y recógelo','Illapa: refleja un proyectil con E y recoge el sello','Killa: espera en una placa, pulsa R y corre a la otra','Q cerca del jefe; E refleja; R deja un eco cerca; F y J']
@dataclass
class Shot:
    x:float; y:float; vx:float; vy:float; friendly:bool=False; life:float=5
@dataclass
class Enemy:
    x:float; y:float; hp:int=2; cooldown:float=1
@dataclass
class Effect:
    x:float; y:float; kind:int; life:float; duration:float
class Game:
    def __init__(self):
        self.state='menu'; self.debug=False; self.reset()
    def reset(self):
        self.elapsed=0.; self.hp=5; self.level=0; self.seals=0; self.score=0; self.energy=100.; self.used=set(); self.boss_hp=12; self.domain=0.; self.state='play'; self.enter(0)
    def enter(self,level):
        self.level=level; self.x,self.y=150.,310.; self.facing=(1.,0.); self.stage_time=0.; self.shots=[]; self.effects=[]; self.enemies=[Enemy(480,190),Enemy(680,440)] if level<3 else []; self.cool=[0.]*6; self.guard=0.; self.dash=0.; self.inv=0.; self.history=deque(maxlen=240); self.echo=[]; self.echo_age=0.; self.boss_tick=1.; self.shield=set(); self.domain=0.; self.gate=False; self.attack_kind=0
    @property
    def target(self): return (770.,310.)
    @property
    def plates(self): return ((370.,310.),(590.,310.))
    @property
    def remaining(self): return max(0.,LIMIT-self.elapsed)
    def finish_level(self):
        if self.level<3:
            self.seals+=1; self.score+=300; self.enter(self.level+1)
        else: self.state='win'
    def damage(self):
        if self.inv<=0 and self.dash<=0:
            self.hp-=1; self.inv=1.1
            if self.hp<=0: self.state='lose'
    def effect(self,kind,x=None,y=None,duration=.65):
        self.effects.append(Effect(self.x if x is None else x,self.y if y is None else y,kind,duration,duration))
    def cast(self,k):
        if self.state!='play' or self.cool[k]>0: return False
        if k<3 and k>self.level: return False
        if k==3 and (self.level!=3 or len(self.shield)!=3 or self.domain>0): return False
        cost=[15,10,20,0,0][k]
        if self.energy<cost:return False
        self.energy-=cost; self.cool[k]=[1.0,1.0,3.,20.,.3][k]; self.effect(k,duration=1.2 if k==3 else .65)
        if k==0:
            for e in self.enemies:
                if hypot(e.x-self.x,e.y-self.y)<155:e.hp-=2
            if hypot(self.target[0]-self.x,self.target[1]-self.y)<155:
                if self.level==0:self.gate=True
                if self.level==3:self.shield.add(0)
        elif k==1:self.guard=.85
        elif k==2:
            self.echo=list(self.history) or [(self.x,self.y)]; self.echo_age=0.
        elif k==3:self.domain=12.; self.inv=2.
        else:
            dx,dy=self.facing; self.shots.append(Shot(self.x,self.y,dx*460,dy*460,True,1.4))
        return True
    def echo_position(self):
        if not self.echo or self.echo_age>=4:return None
        # Reproduce recorded positions with interpolation at 60 samples/s; then hold last.
        f=min(len(self.echo)-1,self.echo_age*60); i=int(f)
        return lerp(self.echo[i],self.echo[min(i+1,len(self.echo)-1)],f-i)
    def update(self,dt,move=(0,0),actions=()):
        if self.state!='play':return
        self.elapsed+=dt; self.stage_time+=dt
        if self.elapsed>=LIMIT:self.state='lose';return
        for i in range(6):self.cool[i]=max(0,self.cool[i]-dt)
        self.inv=max(0,self.inv-dt); self.guard=max(0,self.guard-dt); self.dash=max(0,self.dash-dt); self.domain=max(0,self.domain-dt); self.energy=min(100,self.energy+24*dt)
        dx,dy=norm(*move)
        if dx or dy:self.facing=(dx,dy)
        if 'dash' in actions and self.cool[5]<=0:self.dash=.19;self.cool[5]=.8;self.effect(4)
        speed=620 if self.dash else 235
        self.x=clamp(self.x+dx*speed*dt,45,W-45);self.y=clamp(self.y+dy*speed*dt,125,H-65)
        self.history.append((self.x,self.y)); self.echo_age+=dt
        for key in actions:
            if isinstance(key,int):self.cast(key)
        ep=self.echo_position()
        if self.level==2 and ep:
            a,b=self.plates
            if (hypot(self.x-a[0],self.y-a[1])<42 and hypot(ep[0]-b[0],ep[1]-b[1])<42) or (hypot(self.x-b[0],self.y-b[1])<42 and hypot(ep[0]-a[0],ep[1]-a[1])<42):self.gate=True
        if self.level==3 and ep and hypot(ep[0]-self.target[0],ep[1]-self.target[1])<175 and hypot(self.x-ep[0],self.y-ep[1])>45:self.shield.add(2)
        for e in self.enemies:
            if e.hp<=0:continue
            nx,ny=norm(self.x-e.x,self.y-e.y); d=hypot(self.x-e.x,self.y-e.y)
            if d>110:e.x+=nx*55*dt;e.y+=ny*55*dt
            if d<25:self.damage()
            e.cooldown-=dt
            if e.cooldown<=0:
                e.cooldown=2.8;self.shots.append(Shot(e.x,e.y,nx*140,ny*140))
        self.enemies=[e for e in self.enemies if e.hp>0]
        if self.level in (1,3):
            self.boss_tick-=dt
            if self.boss_tick<=0:
                self.boss_tick=1.45 if self.level==1 else 1.2
                tx,ty=self.target; nx,ny=norm(self.x-tx,self.y-ty)
                self.shots.append(Shot(tx,ty,nx*220,ny*220))
                if self.level==3:
                    self.attack_kind=(self.attack_kind+1)%3
                    if self.attack_kind==0:
                        for i in range(10):
                            a=i*2*pi/10;self.shots.append(Shot(tx,ty,cos(a)*135,sin(a)*135))
        for s in self.shots:
            s.life-=dt;s.x+=s.vx*dt;s.y+=s.vy*dt
            d=hypot(s.x-self.x,s.y-self.y)
            if not s.friendly and self.guard>0 and d<65:
                nx,ny=norm(s.x-self.x,s.y-self.y)
                if s.vx*nx+s.vy*ny<0:
                    s.vx,s.vy=reflect((s.vx,s.vy),(nx,ny));s.friendly=True;s.life=4.;self.effect(1,s.x,s.y)
                    # The reflected bolt charges Illapa's seal immediately.
                    if self.level==1:self.gate=True
                    if self.level==3:self.shield.add(1)
            if not s.friendly and d<17:s.life=0;self.damage()
            if s.friendly and s.life>0:
                for e in self.enemies:
                    if hypot(s.x-e.x,s.y-e.y)<22:e.hp-=1;s.life=0;break
                if self.level==3 and self.domain>0 and s.life>0 and hypot(s.x-self.target[0],s.y-self.target[1])<55:
                    self.boss_hp-=1;s.life=0;self.effect(0,*self.target)
                    if self.boss_hp<=0:self.score+=1000;self.finish_level();return
        self.shots=[s for s in self.shots if s.life>0 and 0<s.x<W and 100<s.y<H]
        for e in self.effects:e.life-=dt
        self.effects=[e for e in self.effects if e.life>0]
        if self.level<3 and self.gate and hypot(self.x-self.target[0],self.y-self.target[1])<48:self.finish_level()
