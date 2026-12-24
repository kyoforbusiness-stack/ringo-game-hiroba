// 『筋肉痛が治るまで』本編。render(t) は t だけで決まる（並列書き出し・差し替えが可能）
'use strict';
const L = require('./lib.js'); const { W, H, fb, bayer, hex, pal, clamp, mix, ss, hash, noise, set, blend, ramp, light, blob, limb, lineTo, poly, text, textW } = L;
const { T, CALLOUTS, HUDS } = require('./script.js');
const sin = Math.sin, cos = Math.cos, PI = Math.PI, abs = Math.abs;
const TARGETS = {};
const INK = hex('1c0a18'), WHITE = hex('fffaf0');

// ───────── 体の外：石段を下りる脚 ─────────
const SKY = pal('3a2a62 5b3673 8c4478 c05a72 e88266 f7ae6c fbd58c'), SKIN = pal('7c3436 a84e42 cf7450 e8986a f6bb8a ffdcb0'), SKIN_FAR = pal('5a2836 7a3a40 9c5248 b86c58');
const NAVY = pal('141a38 1f2a56 2d3f7a 3d569a 5674b8'), NAVY_FAR = pal('10142c 182044 222e5c'), SHIRT = pal('8e8496 b4aab2 d8d0cc f2ece0 fffaf0');
const STONE = pal('2c2540 40365a 5a4c70 7a6a86 9c8c9c c0b0ae'), SHOE = pal('8a1e30 c02e38 e65044 ff8064'), LEAF = pal('1c1c3c 262a4c 34405c 4a5a68'), SAN = pal('5a1a30 8c2434 c03a38 e0583e');
const TR = 74, RI = 34, HX = 152, HY = 178, LT = 112, LC = 106;
function outside(t, phase, pain, calm) {
  const st = Math.floor(phase), f = phase - st, e = ss(0.12, 0.88, f);
  const hipU = st + mix(f, e, 0.5), bob = -5 * sin(PI * f), sh = pain * sin(t * 62) * 1.6;
  const ox = HX - (-hipU * TR), oy = HY + bob - (hipU * RI);              // 世界→画面
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {               // 夕空・雲・山
    let v = y / 330 + 0.03 * sin(x * 0.02 + 1);
    const cl = noise(x * 0.018 + 4, y * 0.075 + 9); if (cl > 0.62 && y < 250) v += 0.17;
    let c = ramp(SKY, clamp(v), x, y, 0.95);
    const sd = Math.hypot(x - 62, y - 236); if (sd < 27) c = WHITE; else if (sd < 44 && bayer(x, y) > (sd - 27) / 17) c = SKY[6];
    const m1 = 272 - 26 * noise(x * 0.022 + 3, 1) - 8 * noise(x * 0.09, 5), m2 = 304 - 30 * noise(x * 0.035 + 20, 3) - 7 * noise(x * 0.2, 8);
    if (y > m1) c = ramp(LEAF, 0.95 - (y - m1) / 70, x, y); if (y > m2) c = ramp(LEAF, 0.6 - (y - m2) / 420 + 0.5 * (noise(x * .3, y * .3) - .5), x, y);
    set(x, y, c);
  }
  // 遠くの鳥居
  const tx = 34, ty = 252;
  const box = (x0, y0, w, h) => { for (let y = y0 - 1; y <= y0 + h; y++) for (let x = x0 - 1; x <= x0 + w; x++) set(x, y, x < x0 || y < y0 || x === x0 + w || y === y0 + h ? INK : ramp(SAN, 0.9 - (x - x0) / w * 0.7 , x, y)); };
  box(tx, ty, 6, 62); box(tx + 40, ty, 6, 62); box(tx - 4, ty + 13, 54, 5); box(tx - 10, ty - 8, 66, 8);
  // 石段：k 段目の上面 y=-k*RI
  for (let y = 200; y < H; y++) for (let x = 0; x < W; x++) {
    const wx = x - ox + 26, k = Math.floor(wx / TR), top = -k * RI, wy = y - (oy + LT + LC - 12); if (wy < top) continue;
    const fx = wx - k * TR, dn = wy - top; let v;
    if (dn < 2) v = 0.98; else if (dn < 9) v = 0.8 - 0.12 * noise(wx * 0.2, wy * 0.5); else v = 0.52 - dn / 330 + 0.22 * (noise(wx * 0.12, wy * 0.14) - 0.5);
    if (dn >= 9 && dn < 12) v = 0.12;
    const row = Math.floor((dn - 12) / 22), br = ((wx + row * 31) % 54 + 54) % 54; if (dn > 12 && (((dn - 12) % 22) < 1.2 || br < 1.2)) v -= 0.22;
    if (fx < 1.5 && dn > 0 && dn < RI) v = 0.95;
    if (hash(Math.floor(wx / 2), Math.floor(wy / 2)) > 0.985) v -= 0.15;
    set(x, y, dn < 1 ? INK : ramp(STONE, clamp(v), x, y));
  }
  const foot = side => { // side 0: 偶数段, 1: 奇数段
    const moving = ((st + 1) & 1) === side; let u, lift = 0;
    if (moving) { u = st - 1 + 2 * e; lift = 26 * sin(PI * e); } else u = st;
    return [ox - u * TR - 10, oy + u * RI + LT + LC - 24 - lift, moving ? sin(PI * f) * 0.35 : 0];
  };
  const leg = (side, near) => {
    const hx = HX + (near ? 0 : 10) + sh * 0.3, hy = HY + bob * 0.3, [ax, ay, tilt] = foot(side);
    let dx = ax - hx, dy = ay - hy, d = Math.min(Math.hypot(dx, dy), LT + LC - 1); const a = Math.atan2(dy, dx), ca = clamp((LT * LT + d * d - LC * LC) / (2 * LT * d), -1, 1);
    const k = a + Math.acos(ca), kx = hx + cos(k) * LT + sh, ky = hy + sin(k) * LT + sh * 0.5;
    const S = near ? SKIN : SKIN_FAR, N = near ? NAVY : NAVY_FAR, q = near ? 1 : 0.92;
    limb(kx, ky, ax, ay, 24 * q, 13 * q, S, { line: INK, bulge: 9 * q, side: -1, bulgeAt: 0.3, shade: (u, tt, v) => { if (abs(u + 0.25 + tt * 0.2) < 0.06 && tt > 0.12 && tt < 0.6) v -= 0.16; return v; } });
    // 靴下と靴
    limb(mix(kx, ax, 0.86), mix(ky, ay, 0.86), ax, ay + 3, 14 * q, 14 * q, SHIRT, { line: INK });
    const c = cos(-tilt), s = sin(-tilt), P = (x, y) => [ax + (x * c - y * s) * q, ay + (x * s + y * c) * q];
    poly([P(17, -2), P(19, 12), P(18, 25), P(-37, 25), P(-41, 17), P(-34, 9), P(-13, -2)], INK);
    poly([P(15, 0), P(17, 12), P(16, 19), P(-37, 19), P(-38, 16), P(-32, 11), P(-12, 0)], (x, y) => ramp(near ? SHOE : SHOE.slice(0, 2), 0.95 - (y - ay + 2) / 24, x, y));
    poly([P(16, 19), P(16, 23), P(-36, 23), P(-38, 19)], near ? WHITE : SHIRT[1]);
    for (let i = 0; i < 3; i++) lineTo(...P(-12 - i * 6, 3 + i * 3), ...P(-6 - i * 6, 8 + i * 2.5), WHITE);
    // 太もも
    limb(hx, hy, kx, ky, 43 * q, 25 * q, S, { line: INK, bulge: 7 * q, side: 1, bulgeAt: 0.5, shade: (u, tt, v, x, y) => {
      if (tt > 0.55 && abs(u - 0.05 - (tt - 0.55) * 0.9) < 0.05) v -= 0.17;                        // 広筋の境目
      if (tt > 0.6 && tt < 0.9 && Math.hypot((tt - 0.77) * 4, u + 0.35) < 0.42) v += 0.1;
      if (near && pain > 0) { const r = Math.hypot((tt - 0.76) * 3.2, u * 0.9), pu = pain * (0.72 + 0.28 * sin(t * 9)); if (r < 0.98 * pu && bayer(x, y) > r / (1.0 * pu)) return r < 0.4 * pu ? hex('ff5a3c') : hex('d8323c'); }
      return v; } });
    if (near) { // 膝のお皿
      for (let i = -5; i <= 5; i++) { const an = k + i * 0.13; set(Math.round(kx + cos(an) * 15), Math.round(ky + sin(an) * 15), S[1]); }
      TARGETS.thigh = [mix(hx, kx, 0.76), mix(hy, ky, 0.76)];
    }
    // 短パン：裾を広げ、白ラインを入れる
    const sx = mix(hx, kx, 0.5), sy = mix(hy, ky, 0.5);
    if (near) blob(hx + 1, hy - 6, 49, 46, N, { line: INK });
    limb(hx, hy - 4, sx, sy, 47 * q, 41 * q, N, { line: INK, cap: false, bulge: 5, side: 1, bulgeAt: 0.6, shade: (u, tt, v) => { if (near && abs(u + 0.18) < 0.1) return v > 0.4 ? WHITE : SHIRT[1]; if (tt > 0.93) v -= 0.18; v += 0.13 * sin(u * 6 + tt * 9) * tt; return v; } });
    return [hx, hy];
  };
  const swing = sin(PI * phase) * 0.55;
  const arm = (dir, S, C) => { const x0 = HX + 2, y0 = 2, a = PI / 2 + dir * swing + 0.05, ex = x0 + cos(a) * 92, ey = y0 + sin(a) * 92, b = a + 0.75, hx = ex + cos(b) * 68, hy = ey + sin(b) * 68;
    limb(ex, ey, hx, hy, 17, 11, S, { line: INK, bulge: 4, side: 1 }); blob(hx + cos(b) * 8, hy + sin(b) * 8, 14, 13, S, { line: INK });
    for (let i = 0; i < 3; i++) lineTo(hx + cos(b) * 8 - 9, hy + sin(b) * 8 - 3 + i * 5, hx + cos(b) * 8 - 3, hy + sin(b) * 8 - 2 + i * 5, S[0]);
    limb(x0, y0 - 20, ex, ey, 25, 18, S, { line: INK }); limb(x0, y0 - 30, mix(x0, ex, .55), mix(y0, ey, .55), 32, 27, C, { line: INK, cap: false }); };
  arm(-1, SKIN_FAR, SHIRT.slice(0, 2));
  leg(1, false);
  // 胴
  limb(HX + 6, -40, HX + 2, HY - 24, 52, 47, SHIRT, { line: INK, shade: (u, tt, v) => v + 0.1 * sin(u * 5 + tt * 11) - (abs(u - 0.55 + tt * .3) < .03 && tt > .6 ? .2 : 0) });
  blob(HX + 5, HY - 8, 48, 40, NAVY, { line: INK });
  leg(0, true);
  for (let i = -45; i <= 47; i++) for (let j = 0; j < 7; j++) if (abs(i) < 46) set(HX + 3 + i, Math.round(HY - 41 + j + 3 * (i / 45) ** 2), j === 0 || j === 6 ? INK : ramp(NAVY, 0.75 - (i + 45) / 130, i + 90, j));
  arm(1, SKIN, SHIRT);
  if (pain > 0.05) { // 冷や汗・痛みの稲妻
    const [px, py] = TARGETS.thigh;
    for (let i = 0; i < 7; i++) { const a = i / 7 * 2 * PI + 0.3, w = (t * 2.2 + i * 0.37) % 1, r = 54 + w * 16; if (w < 0.75) { const p = [px + cos(a) * r, py + sin(a) * r], q = [px + cos(a + .08) * (r + 7), py + sin(a + .08) * (r + 7)], z = [px + cos(a) * (r + 14), py + sin(a) * (r + 14)]; lineTo(p[0] + 1, p[1], q[0] + 1, q[1], INK); lineTo(q[0] + 1, q[1], z[0] + 1, z[1], INK); lineTo(...p, ...q, hex('ffe27a')); lineTo(...q, ...z, hex('ffe27a')); } }
  }
  for (let i = 0; i < 16; i++) { const y = (hash(i, 7) * 520 + t * (22 + 20 * hash(i, 3))) % 520 - 20, x = (hash(i, 5) * 330 - t * 14 + 14 * sin(t * 1.3 + i) + 990) % 330 - 30; const c = i % 2 ? hex('e8623c') : hex('f7ae4c'); set(x | 0, y | 0, c); set((x | 0) + 1, y | 0, c); if (sin(t * 4 + i) > 0) set(x | 0, (y | 0) + 1, hex('a83a34')); }
  if (calm > 0) { const [px, py] = TARGETS.thigh; for (let i = 0; i < 8; i++) { const w = (t * 0.7 + i / 8) % 1, a = i * 2.4; spark(px + cos(a) * 46, py + sin(a) * 40 - w * 14, sin(w * PI) * 4 * calm, hex('c8ffd8')); } }
}
function spark(x, y, r, c) { x |= 0; y |= 0; r = Math.round(r); for (let i = -r; i <= r; i++) { set(x + i, y, c); set(x, y + i, c); } if (r > 1) set(x, y, WHITE); }

