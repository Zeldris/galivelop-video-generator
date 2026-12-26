"""Mide la altura de la voz de la presentación, frase a frase, y escribe video/data.js. Uso: python3 tono.py <voz.wav> <tiempos.tsv> <data.js>

Autocorrelación normalizada: ventana de 40 ms cada 20 ms, a 8 kHz, entre 70 y 350 Hz. Donde no hay altura clara (consonantes, pausas) sale null.
"""
import array, json, math, subprocess, sys
from multiprocessing import Pool
from operator import mul
from statistics import median, quantiles

RATE, WIN, HOP, LOW, HIGH = 8000, 320, 160, 23, 114


def pitch(frame):
    head = frame[:WIN]
    energy = sum(map(mul, head, head))
    if energy / WIN < 300 ** 2:
        return None
    scores = []
    for lag in range(LOW, HIGH + 1):
        tail = frame[lag:lag + WIN]
        scores.append(sum(map(mul, head, tail)) / math.sqrt(energy * (sum(map(mul, tail, tail)) or 1)))
    best = max(scores)
    if best < 0.7:
        return None
    # El primer pico casi tan alto como el mejor: el mejor puede ser el doble del periodo.
    i = next(i for i in range(1, len(scores) - 1) if scores[i] >= 0.9 * best and scores[i - 1] <= scores[i] >= scores[i + 1]) \
        if any(scores[i] >= 0.9 * best and scores[i - 1] <= scores[i] >= scores[i + 1] for i in range(1, len(scores) - 1)) else None
    if i is None:
        return None
    a, b, c = scores[i - 1:i + 2]
    return RATE / (LOW + i + (0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c else 0))


def phrase(job):
    samples, start, end = job
    points = [(n / RATE, pitch(samples[n - WIN // 2:n + WIN // 2 + HIGH]))
              for n in range(max(WIN // 2, round(start * RATE)), min(len(samples) - WIN, round(end * RATE)), HOP)]
    values = [v for _, v in points]
    clean = []
    for i, (t, v) in enumerate(points):
        near = [u for u in values[max(0, i - 2):i + 3] if u]
        # Un punto suelto o que salta más de 3 semitonos de sus vecinos no es de fiar: hueco.
        good = v and len(near) >= 3 and abs(12 * math.log2(v / median(near))) <= 3
        clean.append((round(t, 3), median(near) if good else None))
    return clean


if __name__ == "__main__":
    wav, times, out = sys.argv[1:]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    samples = array.array("h", raw)
    rows = [line.split("\t") for line in open(times, encoding="utf-8").read().splitlines()[1:]]
    with Pool(4) as pool:
        phrases = pool.map(phrase, [(samples, float(a), float(b)) for _, a, b in rows])
    base = median(v for p in phrases for _, v in p if v)
    st = [[[t, round(12 * math.log2(v / base), 2) if v else None] for t, v in p] for p in phrases]
    spans = []
    for p in st:
        q = quantiles([v for _, v in p if v is not None], n=20)
        spans.append(round(q[-1] - q[0], 1))
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Medido por recursos/tono.py. TONO: [segundo, semitonos sobre la altura media] de la frase 1. RECORRIDO: semitonos entre el 5 % y el 95 % de cada frase.\n")
        f.write(f"globalThis.TONO = {json.dumps(st[0])};\nglobalThis.RECORRIDO = {json.dumps(spans)};\n")
    print("base Hz", round(base, 1), "recorrido", spans)
    first = [v for _, v in st[0]]
    print("puntos", len(first), "con altura", sum(v is not None for v in first), "min/max", min(v for v in first if v is not None), max(v for v in first if v is not None))
