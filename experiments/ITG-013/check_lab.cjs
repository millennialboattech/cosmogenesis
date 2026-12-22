// Node.js numerical and interaction checks with a small emulated DOM.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8'),html=read('stopwatch.html');
const dom={};
for(const [tag,key] of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g)){
 assert(!dom[key]);dom[key]={value:(tag.match(/value="([^"]+)"/)||[])[1],setAttribute(k,v){this[k]=v}};
}
const ctx=vm.createContext({document:{getElementById:key=>{assert(dom[key]);return dom[key]}}});
const run=code=>vm.runInContext(code,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
const source=JSON.parse(read('observations.json'));
assert.deepEqual(JSON.parse(run('JSON.stringify(atlas)')),source);
assert.equal(run('match.length'),3);
const click=k=>dom[k].onclick();
const slide=d=>{dom.digits.value=d;dom.digits.oninput()};
for(const [d,num] of [[7,3],[8,2],[9,2],[10,1]]){slide(d);assert.equal(run('match.length'),num)}
for(let ch of ['A','B']){
 click(ch);
 for(let d=1;d<=14;d++){
   slide(d);
   let scale=10n**BigInt(18-d),bins=new Map();
   source.forEach((r,i)=>{
    const q=(BigInt(r[ch==='A'?1:2])+scale/2n)/scale;
    const s=String(q).padStart(d+1,'0'),k=s[0]+'.'+s.slice(1);
    if(!bins.has(k))bins.set(k,[]);
    bins.get(k).push(i);
   });
   const vals=JSON.parse(run('JSON.stringify(Array.from(cache.get(mode+":"+Number($("digits").value))))'));
   assert.deepEqual(vals,Array.from(bins));
   assert.equal(run('match.includes(secret)'),true);
 }
 click('closest');
 console.log('closest',ch,run('match.join(",")'));
 assert.equal(run('keys[mode].every(i=>match.includes(i))'),true);
 click('answer');assert(!dom.reveal.hidden);
 slide(14);assert.equal(run('match.length'),1);
 slide(1);click('next');assert.equal(run('pg'),1);click('prev');assert.equal(run('pg'),0);
 click('other');assert(run('match.includes(secret)'));
}
click('reset');
for(let k=0;k<=8;k++){
 dom.ord.value=k;dom.ord.oninput();assert.equal(dom.order.textContent,k);
}
assert.equal(run('atlas.every((v,i)=>{let s=mapInfo(i);return s.split("<circle").length===9&&!/NaN|undefined/.test(s)})'),true);
console.log('PASS: all 12,346 maps and 345,688 rounding checks, decimal and derivative controls, navigation, reveal and reset.');
