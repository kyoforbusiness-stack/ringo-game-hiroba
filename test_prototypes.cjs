const fs=require('fs'),vm=require('vm'),assert=require('assert');
const root=require('path').join(__dirname,'prototypes');
function boot(file, saved=new Map(),seed=12345){
 const html=fs.readFileSync(root+'/'+file,'utf8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1];
 const nodes={};for(const m of html.matchAll(/id="([^"]+)"/g))nodes[m[1]]={value:'',disabled:false,innerHTML:'',textContent:'',focus(){}};
 const handlers={},doc={getElementById(id){if(id==='prompt'&&nodes.creation?.innerHTML){const m=nodes.creation.innerHTML.match(/<textarea[^>]*>([\s\S]*?)<\/textarea>/);if(m&&!nodes.prompt)nodes.prompt={value:m[1],focus(){}}}return nodes[id]||null},addEventListener(type,fn){handlers[type]=fn}};
 const math=Object.create(Math);math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32};
 let timers=new Map(),id=0;
 const context=vm.createContext({document:doc,localStorage:{getItem:k=>saved.get(k)||null,setItem:(k,v)=>saved.set(k,v),removeItem:k=>saved.delete(k)}, Math:math,confirm:()=>true,setInterval:(fn)=>{timers.set(++id,fn);return id},clearInterval:i=>timers.delete(i),console});
 vm.runInContext(code,context,{filename:file});
 const read=x=>vm.runInContext(x,context);
 const action=x=>{handlers.click({target:{closest:()=>({dataset:{act:x},disabled:false})}})};
 const fight=()=>{action('start');assert(read('!!run'));let i=0;while(timers.size&&i++<200)for(const f of [...timers.values()])f();assert(i<200,'battle fails to finish');assert(!read('run'));};
 const snap=()=>{};
 return {read,action,fight,doc,nodes,saved,snap};
}
const files=['twilight-mine.html','mahoroba-lineage.html','script-arena.html'];
{
 const t=boot(files[0]);t.snap('mine-initial');assert.equal(t.read('s.best'),0);t.fight();assert.equal(t.read('s.best'),1);assert(t.read('s.bag.length')>=3);const id=t.read('s.bag[0].id');t.action('equip:'+id);assert(t.read('s.eq.some(i=>i.id==='+id+')'));t.action('build:1');assert.equal(t.read('s.build'),1);t.action('tab:forge');t.action('forge');assert.equal(t.read('s.forge'),1);t.action('tab:relic');t.snap('mine-relic');for(let i=0;i<15;i++){t.fight();t.action('tab:gear');let gear=t.read('s.bag.filter(i=>power(i)>power(s.eq[i.slot])).sort((a,b)=>power(b)-power(a)).map(i=>i.id)');if(gear.length)t.action('equip:'+gear[0]);t.action('forge')};assert(t.read('s.best')>=5);const b=boot(files[0],t.saved);assert.equal(b.read('s.best'),t.read('s.best'));console.log('PASS 1: first clear, gear equip, build, forge, relic tab, 16 runs, persisted; max floor',t.read('s.best'));
}
{
 const t=boot(files[1]);t.snap('lineage-initial');t.action('tab:breed');t.action('parent:1');t.action('parent:2');assert.equal(t.read('parents.length'),2);assert(t.read('cost()')<=15);assert(t.read('s.ess')<t.read('cost()'));t.fight();assert(t.read('s.ess')>=15);t.action('parent:1');t.action('parent:2'); // toggle off prior selection
 t.action('parent:1');t.action('parent:2');t.action('fuse');assert.equal(t.read('s.maxgen'),2);assert(t.read('s.mon.length')>=3);assert(t.read('mBy(s.lead).g')===2);assert(t.read('mBy(1)&&mBy(2)'));t.action('tab:goal');t.action('goal:2');assert(t.read('goalDone(2)'));let e=t.read('s.ess');t.action('claim');assert(t.read('s.ess')>e);t.action('research');t.action('tab:roster');t.snap('lineage-roster');for(let i=0;i<12;i++){t.fight();t.action('research');if(t.read('s.mon.length')>=4){let p=t.read('s.mon.filter(m=>m.id!==s.lead).sort((a,b)=>b.g-a.g||b.a-a.a)[0].id');t.action('clearparents');t.action('parent:'+t.read('s.lead'));t.action('parent:'+p);t.action('fuse')}}assert(t.read('s.best')>=3);assert(t.read('s.maxgen')>=3);const b=boot(files[1],t.saved);assert.equal(b.read('s.maxgen'),t.read('s.maxgen'));console.log('PASS 2: expedition, recruit, fuse, retain parents, goal, release safety, research, persisted; depth',t.read('s.best'),'generation',t.read('s.maxgen'));
}
{
 const t=boot(files[2]);t.snap('arena-initial');let prompt=t.doc.getElementById('prompt');prompt.value='雷を操る魔導士 <script>alert(1)</script>';t.action('create');assert.equal(t.read('s.char.t'),2);assert(t.nodes.creation.innerHTML.includes('&lt;script&gt;'));t.action('slot:0');t.action('skill:3');t.action('down:0');assert.equal(t.read('s.order[1]'),3);t.action('up:1');assert.equal(t.read('s.order[0]'),3);t.fight();assert.equal(t.read('s.wins+s.loss+s.draw'),1);for(let i=0;i<8;i++)t.fight();assert.equal(t.read('s.wins+s.loss+s.draw'),9);assert.equal(t.read('s.history.length'),9);t.action('tab:history');t.snap('arena-history');let b=boot(files[2],t.saved);assert.equal(b.read('s.rounds'),9);assert.deepEqual(Array.from(b.read('s.order')),Array.from(t.read('s.order')));console.log('PASS 3: prompt/type & escaping, skill reorder, nine matches, history, persisted; outcomes',t.read('[s.wins,s.loss,s.draw]'));
}
{
 const t=boot(files[0]);for(let i=0;i<12;i++)t.fight();assert(t.read("news.some(x=>x.includes('負傷'))")||t.read("result.includes('帰還')"),'unupgraded miner should lose');const rarity=t.read("Array.from(new Set(Array.from({length:1000},()=>drop(5).r))).length");const quality=t.read("Array.from(new Set(Array.from({length:1000},()=>drop(5).q))).length");assert.equal(rarity,5);assert.equal(quality,4);t.action('reset');assert.equal(t.read('s.best'),0);console.log('PASS 1 extra: loss, all rarity/quality outcomes, reset');
}
{
 const t=boot(files[1]);t.read('s.best=30;s.floor=31');t.fight();assert(t.read("result.includes('帰還')"));assert(t.read('s.ess>12'));const total=t.read('s.mon.length');t.action('release:1');assert.equal(t.read('s.mon.length'),total);t.action('release:2');assert.equal(t.read('s.mon.length'),total-1);t.action('reset');assert.equal(t.read('s.best'),0);console.log('PASS 2 extra: loss rewards, active monster protected, release reserve, reset');
}
{
 const t=boot(files[2]);t.read('s.order=[2,2,2,2]');t.fight();assert(t.read('s.loss')===1);assert(t.read('s.exp')===1);t.read('s.order=[1,1,1,1]');t.fight();assert(t.read("news.some(x=>x.includes('気力不足'))")||t.read('s.rounds===2'));t.action('reset');assert.equal(t.read('s.rounds'),0);console.log('PASS 3 extra: losing strategy, insufficient energy fallback, reset');
}

