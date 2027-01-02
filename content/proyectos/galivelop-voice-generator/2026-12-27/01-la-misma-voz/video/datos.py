"""Mide los audios reales del montaje y escribe cuts.js (tiempos), datos.js (formas), voice.wav, voices.json y sound.json.

Uso: python3 video/datos.py. En la carpeta de voice-generator solo lee. Las cinco líneas suenan enteras: a cada una se le aplica una
ganancia fija hasta -18 LUFS, la sonoridad de las grabaciones de ejemplo, y nada más. Las dos grabaciones (pruebas/*-solo-segunda.wav) van sin tocar.

Esas dos no salen de allí: se leen de pruebas/, que no se versiona (.gitignore). Son la segunda frase de antes-conexion.wav y ahora-conexion.wav
(SOCIAL/pareja-B, 31-12; docs/handoff.md, GVV-43), recortadas solo por el principio, en 5,61 y 4,79 s, con una entrada gradual de 10 ms; de
ahí al final, muestra a muestra iguales.

Las 48 lecturas son las de «Ampliación con 24 tomas por receta» (galivelop-voice-generator, b2f5392). criba.txt es la salida de
su filtro (filtro.py --sin-asr --como-inicio sobre criba/ y criba0/, 2027-01-01), sin sus avisos, y se lee así: cortes y tono, de ahí; la nota de
calidad, también, salvo las semillas 7 y 11, que la tienen aparte, en parejas/verif/. Falta DNSMOS en todas: la criba no lo medía.
onda.py y onda.js son de la prueba aprobada (pruebas/onda-aprobada.html): onda.py escribe su propio voice.wav, así que después de
usarlo hay que volver a correr este."""
import array, json, math, pathlib, re, shutil, subprocess, wave

HERE = pathlib.Path(__file__).parent
SOCIAL = pathlib.Path('~/.local/share/galivelop-voice/proyectos/portal/escucha/social-2027-01-hwnbx4').expanduser()
TOMAS = SOCIAL / 'parejas'
SR = 24000
GRABACION = -18.0  # LUFS de las grabaciones de ejemplo


def read(path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2), path
        return array.array('h', w.readframes(w.getnframes()))


def levels(x, rate, width):  # dB por ventana
    out, n = [], int(width * SR / 2)
    for i in range(int(len(x) / SR * rate) + 1):
        c = int(i / rate * SR)
        part = x[max(0, c - n):c + n]
        out.append(20 * math.log10(max(1, math.sqrt(sum(v * v for v in part) / max(1, len(part)))) / 32768))
    return out


def shape(x, rate, width):  # 0..1: lo más fuerte de cada audio, a la misma altura que en la prueba aprobada
    d = levels(x, rate, width)
    top = sorted(d)[int(len(d) * .97)]
    return [round(max(0, min(1, (v - top + 31) / 34)), 3) for v in d]


def voiced(x):  # primer y último segundo que suenan
    d = levels(x, 100, .02)
    loud = [i for i, v in enumerate(d) if v > max(d) - 32]
    return loud[0] / 100, loud[-1] / 100


def lufs(path):
    text = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', text)[-1])


