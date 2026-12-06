// Raw edge candidate rollout on a cube radius-2 neighborhood.
// No normalized Bellman oracle, no hidden target supplied to policy.
import { strict as assert } from 'node:assert';
const rows=[],stickers=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){let p=[x,y,z];if(p.filter(Boolean).length!==2)continue;let row=[];for(let k=0;k<3;k++)if(p[k]){row.push(stickers.length);stickers.push({p,k,s:p[k],c:2*k+(p[k]>0?1:0)})}rows.push(row)}
const moves=[];for(let axis=0;axis<3;axis++)for(let face of [-1,1]){let m=stickers.map((s,i)=>{if(s.p[axis]!==face)return i;let p=s.p.slice(),n=[0,0,0];n[s.k]=s.s;let j=(axis+1)%3,k=(axis+2)%3;for(let a of [p,n]){let t=a[j];a[j]=-a[k];a[k]=t}return stickers.findIndex(s=>s.p.every((v,i)=>v===p[i])&&n[s.k]===s.s)});let m2=m.map(i=>m[i]),m3=m2.map(i=>m[i]);moves.push(m,m2,m3)}
const id=stickers.map((_,i)=>i);
let anchor=id;
if(process.argv.includes('--scrambled'))for(let q of [0,7,15,4,11,3])anchor=anchor.map(j=>moves[q][j]);
const weight=process.argv.includes('--mixed')?3696:0;
const ball=[{s:anchor,d:0}],seen=new Set([anchor.join(',')]);
for(let i=0;i<ball.length;i++)if(ball[i].d<2)for(let m of moves){let s=ball[i].s.map(j=>m[j]),key=s.join(',');if(!seen.has(key)){seen.add(key);ball.push({s,d:ball[i].d+1})}}
assert.equal(ball.length,262);
const edges=rows.map(r=>r.map(i=>stickers[i].c)),state=x=>{let c=Array(24),perm=Array(12);x.s.forEach((j,i)=>{c[j]=stickers[i].c;perm[j>>1]=i>>1});let sign=0;for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)sign^=+(perm[i]>perm[j]);return {c,sign}};
const groups=new Map;for(let x of ball){let a=state(x),key=a.c.filter((_,i)=>i%2===0&&i<22).join('');if(!groups.has(key))groups.set(key,[]);groups.get(key).push(a)}
const stats={ball:ball.length,prefixes:groups.size,base:[0,0,0],roll:[0,0,0],globalBase:0,globalRoll:0,outOfPriorBranches:0,unsafeActions:0,actions:0,maxCandidates:0,states:0,weight,scrambled:process.argv.includes('--scrambled')};
for(let [key,local] of groups){let prefix=Array.from(key,Number),global=[],c=Array(24);function gen(i,used,flip,sign){if(i===12){global.push({c:c.slice(),sign});return}for(let j=0;j<12;j++)if(!(used>>j&1))for(let s=0;s<2;s++){if(i<11&&edges[j][s]!==prefix[i]||i===11&&s!==flip)continue;c[2*i]=edges[j][s];c[2*i+1]=edges[j][s^1];let p=0;for(let k=j+1;k<12;k++)p^=used>>k&1;gen(i+1,used|1<<j,flip^s,sign^p)}}gen(0,0,0,0);
 let map=new Map(global.map((x,i)=>[x.c.join(''),i])),L=new Set(local.map(x=>map.get(x.c.join(''))));assert(!L.has(undefined)&&L.size===local.length);for(let x of local)assert.equal(global[map.get(x.c.join(''))].sign,x.sign);
 stats.maxCandidates=Math.max(stats.maxCandidates,global.length);stats.states+=global.length;
 let order=Array.from({length:11},(_,i)=>i).sort((a,b)=>prefix[a]-prefix[b]||a-b).concat(11).flatMap(i=>[2*i,2*i+1]);let mask=0;for(let i=0;i<11;i++)mask|=1<<(2*i);
 function partition(ids,q,t){let parts=Array.from({length:t===13?12:6},()=>[]);for(let i of ids){let x=global[i];parts[x.c[q]+(t===13?6*x.sign:0)].push(i)}return parts.filter(x=>x.length)}
 function choose(ids,mask,t){let best=Infinity,mx=Infinity,q0=-1;for(let q of order)if(!(mask>>q&1)){let f=Array(12).fill(0);for(let i of ids){let x=global[i];f[x.c[q]+(t===13?6*x.sign:0)]++}let z=f.reduce((s,n)=>s+n*n,0),w=Math.max(...f);if(z<best||z===best&&w<mx){best=z;mx=w;q0=q}}return q0}
 const zero=()=>({worst:0,cost:0,early:0,globalCost:0});
 const join=(out,a)=>{out.worst=Math.max(out.worst,a.worst);out.cost+=a.cost;out.early+=a.early;out.globalCost+=a.globalCost};
 const leaf=(ids,t)=>({worst:t,cost:L.has(ids[0])?t:0,early:L.has(ids[0])&&t===17?1:0,globalCost:t});
 const score=x=>weight?weight*x.cost+x.globalCost:x.cost;
 const better=(a,b)=>score(a)<score(b)||score(a)===score(b)&&a.early>b.early;
 const memo=new Map;function tail(ids,mask,t){if(ids.length===1&&t>=14)return leaf(ids,t);if(t>=19)return {worst:20,cost:Infinity,early:0,globalCost:Infinity};let key=mask+':'+ids.join(',');if(memo.has(key))return memo.get(key);let q=choose(ids,mask,t),out=zero();for(let child of partition(ids,q,t))join(out,tail(child,mask|1<<q,t+1));memo.set(key,out);return out}
 let all=global.map((_,i)=>i),base=tail(all,mask,11);assert(base.worst<=19);stats.base[0]+=base.cost;stats.base[1]+=base.early;stats.base[2]=Math.max(stats.base[2],base.worst);stats.globalBase+=base.globalCost;
 function roll(ids,mask,t){if(ids.length===1&&t>=14)return leaf(ids,t);if(!ids.some(i=>L.has(i))){stats.outOfPriorBranches++;return tail(ids,mask,t)}let q0=choose(ids,mask,t),best=tail(ids,mask,t),bestQ=q0;
 for(let q of order)if(q!==q0&&!(mask>>q&1)){stats.actions++;let v=zero();for(let child of partition(ids,q,t)){join(v,tail(child,mask|1<<q,t+1));if(v.worst>19)break}if(v.worst>19){stats.unsafeActions++;continue}if(better(v,best)){best=v;bestQ=q}}
 let v=zero();for(let child of partition(ids,bestQ,t))join(v,roll(child,mask|1<<bestQ,t+1));assert(v.worst<=19&&!better(best,v));return v}
 let a=roll(all,mask,11);stats.roll[0]+=a.cost;stats.roll[1]+=a.early;stats.roll[2]=Math.max(stats.roll[2],a.worst);stats.globalRoll+=a.globalCost;
}
if(!stats.scrambled&&!weight){assert.deepEqual(stats.base,[4774,56,19]);assert.deepEqual(stats.roll,[4620,108,19]);assert.equal(stats.states,968320)}
console.log(JSON.stringify(stats));
