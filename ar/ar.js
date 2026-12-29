// デジログAR 本体。アプリなしで、スマホのブラウザのカメラにドット絵キャラを立たせる。
//  ・どのスマホでも: カメラ映像の上に、スマホの傾きに合わせてキャラを床/机に置く(傾きセンサー)
//  ・Android の Chrome: WebXR で本物の床を見つけて、ぴったり置く(歩いて回り込める)
// 外部への通信はなし。three.js はこのサイトに置いた r171 を使う。
import * as THREE from './vendor/three.module.min.js';
import { DOTS, SHAPES, SCENES, TIPSY_LINES, KANPAI_LINES, ODAI, ODAI_FOOT } from './data.js';
import { Light, makeShapes } from './light.js';

const $ = id => document.getElementById(id);
const q = new URLSearchParams(location.search);
const SCENE = SCENES.find(s => s.id === q.get('s')) || SCENES[0];
const rnd = (a, b) => a + Math.random() * (b - a);
const pick = a => a[Math.floor(Math.random() * a.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; return d; };

document.title = SCENE.title + '｜デジログAR';
$('sTitle').textContent = SCENE.title;
$('iTitle').textContent = SCENE.title;
$('sLead').textContent = SCENE.lead;
$('hint').textContent = SCENE.hint;
document.body.dataset.scene = SCENE.id;

// ───────── 置き方(机 / 床) ─────────
// h: スマホの高さ(m)  vox: 1マスの大きさ(m)  R: 歩き回る広さ(マス)
const PLACES = {
  desk:  { h: 0.42, vox: 0.009, R: 26, near: 0.3, far: 0.9, def: 0.55 },
  floor: { h: 1.25, vox: 0.019,  R: 30, near: 0.7,  far: 2.6, def: 1.4 },
};
let place = PLACES[localStorage.getItem('dl_ar_place')] ? localStorage.getItem('dl_ar_place') : 'desk';

// ───────── three.js の準備 ─────────
const canvas = $('gl');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: false });
let pxr = Math.min(devicePixelRatio || 1, 1.5);
renderer.setPixelRatio(pxr);
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, 1, 0.01, 30);
camera.position.set(0, PLACES[place].h, 0);
scene.add(new THREE.HemisphereLight(0xffffff, 0x6a7088, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(0.4, 1, 0.7);
scene.add(sun);

const stage = new THREE.Group();   // キャラたちの舞台。床/机の上に置く
scene.add(stage);
const world = new THREE.Group();   // 舞台の中。1 = 1マス
stage.add(world);

// ───────── ボクセルの形を作る ─────────
// 面ごとに、ふちを少し暗くした小さな絵を貼って、ブロックの「マス目」を見せる
const tileTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 32;
  const g = c.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, 32, 32);
  g.fillStyle = 'rgba(0,0,0,.13)'; g.fillRect(0, 0, 32, 2); g.fillRect(0, 0, 2, 32);
  g.fillStyle = 'rgba(0,0,0,.20)'; g.fillRect(0, 30, 32, 2); g.fillRect(30, 0, 2, 32);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true;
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
// cells: [[x,y,z,色(配列, 省略で白)],...]  → 見えている面だけのジオメトリ
function voxGeo(cells, off = [0, 0, 0]) {
  const key = (x, y, z) => x + ',' + y + ',' + z, has = new Set(cells.map(c => key(c[0], c[1], c[2])));
  const P = [], N = [], U = [], C = [], I = [];
  for (const [x, y, z, col] of cells) {
    const cc = col || [1, 1, 1];
    for (const f of FACES) {
      if (has.has(key(x + f.n[0], y + f.n[1], z + f.n[2]))) continue;
      const b = P.length / 3;
      f.v.forEach((v, i) => {
        P.push(x + v[0] + off[0], y + v[1] + off[1], z + v[2] + off[2]); N.push(...f.n);
        U.push(i === 0 || i === 3 ? 0 : 1, i < 2 ? 0 : 1);
        const shade = f.n[1] > 0 ? 1.06 : f.n[1] < 0 ? 0.7 : 1;
        C.push(cc[0] * shade, cc[1] * shade, cc[2] * shade);
      });
      I.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}
// 前の面に貼る小さな四角(目・ほっぺ)
function quadGeo(list, zf) {
  const P = [], C = [], I = [];
  for (const [x, y, col] of list) {
    const b = P.length / 3;
    P.push(x, y, zf, x + 1, y, zf, x + 1, y + 1, zf, x, y + 1, zf);
    for (let i = 0; i < 4; i++) C.push(...col);
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}

const EYE = [0.067, 0.082, 0.165], HI = [1, 1, 1], CHEEK = [1, 0.45, 0.55];
// 形ごとに、体・足・目(ふつう/まばたき/ほろ酔い) を作っておく
const shapeCache = {};
function buildShape(name) {
  if (shapeCache[name]) return shapeCache[name];
  const S = SHAPES[name], rows = S.rows, H = rows.length, W = Math.max(...rows.map(r => r.length));
  const cx = W / 2, body = [], feetL = [], feetR = [], eyes = [];
  let zFront = 0;
  rows.forEach((r, y) => {
    const Y = H - 1 - y, d = S.depth[y] || 4, z0 = -Math.floor(d / 2);
    zFront = Math.max(zFront, z0 + d);
    [...r].forEach((ch, x) => {
      if (ch === ' ') return;
      const X = x - cx;
      for (let z = z0; z < z0 + d; z++) {
        if (y >= H - S.feet) (X < 0 ? feetL : feetR).push([X, Y, z]);
        else body.push([X, Y, z]);
      }
      if (ch === 'E' || ch === 'W') eyes.push([X, Y, ch]);
    });
  });
  const fz = Math.max(...S.depth) - Math.floor(Math.max(...S.depth) / 2) + 0.02;
  const open = eyes.map(([x, y, ch]) => [x, y, ch === 'W' ? HI : EYE]);
  // まばたき・ほろ酔いの目: 目の段の下から2つめの行だけ黒い線にする
  const ys = eyes.map(e => e[1]), lineY = Math.min(...ys) + 1;
  const eyeX = [...new Set(eyes.map(e => e[0]))];
  const closed = eyeX.map(x => [x, lineY, EYE]);
  const tipsy = eyeX.map(x => [x, lineY + 1, EYE]);
  const minEx = Math.min(...eyeX), maxEx = Math.max(...eyeX);
  const cheeks = [[minEx - 1, Math.min(...ys) - 1, CHEEK], [minEx - 2, Math.min(...ys) - 1, CHEEK], [maxEx + 1, Math.min(...ys) - 1, CHEEK], [maxEx + 2, Math.min(...ys) - 1, CHEEK]];
  // 足は、つけねを回転の中心にする
  const footTop = S.feet;
  const out = {
    H, W, fz,
    body: voxGeo(body, [0, -footTop, 0]),
    footL: voxGeo(feetL.map(([x, y, z]) => [x, y, z]), [0, -footTop, 0]),
    footR: voxGeo(feetR.map(([x, y, z]) => [x, y, z]), [0, -footTop, 0]),
    eyeOpen: quadGeo(open.map(([x, y, c]) => [x, y - footTop, c]), fz),
    eyeClosed: quadGeo(closed.map(([x, y, c]) => [x, y - footTop, c]), fz),
    eyeTipsy: quadGeo([...tipsy, ...cheeks].map(([x, y, c]) => [x, y - footTop, c]), fz),
    footTop,
  };
  return (shapeCache[name] = out);
}

// ジョッキ(ビール色＋泡)。手の代わりに体の横に持つ
const mugGeo = (() => {
  const cells = [], amber = [0.98, 0.66, 0.12], foam = [1, 0.98, 0.92], glass = [0.86, 0.92, 0.98];
  for (let y = 0; y < 6; y++) for (let x = 0; x < 4; x++) for (let z = 0; z < 4; z++) {
    if (y === 0) cells.push([x, y, z, glass]);
    else if (y >= 5) cells.push([x, y, z, foam]);
    else cells.push([x, y, z, amber]);
  }
  cells.push([4, 2, 1, glass], [4, 2, 2, glass], [5, 2, 1, glass], [5, 3, 1, glass], [5, 4, 1, glass], [4, 4, 1, glass], [5, 2, 2, glass], [5, 3, 2, glass], [5, 4, 2, glass], [4, 4, 2, glass]);
  cells.push([1, 6, 1, foam], [2, 6, 2, foam], [1, 6, 2, foam]);
  return voxGeo(cells, [-2, 0, -2]);
})();

// 影(ぼかした丸)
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

// ───────── キャラ1ぴき ─────────
class Dot {
  constructor(def, i) {
    this.def = def; this.i = i;
    const sh = buildShape(def.shape || 'dot');
    this.sh = sh;
    const mat = new THREE.MeshLambertMaterial({ color: new THREE.Color(def.css), map: tileTex, vertexColors: true });
    this.root = new THREE.Group();       // 位置と向き
    this.bob = new THREE.Group();        // はねる・ゆれる
    this.root.add(this.bob);
    this.body = new THREE.Mesh(sh.body, mat);
    this.footL = new THREE.Mesh(sh.footL, mat);
    this.footR = new THREE.Mesh(sh.footR, mat);
    this.eyes = { open: new THREE.Mesh(sh.eyeOpen, eyeMat), closed: new THREE.Mesh(sh.eyeClosed, eyeMat), tipsy: new THREE.Mesh(sh.eyeTipsy, eyeMat) };
    this.upper = new THREE.Group(); this.upper.position.y = sh.footTop;
    this.upper.add(this.body, this.eyes.open, this.eyes.closed, this.eyes.tipsy);
    this.legs = new THREE.Group(); this.legs.position.y = sh.footTop;
    this.legs.add(this.footL, this.footR);
    this.bob.add(this.upper, this.legs);
    this.shadow = new THREE.Mesh(shadowGeo, shadowMat);
    this.shadow.scale.set(sh.W * 1.25, 1, sh.W * 0.9);
    this.shadow.position.y = 0.05;
    this.root.add(this.shadow);
    this.body.userData.dot = this; this.footL.userData.dot = this; this.footR.userData.dot = this;
    this.mug = null;
    this.eyeMode = 'open';
    this.setEyes('open');
    this.p = 0; this.t = rnd(0, 10); this.blink = rnd(1, 4);
    this.state = 'idle'; this.timer = rnd(0.2, 2); this.target = null; this.speed = 0;
    this.hop = 0; this.hopV = 0; this.spin = 0; this.sway = 0; this.lean = 0; this.say = null; this.sayT = 0;
    world.add(this.root);
  }
  setEyes(m) { this.eyeMode = m; for (const k in this.eyes) this.eyes[k].visible = k === m; }
  holdMug(on) {
    if (on && !this.mug) {
      this.mug = new THREE.Mesh(mugGeo, new THREE.MeshLambertMaterial({ map: tileTex, vertexColors: true }));
      this.mug.position.set(this.sh.W / 2 + 2.2, 2, 1);
      this.upper.add(this.mug);
    } else if (!on && this.mug) { this.upper.remove(this.mug); this.mug = null; }
  }
  get pos() { return this.root.position; }
  jump(v = 9) { if (this.hop <= 0.001) { this.hopV = v; sfx('hop', this.i); } }
  talk(text, sec = 3.2) { this.say = text; this.sayT = sec; }
  // 歩く: 目的地に向かって向きを変えながら進む
  walkTo(dt, spd, wobble = 0) {
    const d = new THREE.Vector2(this.target.x - this.pos.x, this.target.z - this.pos.z), L = d.length();
    if (L < 1) return true;
    const want = Math.atan2(d.x, d.y) + wobble;
    this.root.rotation.y += angDiff(this.root.rotation.y, want) * Math.min(1, dt * 5);
    const f = Math.min(1, Math.abs(angDiff(this.root.rotation.y, want)) < 0.8 ? 1 : 0.25);
    this.pos.x += Math.sin(this.root.rotation.y) * spd * f * dt;
    this.pos.z += Math.cos(this.root.rotation.y) * spd * f * dt;
    this.speed = spd * f;
    return false;
  }
  face(x, z, dt) { const want = Math.atan2(x - this.pos.x, z - this.pos.z); this.root.rotation.y += angDiff(this.root.rotation.y, want) * Math.min(1, dt * 6); }
  animate(dt) {
    this.t += dt;
    // 足ぶみ
    if (this.speed > 0.2) this.p += dt * (4 + this.speed * 0.55);
    else this.p = lerp(this.p, Math.round(this.p / Math.PI) * Math.PI, Math.min(1, dt * 8));
    const s = Math.sin(this.p), mov = clamp(this.speed / 6, 0, 1);
    this.footL.position.set(0, Math.max(0, s) * 1.1 * mov, s * 1.6 * mov);
    this.footR.position.set(0, Math.max(0, -s) * 1.1 * mov, -s * 1.6 * mov);
    this.upper.position.y = this.sh.footTop + Math.abs(Math.cos(this.p)) * 0.7 * mov;
    this.upper.rotation.z = s * 0.06 * mov + this.sway;
    this.upper.rotation.x = this.lean + 0.07 * mov;
    // ジャンプ
    if (this.hopV || this.hop > 0) { this.hopV -= 40 * dt; this.hop += this.hopV * dt; if (this.hop <= 0) { this.hop = 0; this.hopV = 0; } }
    const sq = this.hopV > 0 ? 1 + clamp(this.hopV / 60, 0, 0.15) : 1;
    this.bob.position.y = this.hop;
    this.bob.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    this.shadow.material.opacity = 1;
    this.shadow.scale.set(this.sh.W * 1.25 * (1 - this.hop / 30), 1, this.sh.W * 0.9 * (1 - this.hop / 30));
    // まばたき
    if (this.eyeMode !== 'tipsy') {
      this.blink -= dt;
      if (this.blink < 0) { this.setEyes('closed'); if (this.blink < -0.13) { this.setEyes('open'); this.blink = rnd(1.8, 5); } }
    }
    if (this.spin > 0) { this.spin = Math.max(0, this.spin - dt * 1.6); this.bob.rotation.y = (1 - this.spin) * Math.PI * 2; } else this.bob.rotation.y = 0;
    if (this.sayT > 0) { this.sayT -= dt; if (this.sayT <= 0) this.say = null; }
    this.speed *= 0.0;
  }
}

const dots = DOTS.map((d, i) => new Dot(d, i));
// 最初はばらばらに置く
dots.forEach((d, i) => { const a = i / dots.length * Math.PI * 2; d.pos.set(Math.sin(a) * 10, 0, Math.cos(a) * 10); d.root.rotation.y = a + Math.PI; });

// ───────── シーンごとの動き ─────────
const R = () => PLACES[place].R;
const randPoint = (r = R()) => { const a = rnd(0, Math.PI * 2), m = Math.sqrt(Math.random()) * r; return new THREE.Vector3(Math.sin(a) * m, 0, Math.cos(a) * m); };
function separate(dt) {
  for (let i = 0; i < dots.length; i++) for (let j = i + 1; j < dots.length; j++) {
    const a = dots[i].pos, b = dots[j].pos, dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz), min = 15;
    if (L > 0.01 && L < min) { const k = (min - L) / L * 0.5 * Math.min(1, dt * 6); a.x -= dx * k; a.z -= dz * k; b.x += dx * k; b.z += dz * k; }
  }
}

let kanpaiN = 0, kanpaiT = -1, drum = -1, star = null;
// 光の粒(登場・光のショー・カンパイで使う)
let light = null, shapes = null, seq = [], seqI = 0, seqT = 0;
if (SCENE.light) {
  light = new Light(world, { n: { minna: 1800, hikari: 4200, hoshi: 4200, kotoba: 4200, hanabi: 3000, kanpai: 3200 }[SCENE.id] || 3000, hc: 34 });
  shapes = makeShapes(34, SHAPES.dot);
}
function nextShape() {
  seqI = (seqI + 1) % seq.length; seqT = 0;
  const s = shapes[seq[seqI]];
  light.form(s);
  showLabel(s.label);
}
function showLabel(t) { const e = $('label'); e.textContent = t || ''; e.classList.toggle('on', !!t); }
const walkAbout = (d, dt, spd = 9) => {
  d.timer -= dt;
  if (d.state === 'walk') { if (d.walkTo(dt, spd) || d.timer < 0) { d.state = 'idle'; d.timer = rnd(0.6, 2.6); if (Math.random() < 0.3) d.jump(); } }
  else if (d.timer < 0) { d.state = 'walk'; d.target = randPoint(); d.timer = rnd(3, 7); }
  else d.root.rotation.y += Math.sin(d.t * 0.9 + d.i) * dt * 0.6;
};

const SCENE_LOGIC = {
  // ① みんな登場: 光のうずが立ちのぼって、はじけると6ぴきが現れる
  minna: {
    init() { dots.forEach(d => { d.holdMug(false); d.setEyes('open'); d.root.visible = false; }); this.t = 0; this.shown = false; light.form(shapes.vortex); },
    start() { this.t = 0; },
    tick(d, dt) { if (this.shown) walkAbout(d, dt); },
    frame(dt) {
      this.t += dt;
      if (!this.shown && this.t > 3.2) {
        this.shown = true; light.burst(0.7); sfx('sparkle'); bigText('みんな 登場！');
        dots.forEach((d, i) => { d.root.visible = true; const a = i / dots.length * Math.PI * 2; d.pos.set(Math.sin(a) * 6, 0, Math.cos(a) * 6); d.target = d.pos.clone().multiplyScalar(2.6); d.state = 'walk'; d.timer = 2; setTimeout(() => d.jump(12), i * 90); });
      }
      if (this.shown && light && light.mode === 'burst' && light.st > 3.4) { light.group.visible = false; light.motes.visible = true; }
    },
    tap(d) { d.jump(11); d.talk(d.def.say); },
    action() { // 押すと、もう一度 光から登場
      if (!this.shown) return;
      light.group.visible = true; light.form(shapes.vortex); this.t = 0; this.shown = false; sfx('rise');
      dots.forEach(d => { d.root.visible = false; });
    },
  },
  // ② ほろ酔い: ふらふら歩き、ヒック、セリフ。「お題」で このゲームで遊ぼう！
  horoyoi: {
    init() { dots.forEach(d => { d.holdMug(true); d.setEyes('tipsy'); }); this.next = 2.5; },
    tick(d, dt) {
      if (drum >= 0) { // お題を決める間は、輪になって ぐるぐる走る
        const a = d.i / dots.length * Math.PI * 2 + drum * 2.6;
        d.target = new THREE.Vector3(Math.sin(a) * 14, 0, Math.cos(a) * 14); d.walkTo(dt, 22); d.sway = 0; return;
      }
      if (star === d) { d.target = new THREE.Vector3(0, 0, 13); if (d.walkTo(dt, 10)) { d.face(0, 60, dt); if (Math.random() < dt * 1.2) d.jump(6); } return; }
      if (star) { // ほかの子は後ろで見ている
        const others = dots.filter(x => x !== star), slot = others.indexOf(d);
        d.target = new THREE.Vector3((slot - (others.length - 1) / 2) * 15, 0, -10);
        if (d.walkTo(dt, 8)) d.face(0, 12, dt); d.sway = Math.sin(d.t * 1.7 + d.i) * 0.1; return;
      }
      d.timer -= dt;
      d.sway = Math.sin(d.t * 1.7 + d.i * 1.3) * 0.16;
      if (d.state === 'walk') { if (d.walkTo(dt, 4.5, Math.sin(d.t * 2.3 + d.i) * 0.9) || d.timer < 0) { d.state = 'idle'; d.timer = rnd(1, 3.5); } }
      else if (d.timer < 0) { d.state = 'walk'; d.target = randPoint(R() * 0.8); d.timer = rnd(3, 6); }
      if (Math.random() < dt * 0.05) { d.jump(6); d.talk('ヒック', 1.2); }
    },
    frame(dt) {
      if (drum >= 0) { drum += dt; if (drum > 2.2) { drum = -1; star = pick(dots); star.jump(12); sfx('fanfare'); showOdai(star); } return; }
      if (star) return;
      this.next -= dt;
      if (this.next < 0) { this.next = rnd(4.5, 7); const free = dots.filter(d => !d.say); if (free.length) pick(free).talk(pick(TIPSY_LINES), 3.6); }
    },
    tap(d) { if (star === d) d.jump(10); else { d.jump(8); d.talk(pick(TIPSY_LINES), 3.4); } },
    action() { if (drum >= 0) return; hideOdai(); star = null; drum = 0; sfx('drum'); },
  },
  // ③ 光の粒のショー: 光の玉から、形が次々に生まれる(並びは data.js の seq)
  hikari: {
    init() { dots.forEach(d => { d.root.visible = false; }); seq = SCENE.seq; seqI = 0; seqT = 0; light.form(shapes[seq[0]]); showLabel(shapes[seq[0]].label); this.ball = 0; },
    tick() { },
    frame(dt) {
      seqT += dt;
      const hold = seq[seqI] === 'vortex' ? 4 : seq[seqI] === 'meteor' ? 6 : 7.5;
      if (this.ball > 0) { this.ball -= dt; if (this.ball <= 0) { sfx('sparkle'); nextShape(); } return; }
      if (light.mode === 'burst' && light.st > 1.6) { light.form(shapes.ball); showLabel(''); this.ball = 1.1; sfx('rise'); return; }
      if (light.mode === 'form' && seqT > hold) this.action();
    },
    tap() { this.action(); },
    action() { if (light.mode === 'burst' || this.ball > 0) return; light.burst(0.9); sfx('boom'); seqT = 0; },
  },
  // 光の花火: 机の上から 打ち上げて、はじける。ときどき 形のある 型物花火
  hanabi: {
    pals: [['#f6b65c', '#ffe2a8', '#ffffff'], ['#ff4a35', '#ffcb1f', '#4fd84a', '#36e2dc', '#4a7dff', '#ff70c0'], ['#74d3f7', '#d9f4ff', '#4a7dff'], ['#ff70c0', '#ffd6e8', '#ffffff'], ['#4fd84a', '#ffcb1f', '#ffffff']],
    init() { dots.forEach(d => { d.root.visible = false; }); this.n = 0; this.wait = 0.6; this.kata = 0; light.form(shapes.ball); light.mode = 'burst'; light.st = 9; },
    tick() { },
    launch() {
      const r = shapes.rocket; r.x = rnd(-14, 14); r.z = rnd(-8, 8);
      light.form(r); sfx('rise'); this.wait = -1; this.n++;
    },
    frame(dt) {
      if (light.shape === shapes.rocket && light.mode === 'form' && light.st > 1.1) {
        if (this.n % 3 === 0) { light.form(pick([shapes.heart, shapes.bigdot, shapes.spiral])); this.kata = 2.4; sfx('sparkle'); }
        else { light.burst(1.0, pick(this.pals), true); sfx('boom'); this.wait = 2.6; }
        return;
      }
      if (this.kata > 0) { this.kata -= dt; if (this.kata <= 0) { light.burst(1.0, pick(this.pals), true); sfx('boom'); this.wait = 2.6; } return; }
      if (this.wait > 0) { this.wait -= dt; if (this.wait <= 0) this.launch(); }
    },
    tap() { this.action(); },
    action() { if (light.mode === 'burst' && light.st > 0.5 && this.kata <= 0) this.launch(); },
  },
  // ④ 光のカンパイ: 3・2・1 で光の玉、カンパイで花火。ドットも輪になってジョッキを合わせる
  kanpai: {
    init() { dots.forEach(d => { d.holdMug(true); d.setEyes('open'); d.sway = 0; }); light.form(shapes.vortex); this.cd = -1; this.after = -1; },
    home(d) { const a = d.i / dots.length * Math.PI * 2; return new THREE.Vector3(Math.sin(a) * 22, 0, Math.cos(a) * 22); },
    tick(d, dt) {
      const k = kanpaiT, h = this.home(d);
      if (k >= 0 && k < 1.6) {
        const t = clamp(k / 0.45, 0, 1), back = clamp((k - 1.0) / 0.5, 0, 1), m = 0.35 * (t - back);
        d.pos.x = h.x * (1 - m); d.pos.z = h.z * (1 - m);
        if (d.mug) { d.mug.position.y = 2 + 7 * (t - back); d.mug.rotation.z = -0.5 * (t - back); }
        d.face(0, 0, dt);
      } else {
        d.target = h; d.walkTo(dt, 6);
        if (Math.hypot(d.pos.x - h.x, d.pos.z - h.z) < 1.5) d.face(0, 0, dt);
        if (d.mug) { d.mug.position.y = 2; d.mug.rotation.z = 0; }
        if (this.cd >= 0 && Math.random() < dt * 2) d.jump(5);
      }
    },
    frame(dt) {
      if (this.cd >= 0) {
        const before = this.cd; this.cd += dt;
        for (const n of [0, 1, 2]) if (before < n && this.cd >= n) { bigText(String(3 - n)); sfx('tick'); }
        if (before < 3 && this.cd >= 3) {
          this.cd = -1; kanpaiT = 0; kanpaiN++;
          $('count').textContent = 'カンパイ ' + kanpaiN + '回目';
          light.burst(1.25); sfx('boom'); bigText('カンパイ！');
          setTimeout(() => { pick(dots).talk(kanpaiN % 3 === 0 ? 'お水も 忘れずにね' : pick(KANPAI_LINES), 2.8); }, 500);
          this.after = 0;
        }
      }
      if (kanpaiT >= 0) { const b = kanpaiT; kanpaiT += dt; if (b < 0.45 && kanpaiT >= 0.45) { sfx('clink'); burst(); dots.forEach(d => d.jump(7)); } if (kanpaiT > 1.7) kanpaiT = -1; }
      if (this.after >= 0) {
        const b = this.after; this.after += dt;
        if (b < 1.8 && this.after >= 1.8) { light.form(shapes.kanpaiText); sfx('sparkle'); }
        if (b < 6 && this.after >= 6) { light.form(shapes.mug); }
        if (b < 10 && this.after >= 10) { light.form(shapes.vortex); this.after = -1; }
      }
    },
    tap() { this.action(); },
    action() {
      if (this.cd >= 0 || (this.after >= 0 && this.after < 1.8)) return;
      this.cd = 0; light.form(shapes.ball); sfx('rise');
    },
  },
};
const logic = SCENE_LOGIC[SCENE.show ? 'hikari' : SCENE.id];
logic.init();

// ───────── 吹き出し・お題カード ─────────
const bubbles = $('bubbles');
const bubbleEls = dots.map(d => { const e = document.createElement('div'); e.className = 'bubble'; e.style.setProperty('--c', d.def.css); bubbles.appendChild(e); return e; });
const tmpV = new THREE.Vector3();
function drawBubbles(cam) {
  const w = innerWidth, h = innerHeight;
  dots.forEach((d, i) => {
    const e = bubbleEls[i];
    if (!d.say) { e.classList.remove('on'); return; }
    tmpV.set(0, d.sh.H + 3 + d.hop, 0); d.bob.localToWorld(tmpV);
    tmpV.project(cam);
    if (tmpV.z > 1 || Math.abs(tmpV.x) > 1.3 || Math.abs(tmpV.y) > 1.3) { e.classList.remove('on'); return; }
    if (e.textContent !== d.say) e.textContent = d.say;
    e.classList.add('on');
    e.style.transform = `translate(${clamp((tmpV.x * 0.5 + 0.5) * w, 70, w - 70)}px,${clamp((-tmpV.y * 0.5 + 0.5) * h, 60, h)}px) translate(-50%,-100%)`;
  });
}
function bigText(t) { bigAt = performance.now(); const e = $('big'); e.textContent = t; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); }
function showOdai(star) {
  const o = pick(ODAI);
  $('oWho').textContent = star.def.name + '「このゲームで 遊ぼう！」';
  $('oWho').style.color = star.def.css;
  $('oTitle').textContent = o.title;
  $('oRule').textContent = o.rule;
  const g = $('oGame');
  if (o.game) { g.hidden = false; g.href = o.game.href; g.textContent = 'デジログの「' + o.game.name + '」を ひらく'; } else g.hidden = true;
  $('oFoot').textContent = pick(ODAI_FOOT);
  $('odaiCard').classList.add('on');
  star.talk('これで あそぼ！', 2.5);
}
function hideOdai() { $('odaiCard').classList.remove('on'); }

// 泡のつぶ(カンパイの時)
const foam = [];
const foamGeo = new THREE.BoxGeometry(1, 1, 1), foamMat = new THREE.MeshLambertMaterial({ color: 0xfffbea }), sparkMats = {};
function burst(at, css, n = 26) {
  const mat = css ? (sparkMats[css] = sparkMats[css] || new THREE.MeshBasicMaterial({ color: new THREE.Color(css) })) : foamMat;
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(foamGeo, mat);
    if (at) m.position.set(at.x + rnd(-2, 2), at.y + rnd(0, 3), at.z + rnd(-2, 2)); else m.position.set(rnd(-2, 2), 16, rnd(-2, 2)); const s = rnd(0.5, 1.2); m.scale.setScalar(s);
    m.userData.v = new THREE.Vector3(rnd(-9, 9), rnd(8, 18), rnd(-9, 9)); m.userData.t = 0;
    world.add(m); foam.push(m);
  }
}
function tickFoam(dt) {
  for (let i = foam.length - 1; i >= 0; i--) {
    const m = foam[i], v = m.userData.v; m.userData.t += dt; v.y -= 40 * dt; m.position.addScaledVector(v, dt);
    if (m.position.y < 0.3 || m.userData.t > 1.6) { world.remove(m); foam.splice(i, 1); }
  }
}

// ───────── 音(その場で作る。ファイルなし) ─────────
let AC = null;
function audioOn() { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); AC.resume(); } catch (e) { } }
let master = null, recDest = null;
function bus() { if (!master) { master = AC.createGain(); master.connect(AC.destination); } return master; }
function noise(t0, dur, vol = 0.2, f = 900) {
  const n = AC.sampleRate * dur, b = AC.createBuffer(1, n, AC.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 2);
  const s = AC.createBufferSource(), g = AC.createGain(), fl = AC.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = f;
  s.buffer = b; g.gain.value = vol; s.connect(fl); fl.connect(g); g.connect(bus()); s.start(t0);
}
function tone(f, t0, dur, type = 'square', vol = 0.07, f2) {
  const o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.setValueAtTime(f, t0);
  if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + dur);
  g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g); g.connect(bus()); o.start(t0); o.stop(t0 + dur + 0.02);
}
function sfx(k, i = 0) {
  if (!AC || $('mute').getAttribute('aria-pressed') === 'true') return;
  const t = AC.currentTime;
  if (k === 'hop') tone(420 + i * 40, t, 0.12, 'square', 0.035, 760 + i * 40);
  if (k === 'clink') { [2093, 2637, 3136, 2349].forEach((f, j) => tone(f, t + j * 0.012, 0.6, 'sine', 0.06)); }
  if (k === 'drum') for (let j = 0; j < 22; j++) tone(140 + (j % 2) * 20, t + j * 0.1, 0.07, 'triangle', 0.08);
  if (k === 'fanfare') [523, 659, 784, 1047].forEach((f, j) => tone(f, t + j * 0.11, 0.28, 'square', 0.045));
  if (k === 'sparkle') for (let j = 0; j < 14; j++) tone(rnd(1400, 3600), t + j * 0.045, 0.5, 'sine', 0.025);
  if (k === 'rise') tone(180, t, 1.1, 'sine', 0.07, 900);
  if (k === 'boom') { noise(t, 1.4, 0.35, 700); tone(90, t, 0.6, 'sine', 0.2, 40); for (let j = 0; j < 10; j++) tone(rnd(1800, 4200), t + 0.15 + j * 0.07, 0.4, 'sine', 0.02); }
  if (k === 'tick') tone(880, t, 0.18, 'square', 0.05);
  if (k === 'twinkle') for (let j = 0; j < 4; j++) tone(rnd(1800, 4200), t + j * 0.03, 0.35, 'sine', 0.025);
  if (k === 'shutter') { noise(t, 0.08, 0.25, 3000); noise(t + 0.09, 0.06, 0.2, 2400); }
}