// ───────── 体の中 ─────────
const NIGHT = pal('0a0a1c 10122a 181c3a'), EPI = pal('6e2a4a 9c4460 c86a7a e89a94 fcc8ae'), DERM = pal('8a3a5c a84c6c c06480 d2809a'), FAT = pal('a85a20 cf8428 eaaa38 f8cc58 ffe88c fffac8'), GAP = pal('4a1230 6c1e3e 8c3050 aa4a64');
const FIB = pal('5a0f2c 7e1a38 a32a46 c4425a de6474 f49292'), DEAD = pal('1e0a1c 321228 4c1c32 6a2c3e 85424a'), NEWF = pal('8c2a4c b84664 dc6a80 f49098 ffb8ac ffdcc8'), PUR = pal('2c1458 4a2488 7244b8 a478e0 d0b0ff');
const CAP = pal('3a0418 5c0822 86102c b0203a'), RBC = pal('7a0a1c b81a2a e23c3c ff7862'), NERVE = pal('8a5a18 c08a28 ecc048 ffe88a fffbd8');
const WBC = pal('6a7aa8 98a8cc c4d2e8 e8f2fa ffffff'), MAC = pal('0e4a50 1a7470 34a490 70d0ac bcf4cc'), SAT = pal('145a30 26883e 50b84e 94e06a dcffa0'), MYO = pal('7a1450 b02468 dc4c84 f890ac ffc8cc'), ACT = pal('1c4a86 3478b8 5cacdc a4e0f4'), ZL = pal('b87820 f0b83c ffe88a');
const DX = 8, DY = 44, P = 9;
const wave = x => 6 * sin(x * 0.018 + 1) + 2.5 * sin(x * 0.041);
const FY = [[-38, 23], [44, 25], [126, 24], [178, 23], [229, 23], [280, 23]];
const sc = (cam, x, y) => [(x - cam.x) * cam.z + W / 2, (y + wave(x) - cam.y) * cam.z + H / 2];

