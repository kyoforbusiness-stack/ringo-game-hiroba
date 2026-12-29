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
        const [x, y] = pts[i % pts.length], k = 0.2;
        return [(x - wide / 2 + rnd(-1, 1)) * k, HC + (45 - y + rnd(-1, 1)) * k, rnd(-1.2, 1.2)];
      },
    };
  };
  S.text = textShape('DIGILOG', i => mixc(CYAN, GOLD, ((i * 37) % 100) / 100));
  S.kanpaiText = textShape('カンパイ!', i => mixc(GOLD, WHITE, ((i * 53) % 100) / 160));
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
  return S;
}

// ───────── 粒の群れ ─────────
export class Light {
  constructor(parent, opts) {
    this.N = opts.n || 6000; this.HC = opts.hc || 34;
    const N = this.N;
    this.pos = new Float32Array(N * 3); this.vel = new Float32Array(N * 3); this.col = new Float32Array(N * 3);
    this.base = new Float32Array(N * 3); this.tcol = new Float32Array(N * 3); this.k = new Float32Array(N); this.seed = new Float32Array(N * 3);
    this.tw = new Float32Array(N);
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
  // はじける(花火)
  burst(power = 1) {
    this.mode = 'burst'; this.st = 0; this.flash = 1;
    const N = this.N, HC = this.HC;
    for (let i = 0; i < N; i++) {
      let x = this.pos[i * 3], y = this.pos[i * 3 + 1] - HC, z = this.pos[i * 3 + 2];
      const L = Math.hypot(x, y, z) || 1, s = rnd(18, 60) * power;
      this.vel[i * 3] = x / L * s + rnd(-8, 8); this.vel[i * 3 + 1] = y / L * s + rnd(4, 22); this.vel[i * 3 + 2] = z / L * s + rnd(-8, 8);
      const c = Math.random(); this.tcol[i * 3] = 1; this.tcol[i * 3 + 1] = 0.85 + c * 0.15; this.tcol[i * 3 + 2] = 0.6 + c * 0.4;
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
        if (sh.anim) sh.anim(i, N, t, o, this.seed, [B[j], B[j + 1], B[j + 2]]); else { o[0] = B[j]; o[1] = B[j + 1]; o[2] = B[j + 2]; }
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
      const tw = 0.62 + 0.38 * Math.sin(t * (2 + (i % 5)) + this.tw[i]) + this.flash * 0.8;
      const fade = this.mode === 'burst' ? Math.max(0, 1 - this.st / 3.2) : 1;
      this.cAttr.array[j] = c[j] * tw * fade; this.cAttr.array[j + 1] = c[j + 1] * tw * fade; this.cAttr.array[j + 2] = c[j + 2] * tw * fade;
    }
    this.geo.attributes.position.needsUpdate = true; this.cAttr.needsUpdate = true;
    // 背景の金の粒
    const mp = this.mpos, mv = this.mv;
    for (let i = 0; i < this.M; i++) { const j = i * 3; mp[j] += (mv[j] + Math.sin(t * 0.5 + i) * 0.6) * dt; mp[j + 1] += mv[j + 1] * dt; mp[j + 2] += mv[j + 2] * dt; if (mp[j + 1] > 90) { mp[j + 1] = 0; mp[j] = rnd(-60, 60); mp[j + 2] = rnd(-60, 60); } }
    this.motes.geometry.attributes.position.needsUpdate = true;
  }
}
