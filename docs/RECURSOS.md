# Recursos y procedencia

## Estado actual

El único recurso externo es la **intro** (video y audio, ver abajo). No hay fuentes externas, y no se descarga nada durante la ejecución. El juego funciona sin conexión a internet.

### Intro (pantalla inicial)

- Al ejecutar el juego aparece primero la intro a pantalla completa: el video en bucle con su audio. Enter lleva al menú y otro Enter empieza la partida. La dibuja `sankai/ui/intro_screen.py`.
- **Autor, origen y licencia de `intro.mp4` (H.264 de 1280x720 a 30 fps, 10.13 s): pendiente de confirmar.** El audio está activado (`PROVENANCE_CONFIRMED = True`) por decisión del equipo.
- **Fotogramas:** `assets/intro/frame_001.jpg` … `frame_150.jpg`, de 640x360 px a 15 fps, 10 s en bucle, unos 4.5 MB en total. Se generaron con:
  `ffmpeg -y -i intro.mp4 -t 10 -an -vf "fps=15,scale=640:360" -q:v 4 assets\intro\frame_%03d.jpg`
  Se guardan en memoria como JPG comprimidos, y se decodifican y escalan a 960x540 solo cuando cambia el fotograma (unos 2.9 ms por cambio en la laptop de pruebas).
- **Audio:** `assets/intro/intro.ogg`, de 10.0 s exactos, con fundidos de 50 ms al principio y al final. Suena en bucle con `pygame.mixer.music` a volumen 0.5 y M lo silencia. El fotograma se calcula a partir de la posición del audio para que imagen y sonido no se separen. Se generó con:
  `ffmpeg -y -i intro.mp4 -vn -af "loudnorm=I=-16:TP=-1.5:LRA=11,atrim=0:10,apad=whole_dur=10,afade=t=in:d=0.05,afade=t=out:st=9.95:d=0.05" -ar 44100 -ac 2 -c:a libvorbis -q:a 4 assets\intro\intro.ogg`
  - Lleva `-ar 44100` porque a 192 kHz, la frecuencia que deja `loudnorm`, pygame no lo reproduce.
  - Lleva `atrim` y `apad` porque con solo `-t 10` se decodifica como 9.969 s y el video se desfasaría unos 31 ms en cada vuelta.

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

**Todos los efectos de sonido los genera el código del proyecto** (`sankai/audio/sfx.py`), sin archivos de audio ni recursos de terceros:

- Ondas senoidales, cuadradas y triangulares con barrido de frecuencia, ruido blanco y envolventes lineales que empiezan y terminan en silencio.
- El ruido usa generadores propios (`random.Random(semilla)`), no el global, así que cada sonido es siempre igual.
- Se generan al arrancar: 12 sonidos, unos 6.5 s de audio en total, mono, 22050 Hz y 16 bits.
- Hay un sonido para cada uno de estos eventos: ataque, esquive, Nina, Illapa, Killa, Retorno de los Apus, daño recibido, sello recogido, cambio de fase del jefe, derrota del jefe, victoria y derrota.
- El volumen inicial es 0.3 y la tecla M silencia. Si el equipo no tiene dispositivo de audio, el juego sigue sin sonido.
- El audio de la intro es el único que no se genera por código; ver la sección "Intro".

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
| `assets/intro/frame_*.jpg` (150) | imagen | Pendiente | Pendiente (derivado de `intro.mp4`) | Pendiente | Pendiente | 2026-12-10 (extracción de fotogramas) | Recorte a 10 s, 15 fps, 640x360, sin audio |
| `assets/intro/intro.ogg` | audio | Pendiente | Pendiente (derivado de `intro.mp4`) | Pendiente | Pendiente | 2026-12-10 (extracción del audio) | Recorte a 10.0 s, normalizado (loudnorm), fundidos de 50 ms, 44.1 kHz |