// 損傷域の形：1=中心, 0=外
const dmgShape = (x, y, r) => { const q = Math.hypot((x - DX) / 34, (y - DY) / 20); return r - q + 0.42 * (noise(x * 0.13 + 7, y * 0.13 + 3) - 0.5) + 0.16 * (noise(x * 0.5, y * 0.5) - 0.5); };

function tissue(cam, S, t) {
  const z = cam.z, inv = 1 / z, micro = ss(4, 8, z), ch = 1 / S.len;    // S.len: サルコメアの長さ倍率
  for (let sy = 0; sy < H; sy++) for (let sx = 0; sx < W; sx++) {
    const x = (sx + 0.5 - W / 2) * inv + cam.x, y0 = (sy + 0.5 - H / 2) * inv + cam.y; let y = y0 - wave(x), c;
    const by = bayer(sx, sy);
    if (S.swell) y -= S.swell * 7 * Math.exp(-(((x - DX) / 62) ** 2)) * Math.tanh((y - DY) / 22);
    const skinY = -214 + x * x * 0.0007;
    if (y < skinY) { c = ramp(NIGHT, (sy + 80) / 520, sx, sy, 1); if (hash(sx, sy) > 0.9985) c = PUR[3]; }
    else if (y < skinY + 22 + 3 * sin(x * 0.42)) { // 表皮：小さな細胞の列
      const d = y - skinY, r = Math.floor(d / 6), cx = ((x + r * 4.5) % 9 + 9) % 9 - 4.5, cy = d % 6 - 3, q = Math.hypot(cx / 4.5, cy / 3);
      c = d < 1.5 ? EPI[4] : q > 0.95 ? EPI[0] : q < 0.3 && r > 0 ? PUR[1] : ramp(EPI, 0.95 - d / 34 - (cy + cx) * 0.03, sx, sy);
    } else if (y < -168) { const n = noise(x * 0.05, y * 0.35 + 3 * noise(x * 0.03, 2)); c = ramp(DERM, n * 0.9 + 0.05, sx, sy); }
    else if (y < -80) c = fat(x, y, sx, sy);
    else if (y < -69) { const d = (y + 80) / 11; c = d < 0.12 || d > 0.9 ? INK : ramp(EPI, 1.02 - d * 0.5 - 0.15 * noise(x * 0.06, y), sx, sy); }
    else { // 筋肉
      let k = 0, best = 1e9; for (let i = 0; i < FY.length; i++) { const q = abs(y - FY[i][0]) / FY[i][1]; if (q < best) { best = q; k = i; } }
      const [fy, fr] = FY[k], v = (y - fy) / fr, edge = (1 - abs(v)) * fr;
      if (edge < 0) c = gap(x, y, sx, sy);
      else if (edge < Math.max(1.0, 1.3 * inv) * (micro ? 0.7 : 1)) c = INK;
      else if (edge < 2.3) c = ramp(FIB, 0.98 - 0.45 * (v * 0.5 + 0.5), sx, sy);
      else c = fibre(x, y, v, k, sx, sy, by, micro, ch, S, t, z);
    }
    const i = (sy * W + sx) * 3; fb[i] = c[0]; fb[i + 1] = c[1]; fb[i + 2] = c[2];
  }
}
const fcache = new Map();
const fpt = (i, j) => { const k = i * 1000 + j; let p = fcache.get(k); if (!p) fcache.set(k, p = [(i + 0.5 + (hash(i, j) - .5) * 0.62) * 37 + (j & 1) * 16, (j + 0.5 + (hash(j, i + 50) - .5) * 0.5) * 30 - 168]); return p; };
function fat(x, y, sx, sy) {
  const gi = Math.floor(x / 37), gj = Math.floor((y + 168) / 30); let d1 = 1e9, d2 = 1e9, p, id = 0;
  for (let j = gj - 1; j <= gj + 1; j++) for (let i = gi - 2; i <= gi + 1; i++) { if (j < 0 || j > 2) continue; const q = fpt(i, j), d = (x - q[0]) ** 2 + ((y - q[1]) * 1.15) ** 2; if (d < d1) { d2 = d1; d1 = d; p = q; id = i * 7 + j; } else if (d < d2) d2 = d; }
  const e = Math.sqrt(d2) - Math.sqrt(d1), lim = Math.min(e, (y + 168) * 1.6, (-80 - y) * 1.6);
  if (lim < 2.2) return GAP[2]; if (lim < 4) return GAP[0]; if (lim < 5.6) return FAT[3];
  const nx = (x - p[0]) / 20, ny = (y - p[1]) / 17;
  if (hash(id, 9) > 0.45) { const a = hash(id, 4) * 6.28, ux = nx - cos(a) * .72, uy = ny - sin(a) * .72, al = ux * cos(a) + uy * sin(a), tn = -ux * sin(a) + uy * cos(a), q = (al / .17) ** 2 + (tn / .42) ** 2; if (q < 1) return q > .72 ? PUR[0] : ux + uy < -.03 ? PUR[3] : PUR[2]; }
  if (Math.hypot(nx + .42, ny + .45) < .13) return FAT[5];
  return ramp(FAT, light(nx, ny) * 0.88 + 0.05 * sin(nx * 5 + ny * 3 + id), sx, sy);
}
function gap(x, y, sx, sy) { const n = noise(x * 0.07 + 5, y * 0.5 + 4 * noise(x * 0.04, 9)); return n > 0.66 ? GAP[3] : ramp(GAP, n * 0.95 + 0.08, sx, sy); }

function fibre(x, y, v, k, sx, sy, by, micro, ch, S, t, z) {
  const main = k === 1; let R = FIB, lum = 0.9 - 0.62 * (v * 0.5 + 0.5) - 0.28 * v * v + 0.1; if (v > -0.62 && v < -0.36) lum += 0.12;
  let dd = 0;
  if (main && S.dmg > 0) dd = dmgShape(x, y, S.dmg);
  // ミクロ表示：アクチンとミオシン
  if (micro > by && z > 4) return sarco(x, y, sx, sy, ch, S, t, main);
  const amp = z < 1.2 ? 0.17 : 0.22, my = Math.floor((y + 500) / 4.6);
  let sph = (DX + (x - DX) * ch) / P + (hash(my, k) > 0.7 ? 0.12 : 0);
  if (dd > 0) { // 壊れた所は縞が乱れて暗い
    const heal = S.heal > 0 ? dmgShape(x, y, S.heal * 1.75) : -1;
    if (heal > 0) { R = by < S.settle ? FIB : NEWF; if (heal < 0.09 && S.settle === 0) return WHITE; }
    else { R = DEAD; sph += 1.8 * noise(x * 0.25, y * 0.3); lum -= 0.05; if (noise(x * 0.33 + 40, y * 0.33) > 0.66) return DEAD[0]; if (dd < 0.07) return hex('e23c4c'); }
  } else if (dd > -0.24 && S.red > 0 && main && by < S.red * (1 + dd / 0.24)) return FIB[1];
  const fr = sph - Math.floor(sph); if (fr < 0.28) lum -= amp; else if (fr > 0.62 && fr < 0.72) lum += 0.07;
  if (((y + 500) % 4.6) < 0.9) lum -= 0.1;
  // 端に並ぶ核
  const gx = Math.floor((x + k * 23) / 74), nx = (gx + 0.5 + (hash(gx, k) - .5) * .5) * 74 - k * 23, up = hash(gx, k + 9) > 0.5 ? -1 : 1, ny = up * 0.72, q = ((x - nx) / 9.5) ** 2 + ((v - ny) * FY[k][1] / 3.6) ** 2;
  if (q < 1 && dd <= 0) return q > 0.68 ? PUR[0] : ramp(PUR, 0.92 - ((x - nx) / 9.5 + (v - ny) * 4 + 1) * 0.32, sx, sy);
  return ramp(R, clamp(lum), sx, sy);
}
function sarco(x, y, sx, sy, ch, S, t, main) {
  const HM = 4.6, j = Math.floor((y - DY) / HM + 0.5), ly = (y - DY) - j * HM, near = j >= -1 && j <= 1;
  let rx = x - DX, torn = 0;
  if (main && near && S.snap > 0 && abs(rx) < 40) { const g = S.snap * [1.5, 2.5, 1.8][j + 1], s = rx < 0 ? -1 : 1; torn = g; if (abs(rx) < g + 0.22 * sin(ly * 9 + s)) { // 裂け目
      const n = noise(x * 1.8 + t * .7, y * 1.8); return n > 0.7 ? DEAD[2] : n > .5 ? DEAD[1] : DEAD[0]; }
    rx -= s * g * Math.exp(-(abs(rx) - g) / 7); }
  if (abs(ly) > 2.0) { // 筋原線維のすき間（筋小胞体）
    const n = Math.hypot(((x * 1.0 + j * .9) % 1.7 + 1.7) % 1.7 - .85, (abs(ly) - 2.3) * 2.2); return abs(ly) < 2.08 ? INK : n < 0.3 ? PUR[2] : n < 0.5 ? PUR[1] : hex('240a34'); }
  const len = P * S.len, u = rx / len, i = Math.floor(u + 0.5), fx = (u - i) * len, ax = abs(fx), half = len / 2; // fx: Z帯からの距離
  const zig = 0.16 * (abs(((ly * 2.2) % 2 + 2) % 2 - 1) * 2 - 1) * (1 + S.strain * (i === 0 ? 2.2 : 0));
  const zw = 0.17, zx = fx - zig; if (abs(zx) < zw + 0.09 && !(torn && i === 0)) return abs(zx) < zw ? (S.strain > 0.5 && i === 0 && sin(t * 40) > 0 ? WHITE : ZL[zx < 0 ? 2 : 1]) : INK;
  const m = half - ax;                                              // M線からの距離
  const rowT = ((ly + 100.5) % 1) - 0.5, tj = Math.floor(ly + 100.5); // 太いフィラメント：1間隔
  if (m < 2.7) { const taper = m > 2.3 ? (2.7 - m) / 0.4 : 1; if (abs(rowT) < 0.2 * taper + 0.02) return abs(rowT) > 0.15 * taper ? MYO[0] : m < 0.12 ? MYO[4] : ramp(MYO, 0.62 - rowT * 2.0, sx, sy);
    if (m > 0.45) { const hp = (m * 1.0 + (tj & 1) * .27), hf = ((hp % 0.54) + 0.54) % 0.54 - 0.27, sw = 0.13 * sin(S.pull * 6.28 + tj), hd = Math.hypot(hf - sw, (abs(rowT) - 0.3) * 1.1); if (hd < 0.115) return hd > 0.08 ? MYO[1] : MYO[3]; }
    if (m < 0.07) return MYO[2]; }
  const rowA = ((ly + 100) % 1) - 0.5 ; // 細いフィラメント：半間隔ずれ
  if (ax < 3.0 && abs(rowA) < 0.11) { const bead = ((ax * 3.1) % 1); return abs(rowA) > 0.08 ? ACT[0] : bead < 0.25 ? ACT[1] : bead < .6 ? ACT[3] : ACT[2]; }
  if (ax >= 0.2 && m > 2.7 && abs(rowT - 0.11 * sin(ax * 13)) < 0.035) return ZL[0]; // タイチン（ばね）
  return ramp(pal0, 0.62 - abs(ly) * 0.18 + (m < 2.7 ? .16 : 0), sx, sy, .8);
}
const pal0 = pal('2a0c30 3a1240 4c1a4c 5e2656');

