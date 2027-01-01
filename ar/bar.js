// デジログAR「カンパイ！ドットをつかまえろ」(試作)
// 夜のお店の机で遊ぶ想定。コップの横にドットを置く → カンパイで踊る → 30秒の的当て → 点数で景品券。
//  ・的当ては「お題の子」だけを ねらう。ちがう子や 何もない所を押すと 減点なので、連打では のびない
//  ・点数の段が上がるほど 割引が大きくなる。お店は遊んでもらえた時点で勝ち、お客さんは 上の段をねらって がんばる
//  ・キャラは data.js の DOTS、光の粒は light.js をそのまま使う
//  ・スマホの傾きでカメラの向きを合わせる(ar.js / shoot.js と同じしくみ)。傾きがない時は見本の向き
// 外部への通信はなし。three.js はこのサイトに置いた r171 を使う。
import * as THREE from './vendor/three.module.min.js';
import { DOTS, SHAPES, KANPAI_LINES } from './data.js';
import { Light, makeShapes } from './light.js';

// ───────── お店ごとに変える所 ─────────
// 今は試作の見本。本物のお店で使う時は、ここの名前と景品を お店と決めて書きかえる
const SHOP = {
  name: 'お店の名前が入ります（見本）',
  item: 'ドリンク1杯',
  // [この点数から, よび名, 割引]  上の段ほど 割引が大きい。金額は仮
  prizes: [
    [1500, 'カンパイ名人', '500円引き'],
    [800, 'すご腕', '300円引き'],
    [400, 'いい感じ', '200円引き'],
    [150, 'まずまず', '100円引き'],
    [0, '参加賞', '50円引き'],
  ],
};
// ───────── 遊びの手ざわり ─────────
const GAME = {
  seconds: 30,
  point: 10, quick: 10,      // お題の子を つかまえた点 + 早いほど ふえる点(最大)
  multi: [[8, 3], [3, 2]],   // [この連続から, 何倍]
  goldPoint: 50,             // にじ色の子(お題でなくても つかまえてよい)
  wrong: 30, miss: 15,       // 減点: ちがう子 / からぶり(ラスト2倍の間は 減点も2倍)
  lock: 0.8,                 // まちがえたあと 押せない秒
  lastRush: 10,              // 残り この秒から 点が2倍
  // だんだん むずかしくなる: [はじめ, おわり]
  limit: [5, 2.6],           // お題の子が かわるまでの秒
  speed: [15, 38],           // 走る速さ(マス/秒)
  rest: [0.7, 0.12],         // 立ち止まる秒
  reach: [1.35, 0.95],       // 当たりの大きさ(体の大きさの何倍)
  back: 0.7,                 // つかまった子が もどってくるまでの秒
  goldEvery: 8, goldStay: 2.2, // にじ色に かわる間かくと、にじ色でいる秒
};
const ramp = (k, p) => lerp(GAME[k][0], GAME[k][1], p);
const SHAKE = 11;            // カンパイとみなす スマホのゆれ(m/s²)
const BEATS = 16, BEAT = 60 / 128;  // 踊りの長さと速さ
const HIT_LINES = ['つかまった〜', 'ぽんっ', 'まいった！', 'やるね〜', 'ひゃっ'];
const RUN_LINES = ['べ〜', 'つかまえて〜', 'おにさん こちら'];
const FAKE_LINES = ['わたしだよ〜', 'お題は ぼく！', 'こっちこっち！'];   // 後半に出る うそ
const WRONG_LINES = ['ちがうよ〜', 'ひとちがい！', 'はずれ〜'];
const DODGE_LINES = ['おっと！', 'あぶない！', 'ひょいっ'];
const WAIT_LINES = ['カンパイ しよ〜！', 'お水でも いいよ', 'コップ、持った？', 'せーの、で いくよ'];

const $ = id => document.getElementById(id);
const rnd = (a, b) => a + Math.random() * (b - a);
const pick = a => a[Math.floor(Math.random() * a.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; return d; };

// ───────── 置き方(机 / 床) ─────────
// h: スマホの高さ(m)  vox: 1マスの大きさ(m)  near/far/def: 置く距離(m)
const PLACES = {
  desk:  { h: 0.42, vox: 0.0055, near: 0.3, far: 0.9, def: 0.5 },
  floor: { h: 1.25, vox: 0.016,  near: 0.7, far: 2.6, def: 1.3 },
};
const AREA = { x: 22, z: 20 };   // ドットが動き回る広さ(マス)。画面からはみ出さない大きさ
let place = PLACES[localStorage.getItem('dl_ar_place')] ? localStorage.getItem('dl_ar_place') : 'desk';
const P = () => PLACES[place];

// ───────── three.js の準備 ─────────
const canvas = $('gl');
let renderer, no3D = false;
try { renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true }); } catch (e) {
  // 3Dが使えない端末: 絵は出せないが、止まらずに 知らせる
  no3D = true;
  renderer = { setPixelRatio() { }, setClearColor() { }, setSize() { }, render() { }, setAnimationLoop(f) { const go = t => { f(t); requestAnimationFrame(go); }; requestAnimationFrame(go); } };
}
let pxr = Math.min(devicePixelRatio || 1, 1.5);
renderer.setPixelRatio(pxr);
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, 1, 0.01, 30);
scene.add(new THREE.HemisphereLight(0xffffff, 0x6a7088, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(0.4, 1, 0.7);
scene.add(sun);
const world = new THREE.Group();   // 机の上の舞台。中は 1 = 1マス、+Z がこちら向き
scene.add(world);

// ───────── ボクセルの形(ar.js と同じ作り) ─────────
const tileTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 32;
  const g = c.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, 32, 32);
  g.fillStyle = 'rgba(0,0,0,.13)'; g.fillRect(0, 0, 32, 2); g.fillRect(0, 0, 2, 32);
  g.fillStyle = 'rgba(0,0,0,.20)'; g.fillRect(0, 30, 32, 2); g.fillRect(30, 0, 2, 32);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
})();
const FACES = [
  { n: [1, 0, 0], v: [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]] },
  { n: [-1, 0, 0], v: [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]] },
  { n: [0, 1, 0], v: [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]] },
  { n: [0, -1, 0], v: [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]] },
  { n: [0, 0, 1], v: [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]] },
  { n: [0, 0, -1], v: [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]] },
];
// cells: [[x,y,z,色(省略で白)],...] → 見えている面だけのジオメトリ
function voxGeo(cells, off = [0, 0, 0]) {
  const key = (x, y, z) => x + ',' + y + ',' + z, has = new Set(cells.map(c => key(c[0], c[1], c[2])));
  const V = [], N = [], U = [], C = [], I = [];
  for (const [x, y, z, col] of cells) {
    const cc = col || [1, 1, 1];
    for (const f of FACES) {
      if (has.has(key(x + f.n[0], y + f.n[1], z + f.n[2]))) continue;
      const b = V.length / 3, shade = f.n[1] > 0 ? 1.06 : f.n[1] < 0 ? 0.7 : 1;
      f.v.forEach((v, i) => {
        V.push(x + v[0] + off[0], y + v[1] + off[1], z + v[2] + off[2]); N.push(...f.n);
        U.push(i === 0 || i === 3 ? 0 : 1, i < 2 ? 0 : 1);
        C.push(cc[0] * shade, cc[1] * shade, cc[2] * shade);
      });
      I.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}
function quadGeo(list, zf) {
  const V = [], C = [], I = [];
  for (const [x, y, col] of list) {
    const b = V.length / 3;
    V.push(x, y, zf, x + 1, y, zf, x + 1, y + 1, zf, x, y + 1, zf);
    for (let i = 0; i < 4; i++) C.push(...col);
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}
const EYE = [0.067, 0.082, 0.165], HI = [1, 1, 1];
const shapeCache = {};
function buildShape(name) {
  if (shapeCache[name]) return shapeCache[name];
  const S = SHAPES[name] || SHAPES.dot, rows = S.rows, H = rows.length, W = Math.max(...rows.map(r => r.length));
  const cx = W / 2, body = [], feetL = [], feetR = [], eyes = [], ft = S.feet;
  rows.forEach((r, y) => {
    const Y = H - 1 - y, d = S.depth[y] || 4, z0 = -Math.floor(d / 2);
    [...r].forEach((ch, x) => {
      if (ch === ' ') return;
      const X = x - cx;
      for (let z = z0; z < z0 + d; z++) (y < H - ft ? body : X < 0 ? feetL : feetR).push([X, Y, z]);
      if (ch === 'E' || ch === 'W') eyes.push([X, Y, ch]);
    });
  });
  const dm = Math.max(...S.depth), fz = dm - Math.floor(dm / 2) + 0.02;
  const lineY = Math.min(...eyes.map(e => e[1])) + 1, eyeX = [...new Set(eyes.map(e => e[0]))];
  return (shapeCache[name] = {
    H, W, ft,
    body: voxGeo(body, [0, -ft, 0]), footL: voxGeo(feetL, [0, -ft, 0]), footR: voxGeo(feetR, [0, -ft, 0]),
    eyes: {
      open: quadGeo(eyes.map(([x, y, ch]) => [x, y - ft, ch === 'W' ? HI : EYE]), fz),
      closed: quadGeo(eyeX.map(x => [x, lineY - ft, EYE]), fz),
      hit: quadGeo(eyeX.flatMap(x => [[x, lineY - ft, EYE], [x, lineY + 2 - ft, EYE]]), fz),
    },
  });
}
// ジョッキ(カンパイの時だけ持つ)
const mugGeo = (() => {
  const cells = [], amber = [0.98, 0.66, 0.12], foam = [1, 0.98, 0.92], glass = [0.86, 0.92, 0.98];
  for (let y = 0; y < 6; y++) for (let x = 0; x < 4; x++) for (let z = 0; z < 4; z++) cells.push([x, y, z, y === 0 ? glass : y >= 5 ? foam : amber]);
  for (const z of [1, 2]) cells.push([4, 2, z, glass], [5, 2, z, glass], [5, 3, z, glass], [5, 4, z, glass], [4, 4, z, glass]);
  cells.push([1, 6, 1, foam], [2, 6, 2, foam], [1, 6, 2, foam]);
  return voxGeo(cells, [-2, 0, -2]);
})();
const mugMat = new THREE.MeshLambertMaterial({ map: tileTex, vertexColors: true });
const shadowTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 2, 32, 32, 31);
  r.addColorStop(0, 'rgba(0,0,0,.55)'); r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
})();
const shadowGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false });
const eyeMat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
const GOLD_CSS = '#ffd447';

