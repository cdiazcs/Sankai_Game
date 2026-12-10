"""Colores de personajes y del HUD, en un solo sitio.

Los valores salen de sankai/model.py (COLORS) y de los literales que ya usaba render.py.
"""
from ..model import COLORS

# Divinidades (model.COLORS)
NINA = COLORS[0]        # fuego
ILLAPA = COLORS[1]      # rayo
KILLA = COLORS[2]       # luna / eco

# Protagonista (render.py: Renderer.draw, jugador)
SAYRI = (185, 59, 55)

# Sombra del Olvido (render.py: draw_boss, nivel 3)
SOMBRA = (167, 111, 231)
SOMBRA_RAGE = (255, 50, 50)
SOMBRA_BODY = (69, 44, 100)
SOMBRA_BODY_RAGE = (100, 20, 20)

# Contorno oscuro (render.py: detalles oscuros del tigre)
OUTLINE = (30, 26, 39)

# Dorado del HUD (render.py: título y "ENTER")
HUD_GOLD = (245, 193, 90)

BOSS_COLORS = {1: ILLAPA, 2: NINA, 3: SOMBRA}
