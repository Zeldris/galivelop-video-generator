// 120 BPM. Las teclas al escribir, un golpe en cada cambio de cámara y una nota por barra que sale del agua.
const B = 0.5;
export default function (s, duration) {
  const chords = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]];
  for (let i = 0; i * 4 * B < duration; i++) {
    const at = i * 4 * B;
    const c = chords[i % 4];
    c.slice(1).forEach((m, j) => s.pad(at, m, 4 * B + 0.2, 0.035, (j - 1) * 0.5));
    if (at < 6) continue;
    for (let k = 0; k < 8; k++) {
      const x = at + k * B / 2;
      if (x >= duration - 2) break;
      s.pluck(x, c[1 + (k * 2) % 3] + 12, k % 4 ? 0.04 : 0.07, k % 2 ? 0.4 : -0.4);
      if (x >= 18 && x < 20.5) continue;
      s.hat(x, k % 2 ? 0.035 : 0.018);
      if (k % 2 === 0) { s.kick(x, 0.24); s.bass(x, c[0] - 12, 0.4, 0.14); }
    }
  }
  for (let k = 0; k < 16; k++) s.tick(4.35 + k / 18, 74, 0.035, 0);
  [0.1, 4.2, 5.6, 8.5, 15.5, 19, 21].forEach((x) => s.kick(x, 0.45));
  [60, 72, 64, 71].forEach((m, i) => s.pluck(10.9 + i * 0.18, m, 0.16, i * 0.4 - 0.6, 1));
  [72, 67].forEach((m, i) => s.pluck(15.7 + i * 0.25, m, 0.16, 0, 1.2));
  s.room(0.1875, 0.18);
  s.fade(1.8);
}
