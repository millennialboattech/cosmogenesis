// Node.js 18+. Test the exact script embedded in the offline page.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(__dirname+'/'+n,'utf8');
const doc=read('coin_lab.html'),ref=JSON.parse(read('records.json')),dom=Object.create(null);
for(const [,id] of doc.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id]);
 dom[id]={textContent:'',innerHTML:'',value:'',disabled:false,scrollIntoView(){},setAttribute(k,v){this[k]=v}}
}
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=s=>vm.runInContext(s,ctx),take=s=>JSON.parse(run('JSON.stringify('+s+')'));
run(doc.split('<script>')[1].split('</script>')[0]);
const click=id=>dom[id].onclick();
assert.deepEqual(take('[R,m,i,k]'),['T','100',0,8]);
assert.deepEqual(take('refs'),ref.solitary);
assert.match(dom.caption.textContent,/乙开局等待/);
click('jump');assert.equal(run('k'),10);click('jump');assert.equal(run('k'),17);
assert.match(dom.explain.textContent,/100.*101.*000、100/);assert.match(dom.reply.innerHTML,/diff/);
assert.match(dom.qa.textContent,/还有/);assert.match(dom.ra.textContent,/17/);
click('v2');assert.equal(run('i'),2);
click('prev');click('next');assert.equal(run('k'),17);
for(const law of ['S','T']){
 dom.law.value=law;dom.law.onchange();
 assert.deepEqual(take("sequence(['000','111','100'],R)"),ref.examples[law]);
 for(const x of ref.runs[law+'+']){
  dom.rows.onclick({target:{dataset:{m:x.mask}}});
  assert.equal(run('m'),x.mask);
  for(const [a,key] of [['r','+'],['q','-']]){
   const target=ref.runs[law+key][parseInt(x.mask,2)];
   for(const f of ['states','views','answers','first'])assert.deepEqual(take(a+'.'+f),target[f]);
   if(a==='r'){
    assert.equal(run('r.mode'),target.mode);assert.equal(run('r.tick'),target.next_tick);
    if(target.next_tick!==null)assert.equal(run('r.out'),target.next_state)
   }
   for(let j=0;j<3;j++){
    const record=target.readings[j];
    if(record.first!==null){
     assert.deepEqual(take(a+'.records['+j+'].journal['+record.first+'].expected'),record.expected)
    }
   }
  }
  for(let j=0;j<3;j++){
   click('v'+j);
   for(let t=0;t<=28;t++){
    dom.slider.value=String(t);dom.slider.oninput();
    for(const id of ['quiet','reply','qa','ra','explain','caption','qList','rList','qRing','rRing']){
     assert(!/undefined|NaN|\[object/.test(dom[id].innerHTML+dom[id].textContent))
    }
    for(const [id,side] of [['qa','-'],['ra','+']]){
     const first=ref.runs[law+side][parseInt(x.mask,2)].first[j];
     assert.equal(dom[id].className.includes('ok'),first!==null&&first<=t)
    }
   }
  }
  click('jump');assert.equal(run('k'),0)
 }
}
click('reset');click('c0');assert.equal(run('m'),'000');click('c1');click('c2');assert.equal(run('m'),'011');
for(let l=0;l<25;l++){
 click('shared');assert(['000','111'].includes(run('m')));click('roll');assert.match(run('m'),/^[01]{3}$/)
}
click('common');assert.match(dom.chainText.textContent,/仍然/);click('chain');click('example');assert.match(dom.chainText.textContent,/90/);
console.log('PASS | inline JS, simulated DOM, both rules, 8 coin patterns, both reply modes, 3 viewpoints and all 29 instants, restart and controls.');

