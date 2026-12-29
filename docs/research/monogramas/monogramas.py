#!/usr/bin/env python3
"""Genera los monogramas Galivelop (GVV-42): un SVG por proyecto y, con --hoja, la hoja de comparación.

Marca de `docs/marca.md` del Portal, §J: cuadrado de 128 con chaflán de 28, acento de fondo y trazo blanco
redondeado, y la esquina cortada doblada en tono hondo (relieve A, elegido por la persona). Las letras se trazan aquí, sin fuentes.
Uso: python3 monogramas.py [--variantes] [--hoja <repo del Portal>]   (las hojas piden rsvg-convert; el Portal solo se lee)
"""
import math
import pathlib
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent

# (archivo, fila 1, fila 2, acento, nombre). «*»: el acento no está declarado en ningún repo; propuesto aquí.
PROYECTOS = [
    ("galivelop", "GV", "", "#1aa6df", "Galivelop"),
    ("galivelop-workflow", "GW", "", "#3D6FD9", "Galivelop Workflow"),
    ("galivelop-ade", "GV", "ADE", "#0097AC", "Galivelop ADE"),
    ("galivelop-artifacts", "GV", "A", "#B0683A", "Galivelop Artifacts"),
    ("galivelop-client-catcher", "GV", "CC", "#159A5C", "Galivelop Client Catcher"),
    ("galivelop-client-center", "GV", "CE", "#1aa6df", "Galivelop Client Center"),
    ("galivelop-forge", "GV", "F", "#DC4A2C", "Galivelop Forge"),
    ("galivelop-image-generator", "GV", "IG", "#7C5CD6", "Galivelop Image Generator"),
    ("galivelop-models", "GV", "MA", "#B455C8", "Galivelop Model Atlas"),
    ("galivelop-runtime", "GV", "Run", "#E3A008", "Galivelop Runtime"),
    ("galivelop-shared-dealer", "GV", "SD", "#4391d7", "Galivelop Share Dealer"),
    ("galivelop-social-manage", "GV", "SM", "#0ca387", "GVSocial"),
    ("galivelop-terminal", "GV", "Term", "#6C5CE7", "Galivelop Terminal"),
    ("galivelop-voice-generator", "GV", "VG", "#D9467A", "Galivelop Voice Generator"),
    ("galivelop-watch", "GV", "WH", "#E8801A", "Galivelop Watch"),
    ("galivelop-worlds", "GV", "WD", "#5AA832", "Galivelop Worlds"),
    ("tarkor", "WM", "FT", "#b8862b", "Tarkor"),
    ("toveriai", "to", "VeriAI", "#2F7A55", "toVeriAI"),
    ("galivelop-video-generator", "GV", "V", "#798131", "Galivelop Video Generator"),
    ("galivelop-music-generator", "GV", "MG", "#9b3b75", "Galivelop Music Generator"),
    ("galivelop-anime-generator", "GV", "AG", "#EE7B72", "Galivelop Anime Generator"),  # *
    ("galivelop-developer", "GV", "Code", "#0E9A93", "Galivelop Developer"),
    ("galivelop-evaluator", "GV", "Eva", "#B4C424", "Galivelop Evaluator"),
    ("galivelop-beta-tester", "GV", "BT", "#64748B", "Galivelop Beta Tester"),  # *
    ("galivelop-marketplace", "GV", "MK", "#1a85c8", "Galivelop Marketplace"),
    ("galivelop-model-creator", "GV", "MC", "#46307F", "Galivelop Model Creator"),  # *
    ("galivelop-system-health", "GV", "SH", "#1D4E63", "Galivelop System Health"),  # *
]

EQUIS = 0.27  # dónde empieza la altura de la x, desde arriba, en parte de la altura de la mayúscula

