# Plan de producción y rúbrica

## Prioridad del concurso
| Rúbrica | Evidencia inicial | Pendiente |
|---|---|---|
| Creatividad 5 | Tres voces materializan la Sombra; sellos y poderes andinos | Prólogo manga de tres testimonios, desintegración del jefe, identidad anime definitiva |
| Código 8 | Paso fijo, reflexión, interpolación, transformaciones, estados, colisiones circulares, partículas, pruebas | Obstáculos, audio, animación de sprites, balance, prueba real de FPS |
| Exposición 7 | F1 muestra trayectoria, vector, colisión, FPS | Ensayo con estudiante ajeno, captura de gameplay, explicación y enlaces reales |

No se garantiza una nota. El concepto original de seis divinidades se conserva en CONCEPTO_ORIGINAL.md; Nina, Illapa y Killa son poderes activos. Inti, Pachamama y Supay todavía no tienen entidades jugables. La historia y poderes son ficción original inspirada en el documento; no afirmar que son canon ni leyendas tradicionales. Mantener recursos originales o licencias verificadas.

## Orden recomendado
- 8 dic: ejecutar en laptop, corregir incompatibilidades, probar campaña completa; incorporar obstáculos y feedback visual/sonoro.
- 9 dic: ilustraciones y sprites originales de Sayri, Nina, Illapa, Killa y Sombra; fondos, prólogo breve y música; ajustar dificultad.
- 10 dic: congelar funcionalidades, 5 pruebas humanas, cronometrar y registrar resultados, grabar demo y preparar GitHub.
- 11 dic antes de las 12:00: verificar enlaces, ejecutar sin internet y llevar respaldo ZIP.

## Criterios de aceptación
- Cero bloqueos en 5 partidas consecutivas; una derrota por tiempo y otra por vida; reinicio correcto.
- Tiempo real máximo 270 s de partida, incluidos cambios de nivel. Menú previo y pantalla final no son tiempo jugable.
- Al menos 3 estudiantes nuevos entienden el primer objetivo sin explicación oral. Registrar tiempos, errores y opiniones (no inventar resultados).
- Objetivo 60 FPS en laptop, medir F1; no afirmar FPS hasta probar.
- Todos los recursos tienen atribución/licencia si corresponde.
- GitHub contiene código, instrucciones y dependencias; enlace de demo apunta a video real grabado tras probar.

## Exposición (8 minutos)
0:00–0:45 historia y relación con proverbio; 0:45–2:15 arquitectura y tres fórmulas; 2:15–6:45 gameplay; 6:45–8:00 F1, pruebas, conclusión. Ajustar si el jugador termina antes. Mostrar reflexión en geometry.py, eco y desbloqueos en model.py y composición en render.py.

## Reutilización académica
- Galaga UNI `main.py`: se adapta el patrón de eventos, actualización, colisión y dibujo; no se copian sprites ni código literal. El bucle a 20 FPS se reemplaza por simulación fija de 60 Hz y reloj monotónico. La eliminación de proyectiles se realiza por filtrado posterior.
- Comp-Grafica-UNI `Semana10-ShadersYCamara/3. Transformaciones/main.py`: conceptos de modelo, cámara y primitivas; se adaptan a transformación afín 2D explícita. No se copian llamadas GL ni se afirma renderizado 3D.
- WebXR-demo2 `main.py`: servidor Flask, no es apropiado para el requisito Pygame. No se reutilizan los modelos ni medios web.
- OpenGL Parte 2, pp. 7–24: transformaciones del modelo y composición. `geometry.transform` implementa rotación, escala y traslación; `render.tiger` lo utiliza.
- OpenGL Parte 3, pp. 25–26: alpha blending; `render.glow` y `render.person` componen superficies RGBA. La luz es una aproximación 2D, no iluminación físicamente basada.
- Introducción OpenGL, p. 25: pipeline como referencia conceptual. Pygame rasteriza primitivas y presenta cuadros, no se implementa un pipeline GPU propio.
- Autoencoders, GAN y difusión: no se incorporan modelos en esta versión; no son necesarios para la mecánica y añadirlos sin pruebas aumenta el riesgo.

## Fórmulas
Reflexión: v' = v - 2(v·n)n, n normal unitaria radial. Interpolación: P=(1-u)P0+uP1. Bézier cuadrática por interpolaciones sucesivas. Transformación: p'=sR(theta)p+t. Colisión: distancia euclidiana menor al radio de interacción.
