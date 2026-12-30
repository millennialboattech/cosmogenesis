// Node.js 18+. No network, no dependencies. Real page code in a minimal DOM.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const h=read('lights.html'),dom={};
for(const [,id] of h.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={innerHTML:'',textContent:'',value:'',setAttribute(k,v){this[k]=v}};
}
dom.data.textContent=h.split('id="data">')[1].split('</script>')[0];
const d=JSON.parse(dom.data.textContent),theory=JSON.parse(read('theory.json'));
assert.deepEqual(d.plan,theory.plan);
assert.deepEqual(d.orders,theory.example.map(e=>e.order));
const ctx=vm.createContext({document:{getElementById(k){assert(dom[k],k);return dom[k]}}});
const run=s=>vm.runInContext(s,ctx),click=id=>dom[id].onclick(),set=(id,v)=>{dom[id].value=String(v);(dom[id].oninput||dom[id].onchange)()};
run(h.split('<script>')[1].split('</script>')[0]);
assert.equal(run('g'),0);assert.equal(run('source'),'101110000');
click('pause');
assert.equal(run('frames[g].s'),'110011111');
assert.equal(run('g'),9);
assert(dom.short.textContent.startsWith('7 盏'));
click('next');assert.equal(run('frames[g].s'),'100001111');
click('back');assert.equal(run('g'),9);click('end');
assert.equal(run('frames[g].s'),'000000000');
click('j3');assert.equal(run('g'),9);
click('roll');assert.equal(run('seed'),1);assert.equal(run('g'),9);
click('b1');assert.equal(run('g'),0);
click('end');assert.equal(run('frames[g].s'),'111111111');
click('store');set('when',16);assert.equal(run('count(frames[g].s)'),5);
click('reader');click('reset');assert.equal(run('source'),'101110000');
for(const m of ['five','four','spent']){
 click(m);
 const key={five:'at_least_five',four:'at_least_four',spent:'after_first_read'}[m];
 for(const k of ['A','B'])assert.equal(run('q'+k.toLowerCase()+'[at].s'),theory.question104[k][key]);
 if(m==='spent'){
  set('qstep',7);assert.equal(run('qa[at].s'),'000000000');
  click('qnext');assert.equal(run('qb[at].s'),'00000000011');
 }
 click('qhome');assert.equal(run('at'),0);click('qend');assert.equal(run('at'),run('qa.length-1'));
}
function fraction(s){let [n,k=1]=s.split('/');return Number(n)/Number(k)}
for(let k=0;k<5;k++){
 set('start',k);
 for(let t=0;t<=16;t++){
  set('meet',t);
  assert(Math.abs(parseFloat(dom.prob.textContent)-100*(1-fraction(theory.unfinished[k][t])))<0.000051);
 }
}
run(`
for(let i=0;i<512;i++){
 const s=i.toString(2).padStart(9,'0');
 for(let seed=0;seed<8;seed++){
   for(const hold of [true,false]){
    const frames=replay(s,hold,seed);
    if(!hold&&frames[13].s!==(count(s)>=5?'111111111':'000000000'))throw Error(s);
    for(const f of frames){
     if(hold&&count(f.s)!==count(s))throw Error(s);
     if(new Set(f.ids).size!==9)throw Error('missing traveller');
    }
   }
 }
}`);
console.log('Lab passed: all 512 starts on 8 seating tapes, both modes, 85 probabilities, three questions and interactions.');
