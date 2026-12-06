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
function build(ids){let lo=new Uint8Array(dim),hi=new Uint8Array(dim);lo.fill(255);for(let i of ids)for(let j=0;j<dim;j++){lo[j]=Math.min(lo[j],V[i][j]);hi[j]=Math.max(hi[j],V[i][j])}if(ids.length<=32)return {lo,hi,ids};let j=0;for(let k=1;k<dim;k++)if(hi[k]-lo[k]>hi[j]-lo[j])j=k;ids.sort((a,b)=>V[a][j]-V[b][j]||a-b);let m=ids.length>>1;return {lo,hi,left:build(ids.slice(0,m)),right:build(ids.slice(m))}}
const root=build(V.map((_,i)=>i));
function box(n,q){let max=0,sq=0;for(let j=0;j<dim;j++){let d=Math.max(0,n.lo[j]-q[j],q[j]-n.hi[j]);max=Math.max(max,d);sq+=d*d}return [max,sq]}
function point(x,q){let max=0;for(let j=0;j<dim;j++)max=Math.max(max,Math.abs(x[j]-q[j]));return max}
function search(q,r,budget){let todo=[{n:root,b:box(root,q)}],hits=[],leaves=0,points=0,boxes=1;while(todo.length&&leaves<budget){todo.sort((a,b)=>b.b[0]-a.b[0]||b.b[1]-a.b[1]);let {n,b}=todo.pop();if(b[0]>r)break;if(n.ids){leaves++;for(let i of n.ids){points++;if(point(V[i],q)<=r)hits.push(i)}}else for(let c of [n.left,n.right]){let x=box(c,q);boxes++;if(x[0]<=r)todo.push({n:c,b:x})}}return {hits,leaves,points,boxes}}
const relative=B.a.slice(0,3502),results={};
for(let {s,kind} of queries){let q=embed(s),inv=inverse(s);
 for(let r of [2,3]){let truth=new Set;for(let a of relative){if(a.d>r)break;let i=lookup.get(key(compose(a.s,s)));if(i!==undefined)truth.add(i)}
 assert(truth.size>0);
 // Independent exact membership check for every indexed result by relative group element.
 let exact=i=>{let j=B.map.get(key(compose(corpus[i],inv)));return j!==undefined&&B.a[j].d<=r};
 let counts={truth:truth.size};
 for(let budget of [16,64,Infinity]){let x=search(q,r,budget),good=x.hits.filter(exact);assert(good.every(i=>truth.has(i)));if(!Number.isFinite(budget))assert.equal(good.length,truth.size);let k=Number.isFinite(budget)?String(budget):'all';counts[k]={hits:x.hits.length,good:good.length,points:x.points,leaves:x.leaves,boxes:x.boxes}}
 let k=kind+':'+r,a=results[k]??={queries:0,truth:0};a.queries++;a.truth+=counts.truth;for(let b of ['16','64','all']){let z=a[b]??={hits:0,good:0,points:0,leaves:0,boxes:0};for(let f of Object.keys(z))z[f]+=counts[b][f]}
 }}
console.log(JSON.stringify({corpus:corpus.length,queries:queries.length,dimensions:dim,tableBytes:patterns.length*anchors.length*48**3,vectorBytes:V.length*dim,results}));
