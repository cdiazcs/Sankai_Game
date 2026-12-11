"""Sprites de pixel art como cuadrículas de texto.

Cada carácter es un color de palette.py ('.' = transparente). Nada se convierte
en superficie al importar: surface() crea y guarda en caché al primer uso.
Escalado siempre con vecino más cercano (pg.transform.scale).
"""
from . import palette as P

CHARS = {
    'K': P.OUTLINE, 'R': P.SAYRI, 'r': P.SAYRI_DARK, 'S': P.SKIN, 's': P.SKIN_SHADE,
    'H': P.HAIR_DARK, 'G': P.HUD_GOLD, 'g': P.GOLD_DARK, 'B': P.BROWN, 'b': P.BROWN_DARK,
    'W': P.SPIRIT_WHITE, 'P': P.SILVER, 'p': P.SILVER_SHADE, 'O': P.NINA, 'L': P.ILLAPA,
    'l': P.ILLAPA_DARK, 'V': P.SOMBRA, 'v': P.KILLA, 'X': P.SOMBRA_BODY, 'E': P.SOMBRA_RAGE,
}
# Fase de rabia de la Sombra: cuerpo y borde rojos, ojos dorados.
RAGE = {'X': P.SOMBRA_BODY_RAGE, 'V': P.SOMBRA_RAGE, 'E': P.HUD_GOLD}


def _over(rows, patch):
    """Copia de rows con {(fila, col): carácter} aplicado."""
    g = [list(r) for r in rows]
    for (y, x), c in patch.items():
        g[y][x] = c
    return [''.join(r) for r in g]


def _shift_down(rows, upto):
    """Baja una fila las filas 0..upto-1 (respiración); la fila 0 queda vacía."""
    return ['.' * len(rows[0])] + rows[:upto - 1] + rows[upto:]


# ---------------- Sayri, 16x24 ----------------
_SAYRI_TOP = [
    "....KKKKKKKK....",
    "...KHHHHHHHHK...",
    "...KHHHHHHHHK...",
    "..KRRRRRRRRRRK..",
    "KRRKSSSSSSSSK...",
    ".KKKSSKSSKSSK...",
    "...KSSSSSSSsK...",
    "....KSSSSSSK..W.",
    ".....KKSSKK...P.",
    "...KKRRRRRRKK.P.",
    "..KRRGRRRRBRRKP.",
    "..KRRRGRRBRRRKP.",
    "..KRRRRGBRRRRKP.",
    "..KRRRRBGRRRKggg",
    "..SRRRBRRGRRKSb.",
    ".KBBBBBKRRGRRK..",
    ".KBBGBBKRRRGRK..",
    ".KbbbbbKrrrrrK..",
    "....KrrrrrrK....",
]
_LEGS_IDLE = [
    "....KSSKKSSK....",
    "....KSSKKSSK....",
    "....KSSKKSSK....",
    "....KbbKKbbK....",
    "....KKKKKKKK....",
]
_LEGS_STEP = [            # pierna izquierda adelante
    "...KSSK.KSSK....",
    "..KSSK..KSSK....",
    ".KSSK...KSSK....",
    ".KbbK...KbbK....",
    ".KKKK...KKKK....",
]
_LEGS_LIFT = [            # pierna izquierda levantada
    "....KSSKKSSK....",
    "....KSSKKSSK....",
    "....KbbKKSSK....",
    "....KKKKKbbK....",
    "........KKKK....",
]
_ATTACK_TOP = [           # espada en alto, lista para el tajo
    "....KKKKKKKK..W.",
    "...KHHHHHHHHK.P.",
    "...KHHHHHHHHK.P.",
    "..KRRRRRRRRRRKP.",
    "KRRKSSSSSSSSK.P.",
    ".KKKSSKSSKSSK.P.",
    "...KSSSSSSSsK.P.",
    "....KSSSSSSK.ggg",
    ".....KKSSKK...S.",
    "...KKRRRRRRKKKS.",
    "..KRRGRRRRBRRRK.",
    "..KRRRGRRBRRRK..",
    "..KRRRRGBRRRRK..",
    "..KRRRRBGRRRK...",
    "..SRRRBRRGRRK...",
] + _SAYRI_TOP[15:]


