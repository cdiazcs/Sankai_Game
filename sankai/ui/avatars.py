"""Avatares de los personajes (PNG generados por tools/rasterize_avatars.py desde los SVG).

load(nombre, size) carga cada imagen una sola vez (caché por nombre y tamaño). Si el PNG
no está, devuelve un círculo con la inicial y el color del personaje, sin lanzar error.
Nada se carga al importar el módulo.
"""
from pathlib import Path

from ..graphics import palette

FOLDER = Path(__file__).resolve().parents[2] / 'assets' / 'avatars'
NAMES = ('sayri', 'nina', 'illapa', 'killa', 'sombra')
COLORS = {
    'sayri': palette.SAYRI,
    'nina': palette.NINA,
    'illapa': palette.ILLAPA,
    'killa': palette.KILLA,
    'sombra': palette.SOMBRA,
}

_cache = {}


def path_for(name, size, folder=FOLDER):
    """<nombre>_<size>.png si existe con ese tamaño exacto; si no, <nombre>.png (256x256)."""
    folder = Path(folder)
    exact = folder / f'{name}_{size}.png'
    return exact if exact.is_file() else folder / f'{name}.png'


def placeholder(name, size):
    """Círculo del color del personaje con su inicial (respaldo si falta el PNG)."""
    import pygame as pg
    img = pg.Surface((size, size), pg.SRCALPHA)
    r = size // 2
    pg.draw.circle(img, COLORS.get(name, palette.HUD_GOLD), (r, r), r - 2)
    pg.draw.circle(img, palette.OUTLINE, (r, r), r - 2, max(2, size // 40))
    font = pg.font.SysFont('dejavusans', max(10, size // 2), bold=True)
    letter = font.render((name[:1] or '?').upper(), True, palette.SPIRIT_WHITE)
    img.blit(letter, letter.get_rect(center=(r, r)))
    return img


def load(name, size=128, folder=FOLDER):
    """Superficie size x size del avatar `name`. Siempre devuelve una superficie."""
    key = (name, size, str(folder))
    if key in _cache:
        return _cache[key]
    import pygame as pg
    try:
        img = pg.image.load(str(path_for(name, size, folder)))
        if img.get_size() != (size, size):
            img = pg.transform.smoothscale(img, (size, size))
        if pg.display.get_surface():
            img = img.convert_alpha()
    except (pg.error, OSError):
        img = placeholder(name, size)
    _cache[key] = img
    return img


def clear_cache():
    """Vacía la caché (pruebas o tras regenerar los PNG)."""
    _cache.clear()
