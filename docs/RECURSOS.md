# Recursos y procedencia

## Estado actual

El proyecto **no usa imágenes, audio ni fuentes externas**. No hay archivos de recursos en el repositorio ni se descarga nada durante la ejecución. El juego funciona sin conexión a internet.

### Gráficos

Todo se dibuja por código con `pygame.draw` y `pygame.transform`. Son primitivas creadas por el equipo, no imágenes:

| Elemento | Dónde se genera |
|---|---|
| Fondos de los cuatro niveles (patrón de andenería, sello central) | `sankai/render.py`, `Renderer.make_background` (aleatoriedad con semilla fija `random.Random(75 + nivel)`) |
| Sayri, eco de Killa y voces del prólogo, con contorno | `sankai/graphics/sprites.py`, `build_person` |
| Jefes (nube de Illapa, fuego de Nina, la Sombra del Olvido) | `sankai/render.py`, `Renderer.draw_boss` |
| Enemigos, proyectiles y efectos de habilidades | `sankai/render.py`, `Renderer._draw_frame` |
| Partículas, destellos y temblor | `sankai/graphics/particles.py`, `fx.py`, `sprites.py` |
| HUD: barra de habilidades, flecha guía y pulso | `sankai/ui/hud.py`, `sankai/ui/guide.py` |
| Retorno de los Apus: chacanas, onda, tinte, distorsión | `sankai/graphics/spirit.py`, `spirit_view.py` |
| Telegrafía de meteoros | `sankai/graphics/boss_fx.py`, `boss_view.py` |
| Prólogo y pantallas finales | `sankai/graphics/prologue.py`, `sankai/ui/prologue_view.py`, `sankai/ui/endscreen.py` |

### Audio

No hay audio: el juego no usa `pygame.mixer`.

### Fuentes

No se incluye ningún archivo de fuente. El texto se dibuja con
`pygame.font.SysFont('dejavusans', tamaño)` (en `sankai/render.py` y `sankai/ui/hud.py`), que busca la fuente entre las instaladas en el sistema:

- Si el equipo tiene DejaVu Sans, se usa esa.
- Si no la tiene, pygame elige otra fuente del sistema. **En Windows cae a otra fuente**: en el portátil de pruebas se resolvió como `C:\Windows\Fonts\ARIALN.TTF` (Arial Narrow).
- El ancho del texto cambia según la fuente. `tests/test_render.py` comprueba que todos los textos caben en 960 px con la fuente que resuelva cada equipo.

## Plantilla para recursos futuros

Completar una fila por cada archivo externo que se añada (imagen, sonido, música o fuente). No añadir recursos sin una licencia verificada.

| Archivo en el repositorio | Tipo (imagen/audio/fuente) | Autor | Fuente (URL o "creado por el equipo") | Licencia | ¿Requiere atribución? | Fecha de descarga / creación | Modificaciones |
|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |
