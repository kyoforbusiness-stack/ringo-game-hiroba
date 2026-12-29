// 光の粒のショー。粒(数千個)が、形から形へ 集まったり はじけたりする。
// 単位は「マス」(キャラと同じ)。舞台の真ん中の上 HC の高さを中心に形を作る。
import * as THREE from './vendor/three.module.min.js';

const TAU = Math.PI * 2, rnd = (a, b) => a + Math.random() * (b - a);
const hex = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
const CYAN = hex('#74d3f7'), ICE = hex('#d9f4ff'), GOLD = hex('#f6b65c'), WHITE = [1, 1, 1];
const DOTC = ['#ff4a35', '#ffcb1f', '#4fd84a', '#36e2dc', '#4a7dff', '#ff70c0'].map(hex);
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

// 丸くぼけた光の絵
function glowTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,.85)'); r.addColorStop(0.55, 'rgba(255,255,255,.22)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}

// ───────── 形 ─────────
// どれも (i, n) → [x,y,z] と色 を返す。anim があれば毎フレーム動かす。
export function makeShapes(HC, dotShape) {
  const S = {};
  // 床から湧き上がる光のうず
  S.vortex = {
    label: '', pt(i, n) { return [0, 0, 0]; }, col: i => mixc(CYAN, GOLD, (i % 7) / 9),
    anim(i, n, t, o, seed) {
      const h0 = seed[i * 3], th0 = seed[i * 3 + 1], sp = seed[i * 3 + 2];
      const H = HC * 2.1, h = (h0 * H + t * (6 + sp * 10)) % H, f = h / H;
      const r = 4 + 20 * Math.pow(f, 0.8) + Math.sin(t * 2 + th0 * 3) * 1.2;
      const th = th0 * TAU + t * (2.2 - f * 1.2) + f * 6;
      o[0] = Math.cos(th) * r; o[1] = h; o[2] = Math.sin(th) * r;
    },
  };
  // 光がひとつにまとまった玉
  S.ball = { label: '', pt() { const u = rnd(-1, 1), a = rnd(0, TAU), r = Math.cbrt(Math.random()) * 3.2, s = Math.sqrt(1 - u * u); return [Math.cos(a) * s * r, HC + u * r, Math.sin(a) * s * r]; }, col: () => WHITE };
  // 大きなドット(キャラの形。目は穴になる)
  S.bigdot = {
    label: '', grow: 1,
    pt(i, n) {
      const rows = dotShape.rows, H = rows.length, W = rows[0].length, cells = [];
      rows.forEach((r, y) => [...r].forEach((ch, x) => { if (ch === '#') cells.push([x, y]); }));
      const [cx, cy] = cells[i % cells.length], k = 4.2;
      return [(cx - W / 2 + Math.random()) * k, HC * 0.35 + (H - cy - Math.random()) * k, rnd(-2.5, 2.5) * k];
    },
    col: i => DOTC[Math.floor(i / 7) % 6],
    spin: 0.35,
  };
  // 銀河(うずまきの円盤)
  S.galaxy = {
    label: '', pt(i) { const arm = i % 3, r = Math.pow(Math.random(), 0.7) * 34 + 1, th = arm / 3 * TAU + Math.log(r) * 2.2 + rnd(-0.35, 0.35); return [Math.cos(th) * r, HC + rnd(-1.5, 1.5) * (1 - r / 40) * 2, Math.sin(th) * r]; },
    col: i => mixc(WHITE, (i % 5 === 0 ? GOLD : CYAN), Math.min(1, Math.random() * 1.4)), spin: 0.25, tilt: 0.45,
  };
  // 文字(DIGILOG / カンパイ!)
  const textShape = (str, colFn, wide = 360) => {
    let pts = null;
    return {
      label: '', face: 1, col: colFn,
      pt(i) {
        if (!pts) {
          const c = document.createElement('canvas'), w = wide, h = 90; c.width = w; c.height = h;
          const g = c.getContext('2d'); g.fillStyle = '#fff'; g.font = '900 74px "DotGothic16","Hiragino Sans","Noto Sans JP","Arial Black",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(str, w / 2, h / 2 + 4, w - 8);
          const d = g.getImageData(0, 0, w, h).data; pts = [];
          for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (d[(y * w + x) * 4 + 3] > 128) pts.push([x, y]);
          if (!pts.length) pts.push([w / 2, h / 2]);
        }
        const [x, y] = pts[i % pts.length], k = Math.min(0.17, 58 / wide);
        return [(x - wide / 2 + rnd(-1, 1)) * k, HC + (45 - y + rnd(-1, 1)) * k, rnd(-1.2, 1.2)];
      },
    };
  };
  S.text = textShape('DIGILOG', i => mixc(CYAN, GOLD, ((i * 37) % 100) / 100));
  S.kanpaiText = textShape('カンパイ!', i => mixc(GOLD, WHITE, ((i * 53) % 100) / 160));
  const warm = i => mixc(GOLD, hex('#ffd6e8'), ((i * 29) % 100) / 100), cool = i => mixc(CYAN, WHITE, ((i * 41) % 100) / 140);
  S.m_otsukare = textShape('おつかれさま', warm, 470);
  S.m_birthday = textShape('HAPPY BIRTHDAY', i => DOTC[(i >> 2) % 6], 620);
  S.m_arigatou = textShape('ありがとう', cool, 400);
  S.m_omedetou = textShape('おめでとう', warm, 400);
  // 光のジョッキ: 泡がのぼる
  S.mug = {
    label: '', face: 1,
    pt(i) {
      const k = i % 10;
      if (k === 0) { const a = rnd(-1.2, 1.2); return [15 + Math.cos(a) * 7, HC + Math.sin(a) * 9, rnd(-1, 1)]; }      // 取っ手
      if (k <= 2) { const a = rnd(0, TAU), r = rnd(0, 13); return [Math.cos(a) * r, HC + 18 + rnd(0, 6) + Math.sin(a * 3) * 1.5, Math.sin(a) * r * 0.5]; } // 泡
      if (k === 3) return [rnd(-10, 10), HC + rnd(-20, 16), rnd(-5, 5)];     // 中の泡つぶ
      const a = rnd(0, TAU), side = Math.random() < 0.7;
      return side ? [Math.cos(a) * 12, HC + rnd(-22, 18), Math.sin(a) * 6] : [Math.cos(a) * rnd(0, 12), HC - 22, Math.sin(a) * 6];
    },
    col: i => { const k = i % 10; return k <= 2 && k > 0 ? WHITE : k === 3 ? ICE : mixc(GOLD, hex('#ffd76a'), Math.random()); },
    anim(i, n, t, o, seed, base) {
      o[0] = base[0]; o[1] = base[1]; o[2] = base[2];
      if (i % 10 === 3) o[1] = HC - 20 + ((seed[i * 3] * 36 + t * 9) % 36);
    },
  };
  // ───── 参考の見本に寄せた形 ─────
  // 原子: まん中の核と、ななめに回る3本の軌道
  S.atom = {
    label: '原子',
    pt(i) {
      if (i % 6 === 0) { const u = rnd(-1, 1), a = rnd(0, TAU), r = Math.cbrt(Math.random()) * 5, s = Math.sqrt(1 - u * u); return [Math.cos(a) * s * r, HC + u * r, Math.sin(a) * s * r]; }
      const k = i % 3, a = Math.random() * TAU, R = 24, x = Math.cos(a) * R, y = Math.sin(a) * R * 0.36, p = new THREE.Vector3(x + rnd(-0.6, 0.6), y + rnd(-0.6, 0.6), rnd(-0.6, 0.6));
      p.applyAxisAngle(new THREE.Vector3(0, 0, 1), k * TAU / 3 + 0.3); p.applyAxisAngle(new THREE.Vector3(1, 0, 0), 0.5);
      return [p.x, HC + p.y, p.z];
    },
    col: i => i % 6 === 0 ? mixc(WHITE, GOLD, 0.35) : mixc(CYAN, ICE, Math.random() * 0.6), spin: 0.5,
  };
  // DNA: 2本のらせんと、はしご
  S.dna = {
    label: 'DNA',
    pt(i) {
      const H = 64, u = Math.random(), y = u * H - H / 2, a = u * TAU * 2.6, kind = i % 5;
      if (kind === 4) { const s = rnd(-1, 1); return [Math.cos(a) * 9 * s, HC + y, Math.sin(a) * 9 * s]; }
      const ph = kind % 2 ? Math.PI : 0;
      return [Math.cos(a + ph) * 10 + rnd(-0.7, 0.7), HC + y + rnd(-0.5, 0.5), Math.sin(a + ph) * 10 + rnd(-0.7, 0.7)];
    },
    col: i => (i % 5 === 4 ? DOTC[(i >> 3) % 6] : i % 2 ? GOLD : CYAN), spin: 0.6,
  };
  // ちょう: はばたく
  S.butterfly = {
    label: 'ちょう',
    pt(i) {
      if (i % 9 === 0) return [rnd(-0.6, 0.6), HC + rnd(-11, 11), 0];
      const th = Math.random() * TAU, r = Math.exp(Math.sin(th)) - 2 * Math.cos(4 * th) + Math.pow(Math.sin((2 * th - Math.PI) / 24), 5);
      const f = Math.sqrt(Math.random()), edge = Math.random() < 0.35 ? 1 : f, k = 6.2;
      return [Math.sin(th) * r * edge * k, HC + Math.cos(th) * r * edge * k * 0.9 + 4, rnd(-0.5, 0.5)];
    },
    col: i => i % 9 === 0 ? GOLD : mixc(CYAN, i % 4 === 0 ? GOLD : ICE, Math.random() * 0.5), face: 1,
    anim(i, n, t, o, seed, base) {
      const x = base[0], a = Math.sin(t * 4) * 0.55 + 0.1, s = Math.sign(x) || 1;
      o[0] = Math.cos(a) * x; o[1] = base[1]; o[2] = base[2] - Math.abs(x) * Math.sin(a) * 1 * (s ? 1 : 1);
    },
  };
  // ハート: どきどき
  S.heart = {
    label: 'ハート',
    pt() {
      for (let k = 0; k < 200; k++) {
        const x = rnd(-1.3, 1.3), y = rnd(-1.3, 1.3), z = rnd(-1.3, 1.3), a = x * x + 2.25 * z * z + y * y - 1;
        const v = a * a * a - x * x * y * y * y - 0.1125 * z * z * y * y * y;
        if (v < 0 && v > -0.06) return [x * 17, HC + y * 17, z * 17];
      }
      return [0, HC, 0];
    },
    col: () => mixc(hex('#ff3b6b'), hex('#ffb0c8'), Math.random() * 0.5), face: 1,
    anim(i, n, t, o, seed, base) { const b = 1 + 0.07 * Math.max(0, Math.sin(t * 7)) * Math.max(0, Math.sin(t * 3.5)); o[0] = base[0] * b; o[1] = HC + (base[1] - HC) * b; o[2] = base[2] * b; },
  };
  // 地球: 光る陸地と、金の輪
  S.earth = {
    label: '地球',
    pt(i) {
      if (i % 7 === 0) { const a = Math.random() * TAU, r = 30 + rnd(-0.6, 0.6); const p = new THREE.Vector3(Math.cos(a) * r, rnd(-0.3, 0.3), Math.sin(a) * r).applyAxisAngle(new THREE.Vector3(1, 0, 0), 0.32); return [p.x, HC + p.y, p.z]; }
      for (let k = 0; k < 40; k++) {
        const u = rnd(-1, 1), a = rnd(0, TAU), s = Math.sqrt(1 - u * u), x = Math.cos(a) * s, z = Math.sin(a) * s;
        const land = Math.sin(x * 3.1 + 1) * Math.sin(u * 2.7 + 0.5) + Math.sin(z * 4.3 - u * 2) * 0.6 + Math.sin(x * 7 + z * 5) * 0.25;
        if (land > 0.15 || Math.random() < 0.18) return [x * 19, HC + u * 19, z * 19];
      }
      return [0, HC + 19, 0];
    },
    col: i => i % 7 === 0 ? GOLD : mixc(ICE, CYAN, Math.random()), spin: 0.4,
  };
  // らせん: 黄金のうずまき
  S.spiral = {
    label: 'らせん',
    pt(i) { const t = Math.pow(Math.random(), 0.8) * 4.2 * Math.PI, r = 1.2 * Math.exp(0.19 * t) + rnd(-0.8, 0.8) * (1 + t / 6); return [Math.cos(t) * r, HC + Math.sin(t) * r, rnd(-1, 1)]; },
    col: (i, n, p) => mixc(ICE, GOLD, Math.min(1, Math.hypot(p[0], p[1] - HC) / 34)), face: 1, roll: 0.5,
  };

  // ───── 2つめのショー用 ─────
  // 流れ星: 空を ななめに 流れていく
  S.meteor = {
    label: '流れ星', pt: () => [0, 0, 0], col: i => i % 9 === 0 ? GOLD : mixc(WHITE, CYAN, Math.random() * 0.6),
    anim(i, n, t, o, seed) {
      const k = i % 14, s0 = seed[i * 3], tail = (i * 0.618) % 1, sp = 18 + (k % 5) * 3;
      const ph = ((t * 0.32 + k * 0.137 + s0 * 0.02) % 1), x0 = -50 + (k * 23) % 90, y0 = HC + 34 + (k * 7) % 20, z0 = -12 + (k * 11) % 24;
      const d = ph * 110 - tail * (6 + (k % 3) * 3);
      o[0] = x0 + d * 0.8; o[1] = y0 - d * 0.55; o[2] = z0 + rnd(-0.3, 0.3);
      if (k > 9) { o[0] = Math.cos(s0 * TAU) * 46 * seed[i * 3 + 1]; o[1] = HC + 10 + seed[i * 3 + 2] * 40; o[2] = Math.sin(s0 * TAU) * 30 - 10; }
    },
  };
  // 結晶: 六角柱が 輪になって並ぶ
  S.crystal = {
    label: '結晶', spin: 0.3,
    pt(i) {
      const k = i % 16, a = k / 16 * TAU, edge = Math.random() < 0.75;
      const u = rnd(-1, 1), side = Math.floor(Math.random() * 6), b = side / 6 * TAU, c = (side + 1) / 6 * TAU, f = Math.random();
      let px = edge ? (Math.random() < 0.5 ? Math.cos(b) : Math.cos(b) * (1 - f) + Math.cos(c) * f) : Math.cos(b) * (1 - f) + Math.cos(c) * f;
      let pz = edge ? (Math.random() < 0.5 ? Math.sin(b) : Math.sin(b) * (1 - f) + Math.sin(c) * f) : Math.sin(b) * (1 - f) + Math.sin(c) * f;
      if (edge && Math.random() < 0.5) { px = Math.cos(b); pz = Math.sin(b); } else if (edge) { const tip = u > 0 ? 1 : -1; return place(a, px * 2.6 * (1 - f), tip * (7 + f * 3), pz * 2.6 * (1 - f)); }
      return place(a, px * 2.6, u * 7, pz * 2.6);
      function place(a, x, y, z) { const R = 22, c = Math.cos(a), sn = Math.sin(a); return [c * (R + y) - sn * x, HC + sn * (R + y) + c * x, z]; }
    },
    col: () => mixc(WHITE, ICE, Math.random()), face: 1,
  };
  // 花: 花びらが ひらく
  S.flower = {
    label: '花', face: 1,
    pt(i) {
      if (i % 8 === 0) { const a = rnd(0, TAU), r = Math.sqrt(Math.random()) * 4; return [Math.cos(a) * r, HC + Math.sin(a) * r, 1]; }
      if (i % 8 === 1) { const y = rnd(-30, -4); return [Math.sin(y * 0.2) * 1.5, HC + y, 0]; }
      const th = Math.random() * TAU, r = 22 * Math.abs(Math.cos(2.5 * th)) * Math.sqrt(Math.random() * 0.7 + 0.3);
      return [Math.cos(th) * r, HC + Math.sin(th) * r, -Math.pow(r / 22, 2) * 6];
    },
    col: i => i % 8 === 0 ? GOLD : i % 8 === 1 ? hex('#4fd84a') : mixc(hex('#ff70c0'), WHITE, Math.random() * 0.5),
    anim(i, n, t, o, seed, base, st) { const k = Math.min(1, st / 2.5), b = 0.3 + 0.7 * (1 - Math.pow(1 - k, 3)); const isPetal = i % 8 > 1; o[0] = base[0] * (isPetal ? b : 1); o[1] = HC + (base[1] - HC) * (isPetal ? b : 1); o[2] = base[2]; },
  };
  // 鳥: はばたいて とぶ
  S.bird = {
    label: '鳥', face: 1,
    pt(i) {
      if (i % 5 === 0) { const u = rnd(-1, 1); return [u * 10, HC + (1 - u * u) * 2 - 2, rnd(-1.5, 1.5)]; }
      const s = Math.random() < 0.5 ? -1 : 1, x = Math.pow(Math.random(), 0.7) * 26, w = 7 * (1 - x / 28);
      return [s * x + rnd(-1, 1), HC + rnd(-w, w) * 0.4 + x * 0.15, rnd(-w, w) * 0.5 + 2];
    },
    col: i => i % 5 === 0 ? GOLD : mixc(CYAN, WHITE, Math.random() * 0.7),
    anim(i, n, t, o, seed, base) { const ax = Math.abs(base[0]), f = Math.sin(t * 5) * 0.6 * (ax / 26); o[0] = base[0] * Math.cos(f); o[1] = base[1] + ax * Math.sin(f) * 1.0 + Math.sin(t * 1.3) * 3; o[2] = base[2]; },
  };
  // 光の木: 幹と枝と、葉の光
  S.tree = {
    label: '光の木',
    pt(i) {
      const k = i % 6;
      if (k === 0) { const y = rnd(0, 26); return [rnd(-1.5, 1.5) * (1 - y / 40), y + HC - 30, rnd(-1.5, 1.5)]; }
      if (k === 1) { const a = rnd(0, TAU), r = rnd(0, 16), y = 26 + r * 0.6; return [Math.cos(a) * r, HC - 30 + y, Math.sin(a) * r]; }
      const u = rnd(-1, 1), a = rnd(0, TAU), s = Math.sqrt(1 - u * u), r = 18 * Math.cbrt(Math.random());
      return [Math.cos(a) * s * r, HC + 8 + u * r * 0.8, Math.sin(a) * s * r];
    },
    col: i => i % 6 === 0 || i % 6 === 1 ? GOLD : mixc(hex('#7dffb0'), WHITE, Math.random() * 0.5), spin: 0.25,
  };
  // 打ち上げ花火の玉: 下から上へ のぼる
  S.rocket = {
    label: '', pt: () => [0, 0, 0], col: () => hex('#ffe2a8'),
    anim(i, n, t, o, seed, base, st) {
      const k = Math.min(1, st / 1.1), y = 2 + (HC * 1.05) * (1 - Math.pow(1 - k, 2)), tail = seed[i * 3] * 10 * (1 - k * 0.6);
      o[0] = S.rocket.x + rnd(-0.4, 0.4); o[1] = y - tail; o[2] = S.rocket.z + rnd(-0.4, 0.4);
    }, x: 0, z: 0,
  };
  return S;
}

// ───────── 粒の群れ ─────────
export class Light {
  constructor(parent, opts) {
    this.N = opts.n || 6000; this.HC = opts.hc || 34;
    const N = this.N;
    this.pos = new Float32Array(N * 3); this.vel = new Float32Array(N * 3); this.col = new Float32Array(N * 3);
    this.base = new Float32Array(N * 3); this.tcol = new Float32Array(N * 3); this.k = new Float32Array(N); this.seed = new Float32Array(N * 3);
    this.tw = new Float32Array(N); this.kick = new Float32Array(N * 3); this.glowK = new Float32Array(N); this.kicking = 0;
    for (let i = 0; i < N; i++) { this.k[i] = rnd(1.4, 3.6); this.seed[i * 3] = Math.random(); this.seed[i * 3 + 1] = Math.random(); this.seed[i * 3 + 2] = Math.random(); this.tw[i] = rnd(0, TAU); this.pos[i * 3 + 1] = -5; }
    this.geo = new THREE.BufferGeometry();
    this.geo.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    this.cAttr = new THREE.BufferAttribute(new Float32Array(N * 3), 3); this.geo.setAttribute('color', this.cAttr);
    const tex = glowTex();
    this.core = new THREE.Points(this.geo, new THREE.PointsMaterial({ size: 1, map: tex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
    this.halo = new THREE.Points(this.geo, new THREE.PointsMaterial({ size: 1, map: tex, vertexColors: true, transparent: true, opacity: 0.22, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
    this.group = new THREE.Group(); this.group.add(this.halo, this.core); parent.add(this.group);
    this.core.frustumCulled = this.halo.frustumCulled = false;
    // 漂う金の粒(背景)
    const M = 260; this.M = M; this.mpos = new Float32Array(M * 3); this.mv = new Float32Array(M * 3);
    for (let i = 0; i < M; i++) { this.mpos[i * 3] = rnd(-60, 60); this.mpos[i * 3 + 1] = rnd(0, 90); this.mpos[i * 3 + 2] = rnd(-60, 60); this.mv[i * 3] = rnd(-1, 1); this.mv[i * 3 + 1] = rnd(0.5, 2.5); this.mv[i * 3 + 2] = rnd(-1, 1); }
    const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.BufferAttribute(this.mpos, 3));
    this.motes = new THREE.Points(mg, new THREE.PointsMaterial({ size: 1, map: tex, color: new THREE.Color('#f6b65c'), transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.motes.frustumCulled = false; parent.add(this.motes);
    this.mode = 'form'; this.shape = null; this.t = 0; this.st = 0; this.rot = 0; this.flash = 0;
    this.tmp = [0, 0, 0];
  }
  setSize(meter) { this.core.material.size = meter * 1.15; this.halo.material.size = meter * 2.4; this.motes.material.size = meter * 1.3; }
  // 形を決める
  form(shape) {
    this.shape = shape; this.mode = 'form'; this.st = 0; this.rot = 0;
    const N = this.N;
    for (let i = 0; i < N; i++) {
      const p = shape.pt(i, N);
      this.base[i * 3] = p[0]; this.base[i * 3 + 1] = p[1]; this.base[i * 3 + 2] = p[2];
      const c = shape.col(i, N, p); this.tcol[i * 3] = c[0]; this.tcol[i * 3 + 1] = c[1]; this.tcol[i * 3 + 2] = c[2];
    }
  }
  // さわったところの粒を はじく。o: 線の始まり、d: 向き(どちらもこの群れの中の座標)
  poke(o, d, radius = 9, power = 70) {
    const N = this.N, P = this.pos, K = this.kick; let hit = 0;
    for (let i = 0; i < N; i++) {
      const j = i * 3, px = P[j] - o.x, py = P[j + 1] - o.y, pz = P[j + 2] - o.z, t = px * d.x + py * d.y + pz * d.z;
      if (t < 0) continue;
      const qx = px - d.x * t, qy = py - d.y * t, qz = pz - d.z * t, L = Math.hypot(qx, qy, qz);
      if (L > radius) continue;
      const f = (1 - L / radius) * power * rnd(0.6, 1.4), n = L > 0.01 ? 1 / L : 0;
      K[j] += qx * n * f + rnd(-8, 8); K[j + 1] += qy * n * f + rnd(-4, 12); K[j + 2] += qz * n * f + rnd(-8, 8);
      this.glowK[i] = 1; hit++;
    }
    if (hit) this.kicking = 2.5;
    return hit;
  }
  // はじける(花火)
  burst(power = 1, palette = null, sphere = false) {
    this.mode = 'burst'; this.st = 0; this.flash = 1;
    const N = this.N; let cx = 0, cy = 0, cz = 0;
    for (let i = 0; i < N; i++) { cx += this.pos[i * 3]; cy += this.pos[i * 3 + 1]; cz += this.pos[i * 3 + 2]; }
    cx /= N; cy /= N; cz /= N;
    const pal = palette && palette.map(hex);
    for (let i = 0; i < N; i++) {
      let x = this.pos[i * 3] - cx, y = this.pos[i * 3 + 1] - cy, z = this.pos[i * 3 + 2] - cz;
      if (sphere || Math.hypot(x, y, z) < 0.5) { const u = rnd(-1, 1), a = rnd(0, TAU), q = Math.sqrt(1 - u * u), sh = sphere ? (i % 3 === 0 ? 1 : rnd(0.85, 1)) : 1; x = Math.cos(a) * q * sh; y = u * sh; z = Math.sin(a) * q * sh; }
      const L = Math.hypot(x, y, z) || 1, s = (sphere ? rnd(27, 31) : rnd(18, 60)) * power;
      this.vel[i * 3] = x / L * s + rnd(-8, 8); this.vel[i * 3 + 1] = y / L * s + rnd(4, 22); this.vel[i * 3 + 2] = z / L * s + rnd(-8, 8);
      if (pal) { const c = pal[i % pal.length]; this.tcol[i * 3] = c[0]; this.tcol[i * 3 + 1] = c[1]; this.tcol[i * 3 + 2] = c[2]; this.col[i * 3] = 1; this.col[i * 3 + 1] = 1; this.col[i * 3 + 2] = 1; }
      else { const c = Math.random(); this.tcol[i * 3] = 1; this.tcol[i * 3 + 1] = 0.85 + c * 0.15; this.tcol[i * 3 + 2] = 0.6 + c * 0.4; }
    }
  }
  tick(dt, facing) {
    this.t += dt; this.st += dt; this.flash = Math.max(0, this.flash - dt * 1.6);
    const N = this.N, P = this.pos, V = this.vel, B = this.base, o = this.tmp, sh = this.shape, t = this.t;
    if (sh && sh.spin) this.rot += sh.spin * dt;
    const cr = Math.cos(this.rot), sr = Math.sin(this.rot), tilt = sh && sh.tilt || 0, ct = Math.cos(tilt), stt = Math.sin(tilt);
    const roll = sh && sh.roll ? this.st * sh.roll : 0, cro = Math.cos(roll), sro = Math.sin(roll), HC = this.HC;
    // 正面を向く形は、見ている人の方へ向ける
    const fy = sh && sh.face ? facing : 0, cf = Math.cos(fy), sf = Math.sin(fy);
    const grow = Math.min(1, this.st / 1.2);
    for (let i = 0; i < N; i++) {
      const j = i * 3;
      if (this.mode === 'burst') {
        P[j] += V[j] * dt; P[j + 1] += V[j + 1] * dt; P[j + 2] += V[j + 2] * dt;
        const d = Math.pow(0.35, dt); V[j] *= d; V[j + 1] = V[j + 1] * d - 9 * dt; V[j + 2] *= d;
        if (P[j + 1] < 0) { P[j + 1] = 0; V[j + 1] *= -0.3; }
      } else {
        if (this.kicking > 0) { const K = this.kick, d = Math.pow(0.08, dt); P[j] += K[j] * dt; P[j + 1] += K[j + 1] * dt; P[j + 2] += K[j + 2] * dt; K[j] *= d; K[j + 1] *= d; K[j + 2] *= d; }
        if (sh.anim) sh.anim(i, N, t, o, this.seed, [B[j], B[j + 1], B[j + 2]], this.st); else { o[0] = B[j]; o[1] = B[j + 1]; o[2] = B[j + 2]; }
        // 回転
        let x = o[0], y = o[1] - HC, z = o[2];
        if (roll) { const nx = x * cro - y * sro; y = x * sro + y * cro; x = nx; }
        if (tilt) { const ny = y * ct - z * stt; z = y * stt + z * ct; y = ny; }
        if (sh.spin && !sh.face) { const nx = x * cr + z * sr; z = -x * sr + z * cr; x = nx; }
        if (sh.face) { const nx = x * cf + z * sf; z = -x * sf + z * cf; x = nx; }
        const tx = x, ty = y + HC, tz = z;
        const k = Math.min(1, dt * this.k[i] * (0.6 + grow * 1.4));
        P[j] += (tx - P[j]) * k + Math.sin(t * 1.7 + this.tw[i]) * 0.02;
        P[j + 1] += (ty - P[j + 1]) * k + Math.cos(t * 1.3 + this.tw[i]) * 0.02;
        P[j + 2] += (tz - P[j + 2]) * k;
      }
      // 色: 目標の色へ。ちかちか またたく
      const c = this.col, tc = this.tcol, kc = Math.min(1, dt * 2.5);
      c[j] += (tc[j] - c[j]) * kc; c[j + 1] += (tc[j + 1] - c[j + 1]) * kc; c[j + 2] += (tc[j + 2] - c[j + 2]) * kc;
      const g2 = this.glowK[i]; if (g2 > 0) this.glowK[i] = Math.max(0, g2 - dt * 1.2);
      const tw = 0.62 + 0.38 * Math.sin(t * (2 + (i % 5)) + this.tw[i]) + this.flash * 0.8 + g2 * 1.6;
      const fade = this.mode === 'burst' ? Math.max(0, 1 - this.st / 3.2) : 1;
      this.cAttr.array[j] = c[j] * tw * fade; this.cAttr.array[j + 1] = c[j + 1] * tw * fade; this.cAttr.array[j + 2] = c[j + 2] * tw * fade;
    }
    if (this.kicking > 0) this.kicking -= dt;
    this.geo.attributes.position.needsUpdate = true; this.cAttr.needsUpdate = true;
    // 背景の金の粒
    const mp = this.mpos, mv = this.mv;
    for (let i = 0; i < this.M; i++) { const j = i * 3; mp[j] += (mv[j] + Math.sin(t * 0.5 + i) * 0.6) * dt; mp[j + 1] += mv[j + 1] * dt; mp[j + 2] += mv[j + 2] * dt; if (mp[j + 1] > 90) { mp[j + 1] = 0; mp[j] = rnd(-60, 60); mp[j + 2] = rnd(-60, 60); } }
    this.motes.geometry.attributes.position.needsUpdate = true;
  }
}
