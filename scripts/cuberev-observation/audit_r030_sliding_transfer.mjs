// Independent transfer experiment: 8-puzzle graph, automorphism retrieval, certificates, one-error recovery.
import {strict as assert} from 'node:assert';
const P=Array.from({length:9},(_,i)=>9**i),N=9;
const encode=a=>a.reduce((s,x,i)=>s+x*P[i],0);
const decode=k=>P.map(p=>Math.floor(k/p)%9);
const goal=[1,2,3,4,5,6,7,8,0];
const color=i=>(Math.floor(i/3)+i%3)%2;
const adj=P.map((_,i)=>P.map((_,j)=>j).filter(j=>Math.abs(Math.floor(i/3)-Math.floor(j/3))+Math.abs(i%3-j%3)===1));
function parity(a){let s=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)s^=+(a[i]>a[j]);return s^color(a.indexOf(0))}
const inv=parity(goal);
function bfs(a){let k=encode(a),q=[k],d=new Map([[k,0]]),hist=[1];for(let i=0;i<q.length;i++){let x=q[i],z=decode(x).indexOf(0),dist=d.get(x);for(let j of adj[z]){let tile=Math.floor(x/P[j])%9,y=x+tile*(P[z]-P[j]);if(!d.has(y)){d.set(y,dist+1);q.push(y);hist[dist+1]=(hist[dist+1]??0)+1}}}assert.equal(q.length,181440);return {q,d,hist}}
const G=bfs(goal);
const rep=(blank)=>decode(G.q.find(k=>decode(k)[blank]===0));
const anchors=[8,7,4].map(rep),tables=anchors.map((a,i)=>i===0?G:bfs(a));
assert(anchors[0].every((x,i)=>x===goal[i]));
let cert=[0,0],pairs=0,triples=0,errors=0,oneRead=0,twoCandidates=0;
const masks=Array.from({length:9},(_,i)=>i).flatMap(i=>Array.from({length:8-i},(_,j)=>[i,i+j+1]));
function repair(a,p,q,missing){let x=a.slice();x[p]=missing;let y=a.slice();y[q]=missing;return [x,y].filter(v=>parity(v)===inv)}
for(let k of G.q){let a=decode(k),b=a.indexOf(0);assert.equal(parity(a),inv);
 let count=0;
 for(let [i,j] of masks){let x=a.slice();[x[i],x[j]]=[x[j],x[i]];let ambiguous=G.d.has(encode(x));assert.equal(ambiguous,(i===b||j===b)&&color(i)!==color(j));count+=!ambiguous;pairs++}
 assert.equal(count,color(b)?31:32);cert[color(b)]+=count;
 // For every omitted triple, exhibit a second legal state with identical observed cells.
 for(let i=0;i<7;i++)for(let j=i+1;j<8;j++)for(let h=j+1;h<9;h++){
 let indices=[i,j,h],found=false;
 for(let p=0;p<3&&!found;p++)for(let q=p+1;q<3&&!found;q++){let x=a.slice(),u=indices[p],v=indices[q];[x[u],x[v]]=[x[v],x[u]];found=G.d.has(encode(x))}
 if(!found){let x=a.slice();[x[i],x[j],x[h]]=[x[j],x[h],x[i]];found=G.d.has(encode(x))}
 assert(found);triples++}
 // A single substituted tile reading creates exactly one duplicate and one missing symbol.
 // If the two potential repairs are both legal, reread one duplicate cell once.
 for(let i=0;i<9;i++)for(let wrong=0;wrong<9;wrong++)if(wrong!==a[i]){
 let j=a.indexOf(wrong),z=a.slice();z[i]=wrong;
 const fixed=repair(z,i,j,a[i]);assert(fixed.length===1||fixed.length===2);
 if(fixed.length===1){assert.equal(encode(fixed[0]),k);oneRead++}
 else {twoCandidates++;let read=Math.min(i,j);let ans=fixed.find(x=>x[read]===a[read]);assert(ans&&encode(ans)===k)}
 errors++}
}
// Board dihedral symmetries and tile relabeling preserve legal adjacency.
// Transform an arbitrary anchor to representative with same blank orbit.
function maps(){let out=[];for(let refl=0;refl<2;refl++)for(let rot=0;rot<4;rot++){out.push(P.map((_,i)=>{let x=Math.floor(i/3),y=i%3;if(refl)y=2-y;for(let j=0;j<rot;j++)[x,y]=[y,2-x];return 3*x+y}))}return out}
const sym=maps();
function normalizer(a){let z=a.indexOf(0),kind=adj[z].length-2,base=anchors[kind],p=sym.find(p=>p[z]===base.indexOf(0));assert(p);let label=Array(9);for(let i=0;i<9;i++)label[a[i]]=base[p[i]];assert.equal(label[0],0);return {kind,f:x=>{let y=Array(9);for(let i=0;i<9;i++)y[p[i]]=label[x[i]];return y}}}
let distanceChecks=0,neighborChecks=0,seed=217;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
const tests=[];
for(let z=0;z<9;z++){let a;do{a=decode(G.q[rnd(G.q.length)])}while(a.indexOf(0)!==z);let norm=normalizer(a),direct=bfs(a),T=tables[norm.kind];assert.equal(encode(norm.f(a)),encode(anchors[norm.kind]));assert.deepEqual(direct.hist,T.hist);
 // Every reachable distance from each test anchor, not just sample.
 for(let k of direct.q){let x=decode(k),v=encode(norm.f(x));assert.equal(T.d.get(v),direct.d.get(k));distanceChecks++}
 // Exact radius search in a common sample corpus by reuse of normalized table.
 let hits=0,truth=0;for(let i=0;i<4096;i++){let k=G.q[rnd(G.q.length)],d=direct.d.get(k),dd=T.d.get(encode(norm.f(decode(k))));truth+=d<=8;hits+=dd<=8;assert.equal(d<=8,dd<=8);neighborChecks++}assert.equal(hits,truth);tests.push({blank:z,orbit:norm.kind,radius8:direct.hist.slice(0,9).reduce((a,b)=>a+b,0),maxDistance:direct.hist.length-1});
}
// Fixed-address repetition design, correcting one adversarial substituted reply.
// Every opposite-color pair and every triple is a possible distinguishing support.
let optimal=Infinity,optimalCount=0,feasible=0,schemes=0;const w=Array(9).fill(0);
function visit(i){if(i<9){for(let j=0;j<=3;j++){w[i]=j;visit(i+1)}return}schemes++;
 for(let [a,b] of masks)if(color(a)!==color(b)&&w[a]+w[b]<3)return;
 for(let a=0;a<7;a++)for(let b=a+1;b<8;b++)for(let c=b+1;c<9;c++)if(w[a]+w[b]+w[c]<3)return;
 feasible++;let n=w.reduce((a,b)=>a+b,0);if(n<optimal){optimal=n;optimalCount=1}else if(n===optimal)optimalCount++;
}
visit(0);assert.equal(optimal,13);assert.equal(optimalCount,1);
console.log(JSON.stringify({fixedError:{schemes,feasible,optimal,optimalCount},states:G.q.length,orbitCount:3,orbitBalls:tables.map(t=>[2,4,8,12].map(r=>t.hist.slice(0,r+1).reduce((a,b)=>a+b,0))),pairs,triples,cert,errors,parityCorrected:oneRead,needsReread:twoCandidates,distanceChecks,neighborChecks,tests}));
