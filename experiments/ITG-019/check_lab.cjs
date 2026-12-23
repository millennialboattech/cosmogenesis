// ITG-019 / Node.js 18+, numerical and interaction tests with a small DOM stub.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('theseus.html','utf8'),dom={};
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);dom[id]={value:'',textContent:'',innerHTML:'',style:{},setAttribute(k,v){this[k]=v}};
}
dom.data.textContent=html.split('id="data">')[1].split('</script>')[0];
const data=JSON.parse(dom.data.textContent),results=JSON.parse(fs.readFileSync('results.json','utf8'));
assert.deepEqual(data,{...JSON.parse(fs.readFileSync('theory.json','utf8')),examples:results.examples});
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=s=>vm.runInContext(s,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
const click=k=>dom[k].onclick(),set=(k,v)=>{dom[k].value=String(v);(dom[k].oninput||dom[k].onchange)()};
const pct=x=>(100*x).toFixed(3)+'%',sum=a=>a.reduce((x,y)=>x+y,0);
assert.equal(dom.sample.value,'36');
click('logs');assert(!dom.words.innerHTML.includes('→'));click('next');assert(dom.remains.textContent.includes('1'));
click('finish');assert(dom.compare.textContent.includes('分向两边'));click('reset');
set('sample',103);click('finish');assert(dom.compare.textContent.includes('相同的选择'));
set('sample',0);click('finish');assert(dom.compare.textContent.includes('出发时就相同'));
const plans=['8,1','1,8','1,1,1,1,1,1,1,1,1','3,3,3','9'];
for(const [i,rec] of data.examples.entries()){
 set('sample',i);
 for(const plan of plans){
  set('plan',plan);
  let k=0;
  const s=plan.split(',').map(Number);
  const boards=[sum(rec.z),sum(rec.z)-2*rec.z[0]].map(h=>Array(9).fill(Math.sign(h)));
  for(const b of [0,...s]){
   if(b)click('next');
   boards.forEach((a,j)=>{
    const score=sum(a.filter((_,i)=>i<k||i>=k+b)),lim=[1,3,5][Math.sign(score)+1];
    for(let t=k;t<k+b;t++)a[t]=rec.dice[t]<lim?1:-1;
    const id=j?'shipB':'shipA',fig=dom[id].innerHTML;
    assert(fig.includes(a.map(t=>t>0?'向右':'向左').join('，')));
    assert.equal((fig.match(/#79cfba/g)||[]).length,k+b);
   });
   k+=b;
  }
  assert(dom.finish.disabled);
 }
}
for(const r of data.all){
 click('empty');
 let idx=0;
 for(const b of r.s.slice(0,-1)){idx+=b;click('c'+idx)}
 assert.equal(dom.schedule.textContent,r.s.join(' + '));
 assert.equal(dom.stay.textContent,pct(r.value));
 assert.equal(dom.first.textContent,pct(r.contrast*data.tie));
 assert.equal(dom.contrast.textContent,pct(r.contrast));
 assert.equal(dom.rank.textContent,'保留率排名 '+(1+data.all.filter(q=>q.value>r.value).length)+' / 256');
}
for(const r of data.correlated){
 if(!Number.isInteger(1000*r.p))continue;
 set('shared',1000*r.p);assert.equal(dom.quickP.textContent,pct(r.eight));assert.equal(dom.slowP.textContent,pct(r.one));
}
for(const p of [0,3,50]){click('p'+p);assert.equal(dom.shared.value,String(10*p))}
for(const a of data.practice){
 set('j',a.j);assert.equal(dom.liveP.textContent,pct(a.active));assert.equal(dom.oldP.textContent,pct(a.archive));
 assert(dom.archive.innerHTML.includes('右 '+(9-a.j)+' 票'));
}
for(let j=1;j<=64;j++){
 set('m',j);assert(!dom.curve.innerHTML.includes('NaN'));
 const ref=data.cycles.find(t=>t.m===j);if(!ref)continue;
 assert.equal(dom.plain.textContent,pct(ref.agreement));assert.equal(dom.align.textContent,pct(ref.aligned));
}
for(const m of [1,10,64]){click('m'+m);assert.equal(dom.m.value,String(m))}
console.log('PASS: 104 paired examples x 5 plans, 256 partitions, shared errors, 10 archive times and 64 cycles.');