# Trazado de cada letra en una caja de 1×1 (se estira a ancho × alto).
LETRAS = {
    "V": "M0 0 L.5 1 L1 0",
    "W": "M0 0 L.25 1 L.5 .22 L.75 1 L1 0",
    "T": "M0 0 H1 M.5 0 V1",
    "A": "M0 1 L.5 0 L1 1 M.13 .74 H.87",
    "D": "M0 0 H.36 C.8 0 1 .2 1 .5 C1 .8 .8 1 .36 1 H0 Z",
    "E": "M1 0 H0 V1 H1 M0 .5 H.86",
    "F": "M1 0 H0 V1 M0 .5 H.84",
    "R": "M0 1 V0 H.52 C.84 0 1 .1 1 .28 C1 .46 .84 .56 .52 .56 H0 M.5 .56 L1 1",
    "B": "M0 0 H.5 C.8 0 .92 .1 .92 .245 C.92 .39 .8 .49 .5 .49 H0 M.5 .49 C.84 .49 1 .59 1 .745 C1 .9 .84 1 .5 1 H0 V0",
    "I": "M0 0 V1",
    "M": "M0 1 V0 L.5 .66 L1 0 V1",
    "K": "M0 0 V1 M1 0 L0 .62 M.36 .4 L1 1",
    "H": "M0 0 V1 M1 0 V1 M0 .5 H1",
    "C": "M.93 .2 C.84 .07 .7 0 .53 0 C.2 0 0 .2 0 .5 C0 .8 .2 1 .53 1 C.7 1 .84 .93 .93 .8",
    "G": "M.92 .17 C.83 .06 .7 0 .52 0 C.2 0 0 .2 0 .5 C0 .8 .2 1 .52 1 C.82 1 1 .84 1 .56 H.6",
    "S": ("M.93 .18 C.84 .06 .69 0 .5 0 C.2 0 .03 .1 .03 .255 C.03 .42 .2 .455 .5 .5 "
          "C.8 .545 .98 .59 .98 .745 C.98 .9 .8 1 .5 1 C.29 1 .12 .94 .02 .81"),
    # Minúsculas: X es la altura de la x, N la mitad de su ojo.
    "u": "M0 X V.7 C0 .9 .15 1 .48 1 C.8 1 1 .9 1 .7 M1 X V1",
    "n": "M0 X V1 M0 .6 C0 .37 .2 X .52 X C.85 X 1 .37 1 .58 V1",
    "m": "M0 X V1 M0 .52 C0 .36 .09 X .25 X C.41 X .5 .36 .5 .52 V1 M.5 .52 C.5 .36 .59 X .75 X C.91 X 1 .36 1 .52 V1",
    "r": "M0 X V1 M0 .62 C0 .38 .35 X 1 X",
    "e": "M0 N H1 C1 .41 .8 X .5 X C.2 X 0 .41 0 N C0 .86 .2 1 .52 1 C.7 1 .84 .96 .94 .87",
    "o": "M.5 X C.2 X 0 .41 0 N C0 .86 .2 1 .5 1 C.8 1 1 .86 1 N C1 .41 .8 X .5 X Z",
    "a": "M1 X V1 M1 N C1 .41 .8 X .5 X C.2 X 0 .41 0 N C0 .86 .2 1 .5 1 C.8 1 1 .86 1 N",
    "d": "M1 0 V1 M1 N C1 .41 .8 X .5 X C.2 X 0 .41 0 N C0 .86 .2 1 .5 1 C.8 1 1 .86 1 N",
    "v": "M0 X L.5 1 L1 X",
    "t": "M.36 0 V.74 C.36 .93 .5 1 .72 1 H1 M0 X H1",
    "i": "M0 X V1 M0 0 H.01",
}

# Ancho de cada letra en parte de la altura de la mayúscula.
ANCHO = dict(V=.86, W=1.2, T=.78, A=1, D=.76, E=.66, F=.66, R=.72, B=.72, I=0, M=.94, K=.74, H=.74, C=.82, G=.88,
             S=.74, u=.54, n=.54, m=.9, r=.3, e=.58, o=.58, a=.56, d=.56, v=.58, t=.42, i=0)

# Cuánto aire sobra a (izquierda, derecha) de cada letra: 0 recta, más si es redonda, diagonal o abierta.
AIRE = {**{c: (0, 0) for c in "MHIni"}, **{c: (.25, .25) for c in "CGSo"}, **{c: (.5, .5) for c in "VWAv"},
        "T": (.6, .6), "D": (0, .25), "B": (0, .25), "E": (0, .15), "F": (0, .4), "R": (0, .2), "K": (0, .3),
        "u": (0, 0), "m": (0, 0), "r": (0, .6), "e": (.25, .25), "a": (.25, 0), "d": (.25, 0), "t": (.4, .3)}
PAREJA = {"Te": -4.5, "Ve": -2.5, "iA": -1, "va": -1}  # ajuste a mano, en unidades del lienzo


def n(v):
    return f"{round(v, 1) + 0:g}"


