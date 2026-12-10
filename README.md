# SANKAI: El despertar de los Apus

Videojuego 2D de acción y aventura desarrollado en Python y Pygame para la GameJam del curso CC431 - Computación Gráfica, UNI 2026-II.

## Descripción

SANKAI combina mitología andina, fantasía y estética anime, tomando como inspiración Apukunapa Kutimuynin, mediante una historia original.

Tres personas repiten una mentira que termina materializando a la Sombra del Olvido, una entidad que amenaza el equilibrio entre el mundo humano y espiritual.

El jugador controla a Sayri, un joven chasqui que deberá recuperar tres sellos ancestrales, dominar los poderes de las divinidades y derrotar a la criatura.

El proyecto está orientado a la frase "Tres personas hacen un tigre".

## Características

- Combate y exploración 2D con vista cenital.
- Tres niveles con diferentes desafíos.
- Poderes divinos de Nina, Illapa y Killa.
- Técnica definitiva: Retorno de los Apus.
- Enemigos y jefe final con diferentes patrones de ataque.
- Sistema de vida, energía, puntuación y progresión.
- Animaciones, partículas y efectos gráficos.
- Condiciones de victoria y derrota.
- Duración máxima de partida: 4 minutos y 30 segundos.
- Modo técnico para visualizar los algoritmos gráficos.

## Integrantes y responsabilidades

### Integrante 1 - Enoc Rosales

Rama: `feature/gameplay`

Responsable del motor de jugabilidad y los algoritmos matemáticos.

- Arquitectura y lógica del videojuego.
- Movimiento, combate y habilidades de Sayri.
- Sistema de vida, energía y colisiones.
- Reflexión vectorial de proyectiles.
- Distorsiones y transformaciones geométricas.
- Grabación e interpolación de clones temporales.
- Inteligencia y comportamiento de los enemigos.
- Progresión de niveles y sellos espirituales.
- Lógica del jefe final y técnica definitiva.
- Condiciones de victoria y derrota.
- Pruebas automatizadas y validación.

Archivos principales:
- `sankai/model.py`
- `sankai/geometry.py`
- `tests/`

### Integrante 2 Cristian Diaz

Rama: `feature/graphics`

Responsable del motor gráfico y la experiencia audiovisual.

- Diseño visual de Sayri y las divinidades.
- Creación de escenarios de fantasía andina.
- Sprites y animaciones de personajes.
- Cámara y renderizado por capas.
- Sistemas de partículas e iluminación 2D.
- Efectos visuales de las habilidades.
- Diseño y animación del jefe final.
- Cinemáticas con estética anime y manga.
- Interfaz, menú, HUD y pantallas finales.
- Música y efectos sonoros.
- Optimización del rendimiento gráfico.

Archivos principales:
- `sankai/render.py`
- `assets/` (por desarrollar)

### Responsabilidades compartidas

- Integración de los módulos.
- Diseño y equilibrio de la jugabilidad.
- Pruebas de rendimiento.
- Documentación del proyecto.
- Grabación del gameplay.
- Exposición final.

## Niveles

| Nivel | Escenario | Objetivo |
|-------|-----------|----------|
| 1 | El santuario olvidado | Dominar el poder de Nina y recuperar el primer sello. |
| 2 | La tormenta de Illapa | Reflejar proyectiles y recuperar el segundo sello. |
| 3 | El retorno de los Apus | Utilizar clones espirituales y recuperar el último sello. |
| Final | Dimensión espiritual | Derrotar a la Sombra del Olvido. |

## Computación Gráfica

El proyecto aplica conceptos desarrollados durante el curso:

- Transformaciones geométricas y matriciales.
- Traslación, rotación y escalamiento.
- Reflexión vectorial.
- Interpolación lineal.
- Curvas de Bézier.
- Rasterización de primitivas.
- Composición RGB y RGBA.
- Alpha blending y transparencias.
- Detección de colisiones.
- Renderizado por capas.
- Animación de sprites.
- Sistemas de partículas.
- Iluminación y efectos visuales 2D.

## Tecnologías

- Python 3.10 - 3.13
- Pygame
- Git y GitHub
- Unittest

## Arquitectura actual

```text
SANKAI/
├── main.py
├── requirements.txt
├── README.md
├── sankai/
│   ├── __init__.py
│   ├── geometry.py
│   ├── model.py
│   └── render.py
├── tests/
│   └── test_game.py
└── docs/
    ├── CONCEPTO_ORIGINAL.md
    ├── PLAN.md
    └── TESTS.txt
```

La arquitectura separa la lógica del videojuego, las operaciones matemáticas y el renderizado gráfico.

## Instalación y ejecución

Crear un entorno virtual:

```bash
python -m venv .venv
```

### Windows

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

### Ubuntu / macOS

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Controles

| Tecla | Acción |
|-------|--------|
| WASD / Flechas | Movimiento |
| J | Ataque básico |
| Espacio | Esquivar |
| Q | Poder de Nina |
| E | Reflejo de Illapa |
| R | Ilusión de Killa |
| F | Retorno de los Apus |
| F1 | Modo técnico |
| Enter | Iniciar o reiniciar |
| Esc | Salir |

## Pruebas

```bash
python -m unittest discover -s tests -v
python -m compileall -q main.py sankai tests
```

La versión inicial cuenta con 13 pruebas automatizadas de geometría y lógica del videojuego. La validación gráfica y de jugabilidad se realizará durante el desarrollo.

## Ramas de desarrollo

| Rama | Descripción |
|------|-------------|
| `main` | Versión estable e integrada. |
| `feature/gameplay` | Motor de jugabilidad y matemáticas. |
| `feature/graphics` | Motor gráfico y experiencia audiovisual. |

Cada integrante trabajará en su propia rama. Los cambios serán integrados en `main` después de realizar las pruebas correspondientes.

## Estado del proyecto

Versión actual: v0.1 - Prototipo inicial.

- [x] Motor base.
- [x] Mecánicas iniciales de combate.
- [x] Sistema de habilidades.
- [x] Progresión de niveles.
- [x] Lógica inicial del jefe final.
- [x] Condiciones de victoria y derrota.
- [x] Pruebas iniciales de lógica.
- [ ] Diseño gráfico definitivo.
- [ ] Sprites y animaciones avanzadas.
- [ ] Escenarios y obstáculos.
- [ ] Cinemáticas anime.
- [ ] Música y sonido.
- [ ] Pulido de jugabilidad.
- [ ] Validación gráfica y rendimiento.
- [ ] Gameplay final.

## GameJam 2026-II

- Universidad Nacional de Ingeniería.
- Facultad de Ciencias.
- Carrera: Ciencia de la Computación.
- Curso: CC431 - Computación Gráfica.
- Presentación: viernes 11 de diciembre de 2026.

### Rúbrica

| Criterio | Puntaje |
|----------|---------|
| Creatividad | 5 |
| Desarrollo del código | 8 |
| Exposición | 7 |
| Total | 20 |

## Gameplay

Enlace pendiente de publicación.
