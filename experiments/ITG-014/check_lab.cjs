// Node.js. Offline checks with an emulated DOM, not a layout test.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8'),html=read('one-life.html');
const dom={};
for(const [t,id] of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g)){
 assert(!dom[id]);dom[id]={value:(t.match(/value="([^"]+)"/)||[])[1],setAttribute(k,v){this[k]=v}};
}
dom.world.value='B4';
const ctx=vm.createContext({document:{getElementById:id=>{assert(dom[id]);return dom[id]}}});
const run=code=>vm.runInContext(code,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
const results=JSON.parse(read('results.json')),table=JSON.parse(read('theory.json'));
const click=id=>dom[id].onclick(),slide=(id,v)=>{dom[id].value=v;dom[id].oninput()};
assert.deepEqual(JSON.parse(run('JSON.stringify(theory)')),table);
assert.deepEqual(JSON.parse(run('JSON.stringify(data)')),results);
const names=JSON.parse(run('JSON.stringify(names)'));
let count=0;
for(const [idx,r] of results.trials.entries()){
 run('choose('+idx+')');assert(dom.truth.hidden);assert.equal(dom.truth.textContent,'');
 assert.equal(dom.pulse.innerHTML.split('<path').length,33);
 for(const [k,b,m] of [['single','all',1],['online','half',2]]){
  click(b);
  for(let j=0;j<5;j++){
    slide('life',j);
    const x=r[k].count[j]*m/results.sizes[j];
    const best=results.labels.slice().sort((a,b)=>Math.abs(table[a].windows[4].p1-x)-Math.abs(table[b].windows[4].p1-x))[0];
    assert.equal(dom.guess.textContent,names[best]);assert.equal(dom.rate.textContent,(x*100).toFixed(4)+'%');
    assert(!/NaN|undefined/.test(dom.pulse.innerHTML+dom.past.innerHTML));count++;
  }
 }
 click('answer');assert(!dom.truth.hidden);assert(dom.truth.textContent.includes(names[r.world]));
}
click('example');slide('life',4);assert.equal(dom.guess.textContent,'甲四灯');
click('mistake');slide('life',3);assert.equal(dom.guess.textContent,'甲五灯');
slide('life',4);assert.equal(dom.guess.textContent,'甲四灯');click('answer');assert(dom.remark.textContent.includes('猜错'));
click('random');assert(dom.truth.hidden);
for(let j=0;j<5;j++){
 slide('group',j);for(let k of ['single','online'])assert(dom.bars.innerHTML.includes(results.scores[k][j].correct+' / 140'));
 for(let w of results.labels){
  dom.world.value=w;dom.world.onchange();slide('span',j);
  assert.equal(dom.ratio.textContent,table[w].windows[[4,20,100,1000,10000][j]].ratio.toFixed(6));
 }
}
for(const b of ['A','B']){
 click('mode'+b);
 for(let i=2;i<=32;i++){
  slide('number',i);
  const rho=b=='B'?7/(7+16*(i-1)):(4*i-1)/(20*i-17);
  assert(dom.lost.textContent.includes((50*rho).toFixed(3)+'%'));
 }
}
console.log('PASS:',count,'individual readings, both diaries, group scores, 35 window settings and 62 coupling bounds.');
