"""Dibujo del HUD de habilidades y de la guía hacia la meta."""
import math
import pygame as pg

from ..model import W, H
from ..graphics import palette
from . import guide, avatars

SKILL_KEYS = ('Q', 'E', 'R', 'F')
SKILL_NAMES = ('Nina', 'Illapa', 'Killa', 'Apus')
# F no tiene divinidad en COLORS: usa el dorado del HUD
SKILL_COLORS = (palette.NINA, palette.ILLAPA, palette.KILLA, palette.HUD_GOLD)
# Avatar de cada tarjeta; el Retorno de los Apus (F) es la técnica de Sayri
SKILL_AVATARS = ('nina', 'illapa', 'killa', 'sayri')

CARD_W, CARD_H, CARD_GAP = 58, 52, 10
BAR_W = CARD_W * 4 + CARD_GAP * 3
BAR_X = (W - BAR_W) // 2
BAR_Y = H - 37 - CARD_H - 6           # justo encima de la franja de controles
BAR_RECT = pg.Rect(BAR_X, BAR_Y, BAR_W, CARD_H)
FADED_ALPHA = 85                      # si el jugador pasa por detrás, la barra se aclara

AVATAR, AVATAR_GAP = 40, 4            # avatar encima de cada tarjeta
AVATAR_Y = BAR_Y - AVATAR - AVATAR_GAP
SKILL_AREA = pg.Rect(BAR_X, AVATAR_Y, BAR_W, BAR_Y + CARD_H - AVATAR_Y)   # tarjetas + avatares
COOLDOWN_SHADE = .45                  # brillo del avatar en enfriamiento
LOCKED_SHADE = .25                    # brillo del avatar aún bloqueado (además, en gris)

# HUD superior (coordenadas que usa render.py)
PORTRAIT_RECT = pg.Rect(16, 56, 36, 36)            # retrato de Sayri, a la izquierda de VIDA
SEAL_GODS = ('nina', 'illapa', 'killa')            # sello 1, 2 y 3 (finish_level de niveles 0, 1, 2)
SEAL_COLORS = (palette.NINA, palette.ILLAPA, palette.KILLA)
SEAL_R = 12
SEAL_CENTERS = ((528, 66), (560, 66), (592, 66))
SEAL_COUNT_POS = (560, 88)                         # "0/3" debajo de los iconos
SEAL_OFF = (60, 60, 66)

# Insignia del jefe junto a su etiqueta
BOSS_AVATAR = 40
BOSS_AVATARS = {1: 'illapa', 2: 'nina', 3: 'sombra'}   # el dios de cada jefe; la Sombra en el final
BOSS_BAR_X = 380                                   # x de la barra de vida del jefe en render.py
BOSS_FLASH = .35                                   # s del destello al cambiar de fase

GUIDE_COLOR = (245, 210, 110)

_fonts = {}


def reset_fonts():
    """Vacía la caché de fuentes. Tras pg.quit() + pg.init() las Font viejas quedan
    inválidas y renderizarlas provoca un access violation; Renderer llama a esto al crearse."""
    _fonts.clear()


def _font(size):
    if size not in _fonts:
        _fonts[size] = pg.font.SysFont('dejavusans', size, bold=True)
    return _fonts[size]


def _blit_text(surface, text, center, size, color):
    img = _font(size).render(text, True, color)
    surface.blit(img, img.get_rect(center=center))


def _dim(color, f=.35):
    return tuple(int(c * f) for c in color)


_shaded = {}


def shaded(img, f, gray=False):
    """Copia de img más oscura (f = brillo 0..1) y opcionalmente en gris; con caché.
    No vuelve a cargar el PNG: parte de la superficie que dio avatars.load()."""
    key = (id(img), f, gray)
    if key not in _shaded:
        out = pg.transform.grayscale(img) if gray else img.copy()
        v = int(255 * f)
        out.fill((v, v, v, 255), special_flags=pg.BLEND_RGBA_MULT)
        _shaded[key] = out
    return _shaded[key]


def skill_avatar_rect(k):
    """Rectángulo (en pantalla) del avatar encima de la tarjeta k."""
    x = BAR_X + k * (CARD_W + CARD_GAP) + (CARD_W - AVATAR) // 2
    return pg.Rect(x, AVATAR_Y, AVATAR, AVATAR)


