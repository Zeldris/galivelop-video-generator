"""Mide las grabaciones reales y escribe onda.js (la forma de la onda y cuándo empieza cada palabra), voz/ y voice.wav.

Uso: python3 onda.py [carpeta de pareja-B]. Las grabaciones se copian tal cual; voice.wav solo las coloca en su segundo.

Los segundos de WORDS se leyeron en el espectrograma y se cotejaron con whisper.cpp (tiempos DTW) y con un alineado entre
grabaciones. Los marcados con «!» empiezan tras un cierre o un silencio y se ajustan aquí a la subida de energía (±10 ms); los
demás van ligados a la palabra anterior y no tienen borde: ±40 ms."""
import json, math, pathlib, shutil, struct, sys, wave

HERE = pathlib.Path(__file__).parent
SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                   '~/.local/share/galivelop-voice/proyectos/portal/escucha/social-2027-01-hwnbx4/pareja-B').expanduser()
TEXT = 'Elige uno, pulsa intro y espera unos segundos a que termine.'
# segundo de cada palabra; al final, el segundo en que acaba «uno» (la única pausa) y el de la voz (el corte, en las de antes)
WORDS = {
    'antes-2': ['.14!', .57, '1.21!', 1.53, 1.83, 1.90, 2.21, 2.48, 2.94, '3.03!', '3.15!', .91, 3.51],
    'antes-1': ['.12!', .57, '1.07!', 1.38, 1.86, 1.93, 2.27, 2.49, 2.97, '3.06!', '3.16!', .92, 3.60],
    'ahora': ['.12!', .55, '1.24!', 1.60, 2.03, 2.10, 2.47, 2.71, 3.15, '3.25!', '3.35!', .85, 3.78],
}
START = {'antes': 0.35, 'ahora': 5.65}  # segundo del vídeo en que empieza cada grabación
TOTAL = 11.0
RATE = 120  # valores de nivel por segundo: cuatro por fotograma


def read(path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (24000, 1, 2), path
        return struct.unpack(f'<{w.getnframes()}h', w.readframes(w.getnframes()))


def db(x, at, width):
    a, b = max(0, int((at - width / 2) * 24000)), min(len(x), int((at + width / 2) * 24000))
    return 20 * math.log10(max(1, math.sqrt(sum(v * v for v in x[a:b]) / max(1, b - a))) / 32768) if b > a else -90


def onset(x, near):  # la mayor subida de energía a menos de 40 ms
    return max((near + k * .002 for k in range(-20, 21)), key=lambda t: db(x, t + .006, .012) - db(x, t - .006, .012))


def measure(x, spec):
    *starts, pause, end = [onset(x, float(s[:-1])) if isinstance(s, str) else s for s in spec]
    if spec is not WORDS['ahora']:  # el corte: la última muestra que suena
        end = max(i for i, v in enumerate(x) if abs(v) > 30) / 24000
    level = [max(0, min(1, (db(x, i / RATE, .045) + 42) / 34)) if i / RATE <= end + .15 else 0
             for i in range(int(len(x) / 24000 * RATE) + 1)]
    return {'words': [round(s, 3) for s in starts], 'pause': pause, 'end': round(end, 3), 'level': [round(v, 3) for v in level]}


(HERE / 'voz').mkdir(exist_ok=True)
sound, out = {}, {'text': TEXT, 'start': START, 'total': TOTAL, 'rate': RATE, 'takes': {}}
for name, spec in WORDS.items():
    shutil.copyfile(SRC / f'{name}-elige-uno.wav', HERE / 'voz' / f'{name}.wav')
    sound[name] = read(HERE / 'voz' / f'{name}.wav')
    out['takes'][name] = measure(sound[name], spec)
    print(name, out['takes'][name]['words'], 'fin', out['takes'][name]['end'])
(HERE / 'onda.js').write_text(f'// Lo escribe onda.py: no se edita a mano.\nwindow.ONDA = {json.dumps(out, ensure_ascii=False)};\n')

before = json.loads((HERE / 'voices.json').read_text())['files'][0].split('/')[1][:-4]  # la misma que elige ANTES en index.html
track = [0] * int(TOTAL * 24000)
for name, at in ((before, START['antes']), ('ahora', START['ahora'])):
    a = round(at * 24000)
    track[a:a + len(sound[name])] = sound[name]
assert len(track) == int(TOTAL * 24000)
with wave.open(str(HERE / 'voice.wav'), 'wb') as w:
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(24000)
    w.writeframes(struct.pack(f'<{len(track)}h', *track))
