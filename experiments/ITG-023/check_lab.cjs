// Node 18+ / mock DOM. Checks the actual inline script, not a JS translation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(__dirname+'/'+f,'utf8');
const doc=read('chair.html'),D=JSON.parse(read('theory.json')),dom={};
for(const [,id] of doc.split('<script>')[0].matchAll(/\bid="([^"]+)"/g)){
 assert(!dom[id],id);
 dom[id]={innerHTML:'',textContent:'',value:'',setAttribute(k,v){this[k]=v},scrollIntoView(){}};
}
let interval;
const ctx=vm.createContext({document:{getElementById(id){assert(dom[id],id);return dom[id]}},
 setInterval(fn){interval=fn;return 1},clearInterval(){interval=null}});
const run=code=>vm.runInContext(code,ctx),click=id=>dom[id].onclick();
const change=(id,v)=>{dom[id].value=String(v);dom[id].onchange()};
const take=s=>JSON.parse(run('JSON.stringify('+s+')'));
run(doc.split('<script>')[1].split('</script>')[0]);
assert.equal(run('t'),3);
for(let k=0;k<2;k++){
 const a=D[k?'B':'A'];
 const rows=take('current().ships['+k+']');
 assert.deepEqual(rows.map(({s})=>s),a.majority_frames.map(r=>r[0]));
 for(const [t,row] of rows.entries()) {
  const a1=Array(9).fill('-');
  row.now.forEach(([i,c])=>{a1[i]=c==='是'?'1':'0'});
  assert.equal(a1.join(''),a.majority_frames[t][1]);
 }
}
click('auto');for(let i=0;i<7;i++)interval();assert.equal(interval,null);
assert.equal(run('t'),10);
click('apply');assert.equal(run('last()'),19);
for(let k=0;k<2;k++){
 const a=D[k?'B':'A'];
 const frames=take('current().ships['+k+']');
 assert.equal(frames[0].s,a.after);
 assert.deepEqual(frames.slice(-9).map(f=>[f.mark,+(f.now[0][1]==='是'),f.s]),a.second);
}
click('stop');assert.equal(run('t'),11);click('last');
assert.equal(run('current().ships[0][19].heard.join("")'),'是'.repeat(9));
assert.equal(run('current().ships[1][19].heard.join("")'),'否'.repeat(9));
change('pattern','exact');change('threshold',2);click('apply');
assert.equal(run('last()'),88);
click('stop');assert.equal(run('t'),26);click('last');
assert.equal(run('current().ships[1][88].heard.join("")'),'是'.repeat(9));
change('pattern','choose');click('q4');click('apply');click('last');
assert.equal(run('current().ships[0][88].heard[1]'),'否');
change('pattern','odd');click('apply');click('last');
assert.equal(run('current().ships[1][88].heard[7]'),'否');
for(let t=9;t>0;t--)click('shift');
assert.equal(dom.low4.textContent,'001010101');
click('reset');assert.equal(run('rounds.length'),1);
run(`
for(let i=0;i<512;i++){
 const s=i.toString(2).padStart(9,'0'),h=lamps(s);
 for(const q of [{type:'plain',k:5},...range(9).map(j=>({type:'threshold',k:j+1})),{type:'choose',bits:range(10).map(j=>j%2)}]){
   const seq=script(s,q),w=val(q.bits?h%2:h>=q.k);
   if(seq.some(f=>lamps(f.s)!==h||f.now.some(pair=>pair[1]!==w)))throw Error(s);
   if(seq[seq.length-1].heard.join('')!==w.repeat(9))throw Error('coverage '+s);
   if(q.type!=='plain'&&seq.reduce((a,f)=>a+f.now.length,0)!==9)throw Error('duplicate');
 }
}`);
console.log('Page passed: 512 x 11 replays, 104 trace, timing, transitions, presets, custom query and input controls.');