function vessel(cam, S, t) { // 毛細血管 y=4
  const z = cam.z, r = 9.5, y0 = 4; if (z > 5) return;
  for (let sx = 0; sx < W; sx++) { const x = (sx + .5 - W / 2) / z + cam.x, sw = S.swell * 7 * Math.exp(-(((x - DX) / 62) ** 2)) * Math.tanh((y0 - DY) / 22), cy = (y0 + sw + wave(x) - cam.y) * z + H / 2, rr = r * z * (1 + S.dil * .22);
    for (let sy = Math.max(0, Math.floor(cy - rr)); sy <= Math.min(H - 1, cy + rr); sy++) { const v = (sy + .5 - cy) / rr, e = (1 - abs(v)) * rr;
      if (e < 0) continue; const seg = ((x % 46) + 46) % 46; let c;
      if (e < 1.2) c = INK; else if (e < 3.4 * z ** .5) { c = seg < 1.2 ? INK : ramp(EPI, .85 - (v + 1) * .3, sx, sy); if (seg > 17 && seg < 29 && e > 1.2 && v < 0) c = PUR[2]; } else c = ramp(CAP, .85 - (v + 1) * .36, sx, sy); set(sx, sy, c); } }
  for (let i = 0; i < 17; i++) { const x = ((i * 27 + hash(i) * 9 + t * 58) % 460 + 460) % 460 - 230, sw = S.swell * 7 * Math.exp(-(((x - DX) / 62) ** 2)) * Math.tanh((y0 - DY) / 22), p = sc(cam, x, y0 + sw + sin(i * 2 + t * 3) * 1.6); blob(p[0], p[1], 5 * z, 3.7 * z, RBC, { line: CAP[0], lw: 1.1, rot: sin(t * 3 + i) * .5 }); blob(p[0], p[1], 2.1 * z, 1.4 * z, RBC, { flat: .1, rot: sin(t * 3 + i) * .5 }); }
}
function nerve(cam, S, t) { // 痛みの神経 y=84 → 損傷部へ枝
  const z = cam.z; if (z > 5) return; const D = S.swell * 5;
  const N = (x, y) => sc(cam, x, y + D * Math.exp(-(((x - DX) / 62) ** 2)));
  const main = []; for (let x = -240; x <= 240; x += 12) main.push([x, 84 + 2.5 * sin(x * .06)]);
  const br = [[[66, 84], [50, 76], [38, 74], [27, 69], [22, 62]], [[38, 74], [26, 76], [14, 73], [8, 68], [4, 61]], [[14, 73], [-2, 77], [-12, 72], [-17, 65]], [[27, 69], [33, 64], [35, 59]]];
  const hot = S.pain, pulse = hot * (.5 + .5 * sin(t * 11));
  const seg = (a, b, r, k) => { const p = N(...a), q = N(...b); limb(p[0], p[1], q[0], q[1], r * z + 1.4, r * z + 1.4, NERVE, { shade: () => INK }); seg2.push([p, q, r * z, k]); }; const seg2 = [];
  for (let i = 0; i + 1 < main.length; i++) seg(main[i], main[i + 1], 4, 0);
  br.forEach((b, n) => { for (let i = 0; i + 1 < b.length; i++) seg(b[i], b[i + 1], n ? 1.2 : 1.7, 1); });
  for (const [p, q, r, k] of seg2) limb(p[0], p[1], q[0], q[1], r, r, NERVE, { shade: k && hot ? (u, tt, v, x, y) => bayer(x, y) < pulse ? RBC[3] : v : null });
  if (hot > .1) for (let i = 0; i < 5; i++) { const w = (t * 1.5 + i / 5) % 1; let p; if (w < .35) { const k = w / .35 * 3.99, a = br[0][4 - (k | 0)], b = br[0][3 - (k | 0)], f = k % 1; p = [mix(a[0], b[0], f), mix(a[1], b[1], f)]; } else { const x = 66 + (w - .35) / .65 * 130; p = [x, 84 + 2.5 * sin(x * .06)]; } const q = N(...p); blob(q[0], q[1], 5.5 * z, 4 * z, NERVE, { flat: .95, alpha: .55 }); spark(q[0], q[1], 5, WHITE); }
  // 発痛物質
  const n = Math.round(26 * S.chem); for (let i = 0; i < n; i++) { const w = (t * (.35 + .3 * hash(i, 1)) + hash(i, 2)) % 1, a = (hash(i, 3) - .5) * 2, x = DX + a * 30 + sin(t * 2 + i) * 3, y = mix(48, 74, w) + (hash(i, 8) - .5) * 6, q = N(x, y), c = i % 3 ? hex('ff70c0') : hex('ffb040'); const X = q[0] | 0, Y = q[1] | 0; for (let b = -3; b <= 3; b++) for (let d = -3; d <= 3; d++) { const m = abs(b) + abs(d); if (m <= 3) set(X + b, Y + d, m === 3 ? INK : b + d < 0 ? WHITE : c); } }
  TARGETS.nerve = N(36, 74);
}
function neutrophil(p, r, z, t, seed, a = 1) { const [x, y] = p; blob(x, y, r * z, r * .92 * z, WBC, { line: hex('28305c'), wob: .09, seed, t: t * 3, alpha: a }); for (const [u, v] of [[-.32, -.18], [.08, .22], [.38, -.12]]) blob(x + u * r * z, y + v * r * z, .3 * r * z, .27 * r * z, PUR, { line: PUR[0], lw: 1, alpha: a }); }
function cells(cam, S, t) {
  const z = cam.z; if (z > 5) return;
  // 好中球：血管からにじみ出て傷へ
  if (S.neu > 0) for (let i = 0; i < 9; i++) { const w = clamp(S.neu * 1.5 - i * .075), q = ss(0, .3, w), h = ss(.25, 1, w); if (w <= 0) continue;
    const sxx = -190 + i * 6, ex = -46 + i * 12, tx = DX - 30 + (i % 3) * 29 + (hash(i, 21) - .5) * 14, ty = DY - 13 + Math.floor(i / 3) * 12 + (hash(i, 22) - .5) * 7;
    const x = mix(mix(sxx, ex, q), tx, h), y = mix(mix(4, 15, ss(.2, .4, w)), ty, h) + sin(t * 4 + i) * 1.2; const p = sc(cam, x, y); if (S.neuOut < 1) neutrophil(p, 6.6 * (1 - S.neuOut * .5), z, t, i, 1 - S.neuOut); if (i === 3) TARGETS.neutro = p; }
  // マクロファージ
  if (S.mac > 0 && S.macOut < 1) for (let i = 0; i < 2; i++) { const w = ss(0, 1, S.mac * 1.25 - i * .25), sg = i ? 1 : -1, x = DX + sg * mix(130, 17 - 9 * sin(t * 1.2 + i), w) + S.macOut * sg * 110, y = DY + mix(-26, i ? 6 : -5, w), p = sc(cam, x, y), a = 1 - S.macOut;
    for (let k = 0; k < 6; k++) { const an = k * 1.05 + sin(t * 1.6 + k) * .25; limb(p[0], p[1], p[0] + cos(an) * 19 * z, p[1] + sin(an) * 15 * z, 6 * z, 2 * z, MAC, { line: hex('062a34'), shade: a < 1 ? null : null }); }
    blob(p[0], p[1], 14.5 * z, 12.5 * z, MAC, { line: null, wob: .08, seed: i * 3, t: t * 2 }); blob(p[0] + 3 * z, p[1] - 2 * z, 6 * z, 4.6 * z, PUR, { line: PUR[0], rot: .5 });
    for (let k = 0; k < 4; k++) blob(p[0] + (-7 + k * 3) * z, p[1] + (5 + (k & 1) * 2.6) * z, 1.9 * z, 1.7 * z, k & 1 ? RBC : FAT, { line: hex('062a34'), lw: .9 }); if (i === 0) TARGETS.macro = p; }
  // 食べられていく残がい
  if (S.debris > 0) for (let i = 0; i < 16; i++) { const w = clamp(S.debris * 1.4 - hash(i, 6) * .4); if (w <= 0) continue; const s = i & 1 ? 1 : -1, x = DX + (hash(i, 1) - .5) * 54, y = DY + (hash(i, 2) - .5) * 28, p = sc(cam, x + sin(t * 2 + i) * 1.5, y + cos(t * 1.7 + i) * 1.5); blob(p[0], p[1], 2.4 * z * w, 1.8 * z * w, i % 3 ? FIB : ZL, { line: INK, lw: 1, rot: i + t * s }); }
  // サテライト細胞
  const wake = S.sat, base = [-52, 65.5];
  if (wake < 1 || S.fuse < 1) { const N = 8, sp = S.div; for (let i = 0; i < N; i++) { const gen = i === 0 ? 0 : i === 1 ? .15 : i < 4 ? .45 : .75; if (sp < gen) continue; const g = ss(gen, gen + .25, sp), par = i === 0 ? 0 : i === 1 ? 0 : i < 4 ? i - 2 : i - 4;
      const home = k => [base[0] + (k % 4) * 12 - (k > 3 ? 3 : 0), base[1] - 8 * wake - (k > 3 ? 9 : 0)]; const a = home(par), b = home(i); let x = i ? mix(a[0], b[0], g) : a[0], y = i ? mix(a[1], b[1], g) : a[1];
      const f = ss(i * .07, .5 + i * .07, S.fuse); x = mix(x, DX - 24 + (i % 4) * 16 + (i >> 2) * 6, f); y = mix(y, DY - 8 + (i >> 2) * 15, f) + sin(t * 5 + i) * wake * .8; const mel = ss(.55 + i * .05, .65 + i * .05, S.fuse); if (mel >= 1) continue;
      const p = sc(cam, x, y), rx = mix(13, 7.5, wake), ry = mix(2.8, 6.4, wake); blob(p[0], p[1], rx * z, ry * z, SAT, { line: hex('08321e'), wob: .06 * wake, seed: i, t: t * 3, alpha: 1 - mel }); blob(p[0], p[1], rx * .42 * z, ry * .46 * z, PUR, { line: PUR[0], lw: 1, alpha: 1 - mel }); if (i === 0) TARGETS.sat = p; } }
  // 治った線維は核が真ん中に並ぶ
  if (S.fuse > .55) for (let i = 0; i < 4; i++) { const a = ss(.6 + i * .08, .75 + i * .08, S.fuse); if (a <= 0) continue; const p = sc(cam, DX - 24 + i * 16, DY + (i & 1 ? 2 : -2)); blob(p[0], p[1], 6 * z, 3.6 * z, PUR, { line: PUR[0], alpha: a }); }
}
function snapFx(cam, t) { // 断裂の破片
  const q = t - 14.1; if (q < 0 || q > 2.4) return; const [x, y] = sc(cam, DX, DY);
  for (let i = 0; i < 46; i++) { const a = hash(i, 1) * 6.28, v = 40 + 150 * hash(i, 2), k = 1 - Math.exp(-q * 2.6), px = x + cos(a) * v * k * .8, py = y + sin(a) * v * k * .8 + 14 * q * q, s = 1 + (hash(i, 3) * 3 | 0); if (hash(i, 4) < q / 2.4) continue; const c = i % 3 ? ZL[i % 3] : ACT[2]; for (let b = -1; b <= s; b++) for (let d = -1; d <= s; d++) set((px | 0) + b, (py | 0) + d, b < 0 || d < 0 || b === s || d === s ? INK : c); }
  if (q < .5) { const r = q * 330; for (let y1 = 0; y1 < H; y1++) for (let x1 = 0; x1 < W; x1++) { const d = Math.hypot(x1 - x, y1 - y) - r; if (d < 0 && d > -10 * (1 - q * 2) && bayer(x1, y1) > .35) set(x1, y1, WHITE); } }
}
function state(s) {
  const st = { len: 1, pull: 0, strain: 0, snap: 0, dmg: 0, heal: 0, red: 0, swell: 0, dil: 0, neu: 0, neuOut: 0, mac: 0, macOut: 0, debris: 0, pain: 0, chem: 0, sat: 0, div: 0, fuse: 0 };
  if (s > 10.4 && s < 12.7) { const q = (1 - cos((s - 10.4) / 1.15 * 2 * PI)) / 2; st.len = 1 - .15 * q; st.pull = q; }
  if (s >= 12.7) { const e = ss(12.7, 14.1, s); st.strain = s < 14.1 ? e : 0; st.len = s < 14.1 ? 1 + .2 * e + (e > .5 ? .008 * sin(s * 90) : 0) : 1 + .2 * Math.exp(-(s - 14.1) * 7) * cos((s - 14.1) * 26); }
  if (s < 9.6) st.len = 1 - .11 * (1 + sin(s * 3.4)) / 2 * ss(5.2, 5.8, s) * (1 - ss(9, 9.6, s));
  st.snap = s >= 14.1 ? 1 - Math.exp(-(s - 14.1) * 9) : 0;
  st.dmg = 1.02 * ss(14.5, 16.4, s); st.red = ss(15.4, 17, s) * (1 - ss(26, 28.5, s)); st.debris = ss(15, 16.4, s) * (1 - ss(18.6, 21.4, s));
  st.swell = ss(16, 20.6, s) * (1 - ss(25, 28.6, s)); st.dil = ss(15.8, 17, s) * (1 - ss(24.5, 27, s));
  st.neu = ss(15.7, 18.6, s) * 1.35; st.neuOut = ss(18.6, 20.2, s); st.mac = clamp((s - 18.2) / 1.7); st.macOut = ss(24.2, 25.4, s);
  st.chem = ss(20.2, 21, s) * (1 - ss(24, 25, s)); st.pain = ss(20.6, 21.2, s) * (1 - ss(24, 24.9, s));
  st.sat = ss(24.7, 25.5, s); st.div = clamp((s - 25.3) / 1.5); st.fuse = clamp((s - 26.7) / 2.1); st.heal = ss(27.0, 29.2, s); st.settle = ss(29.6, 31.4, s) * .85;
  return st;
}
const CAM = [ // [t, x, y, ズーム]
  [3.5, 0, -10, 1], [5.2, 0, -10, 1], [6.4, 0, 20, 1.45], [8.9, 14, 34, 1.55], [10.5, DX + 3, DY, 21], [12.7, DX + 3, DY, 21], [13.9, DX, DY, 17], [15.1, DX, DY, 14.5], [16.5, 0, 20, 1.55], [18.6, 2, 32, 1.75], [20.3, 4, 38, 1.8], [21.2, 14, 58, 2.0], [24.5, 12, 58, 2.08], [25.2, -14, 54, 2.0], [26.7, -10, 52, 2.0], [28.8, 4, 42, 1.75], [30, 2, 26, 1.4], [32, 0, 0, 1.05]];