// ───────── カメラ映像 ─────────
const video = $('cam');
let camOn = false;
async function startCamera() {
  try {
    const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
    video.srcObject = s; await video.play(); camOn = true; document.body.classList.add('cam');
    return true;
  } catch (e) { camOn = false; return false; }
}

// ───────── スマホの傾き → カメラの向き ─────────
let ori = null, oriOK = false;
const zee = new THREE.Vector3(0, 0, 1), q1 = new THREE.Quaternion(-Math.sqrt(0.5), 0, 0, Math.sqrt(0.5)), eul = new THREE.Euler(), q0 = new THREE.Quaternion();
function onOri(e) { if (e.alpha == null && e.beta == null) return; ori = e; oriOK = true; }
async function startOrientation() {
  try { if (window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === 'function') { const r = await DeviceOrientationEvent.requestPermission(); if (r !== 'granted') return false; } } catch (e) { return false; }
  addEventListener('deviceorientation', onOri, true);
  return true;
}
function screenAngle() { return ((screen.orientation && screen.orientation.angle) || window.orientation || 0) * Math.PI / 180; }
function applyOrientation() {
  if (!ori) return;
  const a = (ori.alpha || 0) * Math.PI / 180, b = (ori.beta || 0) * Math.PI / 180, g = (ori.gamma || 0) * Math.PI / 180;
  eul.set(b, a, -g, 'YXZ');
  camera.quaternion.setFromEuler(eul);
  camera.quaternion.multiply(q1);
  camera.quaternion.multiply(q0.setFromAxisAngle(zee, -screenAngle()));
}

