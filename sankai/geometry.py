from math import hypot, sin, cos, atan2, pi

def norm(x, y):
    d = hypot(x, y)
    return (x/d, y/d) if d else (0., 0.)

def reflect(v, n):
    nx, ny = norm(*n)
    dot = v[0]*nx + v[1]*ny
    return v[0] - 2*dot*nx, v[1] - 2*dot*ny

def transform(points, x, y, angle=0, scale=1):
    c, s = cos(angle)*scale, sin(angle)*scale
    return [(x + c*a - s*b, y + s*a + c*b) for a, b in points]

def lerp(a, b, t): 
    return tuple(x + (y - x) * t for x, y in zip(a, b))

def bezier(a, b, c, t): 
    return lerp(lerp(a, b, t), lerp(b, c, t), t)

def clamp(x, a, b): 
    return max(a, min(b, x))

# NUEVAS FUNCIONES DE UTILIDAD MATEMÁTICA
def distance(p1, p2):
    return hypot(p1[0] - p2[0], p1[1] - p2[1])

def collide_circles(p1, r1, p2, r2):
    """Detección de colisión círculo-círculo (útil para proyectiles y personajes)"""
    return distance(p1, p2) < (r1 + r2)

def get_angle(p1, p2):
    """Devuelve el ángulo en radianes entre dos puntos"""
    return atan2(p2[1] - p1[1], p2[0] - p1[0])