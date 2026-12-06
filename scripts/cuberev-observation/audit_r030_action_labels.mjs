// Raw edge candidate rollout on a cube radius-2 neighborhood.
// No normalized Bellman oracle, no hidden target supplied to policy.
import { strict as assert } from 'node:assert';
const rows=[],stickers=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){let p=[x,y,z];if(p.filter(Boolean).length!==2)continue;let row=[];for(let k=0;k<3;k++)if(p[k]){row.push(stickers.length);stickers.push({p,k,s:p[k],c:2*k+(p[k]>0?1:0)})}rows.push(row)}
const moves=[];for(let axis=0;axis<3;axis++)for(let face of [-1,1]){let m=stickers.map((s,i)=>{if(s.p[axis]!==face)return i;let p=s.p.slice(),n=[0,0,0];n[s.k]=s.s;let j=(axis+1)%3,k=(axis+2)%3;for(let a of [p,n]){let t=a[j];a[j]=-a[k];a[k]=t}return stickers.findIndex(s=>s.p.every((v,i)=>v===p[i])&&n[s.k]===s.s)});let m2=m.map(i=>m[i]),m3=m2.map(i=>m[i]);moves.push(m,m2,m3)}
const id=stickers.map((_,i)=>i);
let anchor=id;
const anchorIndex=Number(process.argv[2]??0);assert(anchorIndex>=0&&anchorIndex<6);const anchorMoves=[[],[0,7,15,4,11,3],[2,10,5,16,6],[8,3,12,1,14],[5,17,2,9,13,6],[11,4,16,0,7,12]];
for(let q of anchorMoves[anchorIndex])anchor=anchor.map(j=>moves[q][j]);
const mode='learned';
const weight=0;
// Independent edge-only training: exact depth3 versus depth4 relative transformations.
// No depth<=2 transformations in training, no evaluation targets used in scores.
const trainBall=[{s:id,d:0}],trainSeen=new Set([id.join(',')]);
for(let i=0;i<trainBall.length;i++)if(trainBall[i].d<4)for(let m of moves){let s=trainBall[i].s.map(j=>m[j]),k=s.join(',');if(!trainSeen.has(k)){trainSeen.add(k);trainBall.push({s,d:trainBall[i].d+1})}}
const one=stickers.map((_,i)=>{let d=Array(24).fill(99),q=[i];d[i]=0;for(let j=0;j<q.length;j++)for(let m of moves){let a=m[q[j]];if(d[a]===99){d[a]=d[q[j]]+1;q.push(a)}}return d});
const inverse=a=>{let b=[];a.forEach((v,i)=>b[v]=i);return b};
const ai=inverse(anchor);
function features(p){let moved=0,stick=0,dist=0,mx=0,cycles=0,flip=0;let perm=rows.map(r=>p[r[0]]>>1),used=new Set;
 for(let i=0;i<12;i++){moved+=+(perm[i]!==i);flip+=+(perm[i]===i&&p[2*i]!==2*i);if(!used.has(i)){let j=i,k=0;while(!used.has(j)){used.add(j);j=perm[j];k++}cycles+=k-1}}
 for(let i=0;i<24;i++){stick+=+(p[i]!==i);dist+=one[i][p[i]];mx=Math.max(mx,one[i][p[i]])}
 return [moved/12,stick/24,dist/48,mx/4,cycles/12,flip/12]
}
let seed=183729;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
const pos=trainBall.filter(x=>x.d===3),neg=trainBall.filter(x=>x.d===4);
const data=Array.from({length:4096},()=>[features(pos[rand(pos.length)].s),features(neg[rand(neg.length)].s)]);
let w=Array(6).fill(.1);const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
function loss(){return data.reduce((s,[a,b])=>s+Math.log1p(Math.exp(dot(w,a)-dot(w,b))),0)/data.length}
const before=loss();for(let e=0;e<12;e++)for(let i=0;i<data.length;i++){let [a,b]=data[rand(data.length)],g=1/(1+Math.exp(dot(w,b)-dot(w,a)));w=w.map((v,j)=>v-.05*(g*(a[j]-b[j])+.001*v))}
const after=loss();assert(after<before);
function relFromColors(c){let p=Array(24);for(let i=0;i<12;i++){let a=c[2*i],b=c[2*i+1],j=edges.findIndex(e=>e.includes(a)&&e.includes(b));assert(j>=0);let s=+(edges[j][0]!==a);p[2*j+s]=2*i;p[2*j+(s^1)]=2*i+1}return ai.map(i=>p[i])}

