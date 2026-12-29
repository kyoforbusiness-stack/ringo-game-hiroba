// デジログAR「ドットを撃て！60秒チャレンジ」
// 座ったまま、机の上に次々に出てくるドットを、スマホを向けて撃つ。制限時間内に何体たおせるか。
//  ・キャラは data.js の DOTS をそのまま使う。DOTS に1行足せば、その子もこのゲームに出てくる
//  ・スマホの傾きでカメラの向きを合わせる(ar.js と同じしくみ)。傾きがない時は、見本の向き＋タップで撃つ
// 外部への通信はなし。three.js はこのサイトに置いた r171 を使う。
import * as THREE from './vendor/three.module.min.js';
import { DOTS, SHAPES } from './data.js';

// ───────── ゲームの設定(ここだけ直せば、遊びの手ざわりが変わる) ─────────
const GAME = {
  seconds: 60,        // 制限時間
  goldBonus: 3,       // 金色のドットで ふえる秒数
  goldEvery: 11,      // だいたい何体に1体が 金色か
  maxSeconds: 99,     // 金色で のびても ここまで
  // 時間がたつほど むずかしくなる: [はじめ, おわり]
  alive: [2, 6],      // 同時に出ている数
  gap: [1.0, 0.4],    // 次が出るまでの秒
  life: [3.4, 1.7],   // 出ている秒(過ぎると かくれる)
  spread: [38, 80],   // 正面から左右に 何度まで 出るか
  move: [0.15, 0.7],  // 歩き回る子の 割合
  cooldown: 0.16,     // 連射の間かく(秒)
};
const HIT_LINES = ['やられた〜', 'ぽんっ', 'まいった！', 'つよい…', 'またね〜', 'ひゃっ'];
const HIDE_LINES = ['べ〜', 'ここだよ〜', 'おそい〜', 'またね！'];
const RANKS = [[25, '伝説の ドットハンター！'], [18, '名人！'], [12, 'うまい！'], [7, 'なかなか！'], [0, 'これから これから！']];
const GOLD = { id: 'gold', name: '金のドット', css: '#ffd447', shape: 'dot', gold: true };

