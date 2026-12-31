// Node.js 18+. Runs the embedded script against a minimal simulated DOM.
const fs=require('node:fs'),vm=require('node:vm'),check=require('node:assert/strict');
const read=p=>fs.readFileSync(__dirname+'/'+p,'utf8'),ref=JSON.parse(read('records.json'));
const page=read('first_physicist.html'),dom=Object.create(null);
for(const [,id] of page.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 check(!dom[id],id);
 dom[id]={checked:false,disabled:false,hidden:false,innerHTML:'',textContent:'',value:'',
    setAttribute(k,v){this[k]=v}};
}
const ctx=vm.createContext({document:{getElementById(id){check(dom[id],id);return dom[id]}}});
const run=s=>vm.runInContext(s,ctx),take=s=>JSON.parse(run('JSON.stringify('+s+')'));
run(page.split('<script>')[1].split('</script>')[0]);
const click=id=>dom[id].onclick(),change=(id,v)=>{dom[id].value=String(v);dom[id].onchange()};
check.deepEqual(take('past'),ref.passive);
check.deepEqual(take('fitResult.rules.slice().sort()'),ref.rules);
check.deepEqual(take('candidates'),Object.keys(ref.candidates));
check.deepEqual(take('choices.map(x=>({action:x.id,wait:x.w,side:x.d,classes:x.classes,pairs:x.pairs,worst:x.worst,total:x.total}))'),ref.scores);
check.deepEqual(take('Object.fromEntries(choices.map(a=>[a.id,a.forecasts]))'),ref.forecasts);
check.deepEqual(take('[n,law,gap,k,openFrame]'),[27,'T',27,1,false]);
check(dom.truth.hidden);check.match(dom.real.innerHTML,/unknown/);
for(const k of [1,8,17,26]){
 check.equal(run('k'),k);check(!run('openFrame'));
 click('advance');check(run('openFrame'));
 if(k===26){check.equal(dom.badge.textContent,'首选猜对了，别的解释出局');check.match(dom.headline.textContent,/27T/)}
 click('advance')
}
check.equal(run('k'),44);check(dom.next.disabled);
dom.outside.checked=true;dom.outside.onchange();check(!dom.truth.hidden);
click('choir');check(dom.truth.hidden);
click('advance');click('advance');click('advance');
check.equal(run('k'),8);check.match(dom.headline.textContent,/9T/);check.match(dom.many.textContent,/9、18、27、36、45/);
click('duo');check.deepEqual(take('[n,gap]'),[36,18]);click('prev');check(dom.prev.disabled);click('next');
click('solo');
for(const world of ref.worlds){
 change('size',world.n);change('space',world.gap);change('law',world.rule===184?'T':'S');
 change('act','1L');
 check.deepEqual(take('log.filter(e=>!e.k||e.eliminated.length).map(e=>({k:e.k,before:e.best,after:e.live[0],predicted:e.predicted,observed:e.observed,surprised:e.surprised,eliminated:e.eliminated,live:e.live}))'),world.events);
 check.deepEqual(take('wider(log.at(-1).live).lengths'),world.possible_sizes);
 for(const row of ref.scores){
   change('act',row.action);
   const target=world.gap+(world.rule===184?'T':'S');
   check.deepEqual(take('stage.obs'),ref.forecasts[row.action][target]);
   dom.seek.value=String(45-row.wait);dom.seek.oninput();click('advance');
   for(const key of ['story','many','headline','clock','live','diary','real','why','guess','ringInfo']){
    check(!/undefined|NaN|\[object/.test(dom[key].innerHTML+dom[key].textContent),key);
   }
 }
}
click('reset');check.deepEqual(take('[n,law,gap,k,openFrame,action.id]'),[27,'T',27,1,false,'1L']);
console.log('PASS: inline JS in a simulated DOM, all 19 plans × 20 worlds, predictions, controls and milestones.');

