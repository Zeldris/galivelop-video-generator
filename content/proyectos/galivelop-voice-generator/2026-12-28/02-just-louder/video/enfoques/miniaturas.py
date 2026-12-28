# Miniaturas de los tres enfoques, con las ondas de los audios reales. Uso: python3 miniaturas.py <dir-audios>
import sys, wave, pathlib
here = pathlib.Path(__file__).parent

def peaks(name, n=64):
    with wave.open(f'{sys.argv[1]}/{name}') as w:
        width, raw = w.getsampwidth(), w.readframes(w.getnframes())
    s = [abs(int.from_bytes(raw[i:i+width], 'little', signed=True)) / 2**(8*width-1) for i in range(0, len(raw), width)]
    loud = [i for i, v in enumerate(s) if v > 0.02]
    s = s[loud[0]:loud[-1]]
    return [max(s[i*len(s)//n:(i+1)*len(s)//n]) for i in range(n)]

A, B = peaks('same-sentence-16LUFS.wav'), peaks('same-sentence-23LUFS.wav')

def wav(p, x, y, w, h, color):  # h: media altura a plena escala
    step = w / len(p)
    return ''.join(f'<rect x="{x+i*step:.1f}" y="{y-v*h:.1f}" width="{step*.7:.1f}" height="{max(6,2*v*h):.1f}" rx="6" fill="{color}"/>' for i, v in enumerate(p))

def text(x, y, size, s, color='#f4f1ea', anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="800" fill="{color}" text-anchor="{anchor}">{s}</text>'

def line(y, x0=80, x1=1840):
    return f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#f4f1ea" stroke-width="8" stroke-dasharray="30 20"/>'

CORAL, GREEN, GREY = '#ff6b4a', '#4fd695', '#6d7480'
out = {
  # historia: la toma alta, hundida bajo la línea
  'a': text(90, 230, 170, 'Louder scored worse') + line(520) + text(1840, 490, 72, 'pass', anchor='end')
       + wav(A, 90, 790, 1250, 250, CORAL) + text(1840, 850, 210, '4.23', CORAL, 'end'),
  # metáfora: la balanza
  'b': text(960, 210, 170, 'Volume tips it', anchor='middle') + '<g transform="rotate(12 960 800)">'
       + '<rect x="160" y="790" width="1600" height="30" rx="15" fill="#f4f1ea"/>' + wav(B, 1180, 700, 540, 250, GREEN)
       + wav(A, 200, 610, 760, 250, CORAL) + '</g><path d="M960 830 L860 1010 L1060 1010 Z" fill="#f4f1ea"/>',
  # demostración: las dos, misma toma, dos notas
  'c': text(960, 200, 150, 'Same voice. Two scores.', anchor='middle')
       + wav(A, 90, 480, 1200, 230, CORAL) + text(1830, 550, 200, '4.23', CORAL, 'end')
       + wav(B, 90, 850, 1200, 230, GREEN) + text(1830, 920, 200, '4.81', GREEN, 'end'),
}
for k, body in out.items():
    (here / f'{k}.html').write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0"><svg width="1920" height="1080" viewBox="0 0 1920 1080" style="display:block;background:#14171d;font-family:Inter,system-ui,sans-serif">{body}</svg>')