// ───────── ドット1ぴき ─────────
const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
class Dot {
  constructor(def, i) {
    this.def = def; this.i = i;
    const sh = this.sh = buildShape(def.shape || 'dot');
    this.mat = new THREE.MeshLambertMaterial({ color: new THREE.Color(def.css), map: tileTex, vertexColors: true });
    this.root = new THREE.Group(); this.bob = new THREE.Group(); this.root.add(this.bob);
    this.upper = new THREE.Group(); this.upper.position.y = sh.ft;
    this.legs = new THREE.Group(); this.legs.position.y = sh.ft;
    this.footL = new THREE.Mesh(sh.footL, this.mat); this.footR = new THREE.Mesh(sh.footR, this.mat);
    this.upper.add(new THREE.Mesh(sh.body, this.mat));
    this.eyes = {}; for (const k in sh.eyes) this.upper.add(this.eyes[k] = new THREE.Mesh(sh.eyes[k], eyeMat));
    this.mug = new THREE.Mesh(mugGeo, mugMat); this.upper.add(this.mug);
    this.legs.add(this.footL, this.footR);
    this.bob.add(this.upper, this.legs);
    this.shadow = new THREE.Mesh(shadowGeo, shadowMat); this.shadow.position.y = 0.05; this.root.add(this.shadow);
    this.p = 0; this.t = rnd(0, 9); this.say = ''; this.sayT = 0;
    world.add(this.root);
    this.clear();
  }
  clear() {
    this.state = 'off'; this.st = 0; this.hop = 0; this.hopV = 0; this.speed = 0; this.blink = rnd(1, 4); this.target = null; this.rest = 0;
    this.grow = 1; this.sway = 0; this.turn = 0; this.lift = 0; this.gold = false; this.paint();
    this.setEyes('open'); this.mug.visible = false; this.root.visible = false; this.say = ''; this.bob.rotation.set(0, 0, 0);
  }
  paint() { this.mat.color.set(this.def.css); }   // にじ色の間は animate で 色が めぐる(ひかりの黄色と まちがえないように)
  get css() { return this.gold ? GOLD_CSS : this.def.css; }
  get pos() { return this.root.position; }
  setEyes(m) { this.eye = m; for (const k in this.eyes) this.eyes[k].visible = k === m; }
  show(x, z) { this.root.visible = true; this.pos.set(x, 0, z); this.root.rotation.y = 0; this.grow = 0; }
  jump(v = 16) { if (this.hop <= 0.001) this.hopV = v; }
  talk(t, sec = 2) { this.say = t; this.sayT = sec; }
  face(a, dt, k = 7) { this.root.rotation.y += angDiff(this.root.rotation.y, a) * Math.min(1, dt * k); }
  walkTo(x, z, spd, dt) {
    const dx = x - this.pos.x, dz = z - this.pos.z, L = Math.hypot(dx, dz);
    if (L < 0.6) return true;
    this.face(Math.atan2(dx, dz), dt, 10);
    const s = Math.min(spd * dt, L); this.pos.x += dx / L * s; this.pos.z += dz / L * s; this.speed = spd;
    return false;
  }
  center(out) { out.set(0, this.sh.H * 0.5 + this.hop, 0); return this.root.localToWorld(out); }
  animate(dt) {
    this.t += dt; this.st += dt;
    if (this.gold) this.mat.color.setHSL((this.t * 1.6) % 1, 0.95, 0.6);
    if (this.speed > 0.2) this.p += dt * (5 + this.speed * 0.5); else this.p = lerp(this.p, Math.round(this.p / Math.PI) * Math.PI, Math.min(1, dt * 8));
    const s = Math.sin(this.p), mov = clamp(this.speed / 6, 0, 1);
    this.footL.position.set(0, Math.max(0, s) * 1.1 * mov, s * 1.6 * mov);
    this.footR.position.set(0, Math.max(0, -s) * 1.1 * mov, -s * 1.6 * mov);
    this.speed = 0;
    if (this.hopV || this.hop > 0) { this.hopV -= 70 * dt; this.hop += this.hopV * dt; if (this.hop <= 0) { this.hop = 0; this.hopV = 0; } }
    this.grow = Math.min(1, this.grow + dt * 3.5);
    const g = this.state === 'hit' ? clamp(1 - (this.st - 0.2) / 0.3, 0.001, 1) : Math.max(0.001, 1 - Math.pow(1 - this.grow, 3));
    this.bob.scale.setScalar(g);
    this.bob.position.y = this.hop; this.bob.rotation.y = this.turn;
    this.upper.rotation.z = s * 0.06 * mov + this.sway;
    this.mug.position.set(this.sh.W / 2 + 2.2, 2 + this.lift * 6, 1); this.mug.rotation.z = -0.35 * this.lift;
    const k = clamp(1 - this.hop / 30, 0.2, 1) * g; this.shadow.scale.set(this.sh.W * 1.25 * k, 1, this.sh.W * 0.9 * k);
    if (this.eye !== 'hit') { this.blink -= dt; if (this.blink < 0) { if (this.eye !== 'closed') this.setEyes('closed'); if (this.blink < -0.13) { this.setEyes('open'); this.blink = rnd(1.8, 5); } } }
    if (this.sayT > 0) { this.sayT -= dt; if (this.sayT <= 0) this.say = ''; }
  }
}
const dots = DOTS.map((d, i) => new Dot(d, i));
const host = dots[0];   // コップの横で待っている子

