/* デジログ共通：スコア入りストーリー画像シェア（1080×1920）
   結果画面のシェア文言（各ゲームの shareText()）を使い、縦長カード画像を生成して
   Web Share API (files) で共有する。非対応環境では画像ダウンロード＋文言コピーに落とす。
   最終的な投稿操作は利用者本人が行う。 */
(function () {
  'use strict';

  function onReady(f) {
    if (document.readyState !== 'loading') f();
    else document.addEventListener('DOMContentLoaded', f);
  }

  onReady(function () {
    var foot = document.querySelector('.foot');
    if (!foot || document.getElementById('dlStoryBtn')) return;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'dlStoryBtn';
    btn.textContent = '📸 スコアをストーリーにシェア';
    btn.style.cssText = 'background:linear-gradient(45deg,#f09433,#e6683c,#dc2743,#cc2366,#bc1888);' +
      'color:#fff;border:none;border-radius:6px;padding:3px 10px;margin:0 8px;cursor:pointer;font:inherit';
    foot.appendChild(btn);
    btn.addEventListener('click', shareStory);
  });

  function gameName() {
    var t = document.querySelector('meta[property="og:title"]');
    var s = t ? t.getAttribute('content') : document.title;
    return (s || 'デジログ').replace(/｜.*$/, '').trim();
  }

  function shareLine() {
    try {
      if (typeof window.shareText === 'function') {
        return window.shareText().replace(/\s*#デジログ\s*/g, '').trim();
      }
    } catch (e) {}
    return '';
  }

  function logoUrl() {
    var s = document.querySelector('script[src$="digilog-story.js"]');
    if (!s) return null;
    return s.src.replace(/digilog-story\.js($|\?.*$)/, 'logo.png$1');
  }

  function wrapText(ctx, text, maxWidth) {
    var lines = [], cur = '';
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (ch === '\n') { lines.push(cur); cur = ''; continue; }
      if (cur && ctx.measureText(cur + ch).width > maxWidth) { lines.push(cur); cur = ch; }
      else cur += ch;
    }
    if (cur) lines.push(cur);
    return lines;
  }

  function makeCard(done) {
    var W = 1080, H = 1920;
    var canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    var ctx = canvas.getContext('2d');

    var grad = ctx.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, '#22355c'); grad.addColorStop(0.55, '#1b2a4a'); grad.addColorStop(1, '#101a30');
    ctx.fillStyle = grad; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#c9a227'; ctx.lineWidth = 10; ctx.strokeRect(36, 36, W - 72, H - 72);
    ctx.lineWidth = 3; ctx.strokeRect(60, 60, W - 120, H - 120);

    var name = gameName();
    var line = shareLine();
    // shareText は『ゲーム名』スコア… の形。カードでは名前を大きく出し、残りをスコア行にする。
    var score = line.replace(/^『[^』]*』/, '').trim();

    function draw(logo) {
      var y = 210;
      if (logo) {
        var s = 300 / Math.max(logo.width, logo.height);
        var lw = logo.width * s, lh = logo.height * s;
        ctx.drawImage(logo, (W - lw) / 2, y, lw, lh);
        y += lh + 90;
      } else {
        ctx.fillStyle = '#fff4d6'; ctx.textAlign = 'center';
        ctx.font = '700 72px sans-serif'; ctx.fillText('デジログ', W / 2, y + 80);
        y += 190;
      }
      ctx.textAlign = 'center';
      ctx.fillStyle = '#c9a227';
      ctx.font = '700 44px sans-serif';
      ctx.fillText('DIGILOG', W / 2, y); y += 130;

      ctx.fillStyle = '#ffffff';
      var nameSize = 118;
      ctx.font = '700 ' + nameSize + 'px sans-serif';
      while (nameSize > 56 && ctx.measureText(name).width > W - 200) {
        nameSize -= 8; ctx.font = '700 ' + nameSize + 'px sans-serif';
      }
      var nameLines = wrapText(ctx, name, W - 200);
      nameLines.forEach(function (ln) { ctx.fillText(ln, W / 2, y); y += nameSize * 1.25; });
      y += 60;

      if (score) {
        ctx.fillStyle = '#ffe28d';
        var ss = 84;
        ctx.font = '700 ' + ss + 'px sans-serif';
        while (ss > 44 && ctx.measureText(score).width > W - 180) {
          ss -= 6; ctx.font = '700 ' + ss + 'px sans-serif';
        }
        wrapText(ctx, score, W - 180).forEach(function (ln) { ctx.fillText(ln, W / 2, y); y += ss * 1.3; });
      }

      ctx.fillStyle = '#b7ccff';
      ctx.font = '700 46px sans-serif';
      ctx.fillText('デジタルなのに、アナログっぽい。', W / 2, H - 260);
      ctx.fillStyle = '#8ca0c8';
      ctx.font = '40px sans-serif';
      ctx.fillText(location.origin + location.pathname, W / 2, H - 180);
      done(canvas);
    }

    var url = logoUrl();
    if (!url) { draw(null); return; }
    var img = new Image();
    img.onload = function () { draw(img); };
    img.onerror = function () { draw(null); };
    img.src = url;
  }

  function shareStory() {
    var text = (shareLine() || ('『' + gameName() + '』で遊んだ！')) +
      ' #デジログ ' + location.origin + location.pathname;
    makeCard(function (canvas) {
      canvas.toBlob(function (blob) {
        if (!blob) return;
        var file = new File([blob], 'digilog-score.png', { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], text: text }).catch(function () {});
        } else {
          var a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = 'digilog-score.png';
          a.click();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
          if (navigator.clipboard) navigator.clipboard.writeText(text).catch(function () {});
          alert('画像を保存しました。Instagramのストーリーに貼ってね');
        }
      }, 'image/png');
    });
  }
})();
