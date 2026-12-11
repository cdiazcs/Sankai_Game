"""Escalado de la ventana: la lógica siempre es W×H y solo la presentación cambia de tamaño.

Funciones puras (sin pygame) para poder probarlas sin pantalla.
"""

SCALE = 1.5          # escala deseada de la ventana
TITLE_MARGIN = 80    # alto reservado para barra de título y barra de tareas


def window_size(scale, W, H):
    """Tamaño de ventana (ancho, alto) para una escala dada."""
    return round(W * scale), round(H * scale)


def fit_scale(screen_w, screen_h, W, H):
    """Mayor escala a la que W×H cabe en la pantalla sin deformarse."""
    return min(screen_w / W, screen_h / H)


def letterbox(screen_w, screen_h, W, H):
    """Rectángulo (x, y, w, h) centrado que conserva la proporción; el resto son franjas."""
    w, h = window_size(fit_scale(screen_w, screen_h, W, H), W, H)
    w, h = min(w, screen_w), min(h, screen_h)
    return (screen_w - w) // 2, (screen_h - h) // 2, w, h


def start_scale(desk_w, desk_h, W, H, margin=TITLE_MARGIN):
    """SCALE, reducida si la ventana no cabe en el escritorio."""
    return min(SCALE, fit_scale(desk_w, desk_h - margin, W, H))
