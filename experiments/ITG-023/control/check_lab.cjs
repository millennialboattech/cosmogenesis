// Node 18+, standard library. Execute the actual inline JS in a stand-in DOM.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const doc=read('chair_compare.html'),expected=JSON.parse(read('counts.json')).modes;
const dom={},click=id=>dom[id].onclick(),change=(id,v)=>{dom[id].value=v;dom[id].onchange()};
for(const [,id] of doc.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={innerHTML:'',textContent:'',value:'',checked:false,setAttribute(k,v){this[k]=v},scrollIntoView(){}};
}
let cb=null;
const ctx=vm.createContext({document:{getElementById(id){assert(dom[id],id);return dom[id]}},
 setInterval(fn){assert.equal(cb,null);cb=fn;return 1},clearInterval(){cb=null}});
const run=code=>vm.runInContext(code,ctx),take=code=>JSON.parse(run('JSON.stringify('+code+')'));
run(doc.split('<script>')[1].split('</script>')[0]);
for(const [variant,ref] of Object.entries(expected))
 for(const [k,v] of Object.entries(ref))assert.deepEqual(take('atlas.'+variant+'.'+k),v,variant+'.'+k);
assert.deepEqual(take('[t,pick,q,seed]'),[11,8,'four','continued']);
const info=id=>dom['info'+id].innerHTML;
assert.match(info('p0'),/100.*无标记/);assert.match(info('p1'),/100.*无标记/);
for(const p of ['p0','p1']){assert.match(info(p),/可能亮 1、2、3、4 盏/);assert.match(info(p),/先沉默/)}
assert.match(info('c0'),/011.*椅子在右/);assert.match(info('c1'),/000.*椅子在右/);
assert.match(info('c0'),/答「是」/);assert.match(info('c1'),/答「否」/);
assert.equal(dom.plainfour.textContent,383);assert.equal(dom.chairfour.textContent,512);
change('q','five');
for(const p of ['p0','p1']) {assert.match(info(p),/100.*无标记/);assert.match(info(p),/答「否」/)}
click('last');for(const p of ['p0','p1','c0','c1'])assert.match(info(p),/是 0 · 否 9 · 未答 0/);
click('askfour');assert.match(info('p0'),/是 0 · 否 0 · 未答 9/);
assert.match(info('p1'),/是 0 · 否 9 · 未答 0/);
assert.match(info('c0'),/是 9 · 否 0 · 未答 0/);
assert.match(info('c1'),/是 0 · 否 9 · 未答 0/);
click('auto');assert.equal(run('t'),0);cb();click('auto');assert.equal(cb,null);assert.equal(run('t'),1);
click('zero');click('auto');for(let i=0;i<19;i++)cb();assert.equal(cb,null);assert.equal(run('t'),19);
click('prev');assert.equal(run('t'),18);click('next');assert.equal(run('t'),19);
dom.bar.value='13';dom.bar.oninput();assert.equal(run('t'),13);
dom.follow.checked=true;dom.follow.onchange();assert.equal(run('pick'),1);
for(let t=11;t<=19;t++){
 dom.bar.value=String(t);dom.bar.oninput();
 assert.equal(run('pick'),(8+t-11)%9);
 assert.match(info('c0'),/011.*椅子在右/);assert.match(info('c1'),/000.*椅子在右/);
}
for(const p of ['p0','p1','c0','c1'])for(let i=0;i<9;i++){
 click(p+'b'+i);assert.equal(run('pick'),i);assert.equal(dom.follow.checked,false);
 for(const pp of ['p0','p1','c0','c1']) assert.equal(dom[pp+'b'+i]['aria-pressed'],'true')
}
click('sorted');assert.equal(run('t'),8);assert.match(info('c0'),/尚未开放/);
click('guess0');assert.match(dom.feedback.textContent,/甲船/);click('guess1');assert.match(dom.feedback.textContent,/乙船/);
click('guess2');assert.match(dom.feedback.textContent,/沉默/);
for(const allow of [false,true]) {
 dom.early.checked=allow;dom.early.onchange();
 for(const seed of ['continued','witness','original']){
  change('seed',seed);
  for(const q of ['four','five','three','two']){
   click('ask'+q);
   for(let t=0;t<=19;t++){
    dom.bar.value=String(t);dom.bar.oninput();
    for(const [mode,prefix] of [['plain','p'],['chair','c']]){
     const data=expected[mode];
     for(const [k,s] of take('starts[seed]').entries()){
      const bits=parseInt(s,2),truth=run(`questions[q][1](count('${s}'))`);
      const result=take(`readout('${mode}','${s}',t,pick,q,${allow})`);
      assert.equal(result.s,data.traces[s][t]);
      assert(result.said.every(x=>x==='—'||x===(truth?'是':'否')));
      assert(!/undefined|NaN/.test(info(prefix+k)));
      if(t===19)assert.equal(result.said.reduce((m,a,i)=>a==='—'?m:m|(1<<i),0),data[allow?'early':'responders'][q][bits]);
     }
    }
   }
  }
 }
}
click('focus');assert.deepEqual(take('[t,pick,q,seed,$("early").checked]'),[11,8,'four','continued',false]);
assert.deepEqual(take('widths'),JSON.parse(read('counts.json')).widths);
for (const [k,n] of [[3,383],[5,386],[7,512],[9,512]]){
 click('wide'+k);assert(dom.wResult.textContent.includes(n+' / 512'));
 if(k===7){assert.match(dom.wNote.textContent,/5 号看见 1010101，可能亮 4、5、6 盏，答「是」/);assert.match(dom.wNote.textContent,/9 号看见 1010010，可能亮 3、4 盏，先沉默/)}
}
console.log('PASS: visual spans 3, 5, 7 and 9');
console.log('PASS: 4 modes, 512 starts, 20 frames, 4 queries, 2 speaking schedules. All local possibilities and final speaker masks match Python. Controls and sample playback passed.');
