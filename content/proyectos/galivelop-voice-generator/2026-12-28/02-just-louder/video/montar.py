# Saca de los audios reales las ondas (video/peaks.js) y la pista de voz (video/voice.wav), sin tocar su volumen
# relativo. Uso: python3 montar.py <carpeta de los audios>
import json, pathlib, subprocess, sys, wave
here, src = pathlib.Path(__file__).parent, pathlib.Path(sys.argv[1])
NAMES = {'loud': 'same-sentence-16LUFS.wav', 'quiet': 'same-sentence-23LUFS.wav'}
STARTS = [('loud', 0.3), ('quiet', 5.8), ('quiet', 12.6)]

def samples(path):
    with wave.open(str(path)) as w:
        n, rate, raw = w.getsampwidth(), w.getframerate(), w.readframes(w.getnframes())
    return [abs(int.from_bytes(raw[i:i+n], 'little', signed=True)) / 2**(8*n-1) for i in range(0, len(raw), n)], rate

s, rate = samples(src / NAMES['loud'])
heard = [i for i, v in enumerate(s) if v > 0.01]
a, b = max(0, heard[0] - rate // 20), min(len(s), heard[-1] + rate // 10)  # solo silencio fuera, igual en las dos
data = {'seconds': (b - a) / rate, 'starts': [t for _, t in STARTS]}
for k, name in NAMES.items():
    x = samples(src / name)[0][a:b]
    data[k] = [round(max(x[i*len(x)//80:(i+1)*len(x)//80]), 4) for i in range(80)]
(here / 'peaks.js').write_text(f'window.PEAKS = {json.dumps(data)};\n')

inputs, chains = [], []
for i, (k, t) in enumerate(STARTS):
    inputs += ['-i', str(src / NAMES[k])]
    chains.append(f'[{i}]atrim=start_sample={a}:end_sample={b},asetpts=PTS-STARTPTS,adelay={int(t*1000)}[v{i}]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex',
                ';'.join(chains) + ';[v0][v1][v2]amix=inputs=3:normalize=0,apad=whole_dur=20',
                '-c:a', 'pcm_s24le', str(here / 'voice.wav')], check=True)
(here / 'voz').mkdir(exist_ok=True)
for k, name in NAMES.items():
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src / name), '-af',
                    f'atrim=start_sample={a}:end_sample={b}', '-c:a', 'pcm_s24le', str(here / 'voz' / f'{k}.wav')], check=True)
print(data['seconds'])