// 見ている先の床/机に、舞台を置く
const ray = new THREE.Vector3();
function placeStage() {
  const P = PLACES[place];
  camera.position.set(0, P.h, 0);
  camera.updateMatrixWorld();
  camera.getWorldDirection(ray);
  let d = P.def, yaw = Math.atan2(ray.x, ray.z);
  if (ray.y < -0.05) { const t = P.h / -ray.y; d = clamp(Math.hypot(ray.x * t, ray.z * t), P.near, P.far); }
  if (!isFinite(yaw)) yaw = Math.PI;
  stage.position.set(Math.sin(yaw) * d, 0, Math.cos(yaw) * d);
  stage.rotation.y = yaw + Math.PI;          // キャラの前(+Z)がこちらを向く
  stage.scale.setScalar(P.vox);
  $('place').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === place ? 'true' : 'false'));
}

// 傾きセンサーがない(パソコンなど)時は、ななめ上から見下ろす。指でぐるっと回せる
let demoYaw = 0, demoDrag = null;
function demoCamera(dt) {
  const P = PLACES[place];
  if (!demoDrag) demoYaw += dt * 0.12;
  const dist = P.def * 1.05, el = 0.62;
  stage.position.set(0, 0, 0); stage.rotation.y = 0; stage.scale.setScalar(P.vox);
  camera.position.set(Math.sin(demoYaw) * dist * Math.cos(el), Math.sin(el) * dist, Math.cos(demoYaw) * dist * Math.cos(el));
  camera.lookAt(0, P.vox * 6, 0);
}

