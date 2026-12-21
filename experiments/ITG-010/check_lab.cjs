// Offline DOM emulation. Does not validate visual rendering.
const fs=require("fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const code=fs.readFileSync(process.argv[2]||'two-cameras.html','utf8');
function item(){
 return {dataset:{},style:{},setAttribute(k,v){this[k]=v},
          addEventListener(e,f){this['on'+e]=f}}
}
const ids={};
for(const [,key] of code.matchAll(/ id="([^"]+)"/g)){assert.ok(!ids[key]);ids[key]=item()}
ids.size.value=3;ids.seek.value=1;
const buttons=[];
for(const [,key,val] of code.matchAll(/<button data-(\w+)="(\w+)"/g)){
 let b=item();b.dataset[key]=val;buttons.push(b)
}
const ctx=vm.createContext({document:{getElementById:k=>ids[k],
  querySelectorAll:s=>buttons.filter(b=>s==='[data-'+Object.keys(b.dataset)[0]+']')}});
const run=x=>vm.runInContext(x,ctx), app=code.split('<script>')[1].split('</script>')[0];
run(app);
const click=(g,t)=>buttons.find(b=>b.dataset[g]==String(t)).onclick();
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-12);
const films=()=>run('film.slice(0,10).map(f=>f.x).join(",")+" | "+cuts.slice(0,10).map(f=>f.t).join(",")');
console.log("Initial",films());
assert.equal(ids.full.textContent,"75.00%");assert.equal(ids.event.textContent,"25.00%");
let checked=0;
for(let m of ["W","V"]){
 click('mode',m);
 for(let k of [0,1,2,3]){
  click('k',k);
  const n=3**k;
  const rates=run('theory(cfg.k,cfg.mode)');
  near(rates[0],n/(3+n));near(rates[1],m=='W'?1/4:n/(3*n+1));
  assert.equal(ids.full.textContent,(100*rates[0]).toFixed(2)+'%');
  assert.equal(ids.event.textContent,(100*rates[1]).toFixed(2)+'%');
  assert.ok(run('film.slice(1).every((f,i)=>[0,1,2,4].includes(film[i].x^f.x))'));
  assert.ok(run('film.slice(1).filter((f,i)=>film[i].x!==f.x).every((f,i)=>cuts[i+(cuts[0].t===1?1:0)]===f)'));
  for(let t=1;t<=Number(ids.seek.max);t++){
   ids.seek.value=t;ids.seek.oninput();
   for(let field of ['strip1','strip2']){
    const frames=Array.from(ids[field].innerHTML.matchAll(/<span>(\d+)<\/span>/g),x=>Number(x[1]));
    assert.equal(frames.length,10);assert.ok(frames[0]>=t);
   }
   checked++
  }
  console.log(m,k,ids.fullcount.textContent,ids.eventcount.textContent)
 }
}
for(const u of ["tick","flip"]){
 click('protocol',u);
 const a=Array.from(ids.orders.innerHTML.matchAll(/<td>([0-9.]+)%/g),match=>Number(match[1]));
 assert.deepEqual(a,u==='tick'?[52.5,47.5,52.5,47.5]:[32.14,27.63,25,25])
}
for(let n=3;n<=20;n++){
 ids.size.value=n;ids.size.oninput();
 assert.equal(ids.many.innerHTML.match(/class="alive"/g).length,n)
 let p=run('prob('+n+')');
 let w=1,z=0;
 for(let i=0;i<=n;i++){
  const all=n*(n-1),matching=i*(i-1)+(n-i)*(n-1-i);
  z+=w*10*all*all/(10*all*all-9*matching*matching);
  w=w*(n-i)/(i+1)
 }
 near(p,20/z)
}
const f=films();ids.reroll.onclick();assert.notEqual(f,films());
console.log(checked,'film positions. Eight settings, both schedules, all 18 sizes and reseeding OK.');