def skill_avatar_state(k, g):
    """'ready', 'cooldown' o 'locked', con la misma lógica de guide.py que las tarjetas."""
    if guide.skill_locked(k, g.level, len(g.shield)):
        return 'locked'
    if guide.cooldown_fraction(g.cool[k], guide.COOLDOWN_MAX[k]) > 0:
        return 'cooldown'
    return 'ready'


def draw_skill_bar(surface, g):
    """Tarjetas Q/E/R/F con su avatar: listas, en enfriamiento (se vacían) o bloqueadas."""
    dy = BAR_Y - AVATAR_Y                  # las tarjetas van debajo de los avatares
    layer = pg.Surface(SKILL_AREA.size, pg.SRCALPHA)
    for k in range(4):
        x0 = k * (CARD_W + CARD_GAP)
        locked = guide.skill_locked(k, g.level, len(g.shield))
        frac = guide.cooldown_fraction(g.cool[k], guide.COOLDOWN_MAX[k])
        color = SKILL_COLORS[k]
        ready = not locked and frac <= 0

        # Avatar: completo si está lista, atenuado en enfriamiento, gris si está bloqueada
        ax = x0 + (CARD_W - AVATAR) // 2
        pg.draw.rect(layer, (22, 24, 34, 215), (ax, 0, AVATAR, AVATAR), border_radius=8)
        img = avatars.load(SKILL_AVATARS[k], AVATAR)
        state = skill_avatar_state(k, g)
        if state == 'cooldown':
            img = shaded(img, COOLDOWN_SHADE)
        elif state == 'locked':
            img = shaded(img, LOCKED_SHADE, gray=True)
        layer.blit(img, (ax, 0))
        edge = color if ready else (_dim(color) if locked else _dim(color, .6))
        pg.draw.rect(layer, edge, (ax, 0, AVATAR, AVATAR), 2 if ready else 1, border_radius=8)

        bg = (22, 24, 34, 215) if not locked else (18, 18, 22, 190)
        pg.draw.rect(layer, bg, (x0, dy, CARD_W, CARD_H), border_radius=6)
        border = color if ready else (_dim(color) if locked else _dim(color, .6))
        pg.draw.rect(layer, border, (x0, dy, CARD_W, CARD_H), 2 if ready else 1, border_radius=6)

        cx, cy, r = x0 + CARD_W // 2, dy + 21, 15
        if locked:
            pg.draw.circle(layer, (60, 60, 66), (cx, cy), r, 2)
            _blit_text(layer, SKILL_KEYS[k], (cx, cy), 15, (90, 90, 96))
        else:
            pg.draw.circle(layer, _dim(color, .3), (cx, cy), r, 3)
            if frac > 0:
                # Anillo que se vacía: el arco restante es la fracción de cooldown pendiente.
                # Dos pasadas con radios distintos para tapar los huecos de pg.draw.arc.
                start = math.pi / 2
                for rr in (r, r - 1):
                    pg.draw.arc(layer, color, (cx - rr, cy - rr, 2 * rr, 2 * rr),
                                start, start + frac * math.tau, 3)
            else:
                pg.draw.circle(layer, color, (cx, cy), r)   # lista: disco relleno
            _blit_text(layer, SKILL_KEYS[k], (cx, cy), 15, (24, 22, 30) if ready else (150, 148, 140))
        _blit_text(layer, SKILL_NAMES[k], (cx, dy + CARD_H - 9), 11,
                   (90, 90, 96) if locked else (210, 205, 190))

    player = pg.Rect(int(g.x) - 34, int(g.y) - 44, 68, 76)  # misma caja que Renderer.person
    if player.colliderect(SKILL_AREA):
        layer.set_alpha(FADED_ALPHA)
    surface.blit(layer, SKILL_AREA.topleft)


# ---------- HUD superior: retrato de Sayri y sellos (los llama render.py) ----------

def draw_portrait(surface, rect=PORTRAIT_RECT):
    """Retrato de Sayri con marco dorado."""
    frame = rect.inflate(4, 4)
    pg.draw.rect(surface, palette.OUTLINE, frame, border_radius=6)
    surface.blit(avatars.load('sayri', rect.w), rect.topleft)
    pg.draw.rect(surface, palette.HUD_GOLD, frame, 2, border_radius=6)


def seal_rect(i):
    cx, cy = SEAL_CENTERS[i]
    return pg.Rect(cx - SEAL_R, cy - SEAL_R, 2 * SEAL_R, 2 * SEAL_R)


_seal_icons = {}


