// Node 18+. Test the embedded calculations and all controls in a minimal DOM.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const read=p=>fs.readFileSync(__dirname+'/'+p,'utf8');
const h=read('colony.html'),dom={};
for(const [,id] of h.matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={value:'',textContent:'',innerHTML:'',setAttribute(k,v){this[k]=v}};
}
dom.data.textContent=h.split('id="data">')[1].split('</script>')[0];
const d=JSON.parse(dom.data.textContent),theory=JSON.parse(read('theory.json')),trace=JSON.parse(read('trace.json'));
assert.deepEqual(d.one,theory.one.map(({k_weights,den,...r})=>r));
assert.deepEqual(d.fresh,theory.many['1']);
assert.deepEqual(d.trace,trace.rows.slice(0,129));
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=s=>vm.runInContext(s,ctx);
run(h.split('<script>')[1].split('</script>')[0]);
const click=k=>dom[k].onclick(),set=(k,v)=>{dom[k].value=String(v);(dom[k].oninput||dom[k].onchange)()};
const src=c=>Array.from({length:9},(_,i)=>(i+(c&(1<<i)?1:8))%9);
const check=s=>!/(NaN|Infinity|undefined|null)/.test(s);
const cases=[[117,3,1],[469,5,3],[215,4,1],[479,5,3],[511,4,2]];
for(let i=0;i<cases.length;i++){
 const [c,a,b]=cases[i];
 assert.equal(run('hist[step]'),c);
 assert(dom.reason.textContent.includes('甲有 '+a+' 票向右，乙有 '+b+' 票向右'));
 assert(dom.status.textContent.includes(a>=5?'分开':'同向'));
 assert(dom.ring.innerHTML.includes(new Set(src(c)).size+' / 9'));
 assert(check(dom.ring.innerHTML));
 if(i>0){
  const old=src(cases[i-1][0]);
  old.forEach((j,k)=>{if(old.filter(t=>t===j).length===1)assert.equal(src(c)[k],j)});
 }
 if(i<4)click('next');
}
assert(dom.next.disabled);click('back');click('reset');assert(dom.back.disabled);
for(let c=0;c<512;c++){
 run('hist=['+c+'];step=0;render()');
 const p=src(c), a=p.filter(j=>[0,2,3,4].includes(j)).length, b=p.filter(j=>[0,4].includes(j)).length;
 assert(dom.reason.textContent.includes('甲有 '+a+' 票向右，乙有 '+b+' 票向右'));
 assert.equal(dom.next.disabled,new Set(p).size===9);
 assert.equal(dom.box.className==='call split',a>=5);
 assert(check(dom.ring.innerHTML));
}
for(let i=0;i<20;i++){
 click('other');
 for(let j=0;j<30&&!dom.next.disabled;j++){
  const p=src(run('hist[step]'));
  click('next');
  const c=run('hist[step]'),q=src(c);
  for(let k=0;k<9;k++)if(p.filter(x=>x===p[k]).length===1)assert.equal(q[k],p[k]);
  click('back');click('next');assert.equal(c,run('hist[step]'));
 }
}
click('demo');assert.equal(run('hist[step]'),117);
for(let i=0;i<=128;i++){
 set('budget',i);
 assert(dom.stats.innerHTML.includes(d.one[i].sources.toFixed(3)));
 assert(dom.pair.textContent.includes(run('pct(data.one['+i+'].pair104)')));
 assert(check(dom.stats.innerHTML));
}
click('zero');assert(dom.pair.textContent.includes('31.250%'));
click('one');assert(dom.stats.innerHTML.includes('95.665%'));
click('threshold');assert.equal(+dom.budget.value, theory.first_crossing['95']);
click('infinite');assert(dom.pair.textContent.includes(' 0%'));
for(let k of Object.keys(run('metrics'))){
 set('metric',k);
 for(let g=0;g<=128;g++){
  set('age',g);
  assert(check(dom.results.innerHTML+dom.plot.innerHTML));
  assert.equal((dom.plot.innerHTML.match(/polyline/g)||[]).length,2);
  for(let group of ['fresh','trace'])assert(dom.results.innerHTML.includes(run('fmt("'+k+'",'+d[group][g][k]+')')));
 }
}
click('start');click('first');click('end');click('consensus');
assert.equal(dom.metric.value,'unanimity');
assert.equal(dom.age.value,128);
console.log('Lab passed: 512 routes, 129 budgets, 7 x 129 plots, 104 replay, embedded data and controls.');
