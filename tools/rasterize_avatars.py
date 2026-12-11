"""Convierte los avatares SVG a PNG. Herramienta de desarrollo: el juego no la usa.

    python tools/rasterize_avatars.py

Salida en assets/avatars/:
    <nombre>.png      256x256 (el que carga el juego por defecto)
    <nombre>_128.png  128x128 (el del prólogo; evita reescalar en el juego)

Usa la primera herramienta que funcione: rsvg-convert, Inkscape o el paquete cairosvg.
cairosvg no está en requirements.txt: instálalo en un venv temporal fuera del repo
(python -m venv %TEMP%\\sankai_svgtools && ...\\pip install cairosvg) y ejecuta este
script con ese intérprete.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = ROOT / 'assets' / 'avatars' / 'svg'
OUT_DIR = ROOT / 'assets' / 'avatars'
NAMES = ('sayri', 'nina', 'illapa', 'killa', 'sombra')
SIZES = (256, 128)


def out_path(name, size):
    return OUT_DIR / (f'{name}.png' if size == 256 else f'{name}_{size}.png')


def _runs(cmd):
    """True si el programa existe y se puede ejecutar (puede estar bloqueado por políticas)."""
    exe = shutil.which(cmd[0])
    if not exe:
        return False
    try:
        return subprocess.run([exe] + cmd[1:], capture_output=True, timeout=30).returncode == 0
    except OSError:
        return False


def pick_converter():
    if _runs(['rsvg-convert', '--version']):
        def conv(src, dst, size):
            subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), '-o', str(dst), str(src)], check=True)
        return 'rsvg-convert', conv
    if _runs(['inkscape', '--version']):
        def conv(src, dst, size):
            subprocess.run(['inkscape', str(src), '--export-type=png', f'--export-filename={dst}',
                            '-w', str(size), '-h', str(size)], check=True, capture_output=True)
        return 'inkscape', conv
    try:
        import cairosvg
    except ImportError:
        return None, None

    def conv(src, dst, size):
        cairosvg.svg2png(url=str(src), write_to=str(dst), output_width=size, output_height=size)
    return f'cairosvg {cairosvg.__version__}', conv


def main():
    tool, conv = pick_converter()
    if conv is None:
        sys.exit('No hay rsvg-convert, Inkscape ni cairosvg. Ver el docstring de este archivo.')
    print(f'Herramienta: {tool}')
    made = []
    for name in NAMES:
        src = SVG_DIR / f'{name}.svg'
        for size in SIZES:
            dst = out_path(name, size)
            conv(src, dst, size)
            made.append(dst)
            print(f'  {dst.relative_to(ROOT)}  {dst.stat().st_size / 1024:.1f} KB')
    total = sum(p.stat().st_size for p in made) / 1024
    print(f'{len(made)} PNG, {total:.1f} KB en total')


if __name__ == '__main__':
    main()