def _mirror(rows):
    return [r[::-1] for r in rows]


_sayri_idle = _SAYRI_TOP + _LEGS_IDLE
_sayri_dash_top = ['.' + r[:-1] for r in _SAYRI_TOP]   # inclinado hacia delante
_sayri_dash_top[4] = "KRRRKSSSSSSSSK.."                # banda más larga al viento

SAYRI = {
    'idle': [_sayri_idle, _shift_down(_SAYRI_TOP, 19) + _LEGS_IDLE],
    'walk': [_SAYRI_TOP + _LEGS_STEP, _SAYRI_TOP + _LEGS_LIFT,
             _SAYRI_TOP + _mirror(_LEGS_STEP), _SAYRI_TOP + _mirror(_LEGS_LIFT)],
    'attack': [_ATTACK_TOP + _LEGS_STEP],
    'dash': [_sayri_dash_top + _mirror(_LEGS_STEP)],
}

# ---------------- Divinidades, 16x24 ----------------
# Plantilla común; los dígitos se sustituyen por los colores de cada dios:
# 1 capa, 2 capa oscura, 3 vestido, 4 vestido oscuro, 5 acento, 6 pelo.
_GOD_BODY = [
    "...K66666666K...",
    "...K66666666K...",
    "...K6SSSSSS6K...",
    "...K6SKSSKS6K...",
    "...K6SSSSsS6K...",
    "...K66SSSS66K...",
    "..K11KKSSKK11K..",
    ".K111333333111K.",
    ".K113355553311K.",
    ".K11333333311K..",
    "K111S333333S111K",
    "K11133333333111K",
    "K21133344333112K",
    "K22133344333122K",
    "K22133344333122K",
    "K22133344433122K",
    "K22134444443122K",
    ".K214444444412K.",
    "..K4444444444K..",
]
_ORNAMENT = {
    'nina': [             # corona de fuego sobre banda dorada
        "...O...O...O....",
        "...OO.OGO.OO....",
        "...OGOGRGOGO....",
        "...KGGGGGGGGK...",
        "...KGGGGGGGGK...",
    ],
    'illapa': [           # tocado de rayos
        "..L....WW....L..",
        "...L..WLLW..L...",
        "..LL.WLLLLW.LL..",
        "...KLLLLLLLLK...",
        "...KWlWlWlWlK...",
    ],
    'killa': [            # luna creciente con gema
        ".....P....P.....",
        ".....PW..WP.....",
        "......PPPP......",
        "...KPPPvvPPPK...",
        "...KPPPPPPPPK...",
    ],
}
_GOD_COLORS = {
    'nina': {'1': 'O', '2': 'r', '3': 'R', '4': 'r', '5': 'G', '6': 'H'},
    'illapa': {'1': 'L', '2': 'l', '3': 'V', '4': 'X', '5': 'W', '6': 'H'},
    'killa': {'1': 'v', '2': 'V', '3': 'P', '4': 'p', '5': 'v', '6': 'P'},
}
_CAST = {   # efecto en la mano derecha alzada
    'nina': {(5, 14): 'O', (6, 13): 'O', (6, 14): 'G', (6, 15): 'O', (7, 13): 'R',
             (7, 14): 'O', (7, 15): 'R', (8, 14): 'S', (9, 14): '1'},
    'illapa': {(2, 15): 'W', (3, 14): 'W', (4, 15): 'L', (5, 14): 'W', (6, 13): 'L',
               (7, 14): 'W', (8, 14): 'S', (9, 14): '1'},
}