def traza(c, x, y, w, h):
    """Lleva la letra a su caja: esquina en (x, y), ancho w y alto h."""
    sal, eje = [], 0
    texto = LETRAS[c].replace("X", str(EQUIS)).replace("N", str((1 + EQUIS) / 2))
    for t in texto.replace("M", " M").split():
        orden = t[0] if t[0].isalpha() else ""
        num = t[len(orden):]
        if orden:
            eje = 1 if orden == "V" else 0
        if not num:
            sal.append(orden)
            continue
        sal.append(orden + n(y + float(num) * h if eje else x + float(num) * w))
        eje = 1 - eje
    return " ".join(sal)


def fila(letras, y, h, grosor, claro, util, centro=64):
    """Trazos de una fila centrada; si no cabe en `util` (borde a borde), se estrechan las letras, no el trazo."""
    huecos = [grosor + claro * max(.2, 1 - AIRE[a][1] - AIRE[b][0]) + PAREJA.get(a + b, 0)
              for a, b in zip(letras, letras[1:])] + [0]
    anchos = [ANCHO[c] * h for c in letras]
    k = min(1, (util - grosor - sum(huecos)) / (sum(anchos) or 1))
    anchos = [a * k for a in anchos]
    x = centro - (sum(anchos) + sum(huecos)) / 2
    trazos = []
    for c, a, s in zip(letras, anchos, huecos):
        trazos.append(traza(c, x, y, a or h, h))
        x += a + s
    return trazos, k


# Según cuántas letras lleva la segunda fila: grosor y aire entre letras.
SEGUNDA = {1: (12.5, 0), 2: (12, 7), 3: (10, 6), 4: (8.6, 4.6), 6: (7.4, 3.6)}


# Tono del pliegue donde oscurecer el acento no basta (los dos que vio la persona).
HONDO = {"#6C5CE7": "#3a2a9e", "#EE7B72": "#a23a36"}


def svg(uno, dos, acento, nombre, fondo="", sombra="", centro=60, plegado=True):
    """`fondo`: capas sobre el acento y bajo las letras; `sombra`: color de la sombra dura (solo en las variantes);
    `centro`: dónde se centra la primera de dos filas, apartada del pliegue; `plegado`: esquina doblada."""
    if plegado:
        fondo = f'<path d="M100 0V28H128Z" fill="{HONDO.get(acento) or tono(acento, .62)}"/>\n' + fondo
    if not dos:
        alto = 48 if uno == "GV" else 42
        filas = [(fila(uno, 64 - alto / 2, alto, 12, 6, 112), 12)]
    else:
        g, claro = SEGUNDA[len(dos)]
        filas = [(fila(uno, 19.5, 28, 9, 6, 82 if plegado else 90, centro), 9), (fila(dos, 113 - g / 2 - (52 - g), 52 - g, g, claro, 107), g)]
    grupos = "\n".join(f'    <g stroke-width="{n(g)}">\n' + "\n".join(f'      <path d="{t}"/>' for t in tr) + "\n    </g>"
                       for (tr, _), g in filas)
    if sombra:
        fondo += (f'<g transform="translate(3 3)" fill="none" stroke="{sombra}" stroke-linecap="round" '
                  f'stroke-linejoin="round">\n{grupos}\n  </g>\n')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512" role="img" '
            f'aria-label="Monograma {uno}{dos} de {nombre}">\n'
            f'  <path d="M0 0H100L128 28V128H0Z" fill="{acento}"/>\n{fondo}'
            f'  <g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">\n{grupos}\n  </g>\n</svg>\n')


def antes(portal, slug):
    """El monograma de hoy: el del árbol del Portal o, si falta, el de su rama claude/gvsd."""
    ruta = f"public/marca/monogramas/{slug}.svg"
    if (portal / ruta).exists():
        return (portal / ruta).read_text(encoding="utf-8")
    r = subprocess.run(["git", "-C", str(portal), "show", f"claude/gvsd:{ruta}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def hoja(portal):
    cols, cw, ch, cab = 3, 470, 200, 34
    alto = cab + math.ceil(len(PROYECTOS) / cols) * ch
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols * cw}" height="{alto}" font-family="sans-serif" '
         f'font-size="13" fill="#10202d"><rect width="100%" height="100%" fill="#f4efe4"/>']
    for c in range(cols):
        p += [f'<text x="{c * cw + dx}" y="22">{t}</text>' for dx, t in ((14, "antes"), (184, "después"), (356, "48 px"))]
    for i, (slug, uno, dos, acento, nombre) in enumerate(PROYECTOS):
        x, y = i % cols * cw + 14, i // cols * ch + cab
        for viejo, xg, xp in ((True, x, x + 342), (False, x + 170, x + 396)):
            s = antes(portal, slug) if viejo else svg(uno, dos, acento, nombre)
            if s is None:
                p.append(f'<text x="{xg + 48}" y="{y + 84}" opacity=".6">no había</text>')
                continue
            dentro = s.split("\n", 1)[1].rsplit("</svg>", 1)[0]
            for xx, yy, t in ((xg, y, 160), (xp, y + 56, 48)):
                p.append(f'<svg x="{xx}" y="{yy}" width="{t}" height="{t}" viewBox="0 0 128 128">{dentro}</svg>')
        p.append(f'<text x="{x}" y="{y + 178}">{slug.replace("galivelop-", "")} · {uno}{"/" + dos if dos else ""} · {acento}</text>')
    p.append("</svg>")
    subprocess.run(["rsvg-convert", "-o", str(AQUI / "hoja.png")], input="".join(p).encode(), check=True)