// ───────── WebXR (Android の Chrome): 本物の床に置く ─────────
let xrSession = null, hitSource = null, xrPlaced = false;
const reticle = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.065, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x74d3f7 }));
reticle.matrixAutoUpdate = false; reticle.visible = false; scene.add(reticle);
async function xrCheck() {
  try { if (navigator.xr && await navigator.xr.isSessionSupported('immersive-ar')) $('xrBtn').hidden = false; } catch (e) { }
}
async function startXR() {
  audioOn();
  try {
    const s = await navigator.xr.requestSession('immersive-ar', { requiredFeatures: ['hit-test'], optionalFeatures: ['dom-overlay', 'local-floor', 'camera-access'], domOverlay: { root: $('ui') } });
    xrSession = s; xrPlaced = false; stage.visible = false;
    renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local');
    await renderer.xr.setSession(s);
    document.body.classList.add('xr'); $('hint').textContent = '床や机に 青い輪が出たら、画面を押して 置いてね';
    const view = await s.requestReferenceSpace('viewer');
    hitSource = await s.requestHitTestSource({ space: view });
    s.addEventListener('select', e => {
      if (xrPlaced) {
        try { const p = e.frame.getPose(e.inputSource.targetRaySpace, renderer.xr.getReferenceSpace()); if (p) { const m = new THREE.Matrix4().fromArray(p.transform.matrix), o = new THREE.Vector3().setFromMatrixPosition(m), d = new THREE.Vector3(0, 0, -1).transformDirection(m); reactRay(o, d, true); } } catch (_) { }
        return;
      }
      if (!xrPlaced && reticle.visible) {
        stage.position.setFromMatrixPosition(reticle.matrix);
        const cp = new THREE.Vector3(); renderer.xr.getCamera().getWorldPosition(cp);
        stage.rotation.set(0, Math.atan2(cp.x - stage.position.x, cp.z - stage.position.z), 0);
        stage.scale.setScalar(PLACES[place].vox); stage.visible = true; xrPlaced = true; reticle.visible = false;
        $('hint').textContent = SCENE.hint;
      }
    });
    s.addEventListener('end', () => { xrSession = null; xrBind = null; if (recOn) stopRec(); hitSource = null; renderer.xr.enabled = false; document.body.classList.remove('xr'); stage.visible = true; placeStage(); onResize(); });
  } catch (e) { $('hint').textContent = 'この端末では ぴったり置くモードが 使えませんでした'; toast('ぴったり置くモードが 使えませんでした（' + (e && e.name || 'エラー') + '）。Chromeで開くと 使えることがあります'); }
}