// ───────── 光の粒 ─────────
const HC = 26;
const light = new Light(world, { n: 2600, hc: HC });
const shapes = makeShapes(HC, SHAPES.dot);
// 踊る6ぴきの 頭の上に、画面の幅に おさまる大きさで 出す
const LK = 0.7, LY = 10;
light.group.scale.setScalar(LK); light.group.position.y = LY;
light.group.visible = false;
const PALS = [['#f6b65c', '#ffe2a8', '#ffffff'], DOTS.map(d => d.css), ['#74d3f7', '#d9f4ff', '#ffffff'], ['#ff70c0', '#ffd6e8', '#ffffff']];
// 1点に集めて はじけさせる
function firework(x, y, z, power, pal) {
  x /= LK; y = (y - LY) / LK; z /= LK;
  const A = light.pos;
  for (let i = 0; i < light.N; i++) { A[i * 3] = x + rnd(-0.2, 0.2); A[i * 3 + 1] = y + rnd(-0.2, 0.2); A[i * 3 + 2] = z + rnd(-0.2, 0.2); }
  light.group.visible = true; light.burst(power, pal, true);
}
// 当たった時の 四角い粒
const bits = [], bitGeo = new THREE.BoxGeometry(1, 1, 1), bitMats = {};
function burstBits(at, css, n) {
  const mat = bitMats[css] = bitMats[css] || new THREE.MeshBasicMaterial({ color: new THREE.Color(css) });
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(bitGeo, mat); m.position.copy(at); m.scale.setScalar(rnd(0.6, 1.5));
    m.userData = { v: new THREE.Vector3(rnd(-18, 18), rnd(8, 28), rnd(-18, 18)), t: 0 };
    world.add(m); bits.push(m);
  }
}
function tickBits(dt) {
  for (let i = bits.length - 1; i >= 0; i--) {
    const m = bits[i], u = m.userData; u.t += dt; u.v.y -= 50 * dt; m.position.addScaledVector(u.v, dt); m.scale.multiplyScalar(1 - dt * 1.2);
    if (m.position.y < 0.2 || u.t > 1.3) { world.remove(m); bits.splice(i, 1); }
  }
}

// ───────── 音(その場で作る。ファイルなし) ─────────
let AC = null, master = null, recDest = null;
const muted = () => $('mute').getAttribute('aria-pressed') === 'true';
function audioOn() {
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)(); AC.resume();
    if (!master) { master = AC.createGain(); master.gain.value = muted() ? 0 : 1; master.connect(AC.destination); }
  } catch (e) { }
}
function noise(t0, dur, vol = 0.2, f = 900, type = 'lowpass') {
  const n = Math.floor(AC.sampleRate * dur), b = AC.createBuffer(1, n, AC.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2);
  const s = AC.createBufferSource(), g = AC.createGain(), fl = AC.createBiquadFilter(); fl.type = type; fl.frequency.value = f;
  s.buffer = b; g.gain.value = vol; s.connect(fl); fl.connect(g); g.connect(master); s.start(t0);
}
function tone(f, t0, dur, type = 'square', vol = 0.07, f2) {
  const o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.setValueAtTime(f, t0);
  if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + dur);
  g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g); g.connect(master); o.start(t0); o.stop(t0 + dur + 0.02);
}
function sfx(k, n = 0) {
  if (!AC || !master) return;
  const t = AC.currentTime;
  if (k === 'clink') { [2093, 2637, 3136, 2349].forEach((f, j) => tone(f, t + j * 0.012, 0.7, 'sine', 0.07)); noise(t, 0.9, 0.25, 700); }
  if (k === 'boom') { noise(t, 0.9, 0.16, 700); for (let j = 0; j < 6; j++) tone(rnd(1800, 4200), t + 0.1 + j * 0.06, 0.35, 'sine', 0.015); }
  if (k === 'pop') tone(420 + n * 50, t, 0.12, 'square', 0.035, 800 + n * 50);
  if (k === 'hit') { const c = Math.min(n, 10) * 45; tone(520 + c, t, 0.09, 'square', 0.06, 1040 + c); noise(t, 0.15, 0.16, 2200); }
  if (k === 'gold') [784, 988, 1175, 1568].forEach((f, j) => tone(f, t + j * 0.06, 0.28, 'square', 0.045));
  if (k === 'miss') tone(200, t, 0.1, 'triangle', 0.05, 140);
  if (k === 'tick') tone(880, t, 0.12, 'square', 0.05);
  if (k === 'go') [523, 784, 1047].forEach((f, j) => tone(f, t + j * 0.08, 0.35, 'square', 0.05));
  if (k === 'end') [1047, 784, 523].forEach((f, j) => tone(f, t + j * 0.12, 0.3, 'square', 0.05));
  if (k === 'fanfare') [523, 659, 784, 1047, 1319].forEach((f, j) => tone(f, t + j * 0.11, 0.32, 'square', 0.045));
  if (k === 'stamp') { tone(120, t, 0.16, 'square', 0.14, 60); noise(t, 0.1, 0.25, 1400); }
  if (k === 'shutter') { noise(t, 0.08, 0.25, 3000); noise(t + 0.09, 0.06, 0.2, 2400); }
}
// 踊りの曲: 4つ打ち＋ベース＋メロディ(オリジナル)
function danceTune() {
  if (!AC || !master) return;
  const t0 = AC.currentTime + 0.05, b = BEAT, hz = n => 440 * Math.pow(2, (n - 69) / 12);
  const roots = [48, 53, 55, 48], tune = [72, 0, 76, 79, 0, 79, 81, 79, 77, 0, 81, 84, 0, 81, 79, 77, 79, 0, 83, 86, 0, 83, 79, 83, 84, 0, 79, 76, 72, 0, 84, 0];
  for (let i = 0; i < BEATS; i++) {
    const t = t0 + i * b, r = roots[Math.floor(i / 4) % 4];
    tone(130, t, 0.16, 'sine', 0.28, 45);
    noise(t + b / 2, 0.05, 0.09, 7000, 'highpass');
    if (i % 2) noise(t, 0.12, 0.13, 1800, 'highpass');
    tone(hz(r - 12), t, b * 0.4, 'triangle', 0.13); tone(hz(r), t + b / 2, b * 0.4, 'triangle', 0.11);
  }
  tune.forEach((n, i) => { if (n) tone(hz(n), t0 + i * b / 2, b * 0.45, 'square', 0.04); });
}
const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) { } };