const ball=[{s:anchor,d:0}],seen=new Set([anchor.join(',')]);
for(let i=0;i<ball.length;i++)if(ball[i].d<2)for(let m of moves){let s=ball[i].s.map(j=>m[j]),key=s.join(',');if(!seen.has(key)){seen.add(key);ball.push({s,d:ball[i].d+1})}}
assert.equal(ball.length,262);
const edges=rows.map(r=>r.map(i=>stickers[i].c)),state=x=>{let c=Array(24),perm=Array(12);x.s.forEach((j,i)=>{c[j]=stickers[i].c;perm[j>>1]=i>>1});let sign=0;for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)sign^=+(perm[i]>perm[j]);return {c,sign}};
const groups=new Map;for(let x of ball){let a=state(x),key=a.c.filter((_,i)=>i%2===0&&i<22).join('');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(a)}
// Deterministic prefix sample, selected before evaluating any candidate scores.
const selected=[...groups.keys()].sort((a,b)=>a.localeCompare(b));let sample=[];for(let i=0;i<12;i++)sample.push(selected[Math.floor(i*selected.length/12)]);
const keep=new Set(sample);
const stats={mode,ball:ball.length,prefixes:12,localStates:0,base:[0,0,0],roll:[0,0,0],globalBase:0,globalRoll:0,outOfPriorBranches:0,unsafeActions:0,actions:0,maxCandidates:0,states:0,scrambled:process.argv.includes('--scrambled'),train:[pos.length,neg.length],before:+before.toFixed(6),after:+after.toFixed(6),weights:w.map(x=>+x.toFixed(6)),top8Hits:0,top8Count:0,predictedBase:0,predictedRoll:0};
const training=[];for(let [key,local] of groups){if(!keep.has(key))continue;stats.localStates+=local.length;let prefix=Array.from(key,Number),global=[],c=Array(24);function gen(i,used,flip,sign){if(i===12){global.push({c:c.slice(),sign});return}for(let j=0;j<12;j++)if(!(used>>j&1))for(let s=0;s<2;s++){if(i<11&&edges[j][s]!==prefix[i]||i===11&&s!==flip)continue;c[2*i]=edges[j][s];c[2*i+1]=edges[j][s^1];let p=0;for(let k=j+1;k<12;k++)p^=used>>k&1;gen(i+1,used|1<<j,flip^s,sign^p)}}gen(0,0,0,0);
 let map=new Map(global.map((x,i)=>[x.c.join(''),i])),L=new Set(local.map(x=>map.get(x.c.join(''))));assert(!L.has(undefined)&&L.size===local.length);for(let x of local)assert.equal(global[map.get(x.c.join(''))].sign,x.sign);
 // Scores depend only on anchor and globally feasible candidates, not true local support.
 const scores=global.map((x,i)=>{let f=features(relFromColors(x.c));return [mode==='mismatch'?f[1]:dot(w,f),i]}).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 const W=new Map(mode==='oracle'?[...L].map(i=>[i,1]):scores.slice(0,8).map((x,j)=>[x[1],8-j]));
 for(let [_,i] of scores.slice(0,8)){stats.top8Count++;stats.top8Hits+=+L.has(i)}
 stats.maxCandidates=Math.max(stats.maxCandidates,global.length);stats.states+=global.length;
 let order=Array.from({length:11},(_,i)=>i).sort((a,b)=>prefix[a]-prefix[b]||a-b).concat(11).flatMap(i=>[2*i,2*i+1]);let mask=0;for(let i=0;i<11;i++)mask|=1<<(2*i);
 function partition(ids,q,t){let parts=Array.from({length:t===13?12:6},()=>[]);for(let i of ids){let x=global[i];parts[x.c[q]+(t===13?6*x.sign:0)].push(i)}return parts.filter(x=>x.length)}
 function choose(ids,mask,t){let best=Infinity,mx=Infinity,q0=-1;for(let q of order)if(!(mask>>q&1)){let f=Array(12).fill(0);for(let i of ids){let x=global[i];f[x.c[q]+(t===13?6*x.sign:0)]++}let z=f.reduce((s,n)=>s+n*n,0),w=Math.max(...f);if(z<best||z===best&&w<mx){best=z;mx=w;q0=q}}return q0}
 const zero=()=>({worst:0,cost:0,early:0,globalCost:0,predicted:0});
 const join=(out,a)=>{out.worst=Math.max(out.worst,a.worst);out.cost+=a.cost;out.early+=a.early;out.globalCost+=a.globalCost;out.predicted+=a.predicted};
 const leaf=(ids,t)=>({worst:t,cost:L.has(ids[0])?t:0,early:L.has(ids[0])&&t===17?1:0,globalCost:t,predicted:(W.get(ids[0])??0)*t});
 const score=x=>x.predicted;
 const better=(a,b)=>score(a)<score(b)||score(a)===score(b)&&a.globalCost<b.globalCost;
 const memo=new Map;function tail(ids,mask,t){if(ids.length===1&&t>=14)return leaf(ids,t);if(t>=19)return {worst:20,cost:Infinity,early:0,globalCost:Infinity,predicted:Infinity};let key=mask+':'+ids.join(',');if(memo.has(key))return memo.get(key);let q=choose(ids,mask,t),out=zero();for(let child of partition(ids,q,t))join(out,tail(child,mask|1<<q,t+1));memo.set(key,out);return out}
 let all=global.map((_,i)=>i),base=tail(all,mask,11);assert(base.worst<=19);stats.base[0]+=base.cost;stats.base[1]+=base.early;stats.base[2]=Math.max(stats.base[2],base.worst);stats.globalBase+=base.globalCost;stats.predictedBase+=base.predicted;

 // Collect root actions only: exact greedy continuation labels.
 // Feature vector derived from candidate partitions, never actual local membership.
 const feat=(parts,ids,q)=>{let n=ids.length,p=ids.reduce((a,i)=>a+(W.get(i)??0),0),mass=parts.map(a=>a.length/n),pm=parts.map(a=>a.reduce((s,i)=>s+(W.get(i)??0),0)/(p||1));return [1,Math.log2(n)/13,mass.reduce((a,b)=>a+b*b,0),Math.max(...mass),pm.reduce((a,b)=>a+b*b,0),Math.max(...pm),parts.length/12,q%2,+(q>=22),mass.filter(x=>x*n===1).length/12]};
 const qs=[];for(let q of order)if(!(mask>>q&1)){let parts=partition(all,q,11),v=zero();for(let child of parts)join(v,tail(child,mask|1<<q,12));qs.push({q,f:feat(parts,all,q),ok:v.worst<=19,c:v.worst<=19?v.predicted/36:null,truth:v.worst<=19?v.cost:null,global:v.worst<=19?v.globalCost:null})}
 let best=Math.min(...qs.filter(x=>x.ok).map(x=>x.c));for(let x of qs)if(x.ok)x.regret=x.c-best;
 training.push({prefix:key,local:local.length,base:base.cost,basePred:base.predicted/36,baseQ:choose(all,mask,11),qs});
}
console.log(JSON.stringify({anchorIndex,training,stats:{states:stats.states,local:stats.localStates}}));