const $ = id => document.getElementById(id);
const rnd = (a, b) => a + Math.random() * (b - a);
const pick = a => a[Math.floor(Math.random() * a.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; return d; };
const ramp = (k, p) => lerp(GAME[k][0], GAME[k][1], p);

// ───────── 置き方(机 / 床) ─────────
// h: スマホの高さ(m)  vox: 1マスの大きさ(m)  near/far: 出てくる距離(m)
const PLACES = {
  desk:  { h: 0.40, vox: 0.0105, near: 0.32, far: 0.85 },
  floor: { h: 1.15, vox: 0.022,  near: 0.8,  far: 2.4 },
};
let place = PLACES[localStorage.getItem('dl_ar_place')] ? localStorage.getItem('dl_ar_place') : 'desk';
const P = () => PLACES[place];

// ───────── three.js の準備 ─────────
const canvas = $('gl');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
let pxr = Math.min(devicePixelRatio || 1, 1.5);
renderer.setPixelRatio(pxr);
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, 1, 0.01, 40);
camera.position.set(0, P().h, 0);
scene.add(new THREE.HemisphereLight(0xffffff, 0x6a7088, 2.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(0.4, 1, 0.7);
scene.add(sun);
// field: 机の面。中の1 = 1マス。スマホの真下が原点
const field = new THREE.Group();
scene.add(field);
field.scale.setScalar(P().vox);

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
function voxGeo(cells, off = [0, 0, 0]) {
  const key = (x, y, z) => x + ',' + y + ',' + z, has = new Set(cells.map(c => key(c[0], c[1], c[2])));
  const Pp = [], N = [], U = [], C = [], I = [];
  for (const [x, y, z] of cells) {
    for (const f of FACES) {
      if (has.has(key(x + f.n[0], y + f.n[1], z + f.n[2]))) continue;
      const b = Pp.length / 3;
      f.v.forEach((v, i) => {
        Pp.push(x + v[0] + off[0], y + v[1] + off[1], z + v[2] + off[2]); N.push(...f.n);
        U.push(i === 0 || i === 3 ? 0 : 1, i < 2 ? 0 : 1);
        const shade = f.n[1] > 0 ? 1.06 : f.n[1] < 0 ? 0.7 : 1;
        C.push(shade, shade, shade);
      });
      I.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(Pp, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}
function quadGeo(list, zf) {
  const Pp = [], C = [], I = [];
  for (const [x, y, col] of list) {
    const b = Pp.length / 3;
    Pp.push(x, y, zf, x + 1, y, zf, x + 1, y + 1, zf, x, y + 1, zf);
    for (let i = 0; i < 4; i++) C.push(...col);
    I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(Pp, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  return g;
}
const EYE = [0.067, 0.082, 0.165], HI = [1, 1, 1];
const shapeCache = {};
function buildShape(name) {
  if (shapeCache[name]) return shapeCache[name];
  const S = SHAPES[name] || SHAPES.dot, rows = S.rows, H = rows.length, W = Math.max(...rows.map(r => r.length));
  const cx = W / 2, body = [], feetL = [], feetR = [], eyes = [];
  rows.forEach((r, y) => {
    const Y = H - 1 - y, d = S.depth[y] || 4, z0 = -Math.floor(d / 2);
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
  const ys = eyes.map(e => e[1]), lineY = Math.min(...ys) + 1, eyeX = [...new Set(eyes.map(e => e[0]))];
  const ft = S.feet;
  return (shapeCache[name] = {
    H, W, ft,
    body: voxGeo(body, [0, -ft, 0]),
    footL: voxGeo(feetL, [0, -ft, 0]),
    footR: voxGeo(feetR, [0, -ft, 0]),
    eyeOpen: quadGeo(eyes.map(([x, y, ch]) => [x, y - ft, ch === 'W' ? HI : EYE]), fz),
    // やられた時の目(バツ)
    eyeX: quadGeo(eyeX.flatMap(x => [[x, lineY - ft, EYE], [x, lineY + 2 - ft, EYE]]), fz),
  });
}
const shadowTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 2, 32, 32, 31);
  r.addColorStop(0, 'rgba(0,0,0,.55)'); r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
})();
const shadowGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const eyeMat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
// 出てくる時の 光の柱
const beamGeo = new THREE.CylinderGeometry(7, 7, 40, 20, 1, true).translate(0, 20, 0);

// ───────── ドット1体 ─────────
const dots = [];
class Dot {
  constructor(def) {
    this.def = def;
    const sh = this.sh = buildShape(def.shape || 'dot');
    this.mat = new THREE.MeshLambertMaterial({ color: new THREE.Color(def.css), map: tileTex, vertexColors: true, transparent: true });
    if (def.gold) { this.mat.emissive = new THREE.Color('#8a5a00'); }
    this.root = new THREE.Group(); this.bob = new THREE.Group(); this.root.add(this.bob);
    this.upper = new THREE.Group(); this.upper.position.y = sh.ft;
    this.legs = new THREE.Group(); this.legs.position.y = sh.ft;
    this.body = new THREE.Mesh(sh.body, this.mat);
    this.footL = new THREE.Mesh(sh.footL, this.mat); this.footR = new THREE.Mesh(sh.footR, this.mat);
    this.eyeO = new THREE.Mesh(sh.eyeOpen, eyeMat); this.eyeX = new THREE.Mesh(sh.eyeX, eyeMat); this.eyeX.visible = false;
    this.upper.add(this.body, this.eyeO, this.eyeX); this.legs.add(this.footL, this.footR);
    this.bob.add(this.upper, this.legs);
    this.shadow = new THREE.Mesh(shadowGeo, new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
    this.shadow.scale.set(sh.W * 1.25, 1, sh.W * 0.9); this.shadow.position.y = 0.05;
    this.root.add(this.shadow);
    this.beam = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: new THREE.Color(def.gold ? '#ffe9a0' : '#9fe6ff'), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    this.root.add(this.beam);
    this.state = 'appear'; this.st = 0; this.t = rnd(0, 9); this.p = 0;
    this.hop = 0; this.hopV = 0; this.speed = 0; this.target = null; this.next = rnd(0.3, 1);
    field.add(this.root);
  }
  get pos() { return this.root.position; }
  center(out) { out.set(0, this.sh.H * 0.5, 0); this.root.localToWorld(out); return out; }
  jump(v = 9) { if (this.hop <= 0.001) this.hopV = v; }
  faceCam(dt) {
    tmp.copy(camera.position); field.worldToLocal(tmp);
    const want = Math.atan2(tmp.x - this.pos.x, tmp.z - this.pos.z);
    this.root.rotation.y += angDiff(this.root.rotation.y, want) * Math.min(1, dt * 6);
  }
  walkTo(dt, spd) {
    const dx = this.target.x - this.pos.x, dz = this.target.z - this.pos.z, L = Math.hypot(dx, dz);
    if (L < 1) { this.speed = 0; return true; }
    const want = Math.atan2(dx, dz);
    this.root.rotation.y += angDiff(this.root.rotation.y, want) * Math.min(1, dt * 7);
    this.pos.x += dx / L * spd * dt; this.pos.z += dz / L * spd * dt; this.speed = spd;
    return false;
  }
  hit() {
    this.state = 'hit'; this.st = 0; this.eyeO.visible = false; this.eyeX.visible = true;
    this.hopV = 22; this.spinV = rnd(10, 16) * (Math.random() < 0.5 ? -1 : 1);
  }
  hide() { this.state = 'hide'; this.st = 0; }
  remove() { field.remove(this.root); this.mat.dispose(); this.beam.material.dispose(); this.shadow.material.dispose(); }
  // 返り値 false でおしまい
  update(dt) {
    this.st += dt; this.t += dt;
    if (this.state === 'appear') {
      const k = clamp(this.st / 0.35, 0, 1), e = 1 - Math.pow(1 - k, 3);
      this.bob.scale.set(e, e, e); this.bob.position.y = (1 - e) * -4;
      this.beam.material.opacity = 0.45 * (1 - clamp((this.st - 0.2) / 0.5, 0, 1));
      this.faceCam(dt * 3);
      if (this.st > 0.7) { this.state = 'live'; this.st = 0; this.beam.visible = false; }
      return true;
    }
    if (this.state === 'live') {
      this.next -= dt;
      if (this.mover) {
        if (!this.target || this.walkTo(dt, this.spd)) { this.target = this.home.clone().add(new THREE.Vector3(rnd(-14, 14), 0, rnd(-6, 6))); }
      } else {
        this.faceCam(dt);
        if (this.next < 0) { this.next = rnd(0.5, 1.4); this.jump(rnd(7, 12)); }
      }
      if (this.st > this.life) { this.hide(); say(this, pick(HIDE_LINES)); }
    }
    if (this.state === 'hide') {
      const k = clamp(this.st / 0.4, 0, 1);
      this.bob.scale.setScalar(1 - k); this.bob.position.y = -k * 6;
      if (k >= 1) return false;
    }
    if (this.state === 'hit') {
      this.hopV -= 50 * dt; this.hop += this.hopV * dt;
      this.bob.position.y = Math.max(-2, this.hop);
      this.bob.rotation.y += this.spinV * dt; this.bob.rotation.z += this.spinV * 0.3 * dt;
      const k = clamp((this.st - 0.25) / 0.35, 0, 1); this.mat.opacity = 1 - k; this.bob.scale.setScalar(1 - k * 0.6);
      this.shadow.visible = false;
      if (this.st > 0.32 && !this.popped) { this.popped = true; spark(this.center(new THREE.Vector3()), this.def.css, 26); }
      if (this.st > 0.6) return false;
      return true;
    }
    // 足ぶみ・ジャンプ
    if (this.speed > 0.2) this.p += dt * (5 + this.speed * 0.5);
    else this.p = lerp(this.p, Math.round(this.p / Math.PI) * Math.PI, Math.min(1, dt * 8));
    const s = Math.sin(this.p), mov = clamp(this.speed / 6, 0, 1);
    this.footL.position.set(0, Math.max(0, s) * 1.1 * mov, s * 1.6 * mov);
    this.footR.position.set(0, Math.max(0, -s) * 1.1 * mov, -s * 1.6 * mov);
    if (this.hopV || this.hop > 0) { this.hopV -= 40 * dt; this.hop += this.hopV * dt; if (this.hop <= 0) { this.hop = 0; this.hopV = 0; } }
    if (this.state === 'live') this.bob.position.y = this.hop;
    this.speed = 0;
    if (this.def.gold) this.upper.rotation.y = Math.sin(this.t * 6) * 0.25;
    return true;
  }
}
const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();

// ───────── 光の粒(当たった時) ─────────
const sparks = [], sparkGeo = new THREE.BoxGeometry(1, 1, 1), sparkMats = {};
function spark(at, css, n = 20) {
  const mat = sparkMats[css] = sparkMats[css] || new THREE.MeshBasicMaterial({ color: new THREE.Color(css) });
  const loc = field.worldToLocal(at.clone());
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(sparkGeo, mat); m.position.copy(loc); m.scale.setScalar(rnd(0.6, 1.5));
    m.userData.v = new THREE.Vector3(rnd(-16, 16), rnd(6, 24), rnd(-16, 16)); m.userData.t = 0;
    field.add(m); sparks.push(m);
  }
}
function tickSparks(dt) {
  for (let i = sparks.length - 1; i >= 0; i--) {
    const m = sparks[i], v = m.userData.v; m.userData.t += dt; v.y -= 45 * dt; m.position.addScaledVector(v, dt);
    m.scale.multiplyScalar(1 - dt * 1.2);
    if (m.position.y < 0.2 || m.userData.t > 1.3) { field.remove(m); sparks.splice(i, 1); }
  }
}

// ───────── 音(その場で作る。ファイルなし) ─────────
let AC = null, master = null;
function audioOn() { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); AC.resume(); } catch (e) { } }
function bus() { if (!master) { master = AC.createGain(); master.connect(AC.destination); } return master; }
function noise(t0, dur, vol = 0.2, f = 900) {
  const n = Math.floor(AC.sampleRate * dur), b = AC.createBuffer(1, n, AC.sampleRate), d = b.getChannelData(0);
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
function sfx(k, n = 0) {
  if (!AC || $('mute').getAttribute('aria-pressed') === 'true') return;
  const t = AC.currentTime;
  if (k === 'pew') tone(1400, t, 0.16, 'square', 0.04, 260);
  if (k === 'hit') { tone(520 + Math.min(n, 12) * 40, t, 0.09, 'square', 0.06, 1040 + Math.min(n, 12) * 60); noise(t, 0.18, 0.18, 2200); for (let j = 0; j < 5; j++) tone(rnd(1800, 3600), t + 0.05 + j * 0.03, 0.3, 'sine', 0.025); }
  if (k === 'gold') [784, 988, 1175, 1568].forEach((f, j) => tone(f, t + j * 0.07, 0.3, 'square', 0.045));
  if (k === 'appear') tone(300, t, 0.25, 'sine', 0.035, 900);
  if (k === 'hide') tone(500, t, 0.2, 'triangle', 0.03, 200);
  if (k === 'tick') tone(880, t, 0.12, 'square', 0.05);
  if (k === 'go') [523, 784, 1047].forEach((f, j) => tone(f, t + j * 0.08, 0.35, 'square', 0.05));
  if (k === 'end') { [1047, 784, 523].forEach((f, j) => tone(f, t + j * 0.12, 0.3, 'square', 0.05)); noise(t + 0.4, 0.5, 0.15, 1200); }
  if (k === 'fanfare') [523, 659, 784, 1047, 1319].forEach((f, j) => tone(f, t + j * 0.11, 0.32, 'square', 0.045));
}
const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) { } };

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

// ───────── スマホの傾き → カメラの向き(ar.js と同じ) ─────────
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
// 正面の向き: ドットは この向きを中心に 左右へ出てくる
let front = Math.PI;
function camYaw() { camera.updateMatrixWorld(); camera.getWorldDirection(tmp); return Math.atan2(tmp.x, tmp.z); }
function setFront() { if (oriOK) { const y = camYaw(); if (isFinite(y)) front = y; } }
// 傾きがない時(パソコンなど): 机の手前から 正面を見下ろす
function demoCamera() {
  camera.position.set(0, P().h * 1.25, 0);
  camera.lookAt(0, 0, -(P().near + P().far) * 0.5);
}
function setPlace(p) {
  place = p; try { localStorage.setItem('dl_ar_place', place); } catch (_) { }
  field.scale.setScalar(P().vox); camera.position.y = P().h;
  $('place').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === place ? 'true' : 'false'));
}

// ───────── 画面の上の表示 ─────────
const fx = $('fx'), fxg = fx.getContext('2d');
const beams = [];
function drawFx(dt) {
  const w = fx.width, h = fx.height, k = fx.width / innerWidth;
  fxg.clearRect(0, 0, w, h);
  for (let i = beams.length - 1; i >= 0; i--) {
    const b = beams[i]; b.t += dt; const a = 1 - b.t / 0.18;
    if (a <= 0) { beams.splice(i, 1); continue; }
    const x0 = innerWidth / 2 * k, y0 = (innerHeight - 70) * k, x1 = b.x * k, y1 = b.y * k;
    fxg.lineCap = 'round';
    fxg.strokeStyle = `rgba(116,211,247,${0.35 * a})`; fxg.lineWidth = 16 * k; fxg.beginPath(); fxg.moveTo(x0, y0); fxg.lineTo(x1, y1); fxg.stroke();
    fxg.strokeStyle = `rgba(255,255,255,${0.95 * a})`; fxg.lineWidth = 4 * k; fxg.beginPath(); fxg.moveTo(x0, y0); fxg.lineTo(x1, y1); fxg.stroke();
    fxg.fillStyle = `rgba(255,236,170,${a})`; fxg.beginPath(); fxg.arc(x1, y1, (b.hit ? 22 : 10) * k * (1 + b.t * 3), 0, Math.PI * 2); fxg.fill();
  }
}
function float(x, y, text, css) {
  const e = document.createElement('div'); e.className = 'float'; e.textContent = text; e.style.setProperty('--c', css || '#74d3f7');
  e.style.left = x + 'px'; e.style.top = y + 'px'; $('floats').appendChild(e); setTimeout(() => e.remove(), 950);
}
function toScreen(v) { tmp2.copy(v).project(camera); return { x: (tmp2.x * 0.5 + 0.5) * innerWidth, y: (-tmp2.y * 0.5 + 0.5) * innerHeight, front: tmp2.z < 1 }; }
function say(d, text) { const s = toScreen(d.center(tmp)); if (s.front) float(s.x, s.y - 40, text, d.def.css); }
let bigAt = -9;
function bigText(t) { bigAt = performance.now(); const e = $('big'); e.textContent = t; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); }
let toastT = 0;
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => e.classList.remove('on'), 3200); }
// 画面の外の子を指す矢印
const arrowEls = [];
function drawArrows() {
  const live = dots.filter(d => d.state === 'live' || d.state === 'appear');
  while (arrowEls.length < live.length) { const e = document.createElement('div'); e.className = 'arrow'; $('arrows').appendChild(e); arrowEls.push(e); }
  camera.updateMatrixWorld();
  arrowEls.forEach((e, i) => {
    const d = live[i];
    if (!d || !oriOK) { e.classList.remove('on'); return; }
    d.center(tmp).applyMatrix4(camera.matrixWorldInverse);
    if (tmp.z < 0) { tmp2.copy(tmp).applyMatrix4(camera.projectionMatrix); if (Math.abs(tmp2.x) < 0.95 && Math.abs(tmp2.y) < 0.95) { e.classList.remove('on'); return; } }
    let ang = Math.atan2(tmp.y, tmp.x); if (tmp.z > 0 && Math.abs(tmp.x) < 1e-3) ang = -Math.PI / 2;
    const cx = innerWidth / 2, cy = innerHeight / 2, rx = cx - 26, ry = cy - 110;
    const x = cx + Math.cos(ang) * rx, y = cy - Math.sin(ang) * ry;
    e.style.setProperty('--c', d.def.css);
    e.style.transform = `translate(${x}px,${y}px) translate(-10px,-11px) rotate(${-ang}rad)`;
    e.classList.add('on');
  });
}

