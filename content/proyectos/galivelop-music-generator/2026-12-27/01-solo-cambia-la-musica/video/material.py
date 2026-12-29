#!/usr/bin/env python3
"""Trae y monta el material de la pieza. Se puede repetir: mismo material, mismos archivos.

    python3 video/material.py            imágenes, notas, voice.wav y music.wav
    python3 video/material.py sonido     solo el sonido (tras mover un tiempo de cuts.js)

Las grabaciones y las músicas van enteras: aquí no se corta ninguna.
"""
import json, re, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CASA = Path.home()
DIBUJOS = CASA / 'Desktop/images-social/galivelop/Galivelop/2027-01'
AUDIO = CASA / '.local/share/galivelop-audio/escuchas'
MUSICAS = AUDIO / 'social-2027-01/solo-cambia-la-musica'
EFECTOS = AUDIO / 'efectos/pistas'
FRAGUA = CASA / '.local/share/galivelop-voice/proyectos/portal/escucha/social-2027-01-hwnbx4/entrega/fragua-1.wav'
VUELTAS = ['traviesa', 'inquietante', 'triste']


def tiempos():
    texto = (AQUI / 'cuts.js').read_text()
    leer = lambda n: {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', re.search(rf'{n} = {{(.*?)}}', texto).group(1))}
    return leer('CUTS'), leer('VUELTA')


def webp(origen, salida, filtro):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(origen), '-vf', filtro, '-frames:v', '1', '-c:v', 'libwebp', '-quality', '92',
                    str(AQUI / 'img' / salida)], check=True)


def contorno(png, ancho, alto):
    """El rectángulo de lo que no es transparente: [ancho, alto, x, y]."""
    alfa = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(png), '-vf', 'alphaextract,format=gray', '-f', 'rawvideo', '-'], check=True, capture_output=True).stdout
    filas = [alfa[y * ancho:(y + 1) * ancho] for y in range(alto)]
    ys = [y for y, f in enumerate(filas) if max(f) > 40]
    columnas = [x for x in range(ancho) if max(alfa[x::ancho]) > 40]
    return columnas[-1] - columnas[0] + 1, ys[-1] - ys[0] + 1, columnas[0], ys[0]


def imagenes():
    for nombre in ('encendida', 'apagada'):
        webp(DIBUJOS / f'85-taller-fragua-{nombre}.png', f'taller-{nombre}.webp', 'scale=1920:1080:flags=lanczos')
    # Cada artesano, recortado a su contorno: así su alto y sus pies son los de la ficha 85-86-taller-y-banco.md.
    for nombre in ('voz', 'pintura', 'musica', 'imagen'):
        png = DIBUJOS / f'85-artesano-{nombre}.png'
        webp(png, f'artesano-{nombre}.webp', 'crop={}:{}:{}:{},scale=-1:760:flags=lanczos'.format(*contorno(png, 1536, 2304)))
    webp(DIBUJOS / '87-organillo/organillo.png', 'organillo.webp', 'null')


def notas():
    datos = {n: [[x['inicio_s'], x['duracion_s'], x['altura_midi'], int(x.get('nota_que_no_termina', False)), int(x.get('larga', False))]
                 for x in json.loads((MUSICAS / f'{n}-1.json').read_text())['notas']] for n in VUELTAS}
    (AQUI / 'notas.js').write_text('// Lo escribe material.py con las notas de P-qazc24: [inicio s, duración s, altura MIDI, la que no termina, larga].\n'
                                   f'globalThis.NOTAS = {json.dumps(datos)};\n')


def montar(piezas, salida, canales, total):
    entradas = [x for f, _ in piezas for x in ('-i', str(f))]
    filtros = [f'[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts={canales},adelay={round(t * 48000)}S:all=1[p{i}]' for i, (_, t) in enumerate(piezas)]
    mezcla = ''.join(f'[p{i}]' for i in range(len(piezas))) + f'amix=inputs={len(piezas)}:normalize=0:duration=longest,apad=whole_dur={total}[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros + [mezcla]), '-map', '[a]',
                    '-t', str(total), '-c:a', 'pcm_s24le', '-bitexact', str(salida)], check=True)


def sonido():
    cuts, vuelta = tiempos()
    frase = AQUI / 'voz/fragua-1.wav'
    frase.parent.mkdir(exist_ok=True)
    frase.write_bytes(FRAGUA.read_bytes())
    inicios = [i * vuelta['L'] for i in range(3)]
    # La narración (P-hwnbx4) se añade aquí, en cuts['una'] + 0.3, y en voices.json, cuando la persona la elija.
    montar([(frase, t + vuelta['frase']) for t in inicios], AQUI / 'voice.wav', 'mono', cuts['fin'])
    pistas = [(MUSICAS / f'{n}-1.wav', t) for n, t in zip(VUELTAS, inicios)] + [(MUSICAS / 'traviesa-1.wav', cuts['una'])]
    for t in inicios[:2]:
        pistas += [(EFECTOS / 'roce-1.wav', t + vuelta['roce']), (EFECTOS / 'encaje-1.wav', t + vuelta['encaje'])]
    montar(pistas, AQUI / 'music.wav', 'stereo', cuts['fin'])


if __name__ == '__main__':
    if sys.argv[1:] != ['sonido']:
        (AQUI / 'img').mkdir(exist_ok=True)
        imagenes()
        notas()
    sonido()