def tono(color, k):
    """El color oscurecido: k = 1 lo deja igual."""
    return "#" + "".join(f"{round(int(color[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def grabado(color):
    """Líneas de buril onduladas que engordan hacia abajo a la derecha; tinta plana, sin degradado."""
    trazos = []
    for y0 in range(-1, 134, 5):
        xs = range(0, 129, 4)
        medio = [(x, y0 + 1.3 * math.sin(x / 13 + y0 / 17)) for x in xs]
        g = [.25 + 1.15 * (x + y0) / 256 for x in xs]
        borde = [f"{x} {n(y - d)}" for (x, y), d in zip(medio, g)] + [f"{x} {n(y + d)}" for (x, y), d in zip(medio, g)][::-1]
        trazos.append("M" + " L".join(borde) + "Z")
    return (f'<clipPath id="chaflan"><path d="M0 0H100L128 28V128H0Z"/></clipPath>'
            f'<path clip-path="url(#chaflan)" d="{" ".join(trazos)}" fill="{color}"/>')


def variantes():
    """Hoja de relieves para GV/Term y GV/AG; sobre la base plana."""
    rotulos = ["Actual, plano", "A · esquina doblada", "B · sombra dura", "A+B", "C · dos planos", "D · grabado", "Todo junto"]
    casos = [q for q in PROYECTOS if q[0] in ("galivelop-terminal", "galivelop-anime-generator")]
    cw, ch, cab = 344, 440, 40
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw * len(rotulos) + 24}" height="{cab + ch * len(casos)}" '
         f'font-family="sans-serif" font-size="20" fill="#10202d"><rect width="100%" height="100%" fill="#f4efe4"/>']
    for f, (slug, uno, dos, acento, nombre) in enumerate(casos):
        # Más oscuro que el hondo de texto (#5341c9 en Terminal), que sobre el acento casi no se ve.
        hondo, medio = {"#6C5CE7": "#3a2a9e", "#EE7B72": "#a23a36"}[acento], tono(acento, .84)
        pliegue = f'<path d="M100 0V28H128Z" fill="{hondo}"/>'
        planos = f'<path d="M128 28V128H28Z" fill="{medio}"/>'
        capas = [("", ""), (pliegue, ""), ("", hondo), (pliegue, hondo), (planos, ""), (grabado(medio), ""),
                 (planos + grabado(tono(acento, .74)) + pliegue, hondo)]
        for i, (rotulo, (fondo, sombra)) in enumerate(zip(rotulos, capas)):
            x, y = 24 + i * cw, cab + f * ch
            dentro = svg(uno, dos, acento, nombre, fondo, sombra, 60 if pliegue in fondo else 64, plegado=False).split("\n", 1)[1].rsplit("</svg>", 1)[0]
            p.append(f'<text x="{x}" y="{y - 12}">{uno}/{dos} · {rotulo}</text>')
            for yy, t in ((y, 320), (y + 336, 48)):
                p.append(f'<svg x="{x}" y="{yy}" width="{t}" height="{t}" viewBox="0 0 128 128">{dentro}</svg>')
    p.append("</svg>")
    subprocess.run(["rsvg-convert", "-o", str(AQUI / "variantes.png")], input="".join(p).encode(), check=True)


def main():
    for slug, uno, dos, acento, nombre in PROYECTOS:
        (AQUI / f"{slug}.svg").write_text(svg(uno, dos, acento, nombre), encoding="utf-8")
    print(f"{len(PROYECTOS)} monogramas en {AQUI}")
    if "--variantes" in sys.argv:
        variantes()
    if "--hoja" in sys.argv:
        hoja(pathlib.Path(sys.argv[sys.argv.index("--hoja") + 1]))


if __name__ == "__main__":
    main()
