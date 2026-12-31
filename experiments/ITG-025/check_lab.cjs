// Node.js 18+. Runs the actual HTML script in a light simulated DOM.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(__dirname+'/'+n,'utf8'),ref=JSON.parse(read('results.json'));
const doc=read('seven_frames.html'),dom=Object.create(null);
for(const [,id] of doc.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={checked:false,disabled:false,hidden:false,innerHTML:'',textContent:'',value:''};
}
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=x=>vm.runInContext(x,ctx),take=x=>JSON.parse(run('JSON.stringify('+x+')'));
run(doc.split('<script>')[1].split('</script>')[0]);
const click=id=>dom[id].onclick(),change=(id,v)=>{dom[id].value=String(v);dom[id].onchange()};
assert.equal(run('raw.size'),152);
assert.deepEqual(take('stats'),ref.statistics.map(s=>[s.ambiguous_original,442]));
assert.deepEqual(take('rules'),ref.rules);
assert.deepEqual(take('[k,seat]'),[6,8]);
assert.match(dom.hint.textContent,/每一格都相同/);assert(dom.worlds.hidden);
assert.match(dom.aInfo.innerHTML,/1、3/);assert.match(dom.bInfo.innerHTML,/1、3/);
click('next');assert.match(dom.aInfo.innerHTML,/确定唯一/);assert.match(dom.bInfo.innerHTML,/确定有多处/);
assert(dom.next.disabled);click('prev');click('start');assert(dom.prev.disabled);
dom.show.checked=true;dom.show.onchange();assert(!dom.worlds.hidden);
dom.bar.value='6';dom.bar.oninput();assert.equal(run('k'),6);
for(const [s,v] of Object.entries(ref.samples)){
 const h="journey('"+s+"',8,16)";
 assert.deepEqual(take(h+'.map(x=>x.v)'),v.views);
 assert.deepEqual(take('runBit('+h+')'),v.bit.slice(1));
 assert.deepEqual(take('scan('+h+'.slice(0,7)).map(x=>x.before)'),v.three[0]);
 const l=take('local('+h+')');
 assert.equal(l.timeline.length,v.autonomous[0]);assert.equal(Number(l.answer),v.autonomous[1]);
 assert.deepEqual(l.timeline.map(x=>String(x.before)),v.autonomous[2].map(x=>x==='wait'?'等待':String(x)));
}
for(let i=0;i<9;i++){
 change('seat',i);
 for(const code of ['B','C','D']){
  change('pair',code);
  for(let k=1;k<=7;k++){
   dom.bar.value=String(k);dom.bar.oninput();
   for(const n of ['aInfo','bInfo','fullA','fullB','hint']){
    assert(!/undefined|NaN/.test(dom[n].innerHTML+dom[n].textContent));
   }
  }
 }
 for(const code of ['A','C','B','D']){
  change('chosen',code);
  for(let j=0;j<9;j++){change('phase',j);assert.match(dom.rec.textContent,/开口/)}
 }
}
click('reset');assert(dom.worlds.hidden);assert.equal(run('seat'),8);
run(`for (const s of raw) for (const i of idx){
 const h=journey(s,i,25),answer=bonds(s).length===1;
 if((scan(h.slice(0,7))[6].after<=1)!==answer||runBit(h)[11]!==Number(answer))throw Error('wrong synchronized decision');
 for(let j=0;j<9;j++){
  const r=local(h.slice(j));if(r.answer!==answer||r.timeline.length>16)throw Error('wrong autonomous decision');
 }
}`);
console.log('PASS: actual inline JS, all 512 starts, 152 stable strings, 9 seats, 9 delays, traces and controls.');
