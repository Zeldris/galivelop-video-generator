// 96 BPM (un tiempo = 0,625 s). Tranquila, de taller: acorde largo, notas pulsadas y golpes en los cortes.
const B = 0.625;
export default function (s, duration) {
  const chords = [[50, 57, 62, 66], [47, 54, 62, 66], [43, 55, 59, 62], [45, 57, 61, 64]]; // D, Bm, G, A
  for (let bar = 0; bar * 4 * B < duration; bar++) {
    const at = bar * 4 * B;
    const c = chords[bar % 4];
    c.slice(1).forEach((m, i) => s.pad(at, m, 4 * B + 0.3, 0.035, (i - 1) * 0.5));
    if (bar >= 1) { s.bass(at, c[0] - 12, 1.4, 0.16); s.bass(at + 2.5 * B, c[0] - 12, 0.7, 0.11); }
    for (let k = 0; k < 8; k++) {
      if (bar === 0 && k < 3) continue;
      s.pluck(at + (k * B) / 2, c[[1, 3, 2, 3, 1, 2, 3, 2][k]] + 12, k % 4 ? 0.055 : 0.085, k % 2 ? 0.35 : -0.35);
      if (bar >= 2 && bar < 9) s.hat(at + (k * B) / 2, k % 2 ? 0.03 : 0.016);
    }
    if (bar >= 2 && bar < 9) { s.kick(at, 0.26); s.kick(at + 2 * B, 0.2); s.snap(at + B, 0.05); s.snap(at + 3 * B, 0.05); }
  }
  s.pluck(1.875, 81, 0.09); s.pluck(9.375, 78, 0.07); s.kick(13.75, 0.4); s.snap(13.75, 0.1);
  for (let i = 0; i < 8; i++) s.tick(17.5 + i * 0.078125, [74, 78, 81, 86][i % 4], 0.02, (i % 4) / 2 - 0.75);
  s.room(0.234, 0.2);
  s.fade(1.8);
}