// ───────── カメラ映像 ─────────
const video = $('cam');
let camOn = false;
async function startCamera() {
  try {
    const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
    video.srcObject = s; await video.play(); camOn = true; document.body.classList.add('cam');
  } catch (e) { camOn = false; }
}

// ───────── 傾き(カメラの向き)と ゆれ(カンパイ) ─────────
let ori = null, oriOK = false, fixedView = false;   // fixedView: 傾きが来なかったので 見本の向きに決めた
const zee = new THREE.Vector3(0, 0, 1), q1 = new THREE.Quaternion(-Math.sqrt(0.5), 0, 0, Math.sqrt(0.5)), eul = new THREE.Euler(), q0 = new THREE.Quaternion();
function onOri(e) { if (fixedView || (e.alpha == null && e.beta == null)) return; ori = e; oriOK = true; }
const grav = { x: 0, y: 0, z: 0, n: 0 };
function onMotion(e) {
  const a = e.acceleration; let m = 0;
  if (a && a.x != null) m = Math.hypot(a.x, a.y, a.z);
  else {  // 重力ぬきの値が出ない機種: ゆっくりした成分(重力)を引いて ゆれだけにする
    const g = e.accelerationIncludingGravity; if (!g || g.x == null) return;
    for (const k of ['x', 'y', 'z']) grav[k] = grav.n ? grav[k] * 0.9 + g[k] * 0.1 : g[k];
    if (++grav.n < 20) return;
    m = Math.hypot(g.x - grav.x, g.y - grav.y, g.z - grav.z);
  }
  if (phase === 'wait' && phaseT > 1.2 && m > SHAKE) kanpai();
}
// iPhoneは、ボタンを押した その場で頼まないと断られる。2つとも 待たずに続けて頼む
async function startSensors() {
  const ask = E => E && typeof E.requestPermission === 'function' ? E.requestPermission().catch(() => 'denied') : Promise.resolve('granted');
  const a = ask(window.DeviceOrientationEvent), b = ask(window.DeviceMotionEvent);
  if (await a === 'granted') addEventListener('deviceorientation', onOri, true);
  if (await b === 'granted') addEventListener('devicemotion', onMotion, true);
}
function screenAngle() { return ((screen.orientation && screen.orientation.angle) || window.orientation || 0) * Math.PI / 180; }
function applyOrientation() {
  const r = Math.PI / 180;
  eul.set((ori.beta || 0) * r, (ori.alpha || 0) * r, -(ori.gamma || 0) * r, 'YXZ');
  camera.quaternion.setFromEuler(eul).multiply(q1).multiply(q0.setFromAxisAngle(zee, -screenAngle()));
}
// 見ている先の机に、舞台を置く。戻り値 false = 机のほうを向いていない
function aimStage() {
  camera.updateMatrixWorld(); camera.getWorldDirection(tmp);
  const yaw = Math.atan2(tmp.x, tmp.z), ok = tmp.y < -0.25;
  const d = ok ? clamp(P().h / -tmp.y * Math.hypot(tmp.x, tmp.z), P().near, P().far) : P().def;
  world.position.set(Math.sin(yaw) * d, 0, Math.cos(yaw) * d);
  world.rotation.y = yaw + Math.PI; world.scale.setScalar(P().vox);
  return ok;
}
// 傾きがない時: 机の手前から 見下ろす 決まった向き
function demoCamera() {
  world.position.set(0, 0, 0); world.rotation.y = 0; world.scale.setScalar(P().vox);
  camera.position.set(0, P().h, P().def); camera.lookAt(0, P().vox * 5, 0);
}

// ───────── 画面の上の表示 ─────────
function toScreen(v) { tmp2.copy(v).project(camera); return { x: (tmp2.x * 0.5 + 0.5) * innerWidth, y: (-tmp2.y * 0.5 + 0.5) * innerHeight, front: tmp2.z < 1 }; }
const bubbleEls = dots.map(d => { const e = document.createElement('div'); e.className = 'bubble'; e.style.setProperty('--c', d.def.css); $('bubbles').appendChild(e); return e; });
function drawBubbles() {
  dots.forEach((d, i) => {
    const e = bubbleEls[i]; let s = null;
    if (d.say && d.root.visible) { tmp.set(0, d.sh.H + 2 + d.hop, 0); d.root.localToWorld(tmp); s = toScreen(tmp); }
    const on = !!s && s.front && s.x > -20 && s.x < innerWidth + 20 && s.y > 0 && s.y < innerHeight;
    e.classList.toggle('on', on); if (!on) return;
    if (e.textContent !== d.say) e.textContent = d.say;
    const half = e.offsetWidth / 2 + 6;
    e.style.transform = `translate(${clamp(s.x, half, innerWidth - half)}px,${clamp(s.y, 110, innerHeight)}px) translate(-50%,-100%)`;
  });
}
function float(x, y, text, css) {
  const e = document.createElement('div'); e.className = 'float'; e.textContent = text; e.style.setProperty('--c', css);
  e.style.left = clamp(x, 50, innerWidth - 50) + 'px'; e.style.top = y + 'px'; $('floats').appendChild(e); setTimeout(() => e.remove(), 950);
}
let bigAt = -9e9, toastT = 0;
function bigText(t) { bigAt = performance.now(); const e = $('big'); e.textContent = t; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); }
function toast(t, ms = 3200) { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => e.classList.remove('on'), ms); }
function hint(t) { if ($('hint').textContent !== t) $('hint').textContent = t; }