// ───────── タップ ─────────
const ray2 = new THREE.Raycaster(), pt = new THREE.Vector2();
function hitDot(x, y, cam) {
  pt.set(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1);
  ray2.setFromCamera(pt, cam);
  return hitDotRay();
}
function hitDotRay() {
  const hits = ray2.intersectObjects(dots.flatMap(d => [d.body, d.footL, d.footR]), false);
  return hits.length ? hits[0].object.userData.dot : null;
}
// 光の粒をさわる: 指の先から 光がはじける。花火は さわった所から 打ち上がる
const touchShow = SCENE.light && SCENE.id !== 'minna' && SCENE.id !== 'kanpai';
const pO = new THREE.Vector3(), pD = new THREE.Vector3(), pT = new THREE.Vector3();
let pokeSnd = 0;
function pokeRay(origin, dir, launch) {
  if (!light || !light.group.visible) return;
  light.group.updateMatrixWorld();
  pO.copy(origin); light.group.worldToLocal(pO);
  pT.copy(origin).add(dir); light.group.worldToLocal(pT);
  pD.copy(pT).sub(pO).normalize();
  const hit = light.poke(pO, pD);
  const now = performance.now(); if (hit && now - pokeSnd > 160) { pokeSnd = now; sfx('twinkle'); }
  if (launch && SCENE.id === 'hanabi' && pD.y < -0.05) {
    const t = -pO.y / pD.y; const r = shapes.rocket;
    if (light.mode === 'burst' && light.st > 0.5 && logic.kata <= 0) { logic.launch(); r.x = clamp(pO.x + pD.x * t, -30, 30); r.z = clamp(pO.z + pD.z * t, -20, 20); }
  }
}
function pokeAt(x, y, launch) {
  pt.set(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1);
  ray2.setFromCamera(pt, camera);
  pokeRay(ray2.ray.origin, ray2.ray.direction, launch);
}
// キャラを さわった時: 跳ねて、くるっと回って、色の粒が はじける
function tapDot(d) {
  logic.tap(d);
  d.spin = 1;
  tmpV.set(0, d.sh.H * 0.6, 0); d.root.localToWorld(tmpV); world.worldToLocal(tmpV);
  burst(tmpV, d.def.css, 18); sfx('twinkle');
}
// 机や床を さわった時: 近くのドットが そこへ 走ってくる
const fP = new THREE.Vector3(), fT = new THREE.Vector3();
function callTo(origin, dir) {
  fP.copy(origin); world.worldToLocal(fP); fT.copy(origin).add(dir); world.worldToLocal(fT); fT.sub(fP).normalize();
  if (fT.y > -0.02) return;
  const t = -fP.y / fT.y, x = clamp(fP.x + fT.x * t, -R(), R()), z = clamp(fP.z + fT.z * t, -R(), R());
  burst(new THREE.Vector3(x, 0.5, z), '#74d3f7', 12);
  if (drum >= 0 || star) return;
  const near = dots.filter(d => d.root.visible).sort((a, b) => Math.hypot(a.pos.x - x, a.pos.z - z) - Math.hypot(b.pos.x - x, b.pos.z - z)).slice(0, 2);
  near.forEach((d, i) => { d.target = new THREE.Vector3(x + (i ? 8 : 0), 0, z + (i ? 3 : 0)); d.state = 'walk'; d.timer = 5; d.jump(7); });
  if (near[0] && Math.random() < 0.5) near[0].talk(pick(['なになに？', 'いま 行くよ〜', 'そこ？', 'よんだ？']), 1.8);
}
function reactRay(origin, dir, launch) {
  if (touchShow) return pokeRay(origin, dir, launch);
  ray2.set(origin, dir);
  const d = hitDotRay();
  if (d) return tapDot(d);
  if (SCENE.id === 'kanpai') return pokeRay(origin, dir, false);
  if (launch) callTo(origin, dir);
}
canvas.addEventListener('pointerdown', e => {
  if (!started) return;
  audioOn();
  if (!xrSession) {
    if (!oriOK && !touchShow) demoDrag = { x: e.clientX, yaw: demoYaw };
    pt.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); ray2.setFromCamera(pt, camera);
    reactRay(ray2.ray.origin.clone(), ray2.ray.direction.clone(), true);
    touching = touchShow || SCENE.id === 'kanpai';
  }
});
let touching = false;
addEventListener('pointermove', e => { if (touching) pokeAt(e.clientX, e.clientY, false); if (demoDrag) demoYaw = demoDrag.yaw - (e.clientX - demoDrag.x) * 0.008; });
addEventListener('pointerup', () => { demoDrag = null; touching = false; });