// Integration checks: preserve formal game routes and isolate trial keys.
const top=fs.readFileSync(require('path').join(__dirname,'index.html'),'utf8');
const hub=fs.readFileSync(root+'/index.html','utf8');
// AdSense審査対策（2026-12-28）: トップから試作品の部屋への導線は外す。部屋そのものは直接URLで残す。
assert(!top.includes('prototypes/'));
assert(!top.includes('data-genre="prototype"'));
assert.equal(new Set([...top.matchAll(/<a class="game"[^>]*href="(games\/no\d{3}\.html)"/g)].map(m=>m[1])).size,38);
assert(top.includes('href="sengoku.html"'));
assert(top.includes('href="games/no033.html"'));
const keys=new Set();
for(const name of [...files,'sengoku-trial.html']){
 const html=fs.readFileSync(root+'/'+name,'utf8');
 assert(hub.includes('href="'+name+'"'));
 assert(html.includes('href="index.html">← 試作品の部屋'));
 assert(html.includes('開発中・試作版'));
 assert(!html.includes('firestore.googleapis.com'));
 const m=html.match(/(?:KEY=|const key = )['"](digilog[.-]prototype[.-][^'"]+)['"]/);
 assert(m,'isolated key for '+name);keys.add(m[1]);
 // Compile all inline scripts without executing.
 for(const match of html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)) new vm.Script(match[1],{filename:name});
}
assert.equal(keys.size,4);
console.log('PASS integration: 37 official games, 4 prototypes, direct back links, isolated storage and JS syntax');
