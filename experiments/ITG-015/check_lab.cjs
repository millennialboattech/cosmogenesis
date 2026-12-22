// Headless check of the offline lab's JavaScript with a small DOM stub. Node 18+.
const fs=require('node:fs'), vm=require('node:vm'), a=require('node:assert/strict');
const html=fs.readFileSync('which-diary.html','utf8');
const el={};
for (const m of html.matchAll(/\bid="([^"]+)"/g)){
 a(!el[m[1]]);
 el[m[1]]={style:{},setAttribute(k,v){this[k]=v},textContent:'',innerHTML:''}
}
for(const [id,file] of [['data','results.json'],['reference','theory.json']]){
 const code=html.split('<script id="'+id+'" type="application/json">')[1].split('</script>')[0];
 a.deepEqual(JSON.parse(code),JSON.parse(fs.readFileSync(file,'utf8')));
 el[id].textContent=code;
}
const data=JSON.parse(el.data.textContent),table=JSON.parse(el.reference.textContent).table;
el.world.value='A2';
const ctx={document:{getElementById(id){a(el[id],id);return el[id]}}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx);
a.equal(el.game.value,'9');a.equal(el.answer.textContent,'');
a.equal(el.change.hidden,true);
a(el.theory.innerHTML.includes('83.333%'));
for (const [world,t] of Object.entries(table)){
 el.world.value=world;el.world.onchange();el.remember.onclick();
 a.equal(el.change.hidden,false);
 a(el.delta.textContent.includes((100*t.gap).toFixed(3)));
 for(const v of [t.q0/t.p,t.q1/t.p,(t.p-t.q0)/(1-t.p),(t.p-t.q1)/(1-t.p)])
  a(el.theory.innerHTML.includes((100*v).toFixed(3)+'%'));
 el.forget.onclick();a.equal(el.change.hidden,true);
 a.equal((el.theory.innerHTML.match(/<tr>/g)||[]).length,1);
}
const wins=[0,0,0,0],mixed=[0,0,0,0];
for(const [i,g] of data.trials.entries()){
 el.game.value=String(i);el.game.onchange();
 for(const [j,t] of g.series.entries()){
  el.step.value=String(j);el.step.oninput();
  a.equal(el.length.textContent,data.steps[j].toLocaleString('en-US'));
  for(const scramble of [false,true]){
   (scramble?el.shuffle:el.real).onclick();
   const sidepairs=scramble?t.sham:t.pairs;
   for(const useX of [false,true]){
    (useX?el.both:el.only).onclick();
    a.equal(el.answer.textContent,'');
    const stats=sidepairs.map((pair,k)=>{
     const values=pair.map(d=>[d[1]+d[useX?2:3],d.reduce((u,v)=>u+v,0)]);
     const card=k?el.right:el.left;
     const [[u,y],[v,z]]=values;
     a.equal(y+z,data.steps[j]);
     for(const [x,n] of values)a(card.innerHTML.includes((x/n*100).toFixed(3)+'%'));
     a(card.innerHTML.includes((Math.abs(v/z-u/y)*100).toFixed(3)));
     return {diff:v*y-u*z,score:v-u};
    });
    el.chooseL.onclick();a.equal(el.answer.textContent.startsWith('猜对了'),g.side===0);
    el.chooseR.onclick();a.equal(el.answer.textContent.startsWith('猜对了'),g.side===1);
    el.show.onclick();a.equal(el.answer.textContent,'');el.show.onclick();
    a(el.answer.textContent.includes(g.side?'右边':'左边'));
    if (useX){
      const guess=Number(stats[0].diff<stats[1].diff);
      a.equal(guess,scramble?t.perm:t.pick);
      a.equal(stats[0].score-stats[1].score,scramble?t.random_counter:t.counter);
      if(guess===g.side)(scramble?mixed:wins)[j]++;
    }
   }
  }
 }
}
a.deepEqual(wins,[136,166,201,216]);a.deepEqual(mixed,[95,109,115,107]);
el.next.onclick();a.equal(el.game.value,'0');
a.equal((el.total.innerHTML.match(/class="now"/g)||[]).length,1);
console.log('Verified seven theoretical tables, all 216 games x 4 prefixes x 2 controls x 2 metrics, scoring, buttons and reset.');
