// 120 BPM (un tiempo = 0,5 s). Se corta en el segundo 1, arranca en el 3 y vuelve a parar en el rechazo (10 s).
const B = 0.5;
export default function (s, duration) {
  const chords = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]; // Am, F, C, G
  for (let k = 0; k < 8; k++) s.tick(k * 0.125, 76, 0.03, 0);
  s.kick(1, 0.45); s.bass(1, 33, 1.6, 0.2);
  for (let i = 0; i * 4 * B + 3 < duration; i++) {
    const at = 3 + i * 4 * B;
    const c = chords[i % 4];
    c.slice(1).forEach((m, j) => s.pad(at, m, 4 * B + 0.2, 0.035, (j - 1) * 0.5));
    for (let k = 0; k < 8; k++) {
      const x = at + k * B / 2;
      if (x >= duration - 1.5) break;
      const held = x >= 10 && x < 12.5;
      s.pluck(x, c[1 + (k * 2) % 3] + 12, held ? 0.03 : k % 4 ? 0.05 : 0.08, k % 2 ? 0.4 : -0.4);
      if (held) continue;
      s.hat(x, k % 2 ? 0.04 : 0.02);
      if (k % 2 === 0) { s.kick(x, 0.28); s.bass(x, c[0] - 12, 0.4, 0.15); }
      if (k % 4 === 2) s.snap(x, 0.07);
    }
  }
  [3.5, 4, 4.5, 5].forEach((x, i) => s.tick(x, 76 + i * 3, 0.05, 0.2));
  s.kick(10, 0.5); s.snap(10, 0.12); s.kick(12.5, 0.5); s.kick(16, 0.5);
  s.room(0.1875, 0.18);
  s.fade(1.8);
}