// ───────── ボタン ─────────
let started = false;
async function start(withCam) {
  if (started) return;
  audioOn();
  const intro = $('intro'); intro.hidden = true; intro.style.display = 'none'; document.body.classList.add('run'); started = true;
  // iPhoneは、押した直後に傾きセンサーの許可を求めないと断られるので、先に頼む
  if (withCam) { const o = startOrientation(); await startCamera(); await o; if (!camOn) toast('カメラが使えませんでした。SafariやChromeで開くと使えることがあります'); }
  setTimeout(() => { if (!oriOK) { document.body.classList.add('demo'); $('hint').textContent = (camOn ? '傾きセンサーが使えないので、見本の向きで 表示中。' : '') + SCENE.hint; } else placeStage(); }, 900);
  dots.forEach((d, i) => setTimeout(() => d.jump(10), 300 + i * 120));
}
$('go').onclick = () => start(true);
$('demo').onclick = () => start(false);
$('xrBtn').onclick = () => { toast('ぴったり置くモードを ひらいています…'); startXR(); };
$('reset').onclick = () => { if (xrSession) { xrPlaced = false; stage.visible = false; $('hint').textContent = '青い輪が出たら、画面を押して 置いてね'; } else { placeStage(); toast(oriOK ? '今 見ているところに 置きました' : '傾きセンサーが使えないので、見本の向きのままです'); } };
$('place').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; place = b.dataset.p; try { localStorage.setItem('dl_ar_place', place); } catch (_) { } if (xrSession) stage.scale.setScalar(PLACES[place].vox); else placeStage(); toast(place === 'desk' ? '机の上の 大きさに しました' : '床の上の 大きさに しました'); });
$('mute').onclick = () => { const m = $('mute'); m.setAttribute('aria-pressed', m.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); };
$('act').onclick = () => { audioOn(); logic.action && logic.action(); };
$('oClose').onclick = () => { hideOdai(); star = null; };
$('photo').onclick = takePhoto;
$('recBtn').onclick = toggleRec;
$('act').textContent = { minna: 'もう一度 登場', horoyoi: 'お題を出す', hikari: '次の形へ', hoshi: '次の形へ', kotoba: '次の言葉へ', hanabi: '打ち上げ！', kanpai: 'カンパイ！' }[SCENE.id] || '';
$('resClose').onclick = () => { $('result').hidden = true; };
xrCheck();

