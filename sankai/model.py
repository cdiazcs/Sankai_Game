from dataclasses import dataclass, field
from math import hypot, cos, sin, pi, atan2, sqrt
from collections import deque
import random
from .geometry import norm, reflect, clamp, lerp, distance, get_angle, bezier
from . import difficulty as diff

W, H = 960, 600
LIMIT = 270
COLORS = [(247,112,54),(84,194,255),(187,143,255)]
NAMES = ['El santuario olvidado','La tormenta de Illapa','El retorno de los Apus','La Sombra del Olvido']
GOALS = ['Nina: pulsa Q para onda expansiva y recoge el sello','Illapa: refleja proyectiles con E y recoge el sello','Killa: usa R para el clon y písale las dos placas','Derrota al jefe final usando todas tus habilidades']

@dataclass
class Shot:
    x: float
    y: float
    vx: float
    vy: float
    friendly: bool = False
    life: float = 5
    radius: float = 8
    kind: int = 0 # 0=Bola normal, 1=Rayo, 2=Fuego, 3=Espiral, 4=Bezier
    # Para ataques especiales
    timer: float = 0
    origin_x: float = 0
    origin_y: float = 0

@dataclass
class Enemy:
    x: float
    y: float
    hp: int = 3
    cooldown: float = 1.5
    type: int = 0 # 0=Melee, 1=Ranged, 2=Onda Senoidal
    state: str = "idle"
    stun_timer: float = 0
    phase_time: float = 0

@dataclass
class Boss:
    x: float
    y: float
    hp: int
    max_hp: int
    level: int
    attack_timer: float = 2.0
    phase: int = 1
    attack_pattern: int = 0
    spiral_angle: float = 0

@dataclass
class Effect:
    x: float
    y: float
    kind: int
    life: float
    duration: float
    radius: float = 0
    damage: bool = True     # False: solo visual (destello de impacto)
    hits: set = field(default_factory=set)   # objetivos ya golpeados por esta onda