def pitch(x):  # contorno del tono, en semitonos sobre su mediana, a 20 valores por segundo
    y = [sum(x[i:i + 6]) / 6 for i in range(0, len(x) - 6, 6)]  # 4 kHz
    got, loud = [], max(abs(v) for v in y)
    for c in range(0, len(y) - 240, 200):
        s = y[c:c + 160]
        m = sum(s) / 160
        s = [v - m for v in s]
        e = sum(v * v for v in s)
        if e < 160 * (loud * .04) ** 2:
            got.append(None); continue
        r = {lag: sum(s[i] * s[i + lag] for i in range(160 - lag)) / e * 160 / (160 - lag) for lag in range(12, 41)}
        lag = max(r, key=r.get)
        got.append(4000 / lag if r[lag] > .55 else None)
    mid = sorted(v for v in got if v)
    mid = mid[len(mid) // 2]
    got = [None if v is None else max(-8, min(8, 12 * math.log2(v / mid))) for v in got]
    # mediana de cinco: quita los saltos de octava del medidor, no los de la voz
    near = [sorted(v for v in got[max(0, i - 2):i + 3] if v is not None) for i in range(len(got))]
    return [None if v is None else round(n[len(n) // 2], 1) for v, n in zip(got, near)]


# --- las 48 lecturas ---------------------------------------------------------
LIMITS = {('mos', 'media'): 4.35, ('mos', 'peor'): 3.30, ('dis', 'media'): 4.13, ('dis', 'peor'): 3.19, ('col', 'media'): 4.25}  # NISQA_MIN del filtro
FOLDERS = {'antes': ('A-hoy', 'A-mas'), 'ahora': ('F-17-icl-t06', 'F-mas')}
sieve = {m[1]: m[2] for m in re.finditer(r'^\S+ +parejas-(\S+)(.*)$', (HERE / 'criba.txt').read_text(), re.M)}


def reading(folder, phrase, seed):
    name = f'{folder}-{phrase}-s{seed}'
    said, x = sieve[name], read(TOMAS / folder / f'{phrase}-s{seed}.wav')
    quality = json.loads(next(p for p in (TOMAS / d / f'parejas-{name}.nisqa.json' for d in ('criba', 'verif')) if p.exists()).read_text())
    out = {'seed': seed, 'dur': round(len(x) / SR, 3), 'level': shape(x, 24, .07), 'why': {}}
    for kind, at in re.findall(r'(click|abrupt|trunc_end)@([\d.]+)s', said):
        out['why']['clic' if kind == 'click' else 'corte'] = float(at)
    if 'chasquidos' in said:
        out['why'].setdefault('clic', float(re.search(r'chasquidos en ([\d.]+)', said)[1]))
    if re.search(r'\btono (\d+ Hz fuera|[\d.]+ st >)', said) or 'vaivén' in said:
        out['why']['tono'] = pitch(x)
    if any(quality[k][t] < v for (k, t), v in LIMITS.items()):
        parts = quality['tramos']
        worst = min(parts, key=lambda p: min(p['mos'] - 4.35, p['dis'] - 4.13, p['col'] - 4.25))
        after = [p['t0'] for p in parts if p['t0'] > worst['t0']]
        out['why']['calidad'] = [worst['t0'], min(after) if after else round(len(x) / SR, 2)]
    return out


readings = {}
for when, folders in FOLDERS.items():
    readings[when] = {p: [reading(folders[0] if s in (7, 11) else folders[1], p, s) for s in (3, 5, 7, 11, 13, 21, 23, 29)] for p in ('narra', 'dato', 'guia')}
    flat = [r for row in readings[when].values() for r in row]
    print(when, sum(not r['why'] for r in flat), 'de', len(flat), {k: sum(k in r['why'] for r in flat) for k in ('corte', 'clic', 'tono', 'calidad')})
for p, row in readings['antes'].items():
    print(p, [(r['seed'], sorted(r['why'])) for r in row])
assert [sum(not r['why'] for row in readings[w].values() for r in row) for w in ('antes', 'ahora')] == [5, 17]
assert all(set(r['why']) <= {'clic'} for row in readings['ahora'].values() for r in row)

# --- la narración y los tiempos ----------------------------------------------
lines = []
for n in range(1, 6):
    src = SOCIAL / 'narracion-A-elegida' / f'linea-0{n}.wav'
    shutil.copyfile(src, HERE / 'voz' / src.name)
    x = read(src)
    a, b = voiced(x)
    lines.append({'x': x, 'dur': len(x) / SR, 'from': a, 'to': b, 'gain': GRABACION - lufs(src), 'level': shape(x, 60, .05)})


# Las grabaciones de las escenas 2 y 5: solo la segunda frase (1-01), copiadas tal cual. La de «antes» acaba cortada: su final es la
# última muestra que suena.
takes = {}
for name in ('antes', 'ahora'):
    src = HERE.parent / 'pruebas' / f'{name}-solo-segunda.wav'
    shutil.copyfile(src, HERE / 'voz' / f'{name}-segunda.wav')
    x = read(src)
    takes[name] = {'x': x, 'end': round(max(i for i, v in enumerate(x) if abs(v) > 30) / SR, 3), 'from': voiced(x)[0], 'level': shape(x, 120, .045)}

r2 = lambda v: round(v, 2)
at, cuts = [0.0], {}
cuts['corte'] = r2(lines[0]['dur'] + .1)
cuts['graba1'] = r2(cuts['corte'] + .3)
cuts['vacio'] = r2(cuts['graba1'] + takes['antes']['end'])  # el corte
at.append(r2(cuts['vacio'] + 1 - lines[1]['from']))  # un segundo de nada, y habla
cuts['cinco'] = r2(at[1] + lines[1]['dur'] + .1)
at.append(cuts['cinco'])
cuts['diecisiete'] = r2(at[2] + lines[2]['to'] + 1.25)
at.append(r2(cuts['diecisiete'] - .2))
cuts['entera'] = r2(at[3] + lines[3]['to'] + .9)
cuts['graba2'] = r2(cuts['entera'] + .3)
cuts['posada'] = r2(cuts['graba2'] + takes['ahora']['end'])
cuts['cierre'] = r2(cuts['posada'] + 1)
at.append(r2(cuts['cierre'] - .3))
cuts['fin'] = math.ceil((at[4] + lines[4]['to'] + 2.2) * 10) / 10  # en décimas: fotogramas enteros a 30

track = array.array('h', bytes(2 * round(cuts['fin'] * SR)))
for a, l in zip(at, lines):
    k, i0 = 10 ** (l['gain'] / 20), round(a * SR)
    peak = max(abs(v) for v in l['x']) * k / 32768
    print(f"línea en {a:.2f} s, voz {a + l['from']:.2f}-{a + l['to']:.2f}, dura {l['dur']:.2f}, {l['gain']:+.1f} dB, pico {20 * math.log10(peak):.1f} dBFS")
    assert peak < .99 and i0 + len(l['x']) <= len(track)
    for i, v in enumerate(l['x']):
        track[i0 + i] = round(v * k)
for name, at_take in (('antes', cuts['graba1']), ('ahora', cuts['graba2'])):
    i0, x = round(at_take * SR), takes[name]['x']
    assert i0 + len(x) <= len(track) and not any(track[i0:i0 + len(x)])  # no pisa la narración
    track[i0:i0 + len(x)] = x
with wave.open(str(HERE / 'voice.wav'), 'wb') as w:
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
    w.writeframes(track.tobytes())

(HERE / 'cuts.js').write_text('// Lo escribe datos.py: no se edita a mano.\nglobalThis.CUTS = ' + json.dumps(cuts) + ';\n')
example = read(pathlib.Path('~/.local/share/galivelop-voice/proyectos/portal/escucha/tono-2026-12-23/ref/muestra.wav').expanduser())
data = {'lines': [{'at': a, 'from': l['from'], 'to': l['to'], 'rate': 60, 'level': l['level']} for a, l in zip(at, lines)],
        'readings': readings, 'rate': 24,
        'takes': {n: {'end': t['end'], 'from': t['from'], 'rate': 120, 'level': t['level']} for n, t in takes.items()}, 'example': {'dur': round(len(example) / SR, 2), 'level': shape(example, 24, .07)}}
(HERE / 'datos.js').write_text('// Lo escribe datos.py: no se edita a mano.\nwindow.DATOS = ' + json.dumps(data, separators=(',', ':')) + ';\n')

# Silencios declarados: los huecos largos y el segundo de nada tras el corte.
heard = sorted([(a + l['from'], a + l['to']) for a, l in zip(at, lines)] + [(cuts[c], cuts[c] + takes[n]['end']) for c, n in (('graba1', 'antes'), ('graba2', 'ahora'))])
gaps, last = [{'from': cuts['vacio'], 'to': r2(cuts['vacio'] + 1)}], 0.0
for a, b in [*heard, (cuts['fin'], cuts['fin'])]:
    if a - last > 1.2:
        gaps.append({'from': r2(max(0, last - .3)), 'to': r2(min(cuts['fin'], a + .3))})
    last = b
gaps.sort(key=lambda g: g['from'])
(HERE / 'sound.json').write_text(json.dumps({
    'character': 'Sin música ni efectos todavía: la narración y las dos grabaciones de ejemplo. El segundo de nada tras el corte es a propósito.',
    'silences': gaps}, ensure_ascii=False, indent=1) + '\n')
(HERE / 'voices.json').write_text(json.dumps(
    {'files': [f'voz/{n}.wav' for n in ('linea-01', 'antes-segunda', 'linea-02', 'linea-03', 'linea-04', 'ahora-segunda', 'linea-05')]},
    ensure_ascii=False, indent=1) + '\n')
print(json.dumps(cuts), {k: t['end'] for k, t in takes.items()}, gaps)
