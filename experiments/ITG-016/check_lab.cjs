// Verify numerical readings and controls in a small DOM stub. Node 18+.
const fs=require('node:fs'), vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('one-diary.html','utf8'),dom={};
for(const [m,id] of html.matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id]);dom[id]={textContent:'',innerHTML:'',value:'',setAttribute(k,v){this[k]=v}};
}
for(const [id,name] of [['raw','results'],['ref','theory'],['wit','witness']]){
 const t=html.split('id="'+id+'">')[1].split('</script>')[0];
 assert.deepEqual(JSON.parse(t),JSON.parse(fs.readFileSync(name+'.json','utf8')));
 dom[id].textContent=t;
}
const ctx=vm.createContext({document:{getElementById:k=>{assert(dom[k],k);return dom[k]}}});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx);
const click=k=>dom[k].onclick(),val=(k,v)=>{dom[k].value=String(v);(dom[k].onchange||dom[k].oninput)()};
const data=JSON.parse(dom.raw.textContent),ref=JSON.parse(dom.ref.textContent),wit=JSON.parse(dom.wit.textContent);
const readbars=()=>Array.from(dom.bars.innerHTML.matchAll(/<b>([\d.]+)%<\/b>/g),m=>Number(m[1]));
for(const n of [2,3]){
 click(n===2?'two':'three');
 for(const [k,r] of [['none',n-1],['turn0',0],['turn1',n-2]]){
  click(k);assert.equal(dom.transition.textContent,(n-1)+' → '+r);
  assert.equal((dom.scene.innerHTML.match(/class="edge"/g)||[]).length,r);
 }
}
for(const g of data.games){
 val('world',g.world);val('trial',g.trial);
 const gain=g.world==='A3weak'?.25:1;
 const r=ref[gain===1?g.world:'A3'].rows[1];
 const numbers=[r.skip,r.skip+gain*r.local,r.skip+r.other,r.skip+gain*r.both+(1-gain)*r.other];
 if(g.direct)[numbers[1],numbers[2]]=[numbers[2],numbers[1]];
 for(const [j,s] of g.series.entries()){
  val('length',j);click('sample');
  assert.equal(dom.answer.textContent,'');
  assert.deepEqual(readbars(),s.changed.map((n,i)=>+(100*(n/s.totals[i])).toFixed(3)));
  assert.equal(s.pick,Number(s.changed[1]*s.totals[2]<s.changed[2]*s.totals[1]));
  click('expect');assert.deepEqual(readbars(),numbers.map(v=>+(100*v).toFixed(3)));
  click(g.world==='A2'?'same':g.direct?'right':'left');
  assert(dom.answer.textContent.startsWith(g.world==='A2'?'判断正确':'猜对了'));
  click('reveal');assert.equal(dom.answer.textContent,'');
 }
}
click('next');assert.equal(dom.trial.value,'1');
for(const [w,d] of Object.entries(wit)){
 val('kind',w);
 for(const k of ['full','weak']){
  click(k);
  for(let h=1;h<=24;h++){
   val('level',h);
   for(const x of [d[k==='weak'?'weak':'local'],d.other]){
    assert(dom.limits.innerHTML.includes(x.extrapolated[h-1].toFixed(7)));
    assert(dom.limits.innerHTML.includes(x.value.toFixed(7)));
   }
  }
  val('level',4);assert.equal(dom.cost.textContent,'1,099,511,627,776');
  click('end');assert.equal(dom.level.value,'24');
 }
}
for(const [w,hits] of [['A2',[22,25,23,24]],['clean',[155,195,251,288]],['A3weak',[25,21,18,16]]])
 assert.deepEqual(data.groups[w].map(x=>x.hits),hits);
console.log('Passed 6 configurations of the diagram, 384 games x 4 prefixes x 2 displays and 144 extrapolation settings.');
