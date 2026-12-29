#!/usr/bin/env python3
"""Trae las ilustraciones de P-9nygag, que no van a git. Se puede repetir.

    python3 video/material.py
"""
import subprocess
from pathlib import Path

IMG = Path(__file__).resolve().parent / 'img'
DIBUJOS = Path.home() / 'Desktop/images-social/galivelop/Galivelop/2027-01'


def webp(origen, salida, filtro):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(origen), '-vf', filtro, '-frames:v', '1', '-c:v', 'libwebp', '-quality', '92',
                    str(IMG / salida)], check=True)


def contorno(png, ancho, alto):
    """El rectángulo de lo que no es transparente: [ancho, alto, x, y]."""
    alfa = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(png), '-vf', 'alphaextract,format=gray', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
    filas = [alfa[y * ancho:(y + 1) * ancho] for y in range(alto)]
    ys = [y for y, f in enumerate(filas) if max(f) > 40]
    columnas = [x for x in range(ancho) if max(alfa[x::ancho]) > 40]
    return columnas[-1] - columnas[0] + 1, ys[-1] - ys[0] + 1, columnas[0], ys[0]


if __name__ == '__main__':
    IMG.mkdir(exist_ok=True)
    webp(DIBUJOS / '85-taller-fragua-encendida.png', 'taller.webp', 'scale=1920:1080:flags=lanczos')
    # Recortados a su contorno y a 760 de alto: las poses de escena.js se miden sobre ese tamaño.
    for nombre in ('voz', 'pintura', 'musica', 'imagen'):
        png = DIBUJOS / f'85-artesano-{nombre}.png'
        webp(png, f'artesano-{nombre}.webp', 'crop={}:{}:{}:{},scale=-1:760:flags=lanczos'.format(*contorno(png, 1536, 2304)))
