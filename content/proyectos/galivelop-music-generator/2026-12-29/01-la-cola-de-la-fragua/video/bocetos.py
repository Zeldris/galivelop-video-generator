#!/usr/bin/env python3
"""Bocetos de las dos figuras que faltan: quien pone orden (P-gzxdvm) y quien lleva la fragua (P-0v0ge9).
Al llegar cada una, se cambia su archivo en escena.js y se borra de aquí.

    python3 video/bocetos.py
"""
from pathlib import Path

IMG = Path(__file__).resolve().parent / 'img'
TINTA, HONDO, CELESTE, D3, ORO, PIEL, PAPEL = '#0a141b', '#0072a8', '#1aa6df', '#004a6e', '#ffc65c', '#c98f68', '#fbfcfd'


def svg(nombre, ancho, alto, cuerpo):
    (IMG / f'{nombre}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}">\n{cuerpo}\n</svg>\n')


# gvrun: mira a la fila (a su izquierda), una mano en alto que la para y, en la otra, el tablero con las fichas de turno.
fichas = ''.join(f'<circle cx="{x}" cy="{y}" r="24" fill="{ORO}"/><path fill="none" d="M{x} {y - 24}V{y - 38}"/>' for x, y in ((368, 482), (430, 482), (368, 566), (430, 566)))
svg('gvrun', 480, 900, f'''<g stroke="{TINTA}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">
<path fill="#1d3342" d="M168 600H318L322 850H258L246 660 226 850H162z"/><path fill="{TINTA}" d="M112 852H232V894H106zM210 852H330V894H204z"/>
<path fill="{HONDO}" d="M292 250L352 330 372 452 322 470 292 390z"/>
<path fill="{CELESTE}" d="M172 236L236 218 304 240 326 420 348 700H138L160 420z"/>
<path fill="{HONDO}" d="M270 230L304 240 326 420 348 700H286L280 420z"/>
<path fill="none" d="M214 230L204 440 196 700"/><path fill="{ORO}" d="M157 436L327 436 330 474H154z"/>
<path fill="none" stroke="{PAPEL}" stroke-width="22" d="M182 246L306 428"/>
<path fill="{CELESTE}" d="M178 240L128 300 104 296 92 206 42 214 60 350 122 378 196 322z"/><path fill="{PAPEL}" d="M36 186H98V216H40z"/>
<path fill="{PIEL}" d="M44 186L30 120 42 116 54 146 50 78 64 76 72 140 76 72 90 74 90 142 102 92 114 96 104 160 94 186z"/>
<path fill="{PIEL}" d="M184 96H280V190L262 232H206L196 204H176L174 176 158 164 176 136z"/>
<path fill="#5a3a26" d="M236 100H288V178L268 196 256 150H236z"/>
<path fill="{CELESTE}" d="M170 56L200 22H284L300 62V104H170z"/><path fill="{ORO}" d="M170 82H300V106H170z"/><path fill="{TINTA}" d="M118 108L172 94 226 106V116H120z"/>
<path fill="#5a4632" d="M322 420H476V612H322z"/>{fichas}
<path fill="{PIEL}" d="M312 440H352V486H318z"/>
</g><path fill="{TINTA}" d="M186 134H202V148H186z"/>''')

# quien lleva la fragua: el boceto del montaje anterior, delantal de cuero y martillo bajado.
svg('fragua', 380, 900, f'''<g stroke="{TINTA}" stroke-width="7" stroke-linejoin="round">
<path fill="#1d3342" d="M120 560H282L300 860H222L204 640 182 860H104z"/><path fill="{TINTA}" d="M62 850H190V894H62zM212 850H318V894H200z"/>
<path fill="#7d3b2a" d="M112 250L190 218 272 250 304 420 288 600H106L96 420z"/>
<path fill="#8a5a34" d="M126 300H252L268 700H104z"/><path fill="none" d="M126 300L160 226M252 300L226 226M110 470H262"/>
<path fill="#7d3b2a" d="M118 262L70 400 60 520 104 528 116 420 150 320z"/><path fill="{PIEL}" d="M56 514H108L104 566H60z"/>
<path fill="#5a4632" d="M74 548H92V742H74z"/><path fill="#5d6b75" d="M36 726H130V782H36z"/>
<path fill="#7d3b2a" d="M262 262L318 410 306 540 262 532 268 420 236 330z"/><path fill="{PIEL}" d="M260 526H310L300 580H262z"/>
<path fill="{PIEL}" d="M146 84H238V190L212 226H170L140 196 118 160 140 142z"/>
<path fill="#d9dde0" d="M140 160L206 156 240 120V196L212 236H168L138 204z"/><path fill="#8b949b" d="M140 92L160 40H226L252 84 244 150 222 128V96z"/>
</g><path fill="{TINTA}" d="M148 122H166V134H148z"/>''')
