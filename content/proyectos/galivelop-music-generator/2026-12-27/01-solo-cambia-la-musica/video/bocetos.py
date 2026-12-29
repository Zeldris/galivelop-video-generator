#!/usr/bin/env python3
"""Bocetos de los dibujos que faltan (P-fnrhza y P-0v0ge9), con el tamaño de lo pedido. Al llegar cada uno,
se cambia su línea en PIEZAS, al principio del guion de index.html, y se borra de aquí.

    python3 video/bocetos.py
"""
from pathlib import Path

IMG = Path(__file__).resolve().parent / 'img'
TINTA, HONDO, D2, D3, ORO = '#0a141b', '#0072a8', '#005f8d', '#004a6e', '#d8a24a'


def svg(nombre, ancho, alto, cuerpo):
    (IMG / f'{nombre}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}">\n{cuerpo}\n</svg>\n')


# marco: banda de 135 arriba, ventana de 40,135 a 1880,900 y abertura de 0,915 a 1920,1080, las dos transparentes.
svg('marco', 1920, 1080, f'''<path fill="{D2}" fill-rule="evenodd" d="M0 0H1920V915H0zM40 135V900H1880V135z"/>
<path fill="{HONDO}" d="M0 0H1920V113H0z"/><path fill="{D3}" d="M0 113H1920V123H0z"/>
<path fill="none" stroke="{TINTA}" stroke-width="6" d="M40 135H1880V900H40z"/>
<path fill="{ORO}" d="M0 903H1920V909H0z"/><path fill="{TINTA}" d="M0 909H1920V915H0z"/>''')

# carton: ocho pliegues de 300, se repite sin costura.
hojas = ''.join(f'<path fill="{"#d3bf94" if i % 2 else "#ecdcb8"}" d="M{i * 300} 0H{i * 300 + 300}V300H{i * 300}z"/>'
                f'<path fill="#b49a68" d="M{i * 300} 0H{i * 300 + 5}V300H{i * 300}z"/>' for i in range(8))
svg('carton', 2400, 300, hojas + '<path fill="#9a8358" d="M0 0H2400V7H0zM0 286H2400V300H0z"/>')

MANGA = '<path fill="#4a3a2b" d="M560 1024L470 640 760 470 1024 720V1024z"/><path fill="#f2a64a" d="M470 640L760 470 796 520 492 706z"/>'
PIEL, SOMBRA = '#c98f68', '#8f5e40'


def dedos(puntas):
    trazos = [f'<path d="M{x0} {y0}L{x1} {y1}L{x2} {y2}" fill="none" stroke="{{}}" stroke-width="{{}}" stroke-linejoin="round" stroke-linecap="round"/>' for x0, y0, x1, y1, x2, y2 in puntas]
    return ''.join(t.format(SOMBRA, 92) + t.format(PIEL, 78) for t in trazos)


svg('mano-agarra', 1024, 1024, MANGA + f'<path fill="{PIEL}" stroke="{SOMBRA}" stroke-width="8" d="M486 660L300 420 340 210 560 130 720 300 760 490z"/>'
    + dedos([(560, 190, 440, 70, 300, 190), (480, 230, 360, 110, 220, 230), (410, 290, 290, 170, 160, 290), (370, 360, 260, 260, 140, 370)])
    + f'<path d="M420 520L280 480 200 430" fill="none" stroke="{SOMBRA}" stroke-width="86" stroke-linejoin="round" stroke-linecap="round"/><path d="M420 520L280 480 200 430" fill="none" stroke="{PIEL}" stroke-width="72" stroke-linejoin="round" stroke-linecap="round"/>')
svg('mano-suelta', 1024, 1024, MANGA + f'<path fill="{PIEL}" stroke="{SOMBRA}" stroke-width="8" d="M486 660L330 430 360 240 560 170 720 310 760 490z"/>'
    + dedos([(580, 230, 500, 100, 440, 50), (500, 250, 380, 120, 300, 70), (430, 300, 290, 200, 190, 160), (390, 370, 250, 310, 140, 290)])
    + f'<path d="M430 520L330 540 230 560" fill="none" stroke="{SOMBRA}" stroke-width="86" stroke-linejoin="round" stroke-linecap="round"/><path d="M430 520L330 540 230 560" fill="none" stroke="{PIEL}" stroke-width="72" stroke-linejoin="round" stroke-linecap="round"/>')

# artesano-fragua: mira a la fila (a su izquierda), delantal de cuero y martillo bajado, sin farol.
svg('artesano-fragua', 380, 900, f'''<g stroke="{TINTA}" stroke-width="7" stroke-linejoin="round">
<path fill="#1d3342" d="M120 560H282L300 860H222L204 640 182 860H104z"/><path fill="{TINTA}" d="M62 850H190V894H62zM212 850H318V894H200z"/>
<path fill="#7d3b2a" d="M112 250L190 218 272 250 304 420 288 600H106L96 420z"/>
<path fill="#8a5a34" d="M126 300H252L268 700H104z"/><path fill="none" d="M126 300L160 226M252 300L226 226M110 470H262"/>
<path fill="#7d3b2a" d="M118 262L70 400 60 520 104 528 116 420 150 320z"/><path fill="{PIEL}" d="M56 514H108L104 566H60z"/>
<path fill="#5a4632" d="M74 548H92V742H74z"/><path fill="#5d6b75" d="M36 726H130V782H36z"/>
<path fill="#7d3b2a" d="M262 262L318 410 306 540 262 532 268 420 236 330z"/><path fill="{PIEL}" d="M260 526H310L300 580H262z"/>
<path fill="{PIEL}" d="M146 84H238V190L212 226H170L140 196 118 160 140 142z"/>
<path fill="#d9dde0" d="M140 160L206 156 240 120V196L212 236H168L138 204z"/><path fill="#8b949b" d="M140 92L160 40H226L252 84 244 150 222 128V96z"/>
</g><path fill="{TINTA}" d="M148 122H166V134H148z"/>''')