// ───────── ゲームの進み ─────────
let started = false, phase = 'ready', clock = 0, left = GAME.seconds, elapsed = 0, spawnT = 0, count = 0, shots = 0, hits = 0, combo = 0, bestCombo = 0, golds = 0, spawned = 0, cool = 0, cd = 0, lastTick = 99;
const best = () => +(localStorage.getItem('dl_ar_shoot_best') || 0);
function showBest0() { const b = best(); $('best0').hidden = !b; $('best0').textContent = 'じこベスト ' + b + '体'; }
showBest0();
function hud() {
  $('time').textContent = Math.ceil(Math.max(0, left));
  $('time').classList.toggle('low', phase === 'play' && left <= 10);
  $('score').querySelector('b').textContent = count;
  const c = $('combo'); c.textContent = combo >= 3 ? combo + ' 連続！' : ''; c.classList.toggle('on', combo >= 3);
}
function reset() {
  dots.splice(0).forEach(d => d.remove());
  sparks.splice(0).forEach(m => field.remove(m));
  left = GAME.seconds; elapsed = 0; spawnT = 0.6; count = 0; shots = 0; hits = 0; combo = 0; bestCombo = 0; golds = 0; spawned = 0; lastTick = 99;
  phase = 'count'; cd = 0; hud();
}
function spawn() {
  const p = clamp(elapsed / GAME.seconds, 0, 1), pl = P(), demo = !oriOK;
  const spread = (demo ? Math.min(GAME.spread[0], 24) : ramp('spread', p)) * Math.PI / 180;
  const gold = spawned > 3 && Math.random() < 1 / GAME.goldEvery;
  const def = gold ? GOLD : pick(DOTS);
  let pos = null;
  for (let i = 0; i < 10 && !pos; i++) {
    const a = front + rnd(-spread, spread), dist = rnd(pl.near, pl.far) / pl.vox;
    const c = new THREE.Vector3(Math.sin(a) * dist, 0, Math.cos(a) * dist);
    if (dots.every(o => o.state === 'hit' || o.pos.distanceTo(c) > 20)) pos = c;
  }
  if (!pos) return;
  const d = new Dot(def); d.pos.copy(pos); d.home = pos.clone();
  d.life = ramp('life', p) * (gold ? 0.8 : 1) + 0.7;
  d.mover = Math.random() < ramp('move', p); d.spd = rnd(10, 16 + p * 14);
  tmp.copy(camera.position); field.worldToLocal(tmp); d.root.rotation.y = Math.atan2(tmp.x - pos.x, tmp.z - pos.z);
  dots.push(d); spawned++; sfx('appear');
}
function frameGame(dt) {
  if (phase === 'count') {
    const b = cd; cd += dt;
    for (const n of [0, 1, 2]) if (b < n + 0.2 && cd >= n + 0.2) { bigText(String(3 - n)); sfx('tick'); }
    if (b < 3.2 && cd >= 3.2) { bigText('スタート！'); sfx('go'); phase = 'play'; setFront(); }
    return;
  }
  if (phase !== 'play') return;
  left -= dt; elapsed += dt; cool -= dt;
  const sec = Math.ceil(left); if (sec <= 5 && sec < lastTick && sec > 0) { lastTick = sec; sfx('tick'); }
  const p = clamp(elapsed / GAME.seconds, 0, 1);
  const alive = dots.filter(d => d.state === 'live' || d.state === 'appear').length;
  spawnT -= dt;
  if (spawnT <= 0 && alive < Math.round(ramp('alive', p))) { spawn(); spawnT = ramp('gap', p) * rnd(0.7, 1.3); }
  if (alive === 0 && spawnT > 0.3) spawnT = 0.3;
  if (left <= 0) end();
  hud();
}
// 撃つ: 画面の x,y から まっすぐ 光を飛ばして、いちばん手前のドットに当てる
const ray = new THREE.Raycaster(), pt = new THREE.Vector2();
function aimAt(x, y) {
  pt.set(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1);
  ray.setFromCamera(pt, camera);
  let best = null, bt = Infinity;
  for (const d of dots) {
    if (d.state !== 'live' && d.state !== 'appear') continue;
    d.center(tmp);
    const t = tmp.clone().sub(ray.ray.origin).dot(ray.ray.direction);
    if (t <= 0) continue;
    const r = d.sh.H * 0.62 * P().vox * (d.def.gold ? 1.15 : 1);
    if (ray.ray.distanceSqToPoint(tmp) < r * r && t < bt) { bt = t; best = d; }
  }
  return best;
}
function shoot(x, y) {
  if (phase !== 'play' || cool > 0) return;
  cool = GAME.cooldown; shots++; audioOn(); sfx('pew');
  const d = aimAt(x, y);
  let tx = x, ty = y;
  if (d) {
    const s = toScreen(d.center(tmp)); tx = s.x; ty = s.y;
    d.hit(); count++; hits++; combo++; bestCombo = Math.max(bestCombo, combo);
    sfx('hit', combo); buzz(25);
    if (d.def.gold) {
      golds++; left = Math.min(GAME.maxSeconds, left + GAME.goldBonus); sfx('gold');
      float(s.x, s.y - 50, '+' + GAME.goldBonus + '秒！', '#ffd447');
    } else float(s.x, s.y - 50, combo >= 3 ? '+1 ' + combo + '連続' : '+1', d.def.css);
    setTimeout(() => { if (Math.random() < 0.6) float(s.x, s.y - 90, pick(HIT_LINES), d.def.css); }, 120);
  } else combo = 0;
  beams.push({ x: tx, y: ty, t: 0, hit: !!d });
  hud();
}
function end() {
  phase = 'end'; left = 0; hud(); sfx('end'); bigText('タイムアップ！');
  dots.forEach(d => { if (d.state === 'live' || d.state === 'appear') d.hide(); });
  shotWant = true;
  setTimeout(showResult, 1500);
}

