// 全作品共通の8bit風シンセ。tone() を重ねて save() で WAV にする
'use strict';
const fs = require('fs');
module.exports = T => {
const SR = 44100, N = T * SR, Lc = new Float32Array(N), Rc = new Float32Array(N), hz = m => 440 * 2 ** ((m - 69) / 12);
let seed = 7; const rnd = () => ((seed = Math.imul(seed, 1103515245) + 12345 >>> 0) / 2147483648 - 1);
// f: 周波数 or 関数(0..1)、w: 波形、at/len 秒
function tone(at, len, f, vol, { w = 'pulse', duty = .25, a = .004, d = 5, pan = 0, vib = 0 } = {}) {
  let ph = 0, lp = 0; const n0 = Math.floor(at * SR), n = Math.floor(len * SR);
  for (let i = 0; i < n; i++) { const k = i / n, s = i / SR, fr = (typeof f === 'function' ? f(k) : f) * (1 + vib * Math.sin(s * 36)); ph = (ph + fr / SR) % 1;
    let v = w === 'pulse' ? (ph < duty ? 1 - duty : -duty) * 1.3 : w === 'tri' ? 4 * Math.abs(ph - .5) - 1 : w === 'sin' ? Math.sin(ph * 6.2832) : rnd();
    if (w === 'noise') { lp += (v - lp) * Math.min(1, fr / 9000); v = lp; }
    v *= vol * Math.min(1, s / a, (len - s) / .008) * Math.exp(-d * s); const j = (n0 + i) % N; Lc[j] += v * (1 - Math.max(0, pan)); Rc[j] += v * (1 + Math.min(0, pan)); }
}
const kick = (t, v = .5) => tone(t, .2, k => 150 * (1 - k) ** 3 + 42, v, { w: 'sin', d: 12 }), hat = (t, v = .07) => tone(t, .05, 9000, v, { w: 'noise', d: 60, pan: .3 }), snare = (t, v = .2) => { tone(t, .16, 5500, v, { w: 'noise', d: 22 }); tone(t, .09, k => 220 - 90 * k, v * .7, { w: 'tri', d: 20 }); };
function save(out) {
let pk = 0; for (let i = 0; i < N; i++) { Lc[i] = Math.tanh(Lc[i] * 1.35); Rc[i] = Math.tanh(Rc[i] * 1.35); pk = Math.max(pk, Math.abs(Lc[i]), Math.abs(Rc[i])); }
const b = Buffer.alloc(44 + N * 4), g = .84 / pk * 32767; b.write('RIFF', 0); b.writeUInt32LE(36 + N * 4, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { b.writeInt16LE(Lc[i] * g | 0, 44 + i * 4); b.writeInt16LE(Rc[i] * g | 0, 46 + i * 4); } fs.writeFileSync(out, b);
}
return { tone, hz, kick, hat, snare, save };
};
