import math, random, time
import pygame as pg
from .model import W, H, COLORS, NAMES, GOALS
from .geometry import transform, bezier
from .ui import hud
from .graphics import palette, sprites, anim, pixel_view
from .graphics.fx import FX
from .graphics.spirit_view import SpiritView
from .graphics.spirit import mix
from .graphics.boss_view import BossView
from .graphics.boss_fx import boss_title
from .ui import endscreen
from .ui.prologue_view import PrologueView
from .ui import display
from . import difficulty

class Renderer:
    """Dibuja el juego en un lienzo lógico de W×H y lo escala a la ventana. Solo lee g."""
    def __init__(self, screen):
        self.window = screen
        self.s = self.frame = pg.Surface((W, H))   # lienzo lógico: el juego siempre dibuja a W×H
        self._dest = None                           # zona escalada de la ventana (se recalcula al cambiarla)
        self._big = None                            # lienzo x2 intermedio para el escalado (se crea al primer uso)
        self.fonts = {}
        hud.reset_fonts()   # Fase 7: las fuentes cacheadas de una sesión anterior de pygame no son válidas
        self.backgrounds = [self.make_background(i) for i in range(4)]
        # Fase 2: canvas interno (temblor), efectos y sprites cacheados
        self.canvas = pg.Surface((W, H))
        self.fx = FX()
        self.fx_view = sprites.FXView((W, H))
        self.sprites = sprites.PersonCache()
        # Pixel art (si faltan los sprites, se usa el dibujo anterior)
        self.pixel = pixel_view.PixelView() if pixel_view.available() else None
        self.spirit = SpiritView((W, H))
        self.boss_view = BossView((W, H))
        self.prologue_view = PrologueView((W, H))
        self.clock = time.perf_counter
        self._last = None

    def text(self, text, x, y, size=20, color=(235,230,211), center=False):
        if size not in self.fonts:
            self.fonts[size] = pg.font.SysFont('dejavusans', size, bold=size>=24)
        img = self.fonts[size].render(text, True, color)
        self.s.blit(img, img.get_rect(center=(x,y)) if center else (x,y))

    def make_background(self, i):
        s = pg.Surface((W,H))
        pal = palette.LEVEL_BG
        base = pal[i]
        s.fill(base)
        rng = random.Random(75+i)
        # Patrón de chacana/andenería
        for y in range(100,H,36):
            for x in range(0,W,60):
                xx = x + (30 if y//36%2 else 0)
                c = tuple(max(0,min(255,v+rng.randint(-8,12))) for v in base)
                pg.draw.rect(s,c,(xx,y,57,33),border_radius=3)
        for x in range(45,W,85):
            pg.draw.rect(s,(83,78,69),(x,105,40,28))
            pg.draw.rect(s,(122,108,80),(x,108,40,5))
            pg.draw.rect(s,(83,78,69),(x,H-40,40,24))
        # Sello central
        for r in (70,95,120):
            pg.draw.circle(s,(92,79,59),(770,310),r,2)
        for j in range(12):
            a = j*math.pi/6
            pg.draw.polygon(s,(112,91,62), transform([(0,-7),(6,0),(0,7),(-6,0)], 770+math.cos(a)*108, 310+math.sin(a)*108, a))
        return s

    def glow(self, x, y, r, c):
        r = int(r)
        layer = pg.Surface((r*2+2, r*2+2), pg.SRCALPHA)
        for k in range(4,0,-1):
            pg.draw.circle(layer, (*c, 13+6*(4-k)), (r+1,r+1), max(1,r*k//4))
        self.s.blit(layer, (int(x)-r-1, int(y)-r-1))

    def person(self, x, y, c, ghost=False, sx=1, sy=1, alpha=255):
        img, qx, qy = self.sprites.get(c, ghost, sx, sy)
        pos = sprites.person_topleft(x, y, qx, qy)
        if alpha >= 255:
            self.s.blit(img, pos)
        else:
            img.set_alpha(alpha)
            self.s.blit(img, pos)
            img.set_alpha(255)   # None quitaría la transparencia por píxel

    def draw_boss(self, b, t):
        """Jefe del nivel: pixel art si está disponible; si no, el dibujo vectorial original."""
        if self.pixel is not None:   # jefes en pixel art: Illapa y Nina x3, la Sombra x4
            k = self.fx.boss_mix(b) if b.level == 3 else 0.
            glow = {1: COLORS[1], 2: COLORS[0]}.get(b.level) or mix(palette.SOMBRA, palette.SOMBRA_RAGE, k)
            self.glow(b.x, b.y, 80 if b.level < 3 else 110, glow)
            self.pixel.draw_boss(self.s, b, t, k)
            return
        # JEFE 1: ILLAPA (Nube de tormenta)
        if b.level == 1:
            self.glow(b.x, b.y, 80, COLORS[1])
            pg.draw.circle(self.s, palette.ILLAPA, (int(b.x), int(b.y)), 45)
            for i in range(3):
                angle = t * 2 + i * (math.pi * 2 / 3)
                px, py = b.x + math.cos(angle) * 50, b.y + math.sin(angle) * 50
                pg.draw.circle(self.s, (255,255,255), (int(px), int(py)), 15)
                
        # JEFE 2: NINA (Bola de fuego)
        elif b.level == 2:
            self.glow(b.x, b.y, 90, COLORS[0])
            for i in range(8):
                angle = t * 5 + i * (math.pi * 2 / 8)
                r = 30 + math.sin(t * 10 + i) * 10
                px, py = b.x + math.cos(angle) * r, b.y + math.sin(angle) * r
                pg.draw.circle(self.s, (255, 120, 50), (int(px), int(py)), 12)
            pg.draw.circle(self.s, (200, 40, 20), (int(b.x), int(b.y)), 35)
            
        # JEFE 3: SOMBRA DEL OLVIDO (Tigre oscuro)
        elif b.level == 3:
            k = self.fx.boss_mix(b)   # Fase 5: transición de fase en 0.5 s
            c = mix(palette.SOMBRA, palette.SOMBRA_RAGE, k)
            self.glow(b.x, b.y, 110, c)
            a = math.sin(t*3)*.035
            scale = 1 + math.sin(t*3)*.04
            def poly(points, color):
                pg.draw.polygon(self.s, color, transform(points, b.x, b.y, a, scale))
            
            base_col = mix(palette.SOMBRA_BODY, palette.SOMBRA_BODY_RAGE, k)
            poly([(-65,-25),(-58,-77),(-25,-53),(25,-53),(58,-77),(65,-25),(59,30),(32,58),(0,70),(-32,58),(-59,30)], base_col)
            
            for sign in (-1,1):
                poly([(sign*12,-52),(sign*23,-25),(sign*36,-51)], palette.OUTLINE)
                poly([(sign*61,-12),(sign*30,3),(sign*58,13)], palette.OUTLINE)
                poly([(sign*45,-17),(sign*12,-10),(sign*30,5)], c)
            poly([(-28,30),(0,17),(28,30),(16,50),(-16,50)], mix(palette.SOMBRA_FACE, palette.SOMBRA_FACE_RAGE, k))
            poly([(-12,25),(12,25),(0,37)], palette.OUTLINE)

    def draw(self, g, fps, prologue=None, intro=None):
        """Un cuadro completo: intro, prólogo o juego (con menú y pantallas finales), y lo presenta."""
        if intro is not None and not intro.done:   # intro a pantalla completa (video + texto)
            intro.draw(self.frame)
            self._present()
            return
        if prologue is not None and not prologue.done:   # Fase 6: prólogo en lugar del juego
            self.prologue_view.draw(self, prologue, self.clock())
            self._present()
            return
        now = self.clock()
        dt = 0. if self._last is None else min(.1, max(0., now - self._last))
        self._last = now
        self.fx.frame(g, dt)   # solo lee g
        screen, self.s = self.s, self.canvas
        try:
            self._draw_frame(g, fps)
        finally:
            self.s = screen
        ox, oy = self.fx.screen.offset
        if ox or oy:
            screen.fill(palette.OUTLINE)
        self.spirit.blit(screen, self.canvas, g, (ox, oy))   # temblor + distorsión de F
        if g.state != 'play':   # sobre la pantalla de victoria/derrota (p. ej. explosión del jefe)
            self.fx_view.particles(screen, self.fx.particles)
        self.fx_view.flash(screen, self.fx.screen.flash_alpha())
        self.fx_view.flash(screen, self.fx.screen.white_alpha(), white=True)
        self._present()

    def set_window(self, window):
        """Nueva superficie de ventana (p. ej. tras F11)."""
        self.window = window
        self._dest = None

    def _present(self):
        """Copia el lienzo lógico a la ventana; si su tamaño difiere, escala con franjas negras."""
        size = self.window.get_size()
        if size == (W, H):
            self.window.blit(self.frame, (0, 0))
            return
        if self._dest is None:
            self.window.fill((0, 0, 0))
            self._dest = self.window.subsurface(display.letterbox(*size, W, H))
        dw, dh = self._dest.get_size()
        if dw >= 2 * W or dh >= 2 * H:   # ventana enorme: basta el vecino más cercano
            pg.transform.scale(self.frame, (dw, dh), self._dest)
            return
        # Pixel art nítido sin deformar: x2 entero por vecino más cercano y luego reducción suave
        if self._big is None:
            self._big = pg.Surface((2 * W, 2 * H))
        pg.transform.scale(self.frame, self._big.get_size(), self._big)
        pg.transform.smoothscale(self._big, (dw, dh), self._dest)

    def _draw_frame(self, g, fps):
        self.s.blit(self.backgrounds[g.level], (0,0))
        tx, ty = g.target
        
        # Retorno de los Apus (Técnica Definitiva, Fase 4)
        if g.domain > 0:
            self.spirit.draw_world(self.s, g)

        # Dibujar Sello (Si no es nivel de jefe final puro)
        if g.level < 3:
            c = (245,210,110) if g.gate else COLORS[g.level]
            self.glow(tx,ty,65,c)
            pg.draw.polygon(self.s,c,transform([(0,-30),(23,0),(0,30),(-23,0)],tx,ty,g.stage_time))
            pg.draw.circle(self.s,(248,230,180),(int(tx),int(ty)),40,2)

        # Dibujar Jefe
        if g.boss:
            self.draw_boss(g.boss, g.stage_time)

        if g.level == 2:
            for p in g.plates:
                pg.draw.circle(self.s, COLORS[2], p, 37, 3)
                pg.draw.circle(self.s, (95,62,137), p, 27, 2)

        # Dibujar Enemigos (Variados por tipo)
        for e in g.enemies:
            if e.type == 0: # Melee (Rojizo, puntiagudo)
                self.glow(e.x, e.y, 30, (255, 80, 80))
                pg.draw.circle(self.s, (180, 40, 40), (int(e.x), int(e.y)), 18)
                pg.draw.polygon(self.s, (200, 50, 50), [(e.x-15, e.y+15), (e.x, e.y-25), (e.x+15, e.y+15)])
            elif e.type == 1: # Ranged (Azul, flotante)
                self.glow(e.x, e.y, 30, (100, 200, 255))
                pg.draw.circle(self.s, (50, 100, 200), (int(e.x), int(e.y)), 15)
                pg.draw.circle(self.s, (200, 230, 255), (int(e.x), int(e.y)), 8, 2)
            else: # Senoidal (Morado, alas)
                self.glow(e.x, e.y, 30, (200, 100, 255))
                pg.draw.circle(self.s, (120, 50, 180), (int(e.x), int(e.y)), 14)
                pg.draw.line(self.s, (200, 150, 255), (e.x, e.y), (e.x-20, e.y-10), 3)
                pg.draw.line(self.s, (200, 150, 255), (e.x, e.y), (e.x+20, e.y-10), 3)

        # Telegrafía de meteoros (Fase 5): por dónde caerán
        self.boss_view.telegraph(self.s, g)

        # Dibujar Proyectiles (Nuevos Efectos)
        for b in g.shots:
            if b.kind == 1: # Rayo de Illapa
                c = (115, 232, 255)
                pg.draw.line(self.s, c, (b.x, b.y), (b.x, b.y - 40), 4)
                pg.draw.line(self.s, (255,255,255), (b.x, b.y), (b.x, b.y - 20), 2)
            elif b.kind == 2: # Bola de Fuego de Nina
                self.glow(b.x, b.y, 15, (255, 100, 0))
                pg.draw.circle(self.s, (255, 200, 50), (int(b.x), int(b.y)), int(b.radius))
            elif b.kind == 3: # Meteoro Sombra
                self.glow(b.x, b.y, 20, (200, 0, 0))
                pg.draw.line(self.s, (100, 0, 0), (b.x, b.y), (b.x, b.y - b.vy*0.05), 5)
                pg.draw.circle(self.s, (50, 20, 40), (int(b.x), int(b.y)), int(b.radius))
            else: # Bala normal / Amiga
                c = (115, 232, 255) if b.friendly else (255, 132, 76)
                pg.draw.line(self.s, c, (b.x, b.y), (b.x - b.vx*.035, b.y - b.vy*.035), 3)
                pg.draw.circle(self.s, c, (int(b.x), int(b.y)), 6)

        # Eco de Killa
        ep = g.echo_position()
        if ep and self.pixel is not None: self.pixel.draw_echo(self.s, *ep, g.stage_time)
        elif ep: self.person(*ep, palette.KILLA, True)

        # Jugador (Fase 3: rastro de dash y pose según estado; solo lee g)
        if self.pixel is not None:
            self.pixel.draw_sayri(self.s, g)
        elif g.player_state == 'dash':
            for (hx, hy), a in anim.dash_trail(g.history):
                self.person(hx, hy, palette.SAYRI, alpha=a)
        if self.pixel is None:
            sx, sy, dx, dy = anim.pose(g.player_state, g.stage_time, g.cool[4], g.facing, g.history)
            if g.inv <= 0 or int(g.inv * 12) % 2 == 0:
                self.person(g.x + dx, g.y + dy, palette.SAYRI, sx=sx, sy=sy)
        
        if g.guard > 0:
            # Escudo de Illapa (Polígono en lugar de círculo)
            points = []
            for i in range(6):
                a = g.stage_time * 2 + i * math.pi / 3
                points.append((g.x + math.cos(a) * 65, g.y + math.sin(a) * 65))
            pg.draw.polygon(self.s, COLORS[1], points, 3)

        # Guía hacia la meta (Fase 1)
        hud.draw_goal_pulse(self.s, g)
        hud.draw_goal_arrow(self.s, g)

        # Efectos visuales (Habilidades)
        for e in g.effects:
            u = 1 - e.life / e.duration
            if e.kind == 0: # Onda expansiva de Nina
                radius = int(e.radius)
                if radius > 0:
                    pg.draw.circle(self.s, (255, 120, 0), (int(e.x), int(e.y)), radius, max(1, int(5*(1-u))))
                    pg.draw.circle(self.s, (255, 255, 100), (int(e.x), int(e.y)), radius, 2)
            else: # Otros efectos
                c = COLORS[e.kind % 3]
                radius = int(12 + u * 80)
                pg.draw.circle(self.s, c, (int(e.x), int(e.y)), radius, max(1, int(5*(1-u))))
                for j in range(14):
                    a = j * math.tau / 14 + u
                    px = e.x + math.cos(a) * radius
                    py = e.y + math.sin(a) * radius
                    pg.draw.circle(self.s, c, (int(px), int(py)), 2)
                if e.kind == 1: # Escudo Illapa (Bézier)
                    for j in range(4):
                        a = j * math.pi / 2
                        pts = [bezier((e.x,e.y), (e.x+math.cos(a+.6)*70, e.y+math.sin(a+.6)*70), (e.x+math.cos(a)*100, e.y+math.sin(a)*100), k/10) for k in range(11)]
                        pg.draw.lines(self.s, c, False, pts, 2)

        # Partículas de impacto (Fase 2); fuera de 'play' se dibujan en draw(), sobre el menú
        if g.state == 'play':
            self.fx_view.particles(self.s, self.fx.particles)

        # --- HUD (Interfaz de usuario) ---
        pg.draw.rect(self.s, (18,20,29), (0,0,W,98))
        self.text('SANKAI  /  ' + NAMES[g.level], 20, 10, 26)
        self.text(f'{int(g.remaining)//60:02d}:{int(g.remaining)%60:02d}', 860, 12, 30, (245,196,89))
        self.text(GOALS[g.level], 66, 48, 17)
        hud.draw_portrait(self.s)   # retrato de Sayri en la columna izquierda
        
        # Barras de Vida y Energía (Estilo Chacana)
        self.text('VIDA', 66, 75, 16)
        for i in range(g.max_hp):
            color = palette.SAYRI if i < g.hp else (50, 50, 50)
            pg.draw.rect(self.s, color, (116 + i*25, 78, 20, 12), border_radius=2)
            
        self.text('ENERGIA', 266, 75, 16)
        pg.draw.rect(self.s, (30, 30, 30), (336, 78, 150, 12), border_radius=2)
        pg.draw.rect(self.s, palette.ILLAPA, (336, 78, int(150 * g.energy / 100), 12), border_radius=2)

        hud.draw_seals(self.s, g.seals)   # tres iconos (Nina, Illapa, Killa) y "n/3" debajo
        self.text(f'PUNTOS {g.score}', 790, 75, 16)

        # Barra inferior de controles
        pg.draw.rect(self.s, (17,20,28), (0,H-37,W,37))
        self.text('WASD mover  |  J ataque  |  ESPACIO esquive  |  Q fuego  E reflejo  R eco  F retorno  |  F1 técnico', 12, H-29, 15)

        # Barra de habilidades (Fase 1); fuera del juego quedaría detrás de "ESC · Salir"
        if g.state == 'play':
            hud.draw_skill_bar(self.s, g)

        # HUD del Jefe Final
        if g.boss:
            label = f'{boss_title(g.level)}: {max(0, g.boss.hp)}/{g.boss.max_hp}'
            self.text(label, 480, 112, 18, center=True)
            lr = pg.Rect((0, 0), self.fonts[18].size(label)); lr.center = (480, 112)
            hud.draw_boss_badge(self.s, g.level, lr, hud.badge_flash(self.fx.phase_t))
            pg.draw.rect(self.s, (50, 20, 20), (380, 125, 200, 10))
            pg.draw.rect(self.s, (200, 50, 50), (380, 125, int(200 * g.boss.hp / g.boss.max_hp), 10))
            
        if g.debug:
            pg.draw.circle(self.s, (80,255,155), (int(g.x), int(g.y)), 17, 1)
            pg.draw.line(self.s, (80,255,155), (g.x,g.y), (g.x+g.facing[0]*70,g.y+g.facing[1]*70), 2)
            if len(g.history) > 1:
                pg.draw.lines(self.s, (80,255,155), False, list(g.history), 1)
            self.text(f'FPS {fps:.1f} | proyectiles {len(g.shots)} | partículas {len(self.fx.particles)} | paso 1/60', 20, 100, 15, (120,255,170))

        # Pantallas de Menú / Victoria / Derrota
        if g.state != 'play':
            layer = pg.Surface((W,H), pg.SRCALPHA)
            layer.fill((10,12,20,218))
            self.s.blit(layer,(0,0))
            self.text('SANKAI', 480, 105, 64, palette.HUD_GOLD, True)
            self.text('EL DESPERTAR DE LOS APUS', 480, 165, 27, center=True)
            
            if g.state == 'menu':
                lines = [
                    'Tres voces repitieron una mentira. La Sombra tomó forma.',
                    'Sayri debe recuperar los tres sellos y romper la ilusión.',
                    'Q: Nina · E: Illapa · R: Killa · F: Retorno de los Apus',
                    'WASD: mover · J: atacar · Espacio: esquivar',
                    'Acércate a cada sello cuando esté activado.'
                ]
                for i, line in enumerate(lines):
                    self.text(line, 480, 230 + i*36, 20, center=True)
                self.text(f'<  DIFICULTAD: {difficulty.LABELS[g.difficulty]}  >', 480, 420, 20, palette.HUD_GOLD, True)   # flechas izq./der.
                self.text('ENTER · COMENZAR', 480, 470, 25, palette.HUD_GOLD, True)
            else:
                # Fase 6: causa, sellos, puntuación y tiempo (mm:ss); ENTER parpadea
                endscreen.draw(self, g, self.clock())

            self.text('ESC · Salir', 480, 510, 17, center=True)