_IDLE2 = {
    'nina': lambda r: _mirror(r[:3]) + r[3:],                       # llamas
    'illapa': lambda r: [x.translate(str.maketrans('WL', 'LW')) for x in r[:3]] + r[3:],
    'killa': lambda r: r[:3] + [r[3].replace('vv', 'WW')],          # brillo de la gema
}


def _god(name):
    raw = _ORNAMENT[name] + _GOD_BODY
    m = _GOD_COLORS[name]
    fill = lambda rows: [''.join(m.get(c, c) for c in r) for r in rows]
    idle1 = fill(raw)
    idle2 = fill(_IDLE2[name](raw[:4]) + raw[4:])   # el adorno parpadea
    out = {'idle': [idle1, idle2]}
    if name in _CAST:
        out['cast'] = [fill(_over(raw, _CAST[name]))]
    return out


NINA = _god('nina')
ILLAPA = _god('illapa')
KILLA = _god('killa')      # también es el eco de la R

# ---------------- Sombra del Olvido, 32x32 ----------------
# Mitades izquierdas; la derecha es su reflejo.
_SOMBRA_HALF = [
    "...............V",
    "..........V...XV",
    ".........VX..XXX",
    "........VXX.XXXX",
    ".......VXXXXXXXX",
    "......VXXXXXXXXX",
    ".....VXXXXXXXXXX",
    ".....VXXXKKKKKKK",
    "....VXXXKKKKKKKK",
    "....VXXKKKKKKKKK",
    "....VXXKKEEKKKKK",
    "...VXXXKKEEEKKKK",
    "...VXXXKKKKKKKKK",
    "...VXXXXKKKKKKKK",
    "..VXXXXXXKKKKKKK",
    "..VXXXXXXXXKKKKK",
    "..VXXXXXXXXXXXXX",
    ".VXXXXXXXXXXXXXX",
    ".VXXXXXXXXXXXXXX",
    ".VXXXXXXXXXXXXXX",
    "VXXXVXXXXXXXXXXX",
    "VXXVXXXXXXXXXXXX",
    "VXVXXXXXXXXXXXXX",
    "VXXXXXXXXXXXXXXX",
    "VXXXXXXXXXXXXXXX",
    ".VXXXXXXXXXXXXXX",
    ".VXXXXXXXXXXXXXX",
    "..VXXXXXXXXXXXXX",
    "..VXX.VXXXXX.VXX",
    "..VX...VXXX...VX",
    "...V....VX.....V",
    ".........V......",
]
_SOMBRA_HALF2 = _SOMBRA_HALF[:]
_SOMBRA_HALF2[0:4] = [         # llama de la cabeza y bajo del manto se mueven
    "..............V.",
    "...........V..XV",
    "..........VX.XXX",
    "........VXXXXXXX",
]
_SOMBRA_HALF2[28:32] = [
    "..VXXX.VXXXX.VXX",
    "...VX...VXX...VX",
    "....V....V.....V",
    "................",
]
SOMBRA = {'idle': [[r + r[::-1] for r in h] for h in (_SOMBRA_HALF, _SOMBRA_HALF2)]}

SPRITES = {'sayri': SAYRI, 'nina': NINA, 'illapa': ILLAPA, 'killa': KILLA, 'sombra': SOMBRA}
SIZES = {'sayri': (16, 24), 'nina': (16, 24), 'illapa': (16, 24), 'killa': (16, 24),
         'sombra': (32, 32)}

_cache = {}


def surface(grid, scale=1, rage=False):
    """Superficie con alfa de una cuadrícula, escalada por vecino más cercano."""
    import pygame as pg
    key = (id(grid), scale, rage)
    s = _cache.get(key)
    if s is None:
        colors = dict(CHARS, **RAGE) if rage else CHARS
        base = pg.Surface((len(grid[0]), len(grid)), pg.SRCALPHA)
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c != '.':
                    base.set_at((x, y), colors[c])
        s = pg.transform.scale(base, (base.get_width() * scale, base.get_height() * scale))
        _cache[key] = s
    return s


def clear_cache():
    _cache.clear()