// ───────── 進み方: place → wait → dance → count → play → end → ticket ─────────
let phase = 'intro', phaseT = 0, started = false;
let left = 0, score = 0, hits = 0, combo = 0, bestCombo = 0, golds = 0, wrongs = 0, goal = null, goalT = 0, goalMax = 1, goalN = 0, lockT = 0, goldT = 0, tier = null, rush = false, lastTick = 99, beatN = -1, rounds = 0;
function go(p) {
  phase = p; phaseT = 0; document.body.dataset.phase = p;
  $('reset').hidden = p !== 'wait' || !oriOK;
  if (p === 'place') {
    dots.forEach(d => d.clear()); light.group.visible = false;
    host.show(0, 0); host.state = 'stand';
    $('act').textContent = 'ここに置く';
  }
  if (p === 'wait') {
    dots.forEach(d => { if (d !== host) d.clear(); });
    if (!host.root.visible) host.show(0, 0);
    host.state = 'stand'; host.mug.visible = true; host.talk(WAIT_LINES[0], 3); host.jump(); nextSay = 4;
    $('act').textContent = 'カンパイ！'; hint(oriOK ? 'コップを持って カンパイ！ スマホを軽くふっても OK' : 'コップを持って カンパイ！');
  }
  if (p === 'dance') { hint('いまの うちに 写真や動画も どうぞ'); beatN = -1; }
  if (p === 'count') { hint('お題の子だけを ねらおう。まちがえると 減点！'); beatN = -1; }
  if (p === 'play') {
    left = GAME.seconds; score = hits = combo = bestCombo = golds = wrongs = goalN = 0; lockT = 0; goldT = GAME.goldEvery; tier = prizeOf(0); rush = false; lastTick = 99; hint('');
    dots.forEach(d => { d.state = 'run'; d.target = null; d.rest = rnd(0, 0.4); });
    nextGoal(); hud();
  }
  $('goal').hidden = p !== 'play';
}
let nextSay = 4;
const homeOf = i => ({ x: (i % 3 - 1) * 17, z: i < 3 ? 5 : -11 });   // 踊る時の並び(前3・後ろ3)
const danceOrder = [1, 0, 2, 3, 4, 5];                               // 待っていた子は 前のまん中
function kanpai() {
  if (phase !== 'wait') return;
  audioOn(); rounds++; go('dance');
  bigText('カンパイ！'); sfx('clink'); danceTune(); buzz([40, 40, 80]);
  firework(0, 16, 0, 1.1, PALS[1]);
  dots.forEach((d, i) => {
    const h = homeOf(danceOrder[i]); d.home = h; d.state = 'dance'; d.mug.visible = true;
    if (d !== host) { d.show(h.x, h.z); d.grow = -0.25 * i; }
  });
  host.talk(pick(KANPAI_LINES), 2.2);
}
// 踊り: 4拍ごとに 振りが変わる
function dance(d, i, t, dt) {
  const beat = t / BEAT, bar = Math.floor(beat / 4), f = beat - Math.floor(beat), up = Math.sin(f * Math.PI);
  if (bar === 0) d.walkTo(d.home.x, d.home.z, 20, dt); else d.pos.set(d.home.x, 0, d.home.z);
  d.speed = 0; d.face(0, dt, 9); d.turn = 0; d.sway = 0; d.hop = 0; d.hopV = 0;
  const side = Math.floor(beat) % 2 ? 1 : -1;
  if (bar === 0) { d.hop = up * 4; d.sway = Math.sin(beat * Math.PI) * 0.22; d.lift = clamp(1 - beat / 3, 0, 1); }              // のりのり
  else if (bar === 1) { d.pos.x = d.home.x + Math.sin(beat * Math.PI / 2) * 5; d.sway = side * up * 0.25; d.hop = up * 2; d.lift = up * 0.5; }  // 横ステップ
  else if (bar === 2) { const k = (danceOrder[i] % 3) / 3, w = (((beat / 2 - k) % 1) + 1) % 1; d.hop = Math.max(0, Math.sin(w * Math.PI * 2)) * 11; d.lift = d.hop / 11; }   // ウェーブ
  else { const k = clamp((beat - 12) / 2, 0, 1); d.turn = (1 - Math.pow(1 - k, 3)) * Math.PI * 4; d.hop = beat < 15 ? up * 3 : up * 12; d.lift = beat < 15 ? 0.2 : 1; }   // くるくる → ジャンプ
}
const multi = n => { const m = GAME.multi.find(x => n >= x[0]); return m ? m[1] : 1; };
const progress = () => clamp(1 - left / GAME.seconds, 0, 1);
function hud() {
  $('time').textContent = Math.ceil(Math.max(0, left)); $('time').classList.toggle('low', phase === 'play' && left <= 10);
  $('score').querySelector('b').textContent = score;
  const m = multi(combo) * (rush ? 2 : 1);
  $('combo').textContent = m > 1 ? `×${m}` + (combo >= 3 ? `　${combo}連続` : '') : ''; $('combo').classList.toggle('on', m > 1);
  // いまの割引と、次の段まで
  const i = SHOP.prizes.indexOf(prizeOf(score)), now = SHOP.prizes[i], up = SHOP.prizes[i - 1];
  $('tierNow').textContent = now[2]; $('tierUp').textContent = up ? `あと${up[0] - score}点で ${up[2]}` : '最高の割引！';
  $('tierBar').style.width = (up ? clamp((score - now[0]) / (up[0] - now[0]), 0, 1) * 100 : 100) + '%';
}
// 点を足す・引く。割引の段が 上がったら 知らせる
function addScore(n) {
  score = Math.max(0, score + n);
  const t = prizeOf(score);
  if (t[0] > tier[0]) { bigText(t[2] + '！'); sfx('fanfare'); }
  tier = t;
}
// 次の お題の子を 決める
function nextGoal() {
  const c = dots.filter(d => d.state === 'run' && d !== goal && !d.gold);
  goal = pick(c.length ? c : dots.filter(d => d.state === 'run')) || null;
  if (!goal) return;
  goalN++; goalT = goalMax = ramp('limit', progress());
  $('goal').style.setProperty('--c', goal.def.css); $('goalName').textContent = goal.def.name;
  $('goal').classList.remove('pop'); void $('goal').offsetWidth; $('goal').classList.add('pop');
  if (goalN <= 2) { goal.talk('わたしだよ！', 1.6); goal.jump(18); }   // はじめの2回だけ 自分から 教えてくれる
}
const randPoint = () => { const a = rnd(0, Math.PI * 2), m = Math.sqrt(Math.random()); return { x: Math.sin(a) * m * AREA.x, z: Math.cos(a) * m * AREA.z }; };
function run(d, dt) {
  const p = progress(); d.dash = Math.max(0, (d.dash || 0) - dt);
  const spd = ramp('speed', p) * (d.gold ? 1.2 : 1) * (d.dash > 0 ? 1.9 : 1);
  if (d.state === 'hit') {
    d.turn += 16 * dt;
    if (d.st > 0.5) { d.state = 'gone'; d.st = 0; d.root.visible = false; }
  } else if (d.state === 'gone') {
    if (d.st > GAME.back) {
      const at = randPoint(); d.gold = false; d.paint();
      d.show(at.x, at.z); d.state = 'run'; d.turn = 0; d.hop = 0; d.hopV = 0; d.setEyes('open'); d.target = null; d.rest = 0.25; sfx('pop', d.i);
    }
  } else {
    d.turn = 0; d.sway = 0;
    if (d.rest > 0) { d.rest -= dt; d.face(0, dt); return; }
    if (!d.target) d.target = randPoint();
    if (Math.random() < dt * lerp(0.1, 1.1, p)) d.target = randPoint();   // 後半は 急に向きを変える
    if (d.walkTo(d.target.x, d.target.z, spd, dt)) {
      d.target = null; d.rest = rnd(0.4, 1) * ramp('rest', p);
      if (Math.random() < 0.4) d.jump(rnd(14, 26));
      if (d !== goal && Math.random() < 0.2 && !dots.some(o => o.say)) d.talk(pick(p > 0.45 ? FAKE_LINES : RUN_LINES), 1.1);
    }
  }
}
// ぶつからないように 少し はなす
function separate(dt) {
  const live = dots.filter(d => d.root.visible && d.state === 'run');
  for (let i = 0; i < live.length; i++) for (let j = i + 1; j < live.length; j++) {
    const a = live[i].pos, b = live[j].pos, dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz);
    if (L > 0.01 && L < 13) { const k = (13 - L) / L * 0.5 * Math.min(1, dt * 6); a.x -= dx * k; a.z -= dz * k; b.x += dx * k; b.z += dz * k; }
  }
  live.forEach(d => { d.pos.x = clamp(d.pos.x, -AREA.x, AREA.x); d.pos.z = clamp(d.pos.z, -AREA.z, AREA.z); });
}
// 指の先のドットを つかまえる。お題の子(とにじ色の子)だけが 点になる
function tapAt(x, y) {
  if (phase !== 'play' || lockT > 0) return null;
  let best = null, bd = Infinity, near = null, nd = Infinity;
  for (const d of dots) {
    if (d.state !== 'run') continue;
    const s = toScreen(d.center(tmp)); if (!s.front) continue;
    tmp.y += d.sh.H * 0.5 * P().vox; const r = Math.max(26, Math.abs(toScreen(tmp).y - s.y) * ramp('reach', progress())), L = Math.hypot(s.x - x, s.y - y);
    if (L < nd) { nd = L; near = d; }
    // 重なっている時は お題の子・にじ色の子を 先に見る
    const k = d === goal || d.gold ? L * 0.7 : L;
    if (L < r && k < bd) { bd = k; best = d; }
  }
  if (!best || (best !== goal && !best.gold)) {
    wrongs++; combo = 0; lockT = GAME.lock; const n = (best ? GAME.wrong : GAME.miss) * (rush ? 2 : 1);
    addScore(-n); sfx('miss'); buzz(120); float(x, y - 24, '−' + n, '#ff5a4a');
    document.body.classList.remove('ouch'); void document.body.offsetWidth; document.body.classList.add('ouch');
    if (best) { best.talk(pick(WRONG_LINES), 0.9); best.jump(14); }
    else if (near && nd < 110) { near.dash = 0.45; near.rest = 0; near.target = randPoint(); near.talk(pick(DODGE_LINES), 0.7); }   // おしい所は ひょいと よける
    hud(); return null;
  }
  const d = best, s = toScreen(d.center(tmp)), rate = multi(combo + 1) * (rush ? 2 : 1);
  hits++; combo++; bestCombo = Math.max(bestCombo, combo);
  const pt = (d.gold ? GAME.goldPoint : GAME.point + Math.round(GAME.quick * clamp(goalT / goalMax, 0, 1))) * rate;
  if (d.gold) golds++;
  sfx(d.gold ? 'gold' : 'hit', combo); buzz(d.gold ? [30, 30, 50] : 25);
  float(s.x, s.y - 30, '+' + pt, d.css);
  d.center(tmp); world.worldToLocal(tmp); burstBits(tmp, d.css, d.gold ? 30 : 18);
  d.state = 'hit'; d.st = 0; d.setEyes('hit'); d.hopV = 26; d.talk(pick(HIT_LINES), 0.5);
  addScore(pt); if (d === goal) nextGoal();
  hud(); return d;
}
function frame(dt) {
  const b = phaseT; phaseT += dt;
  if (phase === 'place') {
    const ok = oriOK ? aimStage() : true;
    hint(ok ? 'コップの 横に 合わせて「ここに置く」' : 'スマホを 机のほうへ 向けてね');
    host.face(0, dt);
  }
  if (phase === 'wait') {
    host.face(0, dt); host.sway = Math.sin(host.t * 2.4) * 0.06; host.lift = 0.5 + Math.sin(host.t * 4) * 0.5;
    nextSay -= dt; if (nextSay < 0) { nextSay = rnd(3.5, 5); host.talk(pick(WAIT_LINES), 2.4); host.jump(); }
  }
  if (phase === 'dance') {
    const t = phaseT; dots.forEach((d, i) => dance(d, i, t, dt));
    const beat = Math.floor(t / BEAT);
    if (beat !== beatN) {
      beatN = beat;
      if (beat === 4) { light.form(shapes.kanpaiText); light.group.visible = true; }
      if (beat === 9) { firework(rnd(-10, 10), 30, -6, 0.9, PALS[2]); sfx('boom'); }
      if (beat === 15) { firework(0, 28, 0, 1.2, PALS[0]); sfx('boom'); }
    }
    if (t >= BEATS * BEAT + 0.5) { dots.forEach(d => { d.mug.visible = false; d.lift = 0; d.turn = 0; d.hop = 0; d.sway = 0; }); go('count'); pick(dots).talk('つかまえて ごらん！', 2); }
  }
  if (phase === 'count') {
    dots.forEach(d => d.face(0, dt));
    for (const n of [0, 1, 2]) if (b < n * 0.8 + 0.6 && phaseT >= n * 0.8 + 0.6) { bigText(String(3 - n)); sfx('tick'); pick(dots).jump(18); }
    if (phaseT >= 3) { bigText('スタート！'); sfx('go'); go('play'); }
  }
  if (phase === 'play') {
    left -= dt; lockT -= dt; dots.forEach(d => run(d, dt)); separate(dt);
    if (!rush && left <= GAME.lastRush) { rush = true; bigText('ラスト 2倍！'); sfx('go'); }
    // お題の子は 時間がたつと 逃げ切って 交代。連続も 切れる
    goalT -= dt; $('goalBar').style.width = clamp(goalT / goalMax, 0, 1) * 100 + '%';
    if (goalT <= 0) { if (goal && goal.state === 'run') goal.talk('にげきった〜', 1); combo = 0; nextGoal(); }
    // ときどき 1ぴきが 少しの間だけ にじ色になる
    goldT -= dt;
    if (goldT <= 0) {
      const g = dots.find(d => d.gold && d.state === 'run');
      if (g) { g.gold = false; g.paint(); goldT = rnd(0.7, 1) * GAME.goldEvery; }
      else { const c = dots.filter(d => d.state === 'run' && d !== goal); if (c.length) { const d = pick(c); d.gold = true; d.talk('+' + GAME.goldPoint + ' チャンス！', GAME.goldStay); d.jump(20); sfx('pop', 6); goldT = GAME.goldStay; } }
    }
    const sec = Math.ceil(left); if (sec <= 5 && sec < lastTick && sec > 0) { lastTick = sec; sfx('tick'); }
    if (left <= 0) { left = 0; go('end'); bigText('そこまで！'); sfx('end'); dots.forEach((d, i) => { if (d.state === 'run') { d.target = null; setTimeout(() => d.jump(18), i * 90); } }); }
    hud();
  }
  if (phase === 'end') {
    dots.forEach(d => { if (d.state === 'hit') run(d, dt); else d.face(0, dt); });
    if (phaseT > 1.9) { go('ticket'); showTicket(); }
  }
  // 舞台が 画面の外に出た時の 道しるべ
  let away = '';
  if (oriOK && (phase === 'wait' || phase === 'dance' || phase === 'count' || phase === 'play')) {
    tmp.set(0, 6, 0); world.localToWorld(tmp); tmp.applyMatrix4(camera.matrixWorldInverse);
    const fx = tmp.x, fy = tmp.y, back = tmp.z > 0; tmp2.copy(tmp).applyMatrix4(camera.projectionMatrix);
    if (back || Math.abs(tmp2.x) > 1.25 || Math.abs(tmp2.y) > 1.1) away = back || Math.abs(fx) > Math.abs(fy) ? (fx < 0 ? '← ドットたちは こっち' : 'ドットたちは こっち →') : fy < 0 ? '↓ ドットたちは こっち' : '↑ ドットたちは こっち';
  }
  $('away').hidden = !away; if (away && $('away').textContent !== away) $('away').textContent = away;
}

