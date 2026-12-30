"""ANSI de `tmux capture-pane -e` -> HTML en rejilla. Uso: ansi2png.py entrada salida.html fila0 fila1 col0 col1 cuerpo fuente"""
import html, re, sys
src, out, r0, r1, c0, c1, size, font = sys.argv[1:9]
r0, r1, c0, c1, size = map(int, (r0, r1, c0, c1, size))
def x256(n):
    if n < 16: return ['#0d171e','#e0559a','#3fb27f','#e0a526','#8f82ee','#e0559a','#1aa6df','#e6eef3'][n % 8]
    if n > 231: v = 8 + (n - 232) * 10; return f'rgb({v},{v},{v})'
    n -= 16; l = [0, 95, 135, 175, 215, 255]; return f'rgb({l[n//36]},{l[n//6%6]},{l[n%6]})'
st = dict(fg='#e6eef3', bg='', b=False, d=False); rows = []
for line in open(src, encoding='utf-8').read().split('\n'):
    cells = []
    for m in re.finditer(r'\x1b\[([\d;]*)m|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|(.)', line):
        if m[2] is not None: cells.append((m[2], dict(st))); continue
        if m[1] is None: continue
        p = [int(v or 0) for v in m[1].split(';')]; i = 0
        while i < len(p):
            c = p[i]
            if c == 0: st = dict(fg='#e6eef3', bg='', b=False, d=False)
            elif c == 1: st['b'] = True
            elif c == 2: st['d'] = True
            elif c == 22: st['b'] = st['d'] = False
            elif c in (38, 48):
                k = 'fg' if c == 38 else 'bg'
                if p[i+1] == 5: st[k] = x256(p[i+2]); i += 2
                else: st[k] = 'rgb(%d,%d,%d)' % tuple(p[i+2:i+5]); i += 4
            elif c == 39: st['fg'] = '#e6eef3'
            elif c == 49: st['bg'] = ''
            elif 30 <= c <= 37: st['fg'] = x256(c - 30)
            elif 90 <= c <= 97: st['fg'] = x256(c - 90)
            i += 1
    rows.append(cells)
w = size * .6; h = round(size * 1.5)
o = [f'<!doctype html><meta charset=utf-8><style>@font-face{{font-family:J;src:url("file://{font}")}}body{{margin:0;background:#0d171e;width:{(c1-c0)*w}px;height:{(r1-r0)*h}px;position:relative;overflow:hidden}}i{{position:absolute;font:normal {size}px/{h}px J;white-space:pre;width:{w}px;height:{h}px}}</style>']
for y, cells in enumerate(rows[r0:r1]):
    for x, (ch, s) in enumerate(cells[c0:c1]):
        if ch == ' ' and not s['bg']: continue
        o.append(f'<i style="left:{x*w}px;top:{y*h}px;color:{s["fg"]};{"background:"+s["bg"]+";" if s["bg"] else ""}{"font-weight:700;" if s["b"] else ""}{"opacity:.55;" if s["d"] else ""}">{html.escape(ch)}</i>')
open(out, 'w').write(''.join(o))