// ───────── 撮影(写真・動画) ─────────
// カメラ映像 + キャラ・光 + 吹き出しを1枚の絵に重ねて保存する
const cap = document.createElement('canvas'), cx2 = cap.getContext('2d');
let shotWant = false, recOn = false, rec = null, recChunks = [], recT0 = 0, recTimer = 0, bigAt = -9;
function capSize() { const k = Math.min(1080 / innerWidth, 2, devicePixelRatio || 1); const w = Math.round(innerWidth * k / 2) * 2, h = Math.round(innerHeight * k / 2) * 2; if (cap.width !== w || cap.height !== h) { cap.width = w; cap.height = h; } return k; }
function rrect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function composeFrame(xrSrc) {
  const k = capSize(), W = cap.width, H = cap.height, g = cx2;
  if (xrSrc) {
    // ぴったり置くモード: カメラの映像とキャラを重ねた絵を、画面と同じ切り取りで描く
    const vr = xrSrc.width / xrSrc.height, cr = W / H; let sw, sh, sx, sy;
    if (vr > cr) { sh = xrSrc.height; sw = sh * cr; sx = (xrSrc.width - sw) / 2; sy = 0; } else { sw = xrSrc.width; sh = sw / cr; sx = 0; sy = (xrSrc.height - sh) / 2; }
    g.drawImage(xrSrc, sx, sy, sw, sh, 0, 0, W, H);
  } else if (camOn && video.videoWidth) {
    const vr = video.videoWidth / video.videoHeight, cr = W / H; let sw, sh, sx, sy;
    if (vr > cr) { sh = video.videoHeight; sw = sh * cr; sx = (video.videoWidth - sw) / 2; sy = 0; } else { sw = video.videoWidth; sh = sw / cr; sx = 0; sy = (video.videoHeight - sh) / 2; }
    g.drawImage(video, sx, sy, sw, sh, 0, 0, W, H);
  } else { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#0b1430'); gr.addColorStop(1, '#03060f'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
  if (!xrSrc) g.drawImage(canvas, 0, 0, W, H);
  // 吹き出し
  g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const e of bubbleEls) {
    if (!e.classList.contains('on')) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    g.fillStyle = 'rgba(255,255,255,.95)'; rrect(g, r.left * k, r.top * k, r.width * k, r.height * k, 12 * k); g.fill();
    g.strokeStyle = e.style.getPropertyValue('--c') || '#74d3f7'; g.lineWidth = 3 * k; g.stroke();
    g.fillStyle = '#131a33'; g.font = `700 ${15 * k}px "Hiragino Sans","Noto Sans JP",sans-serif`; g.fillText(e.textContent, (r.left + r.width / 2) * k, (r.top + r.height / 2) * k, r.width * k - 8);
  }
  // 大きな文字・形の名前
  const big = $('big'); if (big.classList.contains('on') && performance.now() - bigAt < 1400) { g.font = `900 ${58 * k}px "DotGothic16","Hiragino Sans",sans-serif`; g.fillStyle = '#fff'; g.shadowColor = '#f6b65c'; g.shadowBlur = 24 * k; g.fillText(big.textContent, W / 2, H * 0.3); g.shadowBlur = 0; }
  const lb = $('label'); if (lb.classList.contains('on')) { g.font = `400 ${30 * k}px "DotGothic16","Hiragino Sans",sans-serif`; g.fillStyle = 'rgba(255,255,255,.92)'; g.shadowColor = '#74d3f7'; g.shadowBlur = 16 * k; g.fillText(lb.textContent, W / 2, H * 0.13); g.shadowBlur = 0; }
  // すかし
  g.textAlign = 'right'; g.font = `400 ${13 * k}px "DotGothic16",sans-serif`; g.fillStyle = 'rgba(255,255,255,.75)'; g.fillText('デジログAR  digilog-jp.com', W - 12 * k, H - 16 * k);
  if (shotWant) { shotWant = false; cap.toBlob(b => showResult(b, 'image'), 'image/jpeg', 0.92); }
}
function pickMime() { for (const m of ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm']) { try { if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m; } catch (e) { } } return ''; }
function canRecord() { return !!(window.MediaRecorder && cap.captureStream && pickMime()); }
function flashScreen() { const f = $('flash'); f.classList.remove('on'); void f.offsetWidth; f.classList.add('on'); }
function takePhoto() {
  audioOn(); shotWant = true; flashScreen(); sfx('shutter');
}
function toggleRec() {
  if (recOn) return stopRec();
  if (!canRecord()) return toast('この端末では 動画の撮影が できません。写真か、スマホの画面収録を 使ってね');
  audioOn(); capSize(); composeFrame();
  const stream = cap.captureStream(30);
  try { if (AC) { recDest = recDest || AC.createMediaStreamDestination(); bus().connect(recDest); recDest.stream.getAudioTracks().forEach(t => stream.addTrack(t)); } } catch (e) { }
  const mime = pickMime();
  try { rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 6e6 }); } catch (e) { return toast('動画の撮影を はじめられませんでした'); }
  recChunks = []; rec.ondataavailable = e => { if (e.data && e.data.size) recChunks.push(e.data); };
  rec.onstop = () => { try { bus().disconnect(recDest); } catch (e) { } showResult(new Blob(recChunks, { type: mime.split(';')[0] }), 'video'); };
  rec.start(500); recOn = true; recT0 = performance.now(); document.body.classList.add('rec');
  recTimer = setInterval(() => { const s = Math.floor((performance.now() - recT0) / 1000); $('recTime').textContent = '● ' + s + '秒'; if (s >= 20) stopRec(); }, 250);
}
function stopRec() { if (!recOn) return; recOn = false; clearInterval(recTimer); document.body.classList.remove('rec'); try { rec.stop(); } catch (e) { } }
let resultBlob = null, resultURL = '';
function showResult(blob, kind) {
  if (!blob || !blob.size) return toast('うまく 撮れませんでした。もう一度 ためしてね');
  resultBlob = blob; if (resultURL) URL.revokeObjectURL(resultURL); resultURL = URL.createObjectURL(blob);
  const ext = kind === 'image' ? 'jpg' : (blob.type.includes('mp4') ? 'mp4' : 'webm'), name = 'digilog-ar-' + Date.now() + '.' + ext;
  const box = $('resMedia'); box.textContent = '';
  const el = document.createElement(kind === 'image' ? 'img' : 'video'); el.src = resultURL;
  if (kind === 'video') { el.controls = true; el.playsInline = true; el.loop = true; el.muted = false; el.setAttribute('playsinline', ''); }
  else el.alt = '撮った写真';
  box.appendChild(el);
  const a = $('resSave'); a.href = resultURL; a.download = name;
  const file = new File([blob], name, { type: blob.type });
  $('resShare').hidden = !(navigator.canShare && navigator.canShare({ files: [file] }));
  $('resShare').onclick = async () => { try { await navigator.share({ files: [file], title: 'デジログAR' }); } catch (e) { } };
  $('resNote').textContent = kind === 'image' ? '写真を長押しして 保存することも できます' : (ext === 'webm' ? 'この形式(webm)は、機種によっては 再生できないことがあります' : '');
  $('result').hidden = false;
}
let toastT = 0;
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => e.classList.remove('on'), 3200); }


