// 全作品共通の画面効果：時間ラベル、引き出し線つき文字、まき戻し、照準、横割れ転換
'use strict';
const { W, H, fb, bayer, hex, clamp, mix, ss, hash, set, blend, lineTo, text, textW } = require('./lib.js');
const abs = Math.abs;
module.exports = ({ CALLOUTS, HUDS }) => {
const TARGETS = {}; // 引き出し線の先。各場面が毎フレーム [画面x, 画面y] を入れる
const INK = hex('1c0a18'), WHITE = hex('fffaf0');
function spark(x, y, r, c) { x |= 0; y |= 0; r = Math.round(r); for (let i = -r; i <= r; i++) { set(x + i, y, c); set(x, y + i, c); } if (r > 1) set(x, y, WHITE); }
const tmp = new Uint8Array(fb.length);
function magnify(x, y, z) { tmp.set(fb); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const a = clamp(Math.floor(x + (i - x) / z), 0, W - 1), b = clamp(Math.floor(y + (j - y) / z), 0, H - 1), s = (b * W + a) * 3, d = (j * W + i) * 3; fb[d] = tmp[s]; fb[d + 1] = tmp[s + 1]; fb[d + 2] = tmp[s + 2]; } }
function glitch(t, k) { tmp.set(fb); const fr = Math.floor(t * 30); for (let y = 0; y < H; y++) { const band = Math.floor((y + fr * 13) / 17), off = hash(band, fr) > .72 ? Math.round((hash(band, fr + 9) - .5) * 34 * k) : 0, sp = Math.round(3 * k), dim = y & 1 ? 1 - .28 * k : 1; for (let x = 0; x < W; x++) { const d = (y * W + x) * 3, g = (dx) => (y * W + clamp(x + off + dx, 0, W - 1)) * 3; fb[d] = tmp[g(-sp)] * dim; fb[d + 1] = tmp[g(0) + 1] * dim; fb[d + 2] = tmp[g(sp) + 2] * dim; } }
  for (let i = 0; i < 26 * k; i++) { const y = hash(i, fr) * H | 0, x = hash(i + 50, fr) * W | 0, n = 5 + hash(i, fr + 3) * 40; for (let q = 0; q < n; q++) if (hash(x + q, y) > .3) set(x + q, y, WHITE); } }
function shutter(k, drawIn, cy = 240) { // 横に割れて次の場面が見える
  const save = new Uint8Array(fb); drawIn(); const h = Math.round(ss(0, 1, k) * 300); if (h > 260) return;
  for (let y = 0; y < H; y++) { const d = abs(y - cy); if (d >= h) { const sy = clamp(y < cy ? y + h : y - h, 0, H - 1); fb.set(save.subarray(sy * W * 3, sy * W * 3 + W * 3), y * W * 3); } if (d === h || d === h + 1 || d === h + 4) for (let x = 0; x < W; x++) set(x, y, d === h + 4 ? hex('5cacb0') : hex('d8fff4')); } }
function reticle(x, y, r, c) { x |= 0; y |= 0; const n = Math.max(6, r * .38) | 0; for (const o of [1, 0]) for (const a of [-1, 1]) for (const b of [-1, 1]) for (let i = 0; i < n; i++) for (let w = 0; w < 2; w++) { const C = o ? INK : c; set(x + a * (r - i) + o, y + b * (r - w) + o, C); set(x + a * (r - w) + o, y + b * (r - i) + o, C); } }
function hud(t) { for (const h of HUDS) if (t >= h.t0 && t < h.t1) {
  const x = 10, y = 38, w = textW(h.text) + 28; for (let j = -3; j < 20; j++) for (let i = -4; i < w; i++) blend(x + i, y + j, [8, 6, 18], .72);
  const tri = (ox, d) => { for (let i = 0; i < 8; i++) for (let j = -7; j <= 7; j++) if (abs(j) <= (d > 0 ? 7 - i : i)) set(x + ox + i, y + 8 + j, WHITE); };
  if (h.icon === 'play') tri(4, 1); else { const q = h.icon === 'ff' ? 1 : -1; if (t * 3 % 1 < .8) { tri(0, q); tri(8, q); } }
  const n = clamp(Math.floor((t - h.t0) * 26) + 1, 0, [...h.text].length); text([...h.text].slice(0, n).join(''), x + 20, y, WHITE); } }
function callouts(t) { for (const c of CALLOUTS) if (t >= c.t0 && t < c.t1) {
  const q = t - c.t0, out = c.t1 - t, tg = TARGETS[c.target], w = Math.max(...c.lines.map(textW)) + 14, h = 43, bw = Math.round(w * Math.min(ss(0, .16, q + (c.t0 === 0 ? 1 : 0)), ss(0, .12, out)));
  if (tg) { const up = tg[1] > c.y, sx = clamp(tg[0], c.x + 12, c.x + w - 12), sy = up ? c.y + h : c.y - 1, e = Math.min(ss(0, .28, q + (c.t0 === 0 ? 1 : 0)), ss(0, .12, out)), ex = mix(sx, clamp(tg[0], 4, W - 5), e), ey = mix(sy, tg[1], e); lineTo(sx + 1, sy, ex + 1, ey, INK); lineTo(sx - 1, sy, ex - 1, ey, INK); lineTo(sx, sy, ex, ey, WHITE); for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) { const m = Math.max(abs(a), abs(b)); set((ex | 0) + a, (ey | 0) + b, m === 3 ? INK : m === 2 ? WHITE : hex(c.tone)); } }
  for (let y = 0; y < h; y++) for (let x = 0; x < bw; x++) blend(c.x + x, c.y + y, [10, 6, 20], .84);
  for (let y = 0; y < h; y++) for (let k = 0; k < 2; k++) set(c.x + k, c.y + y, hex(c.tone));
  if (out < .125) continue;
  let n = Math.floor(q * 24) + (c.t0 === 0 ? 7 : 0); c.lines.forEach((l, i) => { const ch = [...l], m = clamp(n, 0, ch.length); const s = ch.slice(0, m).join(''); text(s, c.x + 8, c.y + 4 + i * 19, i ? hex(c.tone) : WHITE, INK); if (n > 0 && n < ch.length) for (let y = 0; y < 14; y++) for (let k = 0; k < 6; k++) set(c.x + 9 + textW(s) + k, c.y + 6 + i * 19 + y, WHITE); n -= ch.length; }); } }

return { TARGETS, INK, WHITE, spark, magnify, glitch, shutter, reticle, hud, callouts };
};
