// Node.js 18+. Exercise the offline page with a minimal mock DOM.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const h=read('voyage.html'),dom={};
for(const [,id] of h.matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={innerHTML:'',textContent:'',value:'',setAttribute(k,v){this[k]=v}};
}
dom.data.textContent=h.split('id="data">')[1].split('</script>')[0];
const data=JSON.parse(dom.data.textContent);
assert.deepEqual(data.schedules,JSON.parse(read('limits.json')).schedules);
const theory=JSON.parse(read('theory.json')).worlds;
for(let j=0;j<7;j++)for(let t=0;t<=128;t++)for(const [k,x] of Object.entries(data.all[j][t]))assert.equal(x,theory[j].rows[t][k]);
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=s=>vm.runInContext(s,ctx),click=id=>dom[id].onclick(),set=(id,v)=>{dom[id].value=String(v);(dom[id].oninput||dom[id].onchange)()};
run(h.split('<script>')[1].split('</script>')[0]);
assert.equal(run('g'),1);
click('next');assert(dom.note.textContent.includes('最后一份'));
assert.equal(run('A[2].f[2]'),7);assert.equal(run('B[2].f[2]'),3);
assert.equal(run('A[2].tag.filter(x=>x===1).length'),1);assert(!run('B[2].tag.includes(1)'));
assert.equal(run('B[2].proposal[2]'),7);
assert.equal(run('A[2].proposal[2]'),7);
assert.equal(run('B[2].proposal[0]'),7);
const control=run('JSON.stringify(B[2].proposal)');
click('fix');assert.equal(run('B[2].miss'),4);
assert.equal(run('JSON.stringify(A[2].f)'),run('JSON.stringify(B[2].f)'));
assert.deepEqual(JSON.parse(control).slice(1),JSON.parse(run('JSON.stringify(B[2].proposal)')).slice(1));
assert.equal(run('B[2].tag[2]'),1);
click('fix');assert.equal(run('JSON.stringify(B[2].proposal)'),control);
click('last');assert.equal(run('unique(A[128].tag)'),6);assert.equal(run('unique(B[128].tag)'),1);
click('begin');assert(dom.prev.disabled);
click('new');click('sample');assert.equal(run('seed'),53);
for(const rate of [0,1,2,3,4,5,6]){
 set('rate',rate);
 assert.equal(+dom.again.value,rate);
 const seq=JSON.parse(run('JSON.stringify(B)'));
 for(let t=0;t<129;t++){
  set('epoch',t);
  assert.equal(+dom.n.value,t);
  const z=seq[t];
  assert.equal(new Set(z.ring).size,9);
  assert(dom.b.innerHTML.includes(new Set(z.tag).size+' / 9'));
  if(t){
   for(let i=0;i<9;i++){
    const j=z.ring.indexOf(i);
    assert.equal(z.f[i],z.ring[(j+9+z.bit[i])%9]);
    assert.equal(z.tag[i],seq[t-1].tag[z.f[i]]);
    if(z.proposal.filter(x=>x===z.proposal[i]).length===1)assert.equal(z.proposal[i],z.f[i]);
   }
  }
  if(rate===0||t<2)assert.equal(run('JSON.stringify(A[g])'),JSON.stringify(z));
  set('traveler',t%9);
  assert(!/NaN|null|undefined|Infinity/.test(dom.a.innerHTML+dom.b.innerHTML+dom.table.innerHTML));
 }
 for(const k of Object.keys(data.all[rate][0])){
  set('metric',k);
  assert.equal((dom.chart.innerHTML.match(/polyline/g)||[]).length,2);
  assert(!/NaN|undefined|null/.test(dom.chart.innerHTML));
 }
}
click('rare');click('same');click('ind');set('n',0);set('again',1);click('prev');assert.equal(run('g'),0);
for(let t=0;t<=512;t++){
 set('later',t);assert(!/NaN|null|undefined/.test(dom.loss.innerHTML));
 assert.equal(+dom.later.value,t);
}
click('single');assert.equal(dom.fast.textContent,dom.slow.textContent);click('late');assert.equal(dom.fast.textContent,'89.47%');
console.log('Passed all replay steps at 7 rates, seed 53, all 513 horizons, synchronized controls and data.');
