// Offline interaction checks with a small DOM stub, Node.js 18+.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('first-stroke.html','utf8'),dom={};
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);dom[id]={value:'',textContent:'',innerHTML:'',style:{},setAttribute(k,v){this[k]=v}};
}
dom.data.textContent=html.split('id="data">')[1].split('</script>')[0];
const data=JSON.parse(dom.data.textContent),results=JSON.parse(fs.readFileSync('results.json','utf8'));
assert.deepEqual(data,{...JSON.parse(fs.readFileSync('theory.json','utf8')),examples:results.examples});
const run=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],run);
const click=k=>dom[k].onclick(),set=(k,v)=>{dom[k].value=String(v);(dom[k].oninput||dom[k].onchange)()};
const pct=x=>(100*x).toFixed(4)+'%';
assert.equal(dom.record.value,'37');assert(dom.vote.textContent.includes('5 票向左'));
click('t1');click('t2');assert(dom.count.textContent.includes('2 种'));
click('t3');assert(dom.count.textContent.includes('同换也用'));assert(dom.t3.innerHTML.includes('向左'));
set('record','blind');click('t3');click('t2');click('t1');assert(dom.count.textContent.includes('5 种'));
click('paired');assert(dom.count.textContent.includes('同换也用'));
let probes=0;
const masks=['1001','1100','1000','1111','1010'];
for(const m of masks){
 for(const key of ['37','blind','1','104']){
  const neg=data.examples[key].noise.slice(0,9).split('+').length>5;
  for(let subset=0;subset<8;subset++){
   set('record',key);
   const tested=[0];
   for(let k=1;k<4;k++)if(subset&(1<<(k-1))){click('t'+k);tested.push(k)}
   for(let paired of [false,true]){
    if(paired)click('paired');
    const n=masks.filter(a=>tested.every(j=>!paired&&!neg||a[j]===m[j])).length;
    assert.equal((dom.pool.innerHTML.match(/class="in"/g)||[]).length,n);
    for(const j of tested){
     const html=dom['t'+j].innerHTML.split('对照');
     assert.equal(html[0].includes('向左'),neg&&m[j]==='1');
     if(paired)assert.equal(html[1].includes('向左'),!neg&&m[j]==='1');
    }
    probes++;
   }
   click('again');assert(dom.t3.innerHTML.includes('看第一笔'));
  }
 }
 click('next');
}
assert.equal((dom.teamA.innerHTML.match(/1 \/ 3/g)||[]).length,3);assert.equal(dom.teamA.innerHTML,dom.teamB.innerHTML);
click('match');assert.notEqual(dom.teamA.innerHTML,dom.teamB.innerHTML);
for(const id of ['teamA','teamB'])assert.equal((dom[id].innerHTML.match(/class="yes"/g)||[]).length,3);
let settings=0;
for(let a=0;a<8;a++){
 click('restore');
 let sign=-1;
 for(let j=0;j<3;j++)if(a>>j&1){click('s'+j);sign*=-1}
 assert.equal(dom.fourth.textContent,sign>0?'＋':'−');
 for(const flip of [false,true]){
  if(flip)click('break');
  for(const [i,w] of data.widths.entries()){
   set('width',i);
   for(const k of ['single','fresh','joined'])assert.equal(dom[k].textContent,pct(flip&&k!=='single'?1-w[k]:w[k]));
   settings++;
  }
 }
}
click('restore');assert.equal(dom.joined.textContent,'85.2284%');
console.log('OK:',probes,'trials of rule inference, class matching,',settings,'prediction settings.');
