// 『筋肉痛が治るまで』のBGMと効果音（録音素材・既存曲は不使用）
'use strict';
const { T, CALLOUTS, HUDS } = require('./script.js'), { tone, hz, kick, hat, snare, save } = require('../../synth.js')(T);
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
save(process.argv[2]);