// ───────── 結果 ─────────
const cap = document.createElement('canvas'), cg = cap.getContext('2d');
let shotWant = false, resURL = '', resBlob = null;
function composeShot() {
  const k = Math.min(1080 / innerWidth, 2, devicePixelRatio || 1);
  const W = cap.width = Math.round(innerWidth * k / 2) * 2, H = cap.height = Math.round(innerHeight * k / 2) * 2;
  if (camOn && video.videoWidth) {
    const vr = video.videoWidth / video.videoHeight, cr = W / H; let sw, sh, sx, sy;
    if (vr > cr) { sh = video.videoHeight; sw = sh * cr; sx = (video.videoWidth - sw) / 2; sy = 0; } else { sw = video.videoWidth; sh = sw / cr; sx = 0; sy = (video.videoHeight - sh) / 2; }
    cg.drawImage(video, sx, sy, sw, sh, 0, 0, W, H);
  } else { const gr = cg.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#14224a'); gr.addColorStop(1, '#03060f'); cg.fillStyle = gr; cg.fillRect(0, 0, W, H); }
  cg.drawImage(canvas, 0, 0, W, H);
}
function finishCard() {
  const W = cap.width, H = cap.height, k = W / innerWidth;
  cg.fillStyle = 'rgba(3,6,15,.55)'; cg.fillRect(0, H * 0.3, W, H * 0.34);
  cg.textAlign = 'center'; cg.textBaseline = 'middle';
  cg.fillStyle = '#fff'; cg.shadowColor = '#74d3f7'; cg.shadowBlur = 14 * k;
  cg.font = `400 ${24 * k}px "DotGothic16","Hiragino Sans",sans-serif`; cg.fillText('ドットを撃て！ ' + GAME.seconds + '秒チャレンジ', W / 2, H * 0.36);
  cg.shadowColor = '#f6b65c'; cg.shadowBlur = 24 * k;
  cg.font = `400 ${84 * k}px "DotGothic16","Hiragino Sans",sans-serif`; cg.fillText(count + '体', W / 2, H * 0.46);
  cg.shadowBlur = 0; cg.fillStyle = '#f6b65c';
  cg.font = `400 ${26 * k}px "DotGothic16","Hiragino Sans",sans-serif`; cg.fillText(rankOf(count), W / 2, H * 0.56);
  cg.textAlign = 'right'; cg.fillStyle = 'rgba(255,255,255,.8)'; cg.font = `400 ${14 * k}px "DotGothic16",sans-serif`;
  cg.fillText('デジログAR  digilog-jp.com', W - 12 * k, H - 16 * k);
}
const rankOf = n => RANKS.find(r => n >= r[0])[1];
function showResult() {
  const prev = best(), isNew = count > prev;
  if (isNew) { try { localStorage.setItem('dl_ar_shoot_best', String(count)); } catch (_) { } sfx('fanfare'); }
  $('rNum').firstChild.textContent = count;
  $('rRank').textContent = rankOf(count);
  $('rNew').hidden = !(isNew && count > 0);
  $('rInfo').textContent = `命中 ${shots ? Math.round(hits / shots * 100) : 0}%　いちばん長い連続 ${bestCombo}　金のドット ${golds}体` + (isNew ? '' : `　じこベスト ${prev}体`);
  finishCard();
  cap.toBlob(b => {
    resBlob = b; if (resURL) URL.revokeObjectURL(resURL); resURL = b ? URL.createObjectURL(b) : '';
    $('rImg').src = resURL; $('rImg').hidden = !b;
    const name = 'digilog-ar-shoot-' + count + '.jpg'; $('rSave').href = resURL; $('rSave').download = name;
    const file = b && new File([b], name, { type: 'image/jpeg' });
    $('rShare').hidden = !(file && navigator.canShare && navigator.canShare({ files: [file] }));
    $('rShare').onclick = async () => { try { await navigator.share({ files: [file], title: 'デジログAR ドットを撃て！', text: GAME.seconds + '秒で ' + count + '体 たおした！ #デジログ' }); } catch (e) { } };
  }, 'image/jpeg', 0.9);
  $('result').hidden = false; showBest0();
}

// ───────── 操作 ─────────
let aimLock = null;
canvas.addEventListener('pointerdown', e => {
  if (!started) return;
  audioOn();
  if (oriOK) shoot(innerWidth / 2, innerHeight / 2); else shoot(e.clientX, e.clientY);
});
$('fire').addEventListener('pointerdown', e => { e.preventDefault(); audioOn(); if (oriOK || !lastTap) shoot(innerWidth / 2, innerHeight / 2); else shoot(lastTap.x, lastTap.y); });
let lastTap = null;
addEventListener('pointermove', e => { lastTap = { x: e.clientX, y: e.clientY }; });
async function start(withCam) {
  if (started) return;
  audioOn();
  $('intro').hidden = true; document.body.classList.add('run'); started = true;
  if (withCam) { const o = startOrientation(); await startCamera(); await o; if (!camOn) toast('カメラが使えませんでした。SafariやChromeで開くと使えることがあります'); }
  setTimeout(() => {
    if (!oriOK) { document.body.classList.add('demo'); $('hint').textContent = (camOn ? '傾きセンサーが使えないので、見本の向きで あそびます。' : '') + 'ドットを 押して 撃とう'; $('fire').hidden = true; }
    else setFront();
    reset();
  }, 700);
}
$('go').onclick = () => start(true);
$('demo').onclick = () => start(false);
$('again').onclick = () => { $('result').hidden = true; audioOn(); setFront(); reset(); };
$('center').onclick = () => { setFront(); toast(oriOK ? '今 向いている方を 正面にしました' : '傾きセンサーが使えないので、見本の向きのままです'); };
$('place').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setPlace(b.dataset.p); toast(place === 'desk' ? '机の上の 大きさに しました' : '床の上の 大きさに しました'); });
$('mute').onclick = () => { const m = $('mute'); m.setAttribute('aria-pressed', m.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); };
setPlace(place);

