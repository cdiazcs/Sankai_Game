# SANKAI: El despertar de los Apus

Prototipo inicial de GameJam CC431 2026-II. Acción cenital 2D, fantasía andina con inspiración anime. Historia original: tres personas repiten una mentira y materializan a la Sombra del Olvido. Sayri recupera tres sellos y rompe la ilusión.

## Ejecutar (Python 3.10–3.13 recomendado)

Desde la carpeta que contiene `main.py`:

```bash
python -m venv .venv
```
Windows PowerShell:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```
Ubuntu/macOS:
```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```
La instalación requiere internet si Pygame no está disponible; después el juego no necesita conexión ni recursos externos.

## Controles y reglas

Enter inicia/reinicia, WASD o flechas mueven, J mantenido dispara en la última dirección de movimiento, Espacio esquiva, Q onda de Nina, E escudo de Illapa, R eco de Killa, F Retorno de los Apus, F1 modo técnico, Esc sale. Cinco puntos de vida compartidos. Energía regenerativa, enfriamientos y reloj global de 270 segundos.

1. Santuario: acercarse al sello (diamante a la derecha), usar Q a menos de 155 px y recogerlo.
2. Tormenta: usar E cuando un proyectil esté cerca para reflejarlo. El sello se carga automáticamente; recogerlo.
3. Retorno: permanecer unos cuatro segundos sobre una placa, pulsar R y caminar hacia la otra mientras el eco repite el recorrido. Recoger el sello activado.
4. Jefe: acercarse y usar Q; reflejar un proyectil con E; permanecer cerca del jefe varios segundos, alejarse y usar R para que el eco esté cerca del jefe y separado de Sayri. Con las tres protecciones rotas, pulsar F y disparar con J hacia el jefe. El dominio dura 12 s y puede reactivarse tras su enfriamiento. Reducir la vida del jefe a cero gana la partida.

## Pruebas
```bash
python -m unittest discover -s tests -v
python -m compileall -q main.py sankai tests
```
13 pruebas de geometría y lógica, sin depender de Pygame. La prueba de campaña coloca estados controlados y proyectiles: no sustituye una prueba humana del recorrido. La ventana no pudo verificarse en el entorno de generación por falta de Pygame y acceso a pip. Ejecutar localmente antes de entregar.

## Estructura
- `main.py`: eventos, reloj monotónico, paso fijo, presentación.
- `sankai/model.py`: niveles, habilidades, entidades, colisiones y estados.
- `sankai/geometry.py`: transformación afín, reflexión, interpolación, Bézier.
- `sankai/render.py`: arte procedural provisional, composición RGBA, HUD y modo técnico.
- `tests/`: pruebas de lógica.
- `docs/`: concepto original, trazabilidad académica, plan y rúbrica.

Estado: v0.1, base de desarrollo. Arte geométrico provisional, no sprites anime finales; sin audio, cinemáticas completas, obstáculos sólidos ni personajes secundarios interactivos. No contiene shaders, GAN, WebXR ni PyOpenGL. No se incluyen assets de terceros. Ver `docs/PLAN.md` antes de publicar.
