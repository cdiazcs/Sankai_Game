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
SOMBRA_FACE = (220, 194, 160)
SOMBRA_FACE_RAGE = (150, 150, 150)

# Contorno oscuro (render.py: detalles oscuros del tigre)
OUTLINE = (30, 26, 39)

# Dorado del HUD (render.py: título y "ENTER")
HUD_GOLD = (245, 193, 90)

BOSS_COLORS = {1: ILLAPA, 2: NINA, 3: SOMBRA}

# Color base del fondo de cada nivel (render.py: make_background)
LEVEL_BG = [(35, 48, 44), (24, 39, 63), (43, 30, 60), (34, 24, 37)]

# Paleta espiritual: Retorno de los Apus (técnica F)
SPIRIT_VIOLET = (74, 30, 128)     # fondo violeta profundo
SPIRIT_GOLD = (240, 183, 81)      # acento (el círculo dorado original del dominio)
SPIRIT_WHITE = (255, 248, 230)    # destello