function camera(t) { let i = 0; while (i < CAM.length - 2 && t > CAM[i + 1][0]) i++; const a = CAM[i], b = CAM[i + 1], e = ss(a[0], b[0], t), z = Math.exp(mix(Math.log(a[3]), Math.log(b[3]), e));
  const k = a[3] === b[3] ? e : (1 / z - 1 / a[3]) / (1 / b[3] - 1 / a[3]), x = mix(a[1], b[1], k); return { x, y: mix(a[2] + wave(a[1]), b[2] + wave(b[1]), k), z }; }
function inside(t) {
  const rew = t < 5.2 ? ss(3.95, 5.15, t) : 1, s = t < 5.2 ? mix(23, 5.2, rew) : t, S = state(s), cam = camera(t);
  if (t >= 14.1 && t < 14.8) { const k = (14.8 - t) * 9; cam.x += sin(t * 97) * k / cam.z; cam.y += cos(t * 83) * k / cam.z; }
  if (S.pain && t > 5.2) { cam.x += S.pain * .5 * sin(t * 11); }
  TARGETS.fiber = sc(cam, 20, 40); TARGETS.sarcomere = sc(cam, DX + 5, DY - 2); TARGETS.zline = sc(cam, DX, DY); TARGETS.wound = sc(cam, DX + 4, DY - 4);
  tissue(cam, S, t); vessel(cam, S, t); nerve(cam, S, t); cells(cam, S, t); snapFx(cam, t);
  if (t > 29.2 && t < 31.9) { // 修復の光
    const q = (t - 29.2) / .9; if (q < 1.2) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const d = x + y * .35 - q * 460; if (d > -16 && d < 0 && bayer(x, y) > .55) blend(x, y, hex('c8ffd8'), .8); }
    for (let i = 0; i < 9; i++) { const w = (t * .8 + hash(i, 4)) % 1, p = sc(cam, DX - 36 + hash(i, 1) * 72, DY - 18 + hash(i, 2) * 36); spark(p[0], p[1] - w * 10, 4 * sin(w * PI), hex('dcffd8')); }
  }
}

