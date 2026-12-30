// Node 18+ built-ins only. Runs actual embedded JS with a small DOM stand-in.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const read=name=>fs.readFileSync(__dirname+'/'+name,'utf8');
const d=JSON.parse(read('results.json')),doc=read('chair_birth.html');
const dom=Object.create(null);
for(const [,id] of doc.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={checked:false,value:'',textContent:'',innerHTML:'',setAttribute(k,v){this[k]=v},scrollIntoView(){}};
}
let cb=null;
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}},
  setInterval(fn){assert.equal(cb,null);cb=fn;return 1}, clearInterval(){cb=null}});
const js=s=>vm.runInContext(s,ctx),take=s=>JSON.parse(js('JSON.stringify('+s+')')),click=k=>dom[k].onclick();
js(doc.split('<script>')[1].split('</script>')[0]);
assert.deepEqual(take('hist'),d.histogram);
assert.equal(dom.traj.textContent,'7 → 5 → 3 → 1');
for(const [s,ref] of Object.entries(d.cases)){
 const v=take("analyze('"+s+"')");
 for(const [key,answer] of Object.entries(ref))assert.deepEqual(v[key],answer);
 for(const i of v.tags[0]){
  const p=v.paths[i];
  assert.equal(p.ok,ref.survivors.includes(i));
  if(!p.ok)assert(p.path.length<=3);
  else assert.equal(p.path.length,13);
 }
}
click('c4');click('reveal');assert.match(dom.guess.textContent,/留下了/);
click('c7');assert.match(dom.guess.textContent,/第 1 步消失/);
click('third');assert.equal(js('t'),3);assert.equal(take('data.frames[t]'),'101010100');
click('next');click('prev');assert.equal(js('t'),3);click('last');assert.equal(js('t'),12);
click('auto');assert.equal(js('t'),0);cb();click('auto');assert.equal(cb,null);
click('back0');click('auto');for(let i=0;i<12;i++)cb();assert.equal(cb,null);
dom.tick.value='6';dom.tick.oninput();assert.equal(js('t'),6);
for(const s of Object.keys(take('presets'))){
 dom.seed.value=s;dom.seed.onchange();
 assert.equal(js('start'),s);
 for(let t=0;t<=12;t++){
  dom.tick.value=''+t;dom.tick.oninput();
  assert(dom.ring.innerHTML.includes(d.cases[s].frames[t]));
  assert(!/undefined|NaN/.test(dom.ring.innerHTML));
 }
}
click('goA');assert.equal(take('data.frames[t]'),'010101010');assert.equal(js('data.tags[t].length'),1);
click('goB');assert.equal(take('data.frames[t]'),'000100010');assert.equal(js('data.tags[t].length'),5);
assert.equal(js('triple(A)'),"100");assert.equal(js('triple(B)'),"100");
for(const k of ['yes','no','unsure'])click(k);
assert.match(dom.localAns.textContent,/甲船一对，乙船五对/);
for(let i=0;i<9;i++){
 const prev=js('start');click('b'+i);assert.notEqual(js('start'),prev);assert.equal(js('t'),0);
 for(const j of take('data.tags[0]')){
  click('c'+j);dom.trace.checked=true;dom.trace.onchange();
  assert.equal(js('chosen'),j);assert.match(dom.path.innerHTML,/累计/);
 }
}
console.log('PASS: actual page script vs all 512 starts, 13 frames, candidate paths, puzzle and controls.');