// ───────── ぴったり置くモードの撮影 ─────────
// WebXR では、ページから画面をそのまま読めないので、カメラの映像(camera-access)を借りて
// 別の絵(オフスクリーン)に カメラ映像 → キャラ・光 の順で描き直して読み出す
let xrBind = null, xrRT = null, xrCv = null, xrCtx = null, xrBuf = null, xrImg = null, xrNoCam = false, xrTick = 0;
const camTex = new THREE.Texture();
const bgScene = new THREE.Scene(), bgCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
// カメラ映像は sRGB のまま来るので、いったん元に戻してから描く(保存の時にまた sRGB になる)
bgScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
  uniforms: { map: { value: camTex } }, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: 'uniform sampler2D map;varying vec2 vUv;void main(){vec3 c=texture2D(map,vUv).rgb;c=mix(c/12.92,pow((c+0.055)/1.055,vec3(2.4)),step(0.04045,c));gl_FragColor=vec4(c,1.);}',
})));
const capCam = new THREE.PerspectiveCamera(); capCam.matrixAutoUpdate = false;
function xrCapture(frame) {
  const ref = renderer.xr.getReferenceSpace(), pose = ref && frame.getViewerPose(ref);
  if (!pose) return;
  const view = pose.views[0], gl = renderer.getContext();
  let glTex = null, cw = 0, ch = 0;
  try {
    if (view.camera && window.XRWebGLBinding) {
      xrBind = xrBind || new XRWebGLBinding(xrSession, gl);
      glTex = xrBind.getCameraImage(view.camera); cw = view.camera.width; ch = view.camera.height;
    }
  } catch (e) { glTex = null; }
  if (!glTex) { cw = innerWidth * 2; ch = innerHeight * 2; if (!xrNoCam) { xrNoCam = true; toast('この機種では、ぴったり置くモードの カメラ映像が 撮れないので、キャラだけ 写ります'); } }
  const sc = Math.min(1, 720 / Math.min(cw, ch)), w = Math.round(cw * sc), h = Math.round(ch * sc);
  if (!xrRT || xrRT.width !== w || xrRT.height !== h) {
    xrRT = new THREE.WebGLRenderTarget(w, h, { colorSpace: THREE.SRGBColorSpace }); xrBuf = new Uint8Array(w * h * 4);
    xrCv = document.createElement('canvas'); xrCv.width = w; xrCv.height = h; xrCtx = xrCv.getContext('2d'); xrImg = xrCtx.createImageData(w, h);
  }
  const xc = renderer.xr.getCamera(), vc = (xc.cameras && xc.cameras[0]) || xc;
  capCam.matrixWorld.copy(vc.matrixWorld); capCam.matrixWorldInverse.copy(vc.matrixWorldInverse);
  capCam.projectionMatrix.copy(vc.projectionMatrix); capCam.projectionMatrixInverse.copy(vc.projectionMatrixInverse);
  const prevRT = renderer.getRenderTarget(), prevAuto = renderer.autoClear;
  renderer.xr.enabled = false;
  renderer.setRenderTarget(xrRT);
  renderer.setClearColor(0x0b1430, 1); renderer.clear();
  if (glTex) { renderer.properties.get(camTex).__webglTexture = glTex; renderer.properties.get(camTex).__webglInit = true; renderer.render(bgScene, bgCam); }
  const rv = reticle.visible; reticle.visible = false;
  renderer.autoClear = false;
  renderer.render(scene, capCam);
  reticle.visible = rv;
  renderer.readRenderTargetPixels(xrRT, 0, 0, w, h, xrBuf);
  renderer.autoClear = prevAuto; renderer.setClearColor(0x000000, 0);
  renderer.setRenderTarget(prevRT);
  renderer.xr.enabled = true;
  // 上下を入れかえて 2D の絵へ
  const row = w * 4, d = xrImg.data;
  for (let y = 0; y < h; y++) d.set(xrBuf.subarray((h - 1 - y) * row, (h - y) * row), y * row);
  xrCtx.putImageData(xrImg, 0, 0);
  composeFrame(xrCv);
}
// ───────── 毎フレーム ─────────
function onResize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // 縦持ちのスマホの背面カメラは、たて方向の画角がおよそ60度前後
  camera.fov = w < h ? 62 : 46;
  camera.updateProjectionMatrix();
}
addEventListener('resize', onResize); onResize();
placeStage();
let last = performance.now(), slowT = 0, level = 0;
// 重い端末では、自動で 画質を下げる(解像度 → 光のにじみ)
function lighten() {
  level++;
  if (level === 1) { pxr = 1; renderer.setPixelRatio(pxr); onResize(); }
  else if (level === 2 && light) light.halo.visible = false;
  else if (level === 3) { pxr = 0.75; renderer.setPixelRatio(pxr); onResize(); }
}
renderer.setAnimationLoop((now, frame) => {
  const raw = (now - last) / 1000, dt = Math.min(0.05, raw); last = now;
  if (started && !xrSession && level < 3) { slowT = raw > 0.04 ? slowT + raw : Math.max(0, slowT - raw * 0.5); if (slowT > 1.5) { slowT = 0; lighten(); } }
  if (frame && hitSource && !xrPlaced) {
    const hits = frame.getHitTestResults(hitSource);
    if (hits.length) { const p = hits[0].getPose(renderer.xr.getReferenceSpace()); reticle.visible = true; reticle.matrix.fromArray(p.transform.matrix); } else reticle.visible = false;
  }
  if (!xrSession) {
    if (oriOK) { camera.position.y = PLACES[place].h; applyOrientation(); }
    else demoCamera(dt);
  }
  if (started) { dots.forEach(d => logic.tick(d, dt)); logic.frame && logic.frame(dt); }
  separate(dt);
  dots.forEach(d => { d.pos.x = clamp(d.pos.x, -R() - 4, R() + 4); d.pos.z = clamp(d.pos.z, -R() - 4, R() + 4); d.animate(dt); });
  tickFoam(dt);
  if (light && light.group.visible) {
    const P = PLACES[place], cam = xrSession ? renderer.xr.getCamera() : camera;
    cam.getWorldPosition(tmpV); world.worldToLocal(tmpV);
    light.group.scale.setScalar(place === 'desk' ? 0.72 : 1);
    light.setSize(P.vox * (place === 'desk' ? 1.05 : 1.25) * (stage.scale.x / P.vox || 1));
    light.tick(dt, Math.atan2(tmpV.x, tmpV.z));
  }
  renderer.render(scene, camera);
  if (shotWant || recOn) {
    if (xrSession) { if (frame && (shotWant || (xrTick++ % 2 === 0))) xrCapture(frame); }
    else composeFrame();
  }
  if (started) drawBubbles(xrSession ? renderer.xr.getCamera().cameras?.[0] || camera : camera);
});

// 最初の「ここに置く」は、傾きが入ってから
let firstPlace = true;
addEventListener('deviceorientation', () => { if (firstPlace && oriOK && started) { firstPlace = false; applyOrientation(); placeStage(); } });
