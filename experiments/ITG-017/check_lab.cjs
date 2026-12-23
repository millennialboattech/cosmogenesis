// Numerical and interaction checks in a stub DOM, Node.js 18+.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('pen-and-mirror.html','utf8'),els={};
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)){
 assert(!els[id]);els[id]={value:'',textContent:'',innerHTML:'',setAttribute(k,v){this[k]=v}};
}
els.raw.textContent=html.split('id="raw">')[1].split('</script>')[0];
const data=JSON.parse(els.raw.textContent),results=JSON.parse(fs.readFileSync('results.json','utf8'));
assert.deepEqual(data,{...JSON.parse(fs.readFileSync('theory.json','utf8')),examples:results.examples});
const ctx=vm.createContext({document:{getElementById(id){assert(els[id],id);return els[id]}}});
const run=s=>vm.runInContext(s,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
const click=k=>els[k].onclick(),set=(k,x)=>{els[k].value=String(x);(els[k].oninput||els[k].onchange)()};
assert.equal(els.time.value,'19');assert(els.aInk.innerHTML.includes('盖住'));
assert.equal(els.aReport.textContent,'成功');assert.equal(els.bReport.textContent,'成功');
click('reveal');assert(els.aInk.innerHTML.includes('命中'));assert(els.bInk.innerHTML.includes('写反'));
click('ahead');assert(els.aInk.innerHTML.includes('写反'));assert(els.bInk.innerHTML.includes('写反'));
click('back');assert.equal(els.time.value,'19');click('cross');assert.equal(els.time.value,'30');
click('fit');click('remove');assert.equal(els.time.value,'20');
for(const [i,h] of data.examples.entries()){
 set('sample',i);
 const str=[...h].map(ch=>parseInt(ch,16).toString(2).padStart(4,'0')).join('');
 const histories=[[],[]];
 for(let t=0;t<38;t++){
  set('time',t+1);
  const g=str[t*2]==='1'?1:-1,e=str[t*2+1]==='1'?1:-1,active=t>=9&&t<19;
  for(const [j,id] of ['a','b'].entries()){
   const prev=histories[j].slice(-9),corr=prev.filter(z=>z===-1).length>=5&&t>=9?-1:1;
   const tip=corr*((j===0&&(active||t>=29))?-1:1),z=e*((active||(t>=29&&j===0))?-1:1);
   assert.equal(els[id+'Cmd'].textContent,corr*g===1?'右 →':'← 左');
   assert.equal(els[id+'Report'].textContent,corr*z===1?'成功':'落空');
   assert.equal(els[id+'Ink'].innerHTML.includes('命中'),tip===1);
   assert.equal((els[id+'Mem'].innerHTML.match(/class="no"/g)||[]).length,prev.filter(z=>z<0).length);
   histories[j].push(z);
  }
  if(t<29)assert.equal(els.aReport.textContent,els.bReport.textContent);
 }
}
for(const t of data.table){
 set('span',t.w);
 for(const rule of ['vote','recent','oldest']){
  click(rule);
  const delta=rule==='vote'?t.area:(rule==='recent'?1:t.w)*2/3;
  assert.equal(els.extra.textContent,delta.toFixed(3));
  for(let j=0;j<=t.w;j++){
   set('j',j);
   const p=rule==='vote'?t.q[j]:(j<(rule==='recent'?1:t.w)?5/6:1/6);
   assert.equal(els.chance.textContent,(p*100).toFixed(2)+'%');
   assert(!els.chart.innerHTML.includes('NaN'));
  }
 }
}
click('reset');assert(els.posterior.textContent.includes('58.68%'));click('order');
for(const [s,x] of Object.entries(data.bayes.find(z=>z.w===5).patterns)){
 for(let j=0;j<5;j++)if(run('bits['+j+']')!==s[j])click('z'+j);
 assert(els.posterior.textContent.includes((x.prob*100).toFixed(2)+'%'));
 assert.equal(els.likelihood.textContent,x.choice===1?'顺向':'反向');
}
console.log('PASS: all 16 x 38 paired replays, 11 windows x 3 rules and all 32 five-bit records.');
