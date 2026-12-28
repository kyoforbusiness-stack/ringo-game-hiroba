// Each game keeps its own signal tones and shares this context with UI sounds.
let muted = false, audio = null;

function gameFeel(onMute) {
  const stage = document.getElementById('stage');
  const button = document.getElementById('mute');
  const key = 'digilog.muted';
  let motion, message;

  function unlock() {
    try {
      audio ||= new (window.AudioContext || window.webkitAudioContext)();
      if (audio.state !== 'running') audio.resume().catch(() => {});
    } catch {} // Sound is optional.
  }

  const tones = new Set();
  function silence() {
    for (const osc of tones) osc.stop();
    tones.clear();
  }
  function tone(from, duration, delay = 0, type = 'triangle', volume = .085, to = from) {
    if (muted) return;
    unlock();
    if (!audio) return;
    const t = audio.currentTime + delay;
    let osc, gain;
    try {
      osc = audio.createOscillator();
      gain = audio.createGain();
    } catch { return; } // Keep input and round transitions running without sound.
    osc.type = type;
    osc.frequency.setValueAtTime(from, t);
    if (from !== to) osc.frequency.exponentialRampToValueAtTime(to, t + duration);
    gain.gain.setValueAtTime(volume, t);
    gain.gain.exponentialRampToValueAtTime(.0001, t + duration);
    osc.connect(gain).connect(audio.destination);
    tones.add(osc);
    osc.onended = () => tones.delete(osc);
    osc.start(t);
    osc.stop(t + duration);
  }
  function tick(from, to, duration, delay = 0) {
    tone(from, duration, delay, 'triangle', .085, to);
  }

  function render() {
    button.textContent = muted ? '🔇' : '🔊';
    button.setAttribute('aria-pressed', String(!muted));
    button.setAttribute('aria-label', '効果音');
  }
  muted = lsGet(key, '0') === '1';
  render();
  document.addEventListener('pointerdown', unlock, {once:true, capture:true});
  button.onclick = e => {
    e.stopPropagation();
    muted = !muted;
    lsSet(key, muted ? '1' : '0');
    render();
    if (muted) silence();
    onMute?.();
    tick(720, 360, .08);
  };
  stage.addEventListener('pointerdown', e => {
    if (e.target.closest('#mute')) return;
    if (e.target.closest('button')) tick(1550, 410, .038);
    else tick(540, 170, .07);
  }, true);

  let freezeTimer;
  function unfreeze() {
    clearTimeout(freezeTimer);
    stage.classList.remove('hit-stop');
  }
  function hit() {
    if (!stage.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    motion?.cancel();
    unfreeze();
    stage.classList.add('hit-stop');
    freezeTimer = setTimeout(unfreeze, 34);
    motion = stage.animate([
      {translate:'0 0'}, {translate:'0 0', offset:.28},
      {translate:'2px 0'}, {translate:'-1px 0'}, {translate:'0 0'}
    ], 120);
  }
  function result(ok, miss) {
    message = ok ? '' : miss;
    if (ok) {
      hit();
      tick(740, 620, .09);
      tick(1100, 990, .13, .065);
    } else tick(310, 95, .16);
  }
  function retry(detail, restart) {
    if (message) {
      const line = document.createElement('strong');
      line.className = 'miss-line';
      line.textContent = message;
      detail.prepend(line);
    }
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'start retry';
    btn.textContent = 'もう一回';
    btn.onclick = () => {
      motion?.cancel();
      unfreeze();
      silence();
      restart();
    };
    return btn;
  }
  return {hit, result, retry, tone, unlock};
}
