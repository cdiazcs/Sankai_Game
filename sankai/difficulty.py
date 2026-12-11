"""Niveles de dificultad. Sin pygame: solo datos y funciones puras."""

LEVELS = ('basico', 'intermedio', 'avanzado')
DEFAULT = 'intermedio'
LABELS = {'basico': 'BÁSICO', 'intermedio': 'INTERMEDIO', 'avanzado': 'AVANZADO'}

TIME_LIMIT = 270                  # s, igual en las tres (model.LIMIT)
BOSS_HP = {1: 20, 2: 25, 3: 40}   # vida del jefe en intermedio (los valores originales del juego)

TABLE = {
    #              vida jugador, x vida jefe, x enfriamiento de disparos enemigos
    'basico':     {'player_hp': 7, 'boss_hp_mult': .75, 'shot_cooldown_mult': 1.3},
    'intermedio': {'player_hp': 5, 'boss_hp_mult': 1., 'shot_cooldown_mult': 1.},
    'avanzado':   {'player_hp': 3, 'boss_hp_mult': 1.25, 'shot_cooldown_mult': .75},
}


def check(name):
    """Devuelve name si es una dificultad válida; si no, lanza ValueError."""
    if name not in TABLE:
        raise ValueError(f'dificultad desconocida: {name!r} (usa {", ".join(LEVELS)})')
    return name


def player_hp(name):
    return TABLE[check(name)]['player_hp']


def boss_hp(name, level):
    """Vida del jefe del nivel; en intermedio, exactamente 20/25/40."""
    return max(1, round(BOSS_HP[level] * TABLE[check(name)]['boss_hp_mult']))


def shot_cooldown(name, seconds):
    """Enfriamiento de un disparo enemigo ajustado a la dificultad."""
    return seconds * TABLE[check(name)]['shot_cooldown_mult']


def cycle(name, step):
    """Dificultad anterior (step=-1) o siguiente (+1), sin pasar de los extremos."""
    i = LEVELS.index(check(name)) + step
    return LEVELS[max(0, min(len(LEVELS) - 1, i))]