// ───────── 景品券(見本) ─────────
let clockT = 0, holdT = 0;
const prizeOf = n => SHOP.prizes.find(p => n >= p[0]);
// 点数と割引の表。はじめの説明と 結果の両方に出す
function prizeTable(el, on = -1) {
  el.textContent = '';
  SHOP.prizes.forEach((p, i) => { const li = document.createElement('li'); li.className = i === on ? 'on' : ''; for (const t of [p[0] ? p[0] + '点〜' : '遊んだら', p[2]]) { const e = document.createElement('span'); e.textContent = t; li.append(e); } el.append(li); });
}
prizeTable($('iTable'));
function showTicket() {
  if (recOn) stopRec();
  const i = SHOP.prizes.indexOf(prizeOf(score)), pr = SHOP.prizes[i], up = SHOP.prizes[i - 1];
  let best = 0; try { best = +localStorage.getItem('dl_ar_bar_best') || 0; if (score > best) localStorage.setItem('dl_ar_bar_best', String(score)); } catch (_) { }
  $('tScore').querySelector('b').textContent = score; $('tBest').textContent = score > best && best ? '　じこベスト 更新！' : best ? '　じこベスト ' + best + '点' : '';
  $('tShop').textContent = SHOP.name; $('tRank').textContent = pr[1]; $('tPrize').textContent = SHOP.item + ' ' + pr[2];
  $('tUp').textContent = up ? `あと${up[0] - score}点で ${up[2]}だった！` : 'いちばん上の 割引です！'; prizeTable($('tTable'), i);
  $('tNote').textContent = `つかまえた ${hits}回　まちがい ${wrongs}回　いちばん長い連続 ${bestCombo}　にじ色 ${golds}回`;
  $('stamp').hidden = true; $('stamp').classList.remove('pop'); $('use').disabled = false; $('useT').textContent = '店員さんが 長押しで「使用ずみ」に';
  const tick = () => { const d = new Date(), z = n => String(n).padStart(2, '0'); $('tClock').textContent = `${d.getFullYear()}/${z(d.getMonth() + 1)}/${z(d.getDate())} ${z(d.getHours())}:${z(d.getMinutes())}:${z(d.getSeconds())}`; };
  tick(); clearInterval(clockT); clockT = setInterval(tick, 500);   // 動く時計: 画面の写しでは 使えないように
  $('ticket').hidden = false; $('ticket').scrollTop = 0; sfx('fanfare');
  if (shots.length) setTimeout(() => { if (phase === 'ticket' && $('result').hidden && shots.length) showResult(...shots.shift()); }, 2500);
}
function holdStart(e) {
  e.preventDefault(); if ($('use').disabled) return; audioOn(); $('use').classList.add('hold'); clearTimeout(holdT);
  holdT = setTimeout(() => { $('use').classList.remove('hold'); $('use').disabled = true; $('useT').textContent = '使用ずみに しました(見本)'; $('stamp').hidden = false; $('stamp').classList.add('pop'); clearInterval(clockT); sfx('stamp'); buzz(60); }, 1000);
}
function holdEnd() { clearTimeout(holdT); $('use').classList.remove('hold'); }
$('use').addEventListener('pointerdown', holdStart);
for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) $('use').addEventListener(ev, holdEnd);
addEventListener('contextmenu', e => { if (e.target.closest && e.target.closest('#use,#gl')) e.preventDefault(); });
$('again').onclick = () => { audioOn(); clearInterval(clockT); $('ticket').hidden = true; dots.forEach(d => d.clear()); light.group.visible = false; go('wait'); };

