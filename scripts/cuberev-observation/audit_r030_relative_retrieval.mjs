// Cube landmark embedding and bounded/complete k-d tree range retrieval.
import {strict as assert} from 'node:assert';
const st=[],rows=[];
for(let type of [2,3])for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){let p=[x,y,z];if(p.filter(Boolean).length!==type)continue;let row=[];for(let k=0;k<3;k++)if(p[k]){let n=[0,0,0];n[k]=p[k];row.push(st.length);st.push({p,n})}rows.push(row)}
const id=st.map((_,i)=>i),moves=[];
const compose=(a,b)=>b.map(i=>a[i]),inverse=a=>{let b=[];a.forEach((v,i)=>b[v]=i);return b},key=a=>String.fromCharCode(...a);
for(let axis=0;axis<3;axis++)for(let face of [-1,1]){let m=st.map((s,i)=>{if(s.p[axis]!==face)return i;let p=s.p.slice(),n=s.n.slice(),j=(axis+1)%3,k=(axis+2)%3;for(let a of [p,n]){let t=a[j];a[j]=-a[k];a[k]=t}return st.findIndex(s=>s.p.every((v,i)=>v===p[i])&&s.n.every((v,i)=>v===n[i]))});let m2=compose(m,m),m3=compose(m,m2);assert.equal(key(compose(m,m3)),key(id));moves.push(m,m2,m3)}
function ball(r){let a=[{s:id,d:0}],map=new Map([[key(id),0]]);for(let i=0;i<a.length;i++)if(a[i].d<r)for(let m of moves){let s=compose(m,a[i].s),k=key(s);if(!map.has(k)){map.set(k,a.length);a.push({s,d:a[i].d+1})}}return {a,map}}
const B=ball(4);assert.equal(B.a.length,46741);
let rng=123456789;const rand=n=>{rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng%n};
function scramble(n){let s=id;for(let i=0;i<n;i++)s=compose(moves[rand(18)],s);return s}
const anchors=[id,...Array.from({length:3},()=>scramble(12))];
const patterns=Array.from({length:20},(_,i)=>[rows[i][0],rows[(i+7)%20][0],rows[(i+13)%20][0]]);
const tuple=(s,p)=>(s[p[0]]*48+s[p[1]])*48+s[p[2]];
function table(root){let d=new Uint8Array(48**3);d.fill(255);let q=[root];d[root]=0;for(let i=0;i<q.length;i++){let t=q[i],a=Math.floor(t/2304),b=Math.floor(t/48)%48,c=t%48;for(let m of moves){let k=(m[a]*48+m[b])*48+m[c];if(d[k]===255){d[k]=d[t]+1;q.push(k)}}}return d}
const tables=patterns.map(p=>anchors.map(a=>table(tuple(a,p))));
const dim=patterns.length*anchors.length;
function embed(s){let z=new Uint8Array(dim),k=0;for(let i=0;i<patterns.length;i++){let t=tuple(s,patterns[i]);for(let a of tables[i]){assert(a[t]!==255);z[k++]=a[t]}}return z}
// Held-out inside-ball states removed from corpus; outside-ball queries exactly depth5.
const queries=[],excluded=new Set();
while(queries.length<8){let i=3502+rand(B.a.length-3502);if(!excluded.has(i)){excluded.add(i);queries.push({s:B.a[i].s,kind:'inside'})}}
let outside=new Set;while(outside.size<8){let s=compose(moves[rand(18)],B.a[3502+rand(B.a.length-3502)].s),k=key(s);if(!B.map.has(k)&&!outside.has(k)){outside.add(k);queries.push({s,kind:'outside'})}}
const corpus=B.a.filter((_,i)=>!excluded.has(i)).map(x=>x.s),lookup=new Map(corpus.map((s,i)=>[key(s),i])),V=corpus.map(embed);

// Relative PDB lower bounds and translation-hash exact baseline.
// PDB tables rooted at solved positions (anchors[0]); inverse relation yields another bound.
const results={};
for(let {s,kind} of queries){let inv=inverse(s);
 for(let r of [2,3]){let truth=new Set,probes=0;for(let a of B.a){if(a.d>r)break;++probes;let i=lookup.get(key(compose(a.s,s)));if(i!==undefined)truth.add(i)}
 let forward=0,both=0,evalForward=0,evalReverse=0,exact=0;
 for(let i=0;i<corpus.length;i++){
   let x=corpus[i],rel=compose(x,inv),pass=true;
   for(let j=0;j<patterns.length;j++){++evalForward;if(tables[j][0][tuple(rel,patterns[j])]>r){pass=false;break}}
   if(!pass){assert(!truth.has(i));continue}++forward;
   let rev=inverse(rel);
   for(let j=0;j<patterns.length;j++){++evalReverse;if(tables[j][0][tuple(rev,patterns[j])]>r){pass=false;break}}
   if(!pass){assert(!truth.has(i));continue}++both;
   let d=B.map.get(key(rel));if(d!==undefined&&B.a[d].d<=r){assert(truth.has(i));++exact}
 }
 assert.equal(exact,truth.size);
 let k=kind+':'+r,a=results[k]??={queries:0,truth:0,probes:0,forward:0,both:0,evalForward:0,evalReverse:0};a.queries++;a.truth+=truth.size;a.probes+=probes;a.forward+=forward;a.both+=both;a.evalForward+=evalForward;a.evalReverse+=evalReverse;
 }}
console.log(JSON.stringify({corpus:corpus.length,queries:queries.length,results}));
