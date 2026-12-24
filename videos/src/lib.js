// ドット動画エンジン：270x480 の低解像度バッファに直接描く、外部依存なしの描画ライブラリ
'use strict';
const W = 270, H = 480;
const fb = new Uint8Array(W * H * 3);
const B4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + 0.5) / 16);
const bayer = (x, y) => B4[(y & 3) * 4 + (x & 3)];
const hex = s => [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
const pal = s => s.split(' ').map(hex);
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const mix = (a, b, t) => a + (b - a) * t;
const ss = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const hash = (x, y = 0) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function noise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy;
  fx *= fx * (3 - 2 * fx); fy *= fy * (3 - 2 * fy);
  return mix(mix(hash(ix, iy), hash(ix + 1, iy), fx), mix(hash(ix, iy + 1), hash(ix + 1, iy + 1), fx), fy);
}
function set(x, y, c) { if (x < 0 || y < 0 || x >= W || y >= H) return; const i = (y * W + x) * 3; fb[i] = c[0]; fb[i + 1] = c[1]; fb[i + 2] = c[2]; }
function blend(x, y, c, a) { if (x < 0 || y < 0 || x >= W || y >= H) return; const i = (y * W + x) * 3; for (let k = 0; k < 3; k++) fb[i + k] = mix(fb[i + k], c[k], a); }
// v(0..1) を色段階へ。dith は境目のディザ幅
function ramp(R, v, x, y, dith = 0.55) { const n = R.length; const i = Math.floor(v * n + (bayer(x, y) - 0.5) * dith); return R[i < 0 ? 0 : i >= n ? n - 1 : i]; }
const LX = -0.48, LY = -0.62, LZ = 0.62;
const light = (nx, ny) => clamp((nx * LX + ny * LY + Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny)) * LZ) * 0.62 + 0.34);

// 歪む楕円の細胞。o: {wob,seed,t,rot,alpha,rim,line}
function blob(cx, cy, rx, ry, R, o = {}) {
  const { wob = 0, seed = 0, t = 0, rot = 0, alpha = 1, line = null, lw = 1.3, flat = 0, spikes = 0 } = o;
  const m = Math.max(rx, ry) * (1 + wob * 1.6) + 3, co = Math.cos(rot), si = Math.sin(rot), rm = Math.min(rx, ry);
  if (cx + m < 0 || cy + m < 0 || cx - m > W || cy - m > H) return;
  for (let y = Math.max(0, Math.floor(cy - m)); y <= Math.min(H - 1, cy + m); y++) for (let x = Math.max(0, Math.floor(cx - m)); x <= Math.min(W - 1, cx + m); x++) {
    const dx = x + 0.5 - cx, dy = y + 0.5 - cy, a = (dx * co + dy * si) / rx, b = (-dx * si + dy * co) / ry;
    let k = 1;
    if (wob) { const th = Math.atan2(b, a); k = 1 + wob * (Math.sin(th * 3 + seed + t * 1.7) * 0.55 + Math.sin(th * 5 - seed * 2 + t * 2.3) * 0.45 + (spikes ? Math.max(0, Math.sin(th * spikes + seed + t)) * 1.2 : 0)); }
    const r = Math.sqrt(a * a + b * b) / k; if (r > 1) continue;
    if (alpha < 1 && bayer(x, y) > alpha) continue;
    if (line && (1 - r) * rm < lw) { set(x, y, line); continue; }
    const nx = dx / (m - 3), ny = dy / (m - 3);
    set(x, y, ramp(R, flat ? flat : light(nx * 0.95, ny * 0.95), x, y));
  }
}
// 太さの変わる丸棒。u=幅方向 -1..1 / t=長さ方向 0..1 を shade に渡せる
function limb(x0, y0, x1, y1, r0, r1, R, o = {}) {
  const { line = null, lw = 1.4, shade = null, bulge = 0, bulgeAt = 0.35, side = 0, cap = true } = o;
  const dx = x1 - x0, dy = y1 - y0, L2 = dx * dx + dy * dy || 1, L = Math.sqrt(L2), m = Math.max(r0, r1) + bulge + 2;
  for (let y = Math.max(0, Math.floor(Math.min(y0, y1) - m)); y <= Math.min(H - 1, Math.max(y0, y1) + m); y++) for (let x = Math.max(0, Math.floor(Math.min(x0, x1) - m)); x <= Math.min(W - 1, Math.max(x0, x1) + m); x++) {
    const px = x + 0.5 - x0, py = y + 0.5 - y0, tr = (px * dx + py * dy) / L2, t = clamp(tr);
    if (!cap && (tr < 0 || tr > 1)) continue;
    const s = (px * dy - py * dx) / L, qx = px - dx * t, qy = py - dy * t, d = Math.sqrt(qx * qx + qy * qy);
    let r = mix(r0, r1, t); if (bulge && s * side > 0) r += bulge * Math.exp(-Math.pow((t - bulgeAt) / 0.23, 2));
    if (d > r) continue;
    if (line && (r - d < lw || (!cap && (1 - tr) * L < lw))) { set(x, y, line); continue; }
    let v = light(qx / r, qy / r), c = null;
    if (shade) { const q = shade(s / r, t, v, x, y); if (typeof q === 'number') v = q; else c = q; }
    set(x, y, c || ramp(R, v, x, y));
  }
}
function lineTo(x0, y0, x1, y1, c, dash = 0) {
  x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1);
  const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) || 1;
  if (n > 3000) return;
  for (let i = 0; i <= n; i++) if (!dash || i % (dash * 2) < dash) set(Math.round(mix(x0, x1, i / n)), Math.round(mix(y0, y1, i / n)), c);
}
function poly(pts, f) {
  const ys = pts.map(p => p[1]);
  for (let y = Math.max(0, Math.floor(Math.min(...ys))); y <= Math.min(H - 1, Math.max(...ys)); y++) {
    const xs = []; const Y = y + 0.5;
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; if ((a[1] <= Y) !== (b[1] <= Y)) xs.push(a[0] + (Y - a[1]) / (b[1] - a[1]) * (b[0] - a[0])); }
    xs.sort((a, b) => a - b);
    for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.max(0, Math.ceil(xs[i] - 0.5)); x < Math.min(W, xs[i + 1] - 0.5); x++) { const c = typeof f === 'function' ? f(x, y) : f; if (c) set(x, y, c); }
  }
}
// 文字（GNU Unifont JP の16pxドットを書き出した glyphs.json）
const G = require('./glyphs.json');
const textW = s => [...s].reduce((w, c) => w + G[c].w, 0);
function text(s, x, y, c, shadow) {
  for (const ch of s) {
    const g = G[ch];
    for (let j = 0; j < 18; j++) for (let i = 0; i < g.w; i++) if (g.r[j] >> i & 1) {
      if (shadow) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1]]) if (!((g.r[j + b] || 0) >> (i + a) & 1)) set(x + i + a, y + j + b, shadow);
      set(x + i, y + j, c);
    }
    x += g.w;
  }
}
module.exports = { W, H, fb, bayer, hex, pal, clamp, mix, ss, hash, noise, set, blend, ramp, light, blob, limb, lineTo, poly, text, textW };