def seal_icon(i, on):
    """Icono redondo del sello i: avatar del dios recortado en círculo; en gris si está apagado."""
    key = (i, on)
    if key not in _seal_icons:
        d = 2 * SEAL_R
        icon = pg.Surface((d, d), pg.SRCALPHA)
        pg.draw.circle(icon, palette.OUTLINE if on else (30, 30, 34), (SEAL_R, SEAL_R), SEAL_R)
        face = avatars.load(SEAL_GODS[i], d)
        if not on:
            face = shaded(face, LOCKED_SHADE, gray=True)
        icon.blit(face, (0, 0))
        mask = pg.Surface((d, d), pg.SRCALPHA)
        pg.draw.circle(mask, (255, 255, 255, 255), (SEAL_R, SEAL_R), SEAL_R)
        icon.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MIN)          # recorte circular
        pg.draw.circle(icon, SEAL_COLORS[i] if on else SEAL_OFF, (SEAL_R, SEAL_R), SEAL_R, 2)
        _seal_icons[key] = icon
    return _seal_icons[key]


def draw_seals(surface, seals):
    """Tres iconos (Nina, Illapa, Killa) encendidos según g.seals y el número debajo."""
    for i in range(3):
        surface.blit(seal_icon(i, i < seals), seal_rect(i).topleft)
    _blit_text(surface, f'{seals}/3', SEAL_COUNT_POS, 13, (210, 205, 190))


def seal_count_rect(seals=0):
    img = _font(13).size(f'{seals}/3')
    r = pg.Rect(0, 0, *img)
    r.center = SEAL_COUNT_POS
    return r


# ---------- insignia del jefe ----------

def boss_badge_rect(label_rect):
    """A la izquierda de la etiqueta y de la barra de vida del jefe, sin tocarlas."""
    x = min(label_rect.left, BOSS_BAR_X) - 8 - BOSS_AVATAR
    return pg.Rect(x, label_rect.top + 2, BOSS_AVATAR, BOSS_AVATAR)   # su destello no invade el HUD


def badge_flash(phase_t, duration=BOSS_FLASH):
    """1 justo al cambiar de fase y 0 tras `duration` s (phase_t viene de FX.phase_t)."""
    if phase_t is None or phase_t >= duration or duration <= 0:
        return 0.
    return 1. - phase_t / duration


def draw_boss_badge(surface, level, label_rect, flash=0.):
    """Avatar del jefe junto a su etiqueta; flash (0..1) es el destello del cambio de fase."""
    rect = boss_badge_rect(label_rect)
    color = palette.BOSS_COLORS.get(level, palette.SOMBRA)
    pg.draw.rect(surface, palette.OUTLINE, rect.inflate(4, 4), border_radius=8)
    surface.blit(avatars.load(BOSS_AVATARS.get(level, 'sombra'), BOSS_AVATAR), rect.topleft)
    if flash > 0:
        glow = pg.Surface(rect.size, pg.SRCALPHA)
        glow.fill((*palette.SOMBRA_RAGE, int(170 * flash)))
        surface.blit(glow, rect.topleft)
        pg.draw.rect(surface, palette.SPIRIT_WHITE, rect.inflate(8, 8), 2, border_radius=10)
    pg.draw.rect(surface, palette.SOMBRA_RAGE if flash > 0 else color, rect.inflate(4, 4), 2, border_radius=8)


def draw_goal_pulse(surface, g):
    if g.state != 'play':
        return
    tx, ty = g.target
    p = guide.pulse(g.stage_time)
    r = int(50 + 12 * p)
    layer = pg.Surface((r * 2 + 4, r * 2 + 4), pg.SRCALPHA)
    pg.draw.circle(layer, (*GUIDE_COLOR, int(70 + 130 * p)), (r + 2, r + 2), r, 3)
    surface.blit(layer, (int(tx) - r - 2, int(ty) - r - 2))


def draw_goal_arrow(surface, g):
    if g.state != 'play':
        return
    origin = (g.x, g.y)
    if not guide.should_show_arrow(origin, g.target):
        return
    start, tip, (dx, dy) = guide.arrow_segment(origin, g.target)
    pg.draw.line(surface, GUIDE_COLOR, start, tip, 4)
    px, py = -dy, dx
    head = [tip,
            (tip[0] - dx * 14 + px * 9, tip[1] - dy * 14 + py * 9),
            (tip[0] - dx * 14 - px * 9, tip[1] - dy * 14 - py * 9)]
    pg.draw.polygon(surface, GUIDE_COLOR, head)
