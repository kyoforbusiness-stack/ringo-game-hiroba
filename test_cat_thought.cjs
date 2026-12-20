'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),test=require('node:test'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'prototypes/cat-thought.html'),'utf8');
function script(id){const m=html.match(new RegExp('<script[^>]*id="'+id+'"[^>]*>([\\s\\S]*?)</script>'));assert(m,id);return m[1]}
const sample=JSON.parse(script('cat-game-data'));
const sandbox=vm.createContext({});
vm.runInContext(script('cat-game-core')+'\nthis.game=CatGame;',sandbox);
const game=sandbox.game;
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32}}
test('5問・各分類1択・正解は1件・最大1件の長文正解',()=>{
  for(let i=0;i<1000;i++){
    const round=game.createRound(sample,{},rng(i));
    assert.equal(round.length,5); assert.equal(new Set(round.map(q=>q.scene.id)).size,5);
    assert(round.filter(q=>sample.lines.find(o=>o.id===q.correctId).category===4).length<=1);
    for(const q of round){
      assert.equal(q.options.length,4);assert.equal(new Set(q.options.map(o=>o.id)).size,4);
      assert.equal(new Set(q.options.map(o=>o.text)).size,4);
      assert.equal(new Set(q.options.map(o=>o.category)).size,4);
      assert.equal(q.options.filter(o=>o.id===q.correctId).length,1);
      for(const o of q.options) assert((o.id===q.correctId?q.scene.answers:q.scene.distractors)[o.category].includes(o.id));
    }
  }
});
test('同じ場面の前回の4択が次回は1件も重複しない',()=>{
  const random=rng(42);let previous={};
  for(let i=0;i<100;i++){
    const round=game.createRound(sample,previous,random);
    for(const q of round) assert(q.options.every(o=>!(previous[q.scene.id]||[]).includes(o.id)));
    previous=game.nextHistory(previous,round);
  }
});
test('長文が正解として選ばれる頻度は他の各分類より低い',()=>{
  const counts=[0,0,0,0],random=rng(123);
  for(let i=0;i<4000;i++) for(const q of game.createRound(sample,{},random)){const c=q.options.find(o=>o.id===q.correctId).category;counts[c-1]++}
  assert(counts[3]>0&&counts[3]<Math.min(...counts.slice(0,3)),counts.join(','));
  assert(counts[3]/20000<0.11); console.log('正解カテゴリの抽選数（実測プレイヤー正解率ではない）:',counts.join('/'));
});
test('不正データの拒否と72件への置き換え可能性',()=>{
  for(const modify of [
    d=>d.lines.push({...d.lines[0],id:'dup'}),
    d=>d.lines[0].category=2,
    d=>d.scenes[0].answers['1'].pop(),
    d=>d.scenes[0].distractors['1'].push(d.scenes[0].answers['1'][0]),
    d=>d.scenes.pop()
  ]) {const d=structuredClone(sample);modify(d);assert.throws(()=>game.validate(d))}
  const d=structuredClone(sample);
  while(d.lines.length<72){let i=d.lines.length;d.lines.push({id:'new-'+i,category:i%4+1,text:'差し替えテスト '+i})}
  for(const l of d.lines.slice(sample.lines.length))d.scenes[0].distractors[l.category].push(l.id);
  assert.equal(game.validate(d).size,72);assert.equal(game.createRound(d,{},rng(12)).length,5);
});
test('映像3秒・実際の選択肢表示から7秒・期限境界・二重加算防止',()=>{
  const q=game.createRound(sample,{},rng(12))[0];
  const watch=game.startQuestion(100);assert.equal(watch.deadline,3100);
  assert.equal(game.resolve(watch,q,q.correctId,500),watch);
  assert.equal(game.openAnswer(watch,3099),watch);
  const answer=game.openAnswer(watch,3200);assert.equal(answer.deadline,10200);
  assert.equal(game.resolve(answer,q,'bad-id',3300),answer);
  const win=game.resolve(answer,q,q.correctId,10199);
  assert.equal(win.answer.correct,true);
  assert.equal(game.resolve(win,q,q.correctId,10199),win);
  const timeout=game.resolve(answer,q,q.correctId,10200);
  assert.equal(timeout.answer.id,null);assert.equal(timeout.answer.correct,false);
  const wrong=q.options.find(o=>o.id!==q.correctId);
  assert.equal(game.resolve(answer,q,wrong.id,3300).answer.correct,false);
});
// Simulate actual UI script, DOM events and a manually advanced animation clock.
function boot(data=sample,storage=new Map(),videoFailure=false){
  let clock=0,seq=0,timers=new Map(),frames=new Map();
  const ids={};
  class Element{
    constructor(){this.hidden=false;this.disabled=false;this.textContent='';this.children=[];this.dataset={};this.style={};this.listeners={};const classes=new Set();this.classList={add:(...v)=>v.forEach(x=>classes.add(x)),remove:(...v)=>v.forEach(x=>classes.delete(x)),toggle:(x,b)=>b?classes.add(x):classes.delete(x),contains:x=>classes.has(x)};}
    append(...v){this.children.push(...v)} replaceChildren(...v){this.children=[...v]}
    addEventListener(evt,fn){this.listeners[evt]=fn} setAttribute(){} removeAttribute(){} pause(){this.paused=true} load(){}
    play(){if(videoFailure){this.onerror?.();return Promise.resolve()}this.onplaying?.();return Promise.resolve()}
    click(){if(!this.disabled)this.listeners.click?.()}
  }
  for(const m of html.matchAll(/id="([^"]+)"/g))ids[m[1]]=new Element();
  ids['cat-game-data'].textContent=JSON.stringify(data);
  const context=vm.createContext({
    document:{getElementById:id=>ids[id],createElement:()=>new Element()},
    performance:{now:()=>clock},
    requestAnimationFrame:fn=>{frames.set(++seq,fn);return seq},cancelAnimationFrame:id=>frames.delete(id),
    setTimeout:(fn,ms)=>{timers.set(++seq,{fn,due:clock+ms});return seq},clearTimeout:id=>timers.delete(id),
    sessionStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
    console
  });
  vm.runInContext(script('cat-game-core')+'\n'+script('cat-game-ui'),context);
  const step=ms=>{
    clock+=ms;
    for(const [id,timer] of [...timers])if(timer.due<=clock){timers.delete(id);timer.fn()}
    const batch=[...frames];frames.clear();for(const [,fn] of batch)fn(clock);
  };
  return {ids,step,storage};
}
test('UI: 5問を回答・誤答・時間切れで完走し、再試行・動画失敗からの仮映像復帰',()=>{
  const modified=structuredClone(sample);for(const s of modified.scenes)s.videoSrc='sample-not-included.mp4';
  const {ids,step,storage}=boot(modified,new Map(),true);
  ids['start-button'].click();
  for(let i=0;i<5;i++){
    assert.equal(ids.play.hidden,false);assert.equal(ids.choices.hidden,true);
    assert.equal(ids.placeholder.hidden,false);
    step(2999);assert.equal(ids.choices.hidden,true);
    step(1);assert.equal(ids.choices.hidden,false);assert.equal(ids.choices.children.length,4);
    assert.equal(ids.time.textContent,'7.0秒');
    const correct=ids.choices.children.find(b=>!b.dataset.id.startsWith('other-'));
    const wrong=ids.choices.children.find(b=>b.dataset.id.startsWith('other-'));
    if(i===0||i===4){correct.click();correct.click()}else if(i===2)wrong.click();else step(7000);
    assert(ids.choices.children.every(b=>b.disabled));
    step(1100);
  }
  assert.equal(ids.result.hidden,false);
  assert.equal(ids['result-list'].children.length,5);
  assert.equal(ids.score.textContent,'2 / 5');
  assert.match(ids['result-list'].children[1].children[0].textContent,/時間切れ/);
  assert(storage.size>0);ids.retry.click();assert.equal(ids.play.hidden,false);
  assert.equal(ids.choices.hidden,true);
  assert.equal(ids.progress.textContent,'1 / 5 問');
});

test('UI: 設定動画の再生開始から3秒後に停止し選択肢を表示',()=>{
  const modified=structuredClone(sample);for(const s of modified.scenes)s.videoSrc='owned-example.mp4';
  const {ids,step}=boot(modified);
  ids['start-button'].click();
  assert.equal(ids.video.hidden,false);assert.equal(ids.placeholder.hidden,true);
  step(2999);assert.equal(ids.choices.hidden,true);
  step(1);assert.equal(ids.video.paused,true);
  assert.equal(ids.video.hidden,false);assert.equal(ids.choices.hidden,false);
  assert.equal(ids['media-tag'].textContent,'停止');
});