// ───────── 毎フレーム ─────────
function onResize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.fov = w < h ? 62 : 46; camera.updateProjectionMatrix();
  const k = Math.min(devicePixelRatio || 1, 2); fx.width = Math.round(w * k); fx.height = Math.round(h * k);
}
addEventListener('resize', onResize); onResize();
let last = performance.now(), slowT = 0, level = 0;
renderer.setAnimationLoop(now => {
  const raw = (now - last) / 1000, dt = Math.min(0.05, raw); last = now;
  if (started && level < 2) { slowT = raw > 0.04 ? slowT + raw : Math.max(0, slowT - raw * 0.5); if (slowT > 1.5) { slowT = 0; level++; pxr = level === 1 ? 1 : 0.75; renderer.setPixelRatio(pxr); onResize(); } }
  if (oriOK) { camera.position.set(0, P().h, 0); applyOrientation(); } else demoCamera();
  if (started) frameGame(dt);
  for (let i = dots.length - 1; i >= 0; i--) if (!dots[i].update(dt)) { dots[i].remove(); dots.splice(i, 1); }
  tickSparks(dt);
  // 照準に ドットが 重なったら 金色に
  const lock = oriOK && phase === 'play' && !!aimAt(innerWidth / 2, innerHeight / 2);
  if (lock !== aimLock) { aimLock = lock; $('aim').classList.toggle('lock', lock); }
  renderer.render(scene, camera);
  if (shotWant) { shotWant = false; composeShot(); }
  drawFx(dt);
  if (started) drawArrows();
});
// テスト用(画面なしの確認で使う)
window.__shoot = { get state() { return { phase, left, count, shots, dots: dots.length, oriOK, front }; }, aimAt, shoot, dots, camera, toScreen, end };