// ───────── 撮影(ar.js と同じしくみ) ─────────
const cap = document.createElement('canvas'), cg = cap.getContext('2d');
let shotWant = false, recOn = false, rec = null, recChunks = [], recT0 = 0, recTimer = 0, resURL = '';
function capSize() { const k = Math.min(1080 / innerWidth, 2, devicePixelRatio || 1), w = Math.round(innerWidth * k / 2) * 2, h = Math.round(innerHeight * k / 2) * 2; if (cap.width !== w || cap.height !== h) { cap.width = w; cap.height = h; } return k; }
function rrect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function composeFrame() {
  const k = capSize(), W = cap.width, H = cap.height, g = cg;
  if (camOn && video.videoWidth) {
    const vr = video.videoWidth / video.videoHeight, cr = W / H; let sw, sh, sx, sy;
    if (vr > cr) { sh = video.videoHeight; sw = sh * cr; sx = (video.videoWidth - sw) / 2; sy = 0; } else { sw = video.videoWidth; sh = sw / cr; sx = 0; sy = (video.videoHeight - sh) / 2; }
    g.drawImage(video, sx, sy, sw, sh, 0, 0, W, H);
  } else { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#14224a'); gr.addColorStop(0.46, '#070d22'); gr.addColorStop(0.461, '#3a2415'); gr.addColorStop(1, '#1c1009'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
  g.drawImage(canvas, 0, 0, W, H);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const e of bubbleEls) {
    if (!e.classList.contains('on')) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    g.fillStyle = 'rgba(255,255,255,.95)'; rrect(g, r.left * k, r.top * k, r.width * k, r.height * k, 12 * k); g.fill();
    g.strokeStyle = e.style.getPropertyValue('--c'); g.lineWidth = 3 * k; g.stroke();
    g.fillStyle = '#131a33'; g.font = `700 ${15 * k}px "Hiragino Sans","Noto Sans JP",sans-serif`; g.fillText(e.textContent, (r.left + r.width / 2) * k, (r.top + r.height / 2) * k, r.width * k - 8);
  }
  if (performance.now() - bigAt < 1000) { g.font = `400 ${52 * k}px "DotGothic16","Hiragino Sans",sans-serif`; g.fillStyle = '#fff'; g.shadowColor = '#f6b65c'; g.shadowBlur = 24 * k; g.fillText($('big').textContent, W / 2, H * 0.24); g.shadowBlur = 0; }
  g.textAlign = 'right'; g.font = `400 ${13 * k}px "DotGothic16",sans-serif`; g.fillStyle = 'rgba(255,255,255,.75)'; g.fillText('デジログAR  digilog-jp.com', W - 12 * k, H - 16 * k);
  if (shotWant) { shotWant = false; cap.toBlob(b => showResult(b, 'image'), 'image/jpeg', 0.92); }
}
function pickMime() { for (const m of ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm']) { try { if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m; } catch (e) { } } return ''; }
function takePhoto() { audioOn(); shotWant = true; const f = $('flash'); f.classList.remove('on'); void f.offsetWidth; f.classList.add('on'); sfx('shutter'); }
function toggleRec() {
  if (recOn) return stopRec();
  const mime = pickMime();
  if (!mime || !cap.captureStream) return toast('この端末では 動画の撮影が できません。写真か、スマホの画面収録を 使ってね');
  audioOn(); composeFrame();
  const stream = cap.captureStream(30);
  try { recDest = recDest || AC.createMediaStreamDestination(); master.connect(recDest); recDest.stream.getAudioTracks().forEach(t => stream.addTrack(t)); } catch (e) { }
  try { rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 6e6 }); } catch (e) { return toast('動画の撮影を はじめられませんでした'); }
  recChunks = []; rec.ondataavailable = e => { if (e.data && e.data.size) recChunks.push(e.data); };
  rec.onstop = () => { try { master.disconnect(recDest); } catch (e) { } recBlob = new Blob(recChunks, { type: mime.split(';')[0] }); };
  rec.start(500); recOn = true; recT0 = performance.now(); document.body.classList.add('rec');
  recTimer = setInterval(() => { const s = Math.floor((performance.now() - recT0) / 1000); $('recTime').textContent = '● ' + s + '秒'; if (s >= 20) stopRec(); }, 250);
}
let recBlob = null;
function stopRec() { if (!recOn) return; recOn = false; clearInterval(recTimer); document.body.classList.remove('rec'); try { rec.stop(); } catch (e) { } }
const shots = [];   // 踊りや的当ての間に撮ったもの。じゃましないように、券を出したあとに 順に見せる
function showResult(blob, kind) {
  if (!blob || !blob.size) return toast('うまく 撮れませんでした。もう一度 ためしてね');
  if (phase !== 'wait' && phase !== 'place' && phase !== 'ticket' || !$('result').hidden) { shots.push([blob, kind]); return toast('撮れました！ あとで 見られます', 1800); }
  if (resURL) URL.revokeObjectURL(resURL); resURL = URL.createObjectURL(blob);
  const ext = kind === 'image' ? 'jpg' : (blob.type.includes('mp4') ? 'mp4' : 'webm'), name = 'digilog-ar-' + Date.now() + '.' + ext;
  const box = $('resMedia'); box.textContent = '';
  const el = document.createElement(kind === 'image' ? 'img' : 'video'); el.src = resURL;
  if (kind === 'video') { el.controls = true; el.loop = true; el.setAttribute('playsinline', ''); } else el.alt = '撮った写真';
  box.appendChild(el);
  $('resSave').href = resURL; $('resSave').download = name;
  const file = new File([blob], name, { type: blob.type });
  $('resShare').hidden = !(navigator.canShare && navigator.canShare({ files: [file] }));
  $('resShare').onclick = async () => { try { await navigator.share({ files: [file], title: 'デジログAR' }); } catch (e) { } };
  $('resNote').textContent = kind === 'image' ? '写真を長押しして 保存することも できます' : (ext === 'webm' ? 'この形式(webm)は、機種によっては 再生できないことがあります' : '');
  $('result').hidden = false;
}

