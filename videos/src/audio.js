// 8bit風のBGMと効果音を合成して WAV にする: node audio.js out.wav（録音素材・既存曲は不使用）
'use strict';
const fs = require('fs'), { T, CALLOUTS, HUDS } = require('./script.js');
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
const MIN = [[45, 57, 60, 64], [41, 57, 60, 65], [43, 55, 59, 62], [40, 56, 59, 64]], MAJ = [[48, 60, 64, 67], [43, 59, 62, 67], [45, 57, 60, 64], [41, 57, 60, 65]];
for (let b = 0; b < T * 2; b++) { // 120BPM
  const t = b / 2, bar = b >> 2, bright = t >= 24.5; if ((t >= 3.5 && t < 5) || (t >= 14 && t < 15.5)) continue;
  const ch = (bright ? MAJ : MIN)[bar % 4], tense = t >= 15.5 && !bright, quiet = t >= 12.5 && t < 14;
  if (!quiet) { kick(t, tense ? .34 : .46); if (b % 2 && !tense) snare(t); hat(t + .25); if (bright) { hat(t); hat(t + .125, .04); hat(t + .375, .04); } }
  for (const o of tense ? [0] : [0, .25]) tone(t + o, .23, hz(ch[0] - (o ? 0 : 12) + (o ? 0 : 12)), .3, { w: 'tri', d: 3 });
  if (!quiet) for (let i = 0; i < 4; i++) { if (tense && i & 1) continue; const n = ch[1 + (i + b) % 3] + (i === 3 ? 12 : 0) + (bright ? 12 : 0); tone(t + i / 8, .13, hz(n), .085, { duty: bright ? .5 : .25, d: 9, pan: i & 1 ? .35 : -.35 }); }
}
[[24.5, 76], [25, 79], [25.5, 84], [26.5, 83], [27, 79], [27.5, 74], [28.5, 76], [29, 81], [29.5, 84], [30, 88], [30.5, 86], [31, 84], [31.5, 81], [32.5, 79], [33, 84], [33.5, 88], [34.5, 86], [35, 83], [35.5, 79]].forEach(([t, m]) => tone(t, .42, hz(m), .1, { duty: .5, d: 3, vib: .004 }));
for (const c of CALLOUTS) { const n = [...c.lines.join('')].length, k = c.t0 === 0 ? 7 : 0; for (let i = k; i < n; i += 2) tone(c.t0 + (i - k) / 24, .028, c.tone === '9af0b4' ? 1500 : 1180, .05, { duty: .5, d: 30 }); }
for (const h of HUDS) if (h.icon === 'ff') for (let i = 0; i < 5; i++) tone(h.t0 + i * .045, .05, 500 * 1.25 ** i, .08, { d: 12 });
tone(1.55, .07, 1760, .12, { d: 14 }); tone(1.68, .1, 2349, .12, { d: 12 });                                      // 照準
for (const t of [.35, .95, 1.55]) tone(t, .22, k => 190 - 80 * k, .14, { duty: .5, d: 7, vib: .1 });            // ズキッ
tone(2.35, 1.15, k => 200 + 5200 * k * k, .3, { w: 'noise', a: .9, d: 0 }); tone(3.45, .3, k => 7000 * (1 - k), .35, { w: 'noise', d: 9 });
tone(3.85, 1.35, k => 260 + 1500 * k * k + 160 * Math.sin(k * 90), .09, { duty: .5, d: 0, a: .1 }); tone(3.85, 1.35, k => 2500 + 5000 * k, .12, { w: 'noise', d: 0 }); // まき戻し
tone(9, 1.5, k => 900 * .5 ** (k * 2.4), .1, { w: 'tri', d: .8, a: .2 });
tone(12.75, 1.32, k => 110 * 2 ** (k * 2.6), .13, { a: .5, d: 0, vib: .02 }); for (let i = 0; i < 12; i++) tone(12.8 + 1.28 * Math.sqrt(i / 12), .03, 3000, .2, { w: 'noise', d: 50 });
tone(14.1, 1.3, k => 130 * (1 - k) ** 2 + 30, .85, { w: 'sin', d: 3 }); tone(14.1, .5, k => 8000 * (1 - k) + 500, .7, { w: 'noise', d: 7 }); tone(14.1, .16, k => 1900 - 1500 * k, .22, { d: 9 }); tone(14.45, .9, 3950, .035, { w: 'sin', d: 2 });
for (let t = 20.6; t < 24.2; t += .75) { tone(t, .1, k => 420 - 240 * k, .13, { duty: .5, d: 9 }); tone(t + .15, .12, k => 330 - 200 * k, .1, { duty: .5, d: 9 }); }
[25.4, 25.7, 25.95, 26.1, 26.3].forEach((t, i) => tone(t, .1, k => 400 + i * 80 + 500 * k, .11, { w: 'tri', d: 7 })); for (let i = 0; i < 8; i++) tone(27.5 + i * .14, .08, k => 700 + i * 60 - 300 * k, .09, { w: 'sin', d: 10 });
[72, 76, 79, 84, 88].forEach((m, i) => tone(29.2 + i * .07, .5, hz(m + 12), .08, { duty: .5, d: 5, pan: i * .15 - .3 })); tone(31.75, .4, k => 1500 + 5000 * k, .22, { w: 'noise', a: .2, d: 1 });
let pk = 0; for (let i = 0; i < N; i++) { Lc[i] = Math.tanh(Lc[i] * 1.35); Rc[i] = Math.tanh(Rc[i] * 1.35); pk = Math.max(pk, Math.abs(Lc[i]), Math.abs(Rc[i])); }
const b = Buffer.alloc(44 + N * 4), g = .84 / pk * 32767; b.write('RIFF', 0); b.writeUInt32LE(36 + N * 4, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { b.writeInt16LE(Lc[i] * g | 0, 44 + i * 4); b.writeInt16LE(Rc[i] * g | 0, 46 + i * 4); } fs.writeFileSync(process.argv[2], b);