// ───────── 画面効果 ─────────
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

function render(t) {
  t = clamp(t, 0, T - 1e-4);
  const A = tt => { const ph = clamp(tt / 1.5) , pain = .55 + .45 * ss(1.0, 1.7, tt); outside(tt, ph, pain, 0); };
  if (t < 3.45) { A(t); const z = Math.exp(ss(2.3, 3.5, t) * 2.3), [x, y] = TARGETS.thigh;
    if (z > 1.01) { magnify(x, y, z); }
    if (t > 1.5 && t < 3.2) { const q = t - 1.5, r = mix(80, 34, ss(0, .35, q)) * Math.min(z, 3); if (q > .4 || (q * 20 & 1)) reticle(x, y, r, hex('d8fff4')); }
    if (t > 2.5) for (let i = 0; i < 26; i++) { const a = hash(i, 1) * 6.28, r = ((t * 2.4 + hash(i, 2)) % 1) * 240 + 50; lineTo(x + cos(a) * r, y + sin(a) * r, x + cos(a) * (r + 22), y + sin(a) * (r + 22), WHITE); }
    if (z > 1.5) TARGETS.thigh = [x, y];
  } else if (t < 3.95) { A(3.45); magnify(...TARGETS.thigh, Math.exp(2.29)); shutter((t - 3.45) / .42, () => inside(t)); }
  else if (t < 31.8) inside(t);
  else { const B = () => outside(t, 2 - 0 + clamp((t - 31.8) / (T - 31.8)) * 4, .55 * ss(35.6, 36, t), 1 - ss(35.2, 35.8, t)); if (t < 32.3) { inside(t); shutter((t - 31.8) / .5, B); } else B(); }
  if (t > 3.7 && t < 5.35) glitch(t, Math.min(ss(3.7, 3.95, t), 1 - ss(5.15, 5.35, t)));
  if (t >= 14.1 && t < 14.2) for (let i = 0; i < fb.length; i += 3) { const g = fb[i] * .4 + fb[i + 1] * .5 + fb[i + 2] * .1 > 70 ? WHITE : hex('a3142c'); fb[i] = g[0]; fb[i + 1] = g[1]; fb[i + 2] = g[2]; }   // 断裂の瞬間だけ反転
  hud(t); callouts(t);
  return fb;
}
module.exports = { render, T, W, H };
