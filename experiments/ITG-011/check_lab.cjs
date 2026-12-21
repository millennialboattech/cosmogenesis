// Offline DOM emulation, no actual layout or browser testing.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm'),path=require('node:path');
const page=fs.readFileSync(path.join(__dirname,'neighbors-after-reset.html'),'utf8');
const report=fs.readFileSync(path.join(__dirname,'results_itg011.txt'),'utf8');
const dom={};
for(const [tag,id] of page.matchAll(/<[^>]+ id="([^"]+)"[^>]*>/g)){
 assert(!dom[id]);
 dom[id]={value:(tag.match(/value="(.*?)"/)||[])[1],setAttribute(k,x){this[k]=String(x)}};
}
const ctx=vm.createContext({document:{getElementById:id=>{assert(dom[id]);return dom[id]}}});
const run=s=>vm.runInContext(s,ctx);
run(page.split('<script>')[1].split('</script>')[0]);
const near=(x,y,eps=1e-11)=>assert(Math.abs(x-y)<=eps,'got '+x+' expected '+y);
const click=id=>dom[id].onclick();
assert.equal(dom.gap.textContent,'8.7983');
const row=report.split('feedback True keep,cut,delta (+/- 1e-12) ')[1].split('\n')[0].split(' ').map(Number);
const v=run('read(log2/4,true)');near(v[0],row[0]);near(v[1],row[1]);
console.log('keep / cut at t=ln 2:',...run('read(log2,true)'));
for(const active of [1,0]){
 click(active?'on':'off');
 const out=run('Array.from({length:241},(_,i)=>read(i*log2/240,feedback))');
 for(let [pos,[a,b]] of out.entries()){
  if(!active||pos===0){near(a,.5);near(b,.5)}
  assert(a>=.5-1e-12&&a<=.70&&b>=.5-1e-12&&b<=.70);
  if(pos%5===0){
   dom.time.value=pos;dom.time.oninput();
   assert.equal(dom.kept.textContent,(a*100).toFixed(4)+'%');
   assert(!/NaN|undefined/.test(dom.trace.innerHTML));
  }
 }
}
click('mark');click('on');assert.equal(dom.gap.textContent,'8.7983');
const graph=(...p)=>{let a=run('paintGraph()');for(let i=0;i<p.length;i++)near(a[i+1],p[i]);near(a[4],.5);near(a[5],.5)};
graph(.75,.625,.5625);click('shortcut');graph(5/6,5/6,2/3);
click('bridge');graph(.75,.75,.625);click('shortcut');graph(.75,.5,.5);click('reset');graph(.75,.625,.5625);
for(const n of [4,16,128]){
 click(n===4?'four':n===16?'sixteen':'big');assert.equal(Number(dom.size.value),n);
}
for(let n=2;n<=128;n++){
 dom.size.value=n;dom.size.oninput();
 assert(!/NaN|undefined|Infinity/.test(dom.scale.innerHTML+dom.local.textContent));
}
const sections=report.split('contact expiry: ').slice(1);
for(const [i,section] of sections.entries()){
 const table=section.split('mean_visit_length\n')[1].split('independent expiry only')[0].trim();
 for(let line of table.split('\n')){
  const [n,p,r,t]=line.split(' ').map(Number);
  const o=run('scale('+n+','+i+')');
  near(o.all/p,1,1e-8);near(o.other/r,1,1e-8);near(o.stay/t,1,1e-8);
 }
}
for(const line of report.split('3_path\n')[1].split('t=ln')[0].trim().split('\n')){
 const [n,q,p,isolated,dimer]=line.split(' ').map(Number);
 const a=run('scale('+n+',false)');
 near(a.q,q,6e-10);near(a.linked,p,6e-10);near(a.dimer,dimer,6e-10);
}
console.log('PASS: both time courses, four contact graphs, 127 sizes, numerical comparisons with the Python report.');
