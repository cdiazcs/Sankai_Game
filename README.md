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
- `sankai/graphics/`, `sankai/ui/`, `sankai/audio/`
- `assets/`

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
| Final | La Sombra del Olvido | Derrotar a la Sombra del Olvido. |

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

- Python 3.10 - 3.13 (probado con 3.12)
- Pygame 2 (`requirements.txt`)
- Git y GitHub
- Unittest

## Arquitectura actual

```text
SANKAI/
├── main.py              # bucle principal: intro, menú, prólogo y partida
├── requirements.txt
├── sankai/
│   ├── model.py         # lógica del juego (sin pygame)
│   ├── geometry.py      # vectores, reflexión, interpolación, Bézier
│   ├── difficulty.py    # tabla de dificultades
│   ├── render.py        # dibujo de cada cuadro y escalado a la ventana
│   ├── graphics/        # sprites, pixel art, partículas, efectos, prólogo
│   ├── ui/              # HUD, avatares, intro, pantallas finales, ventana
│   └── audio/           # efectos de sonido generados por código
├── assets/
│   ├── intro/           # fotogramas y audio de la intro
│   └── avatars/         # avatares (SVG y PNG)
├── tools/               # conversión de avatares SVG a PNG (fuera del juego)
├── docs/                # concepto, plan, pruebas y procedencia de recursos
└── tests/               # pruebas automatizadas
```

La lógica del juego (`model.py`) no depende de Pygame; el dibujo solo lee el estado del juego.

## Instalación y ejecución

Crear un entorno virtual e instalar Pygame en él. **`python` sin el entorno virtual no tiene Pygame**: usa siempre el Python de `.venv`.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

### Ubuntu / macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Controles

| Tecla | Acción |
|-------|--------|
| WASD / Flechas | Mover |
| J | Atacar |
| Espacio | Esquivar |
| Q | Onda de Nina |
| E | Reflejo de Illapa |
| R | Eco de Killa |
| F | Retorno de los Apus |
| F1 | Modo técnico |
| F11 | Pantalla completa |
| M | Silenciar |
| Enter | Avanzar (intro y prólogo) y empezar |
| ← → (en el menú) | Cambiar la dificultad |
| Esc | Salir |

## Dificultades

Se eligen en el menú con ← →. La partida dura 4:30 en las tres.

| Dificultad | Vida de Sayri | Vida del jefe (niveles 1 / 2 / 3) | Disparos enemigos |
|---|---|---|---|
| Básico | 7 | 15 / 19 / 30 | más lentos (×1.3 de espera) |
| Intermedio (por defecto) | 5 | 20 / 25 / 40 | normales |
| Avanzado | 3 | 25 / 31 / 50 | más rápidos (×0.75 de espera) |

## Pruebas

Windows:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m compileall -q main.py sankai tests
```

Ubuntu / macOS: lo mismo con `.venv/bin/python`.

Hay 191 pruebas automatizadas (lógica, geometría, dificultad, dibujo, HUD, sonido e intro). Las de dibujo y sonido funcionan sin ventana ni altavoces.

## Recursos

La procedencia de los gráficos, el audio, la intro y los avatares está en [docs/RECURSOS.md](docs/RECURSOS.md).

## Ramas de desarrollo

| Rama | Descripción |
|------|-------------|
| `main` | Versión estable e integrada. |
| `feature/gameplay` | Motor de jugabilidad y matemáticas. |
| `feature/graphics` | Motor gráfico y experiencia audiovisual. |

Cada integrante trabajará en su propia rama. Los cambios serán integrados en `main` después de realizar las pruebas correspondientes.

## Estado del proyecto

- [x] Motor base.
- [x] Mecánicas de combate.
- [x] Sistema de habilidades.
- [x] Progresión de niveles.
- [x] Lógica del jefe final.
- [x] Condiciones de victoria y derrota.
- [x] Tres niveles de dificultad.
- [x] Pruebas automatizadas.
- [x] Sprites de pixel art y animaciones de Sayri.
- [x] Intro, prólogo, HUD y pantallas finales.
- [x] Efectos de sonido.
- [ ] Escenarios y obstáculos.
- [ ] Pulido de jugabilidad.
- [ ] Pruebas con jugadores (`docs/PRUEBAS.md`).
- [ ] Validación de rendimiento en la ventana real.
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
