// 書き出し: node build.js <作品名> sheet out.png 1 2 3...  /  node build.js <作品名> video out.mp4 [音声.wav] [横幅=1080] [crf=16]
'use strict';
const { spawn, fork } = require('child_process'), os = require('os'), fs = require('fs'), path = require('path');
const FPS = 30, name = process.argv[2], ep = require(`./episodes/${name}/episode.js`), { W, H, T } = ep, N = T * FPS;
const ff = (args, stdin) => spawn('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: [stdin ? 'pipe' : 'ignore', 'inherit', 'inherit'] });
if (process.argv[3] === 'part') { const [a, b, f] = process.argv.slice(4); const fd = fs.openSync(f, 'w'); for (let i = +a; i < +b; i++) fs.writeSync(fd, ep.render(i / FPS)); fs.closeSync(fd); }
else if (process.argv[3] === 'sheet') { const ts = process.argv.slice(5).map(Number), c = Math.min(ts.length, 6), z = ts.length < 4 ? 3 : 2, p = ff(['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-i', '-', '-vf', `scale=iw*${z}:ih*${z}:flags=neighbor,tile=${c}x${Math.ceil(ts.length / c)}`, '-frames:v', '1', process.argv[4]], true); for (const t of ts) p.stdin.write(Buffer.from(ep.render(t))); p.stdin.end(); }
else (async () => {
  const [out, wav, width = 1080, crf = 16] = process.argv.slice(4), n = os.cpus().length, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'dot-')), parts = [], K = n * 3;
  let next = 0; const jobs = [...Array(K)].map((_, i) => [Math.round(i * N / K), Math.round((i + 1) * N / K), path.join(dir, `${i}.raw`)]); jobs.forEach(j => parts.push(j[2]));
  await Promise.all([...Array(n)].map(async () => { while (next < K) { const j = jobs[next++]; await new Promise((ok, ng) => fork(__filename, [name, 'part', ...j]).on('exit', c => c ? ng(new Error('render failed')) : ok())); } }));
  const p = ff(['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-r', FPS, '-i', `concat:${parts.join('|')}`, ...(wav ? ['-i', wav, '-c:a', 'aac', '-b:a', '160k', '-shortest'] : []), '-vf', `scale=${width}:-2:flags=neighbor:out_color_matrix=bt709:out_range=tv`, '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out]);
  p.on('exit', c => { fs.rmSync(dir, { recursive: true }); process.exit(c); });
})().catch(e => { console.error(e); process.exit(1); });
