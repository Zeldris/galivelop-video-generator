// 120 BPM (un tiempo = 0,5 s). Entra en el 2,5, con el panel, y se detiene cuando acaban los procesos (16 s).
const B = 0.5;
export default function (s, duration) {
  const chords = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]];
  for (let k = 0; k < 16; k++) s.tick(1 + k / 15, 74, 0.03, 0);
  s.kick(2.5, 0.4);
  for (let i = 0; i * 4 * B + 4.5 < duration; i++) {
    const at = 4.5 + i * 4 * B;
    const c = chords[i % 4];
    c.slice(1).forEach((m, j) => s.pad(at, m, 4 * B + 0.2, 0.035, (j - 1) * 0.5));
    for (let k = 0; k < 8; k++) {
      const x = at + k * B / 2;
      if (x >= duration - 1.5) break;
      s.pluck(x, c[1 + (k * 2) % 3] + 12, k % 4 ? 0.045 : 0.075, k % 2 ? 0.4 : -0.4);
      if (x >= 16 && x < 18) continue;
      s.hat(x, k % 2 ? 0.035 : 0.018);
      if (k % 2 === 0) { s.kick(x, 0.24); s.bass(x, c[0] - 12, 0.4, 0.14); }
    }
  }
  [11, 16, 20.5].forEach((x) => s.kick(x, 0.45));
  s.room(0.1875, 0.18);
  s.fade(1.8);
}
