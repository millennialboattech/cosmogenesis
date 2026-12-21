// Offline DOM logic tests, no browser layout.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8'),html=read('childhood.html');
const source=JSON.parse(read('results.json')),dom={};
for(let [tag,id] of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g)){
 assert(!dom[id]);dom[id]={value:(tag.match(/value="([^"]+)"/)||[])[1],setAttribute(k,v){this[k]=String(v)}};
}
dom.n.value=32;dom.rule.value='B';
const ctx=vm.createContext({document:{getElementById:id=>{assert(dom[id]);return dom[id]}}});
const run=x=>vm.runInContext(x,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
assert.equal(run('JSON.stringify(data)'),JSON.stringify(source));
const click=id=>dom[id].onclick(),pct=x=>(100*x).toFixed(2)+'%';
assert.equal(dom.first.textContent,'10.69%');assert.equal(dom.visit.textContent,'83.61%');
assert(dom.quiz.textContent.includes('86.15%'));
assert(dom.quarters.innerHTML.includes('1,065'));
for(const n of [4,8,12,16,20,24,28,32,40,48]){
 dom.n.value=n;dom.n.onchange();
 for(let i=1;i<=81;i++){
  dom.t.value=i;dom.t.oninput();
  const a=source.records['B'+n].curve[i],b=source.records['V'+n].curve[i];
  assert.equal(dom.first.textContent,pct(a/12000));assert.equal(dom.visit.textContent,pct(b/12000));
  assert(!/undefined|Infinity|NaN/.test(dom.plot.innerHTML+dom.delay.textContent+dom.summary.innerHTML));
 }
 for(let [id,t] of [['one',1],['ten',10],['hundred',100]]){click(id);assert.equal(+dom.clock.textContent,t)}
 if(n>=40)assert(dom.summary.innerHTML.includes('超过 100'));
}
click('home');assert.equal(dom.n.value,32);
for(const rule of ['A','B']){
 dom.rule.value=rule;dom.rule.onchange();
 for(const n of [5,6]){
  click(n===5?'five':'six');
  const m=n===5?3:6;
  const deg=id=>{
   const s=dom[id]['aria-label'].split('连线为 ')[1];
   assert.equal(s.split('、').length,n===5?4:6);
   return [...'ABCDEF'].map(c=>s.split(c).length-1);
  };
  assert.deepEqual(deg('g1'),deg('g2'));
  for(let j=0;j<m;j++){
    dom.order.value=j;dom.order.oninput();assert.equal(dom.coeff.textContent,'');
  }
  click('reveal');
  const expected=n===5?(rule==='A'?'47 / 2187':'11 / 2187'):(rule==='A'?'−410758 / 996451875':'−2662 / 996451875');
  assert(dom.coeff.textContent.endsWith(expected));
 }
}
console.log("PASS. Embedded JSON, 810 time and size combinations, observation controls, four graph comparisons and coefficients.");