// ───────── ボタン ─────────
function setPlace(p) {
  place = p; try { localStorage.setItem('dl_ar_place', p); } catch (_) { }
  $('place').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === p ? 'true' : 'false'));
}
async function start(withCam) {
  if (started) return;
  started = true; audioOn();
  $('intro').hidden = true; document.body.classList.add('run'); hint('じゅんび中…');
  if (withCam) {
    const s = startSensors(); await startCamera(); await s;
    if (!camOn) toast('カメラが 使えませんでした。SafariやChromeで 開くと 使えることがあります', 6000);
  }
  if (no3D) toast('この端末では 3Dの絵が 出せませんでした。別のブラウザで ためしてね', 8000);
  const t0 = performance.now(), ready = () => {   // 傾きの最初の値が とどくのを 少し待つ
    if (oriOK) return go('place');
    if (withCam && performance.now() - t0 < 1500) return setTimeout(ready, 100);
    fixedView = true; document.body.classList.add('demo'); go('place'); go('wait');
    if (withCam && camOn) toast('傾きセンサーが使えないので、決まった場所に 出しています', 5000);
  };
  setTimeout(ready, 50);
}
$('go').onclick = () => start(true);
$('demo').onclick = () => start(false);
$('act').onclick = () => { audioOn(); if (phase === 'place') { if (oriOK) aimStage(); sfx('pop', 3); go('wait'); } else kanpai(); };
$('reset').onclick = () => go('place');
$('place').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setPlace(b.dataset.p); if (started && oriOK) go('place'); toast(place === 'desk' ? '机の上の 大きさに しました' : '床の上の 大きさに しました'); });
$('mute').onclick = () => { const m = $('mute'); m.setAttribute('aria-pressed', muted() ? 'false' : 'true'); if (master) master.gain.value = muted() ? 0 : 1; };
$('photo').onclick = takePhoto; $('recBtn').onclick = toggleRec;
$('resClose').onclick = () => { $('result').hidden = true; $('resMedia').textContent = ''; if (shots.length) showResult(...shots.shift()); };
canvas.addEventListener('pointerdown', e => {
  if (!started) return; audioOn();
  if (phase === 'play') tapAt(e.clientX, e.clientY);
  else if (phase === 'wait') { host.jump(); host.talk(host.def.say, 1.6); nextSay = 3; }
});
setPlace(place);

// ───────── 毎フレーム ─────────
function onResize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.fov = w < h ? 62 : 46; camera.updateProjectionMatrix();
}
addEventListener('resize', onResize); onResize();
let last = performance.now(), slowT = 0, level = 0;
renderer.setAnimationLoop(now => {
  const raw = (now - last) / 1000, dt = clamp(raw, 0, 0.05); last = now;
  // 重い端末では 自動で 画質を下げる
  if (started && level < 3) { slowT = raw > 0.04 ? slowT + raw : Math.max(0, slowT - raw * 0.5); if (slowT > 1.5) { slowT = 0; level++; if (level === 2) light.halo.visible = false; else { pxr = level === 1 ? 1 : 0.75; renderer.setPixelRatio(pxr); onResize(); } } }
  if (oriOK) { camera.position.set(0, P().h, 0); applyOrientation(); } else demoCamera();
  camera.updateMatrixWorld();
  // 撮ったものを見ている間は 止めておく
  const paused = !$('result').hidden;
  if (started && phase !== 'intro' && !paused) frame(dt);
  if (!paused) { dots.forEach(d => { if (d.root.visible || d.state === 'gone') d.animate(dt); }); tickBits(dt); }
  if (light.group.visible) {
    light.setSize(P().vox * 1.25);
    camera.updateMatrixWorld(); camera.getWorldPosition(tmp); world.worldToLocal(tmp);
    light.tick(dt, Math.atan2(tmp.x, tmp.z));
    if (light.mode === 'burst' && light.st > 3.2) light.group.visible = false;
  }
  light.motes.visible = phase === 'dance';
  renderer.render(scene, camera);
  if (shotWant || recOn) composeFrame();
  if (recBlob) { const b = recBlob; recBlob = null; showResult(b, 'video'); }
  if (started) drawBubbles();
});
// 確認用(画面なしのテストで使う)
window.__bar = { get state() { return { phase, phaseT, left, score, hits, combo, oriOK, camOn, place, rounds }; }, dots, camera, world, light, toScreen, tapAt, kanpai, prizeOf, get goal() { return goal; } };