class Game:
    def __init__(self, difficulty=diff.DEFAULT):
        self.difficulty = diff.check(difficulty)   # se conserva al reintentar
        self.state = 'menu'
        self.debug = False
        self.reset()

    def reset(self):
        self.elapsed = 0.
        self.hp = self.max_hp = diff.player_hp(self.difficulty)
        self.level = 0
        self.seals = 0
        self.score = 0
        self.energy = 100.
        self.domain = 0.
        self.state = 'play'
        self.enter(0)

    def enter(self, level):
        self.level = level
        self.x, self.y = 150., 310.
        self.facing = (1., 0.)
        self.player_state = "idle"
        self.stage_time = 0.
        self.shots = []
        self.effects = []
        self.cool = [0.] * 6
        self.guard = 0.
        self.dash = 0.
        self.inv = 0.
        self.history = deque(maxlen=240)
        self.echo = []
        self.echo_age = 0.
        self.shield = set()
        self.domain = 0.
        self.gate = False
        
        self.enemies = []
        self.boss = None

        # CONFIGURACIÓN DE NIVELES Y ENEMIGOS
        if level == 0: # Santuario (Enemigos básicos)
            self.enemies = [Enemy(600, 200, 3, 2.0, 1), Enemy(700, 400, 3, 2.0, 0)]
        elif level == 1: # Tormenta (Enemigos con ondas y Jefe 1)
            self.enemies = [Enemy(500, 150, 2, 0, 2), Enemy(600, 450, 2, 0, 2)] # Enemigos senoidales
            hp = diff.boss_hp(self.difficulty, 1); self.boss = Boss(800, 300, hp, hp, 1)
        elif level == 2: # Retorno de Apus (Jefe 2 - Fuego)
            self.enemies = [Enemy(400, 200, 2, 0, 0), Enemy(400, 400, 2, 0, 0)]
            hp = diff.boss_hp(self.difficulty, 2); self.boss = Boss(800, 300, hp, hp, 2)
        elif level == 3: # Jefe Final (Sombra)
            hp = diff.boss_hp(self.difficulty, 3); self.boss = Boss(750, 300, hp, hp, 3)

    @property
    def boss_hp(self):
        return self.boss.hp if self.boss else 0

    @property
    def target(self): 
        return (770., 310.) if not self.boss else (self.boss.x, self.boss.y)

    @property
    def plates(self): 
        return ((370., 310.), (590., 310.))

    @property
    def remaining(self): 
        return max(0., LIMIT - self.elapsed)

    def finish_level(self):
        if self.level < 3:
            self.seals += 1
            self.score += 300
            self.enter(self.level + 1)
        else:
            self.state = 'win'

    def damage(self, amount=1):
        if self.inv <= 0 and self.dash <= 0:
            self.hp -= amount
            self.inv = 1.0 
            self.player_state = "hurt"
            self.effect(5, duration=0.3) 
            if self.hp <= 0:
                self.hp = 0
                self.state = 'lose'

    def effect(self, kind, x=None, y=None, duration=.65, radius=0, damage=True):
        self.effects.append(Effect(self.x if x is None else x, self.y if y is None else y, kind, duration, duration, radius, damage))

    def cast(self, k):
        if self.state != 'play' or self.cool[k] > 0: return False
        if k < 3 and k > self.level: return False
        if k == 3 and (self.level != 3 or len(self.shield) != 3 or self.domain > 0): return False
        
        cost = [15, 10, 20, 0, 0][k]
        if self.energy < cost: return False
        
        self.energy -= cost
        self.cool[k] = [1.0, 1.0, 3., 20., .3][k]
        
        if k == 0: # NINA: Onda Expansiva (Ahora crece con el tiempo)
            self.effect(k, duration=0.6, radius=50) # Empezará a crecer en update()
            if self.level == 0: self.gate = True
            if self.level == 3: self.shield.add(0)
            
        elif k == 1: # ILLAPA: Escudo Reflectante
            self.guard = 1.2
            self.effect(k, duration=1.2, radius=65)
            
        elif k == 2: # KILLA: Clon de Eco
            self.echo = list(self.history) or [(self.x, self.y)]
            self.echo_age = 0.
            self.effect(k, duration=1.5)
            
        elif k == 3: # DEFINTIVA
            self.domain = 12.
            self.inv = 3. 
            self.effect(k, duration=2.0, radius=300)
            
        else: # Ataque Básico
            dx, dy = self.facing
            # Ataque en ráfaga de 3 (como un combo)
            for i in range(3):
                offset_angle = atan2(dy, dx) + (i - 1) * 0.2
                self.shots.append(Shot(self.x, self.y, cos(offset_angle)*500, sin(offset_angle)*500, True, 1.0, radius=8, kind=0))
            self.player_state = "attack"
            self.cool[4] = 0.4 
            
        return True

    def echo_position(self):
        if not self.echo or self.echo_age >= 4: return None
        f = min(len(self.echo) - 1, self.echo_age * 60)
        i = int(f)
        return lerp(self.echo[i], self.echo[min(i+1, len(self.echo)-1)], f - i)

    def update(self, dt, move=(0,0), actions=()):
        if self.state != 'play': return
        
        self.elapsed += dt
        self.stage_time += dt
        if self.elapsed >= LIMIT: 
            self.state = 'lose'
            return

        for i in range(6): self.cool[i] = max(0, self.cool[i] - dt)
        self.inv = max(0, self.inv - dt)
        self.guard = max(0, self.guard - dt)
        self.dash = max(0, self.dash - dt)
        self.domain = max(0, self.domain - dt)
        self.energy = min(100, self.energy + 25 * dt)

        # Movimiento
        dx, dy = norm(*move)
        if dx or dy:
            self.facing = (dx, dy)
            if self.dash <= 0 and (self.player_state != "attack" or self.cool[4] <= 0):
                self.player_state = "run"
        else:
            if self.dash <= 0 and (self.player_state != "attack" or self.cool[4] <= 0):
                self.player_state = "idle"

        if 'dash' in actions and self.cool[5] <= 0:
            self.dash = 0.25
            self.cool[5] = 0.8
            self.player_state = "dash"
            self.effect(4, duration=0.3)
            self.inv = max(self.inv, 0.15)
            
        speed = 750 if self.dash else 260
        self.x = clamp(self.x + dx * speed * dt, 45, W - 45)
        self.y = clamp(self.y + dy * speed * dt, 125, H - 65)
        
        self.history.append((self.x, self.y))
        self.echo_age += dt

        for key in actions:
            if isinstance(key, int): self.cast(key)

        # --- ACTUALIZACIÓN DE HABILIDADES ---
        # La onda de Nina crece en radio
        for e in self.effects:
            if e.kind == 0:
                e.radius += 300 * dt
                if not e.damage: continue   # destello de impacto: no hace daño
                for en in self.enemies:   # cada onda golpea una sola vez a cada objetivo
                    if id(en) not in e.hits and distance((en.x, en.y), (e.x, e.y)) < e.radius and en.hp > 0:
                        e.hits.add(id(en))
                        en.hp -= 1
                        en.stun_timer = 0.5
                if self.boss and self.boss.hp > 0 and 'boss' not in e.hits:
                    if distance((self.boss.x, self.boss.y), (e.x, e.y)) < e.radius:
                        e.hits.add('boss')
                        self.boss.hp -= 1
                        if self.boss.hp <= 0:   # igual que con el disparo
                            self.score += 1000
                            self.finish_level()
                            return

        # Eco de Killa
        ep = self.echo_position()
        if self.level == 2 and ep:
            a, b = self.plates
            if (distance((self.x, self.y), a) < 42 and distance(ep, b) < 42) or \
               (distance((self.x, self.y), b) < 42 and distance(ep, a) < 42):
                self.gate = True
        if self.level == 3 and ep and distance(ep, self.target) < 175 and distance((self.x, self.y), ep) > 45:
            self.shield.add(2)

        # --- IA DE ENEMIGOS (Ondas Senoidales) ---
        for e in self.enemies:
            if e.hp <= 0: continue
            if e.stun_timer > 0:
                e.stun_timer -= dt
                continue
            
            e.phase_time += dt
            dist_to_player = distance((e.x, e.y), (self.x, self.y))
            nx, ny = norm(self.x - e.x, self.y - e.y)
            
            if e.type == 0: # Melee (Persigue)
                if dist_to_player > 40:
                    e.x += nx * 130 * dt
                    e.y += ny * 130 * dt
                elif e.cooldown <= 0:
                    self.damage()
                    e.cooldown = 1.5
            elif e.type == 1: # Ranged (Dispara)
                if dist_to_player < 200: e.x -= nx * 80 * dt
                elif dist_to_player > 350: e.x += nx * 80 * dt
                
                e.cooldown -= dt
                if e.cooldown <= 0 and dist_to_player < 450:
                    e.cooldown = diff.shot_cooldown(self.difficulty, 2.5)
                    angle = get_angle((e.x, e.y), (self.x, self.y))
                    self.shots.append(Shot(e.x, e.y, cos(angle)*300, sin(angle)*300, False, 3.0, 6))
            elif e.type == 2: # Onda Senoidal (Se mueve en zigzag y dispara curvo)
                e.x -= 100 * dt # Avanza hacia la izquierda
                # Movimiento senoidal: y = base + A * sin(w * t)
                e.y += cos(e.phase_time * 5) * 150 * dt 
                
                e.cooldown -= dt
                if e.cooldown <= 0:
                    e.cooldown = diff.shot_cooldown(self.difficulty, 1.8)
                    # Trayectoria de Bézier (Curva)
                    p0 = (e.x, e.y)
                    p1 = (e.x - 150, e.y + (random.random() - 0.5) * 300)
                    p2 = (self.x, self.y)
                    self.shots.append(Shot(p0[0], p0[1], 0, 0, False, 3.0, 8, kind=4, timer=0, origin_x=p1[0], origin_y=p1[1]))

        self.enemies = [e for e in self.enemies if e.hp > 0 and e.x > -100]

        # --- LÓGICA DE JEFES (PATRONES MATEMÁTICOS) ---
        if self.boss and self.boss.hp > 0:
            self.boss.attack_timer -= dt
            if self.boss.hp < self.boss.max_hp * 0.5:
                self.boss.phase = 2
                
            # JEFE 1: ILLAPA (Tormenta)
            if self.boss.level == 1:
                if self.boss.attack_timer <= 0:
                    self.boss.attack_timer = diff.shot_cooldown(self.difficulty, 1.5 if self.boss.phase == 1 else 1.0)
                    if self.boss.phase == 1:
                        # Rayos cayendo del cielo (Lluvia vertical)
                        for i in range(4):
                            rx = random.randint(100, W-100)
                            self.shots.append(Shot(rx, 0, 0, 450, False, 5.0, 10, kind=1)) # kind=1 Rayo
                    else:
                        # Anillo expansivo de rayos
                        for i in range(16):
                            a = i * (2*pi/16)
                            self.shots.append(Shot(self.boss.x, self.boss.y, cos(a)*200, sin(a)*200, False, 4.0, 8, kind=1))

            # JEFE 2: NINA (Fuego)
            elif self.boss.level == 2:
                if self.boss.attack_timer <= 0:
                    self.boss.attack_timer = diff.shot_cooldown(self.difficulty, 0.1 if self.boss.phase == 2 else 0.2)
                    # Ataque en Espiral (Usando coordenadas polares)
                    self.boss.spiral_angle += 0.5
                    for arm in range(3 if self.boss.phase == 1 else 5): # Más brazos en fase 2
                        angle = self.boss.spiral_angle + (arm * 2*pi / (3 if self.boss.phase == 1 else 5))
                        self.shots.append(Shot(self.boss.x, self.boss.y, cos(angle)*180, sin(angle)*180, False, 5.0, 12, kind=2))

            # JEFE 3: SOMBRA DEL OLVIDO
            elif self.boss.level == 3:
                # El jefe se mueve en un patrón de Lissajous
                self.boss.x = 700 + cos(self.stage_time * 1.5) * 150
                self.boss.y = 300 + sin(self.stage_time * 2.0) * 150
                
                if self.boss.attack_timer <= 0:
                    self.boss.attack_timer = diff.shot_cooldown(self.difficulty, 1.8 if self.boss.phase == 1 else 1.2)
                    self.boss.attack_pattern = (self.boss.attack_pattern + 1) % 2
                    
                    if self.boss.attack_pattern == 0:
                        # Lluvia de meteoros (Aleatoria con ligera predicción)
                        for _ in range(8 if self.boss.phase == 2 else 5):
                            rx = self.x + (random.random() - 0.5) * 200
                            self.shots.append(Shot(rx, 0, 0, 350, False, 4.0, 15, kind=3))
                    else:
                        # Ráfaga dirigida al jugador
                        angle = get_angle((self.boss.x, self.boss.y), (self.x, self.y))
                        for i in range(-2, 3):
                            a = angle + i * 0.15
                            self.shots.append(Shot(self.boss.x, self.boss.y, cos(a)*400, sin(a)*400, False, 3.0, 10, kind=0))

        # --- ACTUALIZACIÓN DE PROYECTILES (Física y Colisiones) ---
        for s in self.shots:
            s.life -= dt
            s.timer += dt
            
            # Comportamiento especial según el tipo
            if s.kind == 4: # Curva de Bézier (Enemigo tipo 2)
                # Evaluamos la curva con t (de 0 a 1)
                t = clamp(s.timer / 2.0, 0, 1)
                p0 = (s.x, s.y) # En la práctica, deberíamos guardar el origen real
                p1 = (s.origin_x, s.origin_y)
                p2 = (self.x, self.y)
                # Nota: Para un Bézier perfecto, necesitas guardar la posición inicial fija. 
                # Para simplificar y que sea dinámico, apuntamos al jugador.
                nx, ny = norm(p2[0] - s.x, p2[1] - s.y)
                s.vx += nx * 400 * dt
                s.vy += ny * 400 * dt
                s.vx *= 0.95 # Fricción
                s.vy *= 0.95
            elif s.kind == 1: # Rayos (caen rápido)
                s.vy += 800 * dt # Gravedad
            elif s.kind == 3: # Meteoros
                s.vy += 400 * dt

            s.x += s.vx * dt
            s.y += s.vy * dt
            
            if not s.friendly:
                # Colisión con Escudo de Illapa
                if self.guard > 0 and distance((s.x, s.y), (self.x, self.y)) < 75:
                    nx, ny = norm(s.x - self.x, s.y - self.y)
                    if s.vx * nx + s.vy * ny < 0:
                        s.vx, s.vy = reflect((s.vx, s.vy), (nx, ny))
                        s.friendly = True
                        s.life = 4.
                        self.effect(1, s.x, s.y, duration=0.4, radius=30)
                        if self.level == 1: self.gate = True
                        if self.level == 3: self.shield.add(1)
                        
                # Daño al jugador
                elif distance((s.x, s.y), (self.x, self.y)) < (17 + s.radius):
                    s.life = 0
                    self.damage()
                    
            elif s.friendly and s.life > 0:
                # Daño a enemigos
                for e in self.enemies:
                    if distance((s.x, s.y), (e.x, e.y)) < (22 + s.radius):
                        e.hp -= 1
                        e.stun_timer = 0.2
                        s.life = 0
                        break
                # Daño al Jefe
                if self.boss and self.boss.hp > 0 and s.life > 0:
                    if distance((s.x, s.y), (self.boss.x, self.boss.y)) < 50:
                        self.boss.hp -= 1
                        s.life = 0
                        self.effect(0, s.x, s.y, duration=0.3, damage=False)
                        if self.boss.hp <= 0:
                            self.score += 1000
                            self.finish_level()
                            return

        # Limpieza
        self.shots = [s for s in self.shots if s.life > 0 and -50 < s.x < W+50 and -50 < s.y < H+50]
        for e in self.effects: e.life -= dt
        self.effects = [e for e in self.effects if e.life > 0]

        if self.level < 3 and self.gate and distance((self.x, self.y), self.target) < 48:
            self.finish_level()