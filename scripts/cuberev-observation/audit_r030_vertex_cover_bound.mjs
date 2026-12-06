// Exhaustive small graph control for a structural worst-case lower bound.
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
const s=readFileSync(process.argv[2],'utf8');
const a=s.indexOf('function solveGraphClockMean('),b=s.indexOf('function auditRawClockConflict(',a);
const solve=new Function(s.slice(a,b)+'return solveGraphClockMean;')();
const ra=s.indexOf('function auditRawGraphClock('),rb=s.indexOf('function auditGraphClockControls(',ra);
const raw=new Function(s.slice(ra,rb)+'return auditRawGraphClock;')();
const pop=x=>x.toString(2).replace(/0/g,'').length;
let count=0,knownTight=0,unknownTight=0,rawChecks=0;const examples=[],stats={};
for(let v=2;v<=5;v++){
 const es=[];for(let u=0;u<v;u++)for(let w=u+1;w<v;w++)es.push([u,w]);
 for(let mask=1;mask<2**es.length;mask++){
  const n=pop(mask);if(n<2||n>5)continue;const E=es.filter((_,i)=>mask>>i&1);
  const deg=Array(v).fill(0);for(const [u,w] of E){deg[u]++;deg[w]++}if(deg.includes(0))continue;
  let tau=v;for(let m=0;m<2**v;m++)if(E.every(([u,w])=>(m>>u&1)||(m>>w&1)))tau=Math.min(tau,pop(m));
  let c=0;const seen=new Set();for(let u=0;u<v;u++)if(!seen.has(u)){c++;const q=[u];seen.add(u);while(q.length){const x=q.pop();for(const e of E)if(e.includes(x)){const y=e[0]^e[1]^x;if(!seen.has(y)){seen.add(y);q.push(y)}}}}
  const beta=n-v+c,cl=n+beta-1,ck=cl-(beta>0?1:0),lbK=Math.max(ck,2*n-tau-2),lbU=Math.max(cl,2*n-tau-1);
  let K=-1,U=-1;for(let cap=Math.min(lbK,lbU);cap<=2*n-2;cap++){const r=solve(E,v,cap,2*n+1,false,false,'row');if(K<0&&r.costs.every(Number.isFinite))K=cap;if(U<0&&Number.isFinite(r.clock))U=cap;if(K>=0&&U>=0)break}
  assert(K>=lbK&&U>=lbU);count++;knownTight+=+(K===lbK);unknownTight+=+(U===lbU);
  const key=[n,beta,tau].join(':');const st=stats[key]??={count:0,K:0,U:0};st.count++;st.K+=+(K===lbK);st.U+=+(U===lbU);
  if((K>lbK||U>lbU)&&examples.length<6)examples.push({E,K,U,lbK,lbU,beta,tau});
  if(n<=4&&rawChecks<24){for(const cap of new Set([K,K-1,U,U-1])){const r=raw(E,cap,2*n+1);assert.equal(r.costs.every(Number.isFinite),cap>=K);assert.equal(Number.isFinite(r.clock),cap>=U)}rawChecks++}
 }
}
assert.deepEqual([count,knownTight,unknownTight,rawChecks],[431,240,168,24]);
console.log(JSON.stringify({count,knownTight,unknownTight,rawChecks,examples,stats}));
