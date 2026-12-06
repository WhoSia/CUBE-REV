// Greedy prefix + local cap19 lexicographic tail. Uniform legal edge model.
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
const source=readFileSync(process.argv[2],'utf8');
let s=source.slice(source.indexOf('function solveGraphClockMean('),source.indexOf('function auditRawClockConflict'));
s=s.replace('caps,n,v,all,H};','caps,n,v,all,H,counters:()=>({mc,cc,uc})};');
const solve=new Function(s+'return solveGraphClockMean;')();
const E=['UR','UF','UL','UB','DR','DF','DL','DB','FR','FL','BL','BR'].map(l=>[...l].map(c=>'URFDLB'.indexOf(c)));
const {mass,actions,digits,pop,sum,all,H,counters}=solve(E,6,19,14,'oracle',false,process.argv.includes('--row')?'row':'character');
const fact=n=>n<2?1:n*fact(n-1),N=980995276800;
function run(mode){const memo=new Map();let visited=0,choices=0,lateActions=0,lateCount=0;
const tOf=(h,m)=>24-2*pop[m]+sum[h],z=(h,m,r,p)=>p<0?mass(h,m,r,0)+mass(h,m,r,1):mass(h,m,r,p);
const norm=(h,m,r,p)=>{let b=pop[m]-sum[h];if(b>0)r=0;if(b>=2||Array.from({length:6},(_,c)=>digits[h*6+c]).some(x=>x>=2))p=0;return [h,m,r,p]};
const better=(x,y)=>!y||(mode==='deadline'?(x[1]>y[1]||x[1]===y[1]&&x[0]<y[0]):(x[0]<y[0]||x[0]===y[0]&&x[1]>y[1]));
function late(h,m,r,p){[h,m,r,p]=norm(h,m,r,p);let w=z(h,m,r,p),t=tOf(h,m);if(w<=1)return [0,t===17?w:0];if(t>=19)return [Infinity,0];let key=[h,m,r,p].join(':');if(memo.has(key))return memo.get(key);lateCount++;let best=null;actions(h,m,r,true,ch=>{lateActions++;let c=w,a=0,total=0;for(let [x,l,u,s] of ch){let v=z(x,l,u,p^s);total+=v;if(v){let [k,e]=late(x,l,u,p^s);c+=k;a+=e}}assert.equal(total,w);if(Number.isFinite(c)&&better([c,a],best))best=[c,a]});let out=best??[Infinity,0];memo.set(key,out);return out}
function add(map,h,m,r,p,k){if(pop[m]>sum[h])r=0;const key=[h,m,r,p].join(':');let x=map.get(key);if(x)x.k+=k;else map.set(key,{h,m,r,p,k})}
let layer=new Map(),hist=Array(20).fill(0);
for(let h=0;h<H;h++)if(sum[h]===11&&z(h,all,0,-1)){let k=fact(11);for(let c=0;c<6;c++)k/=fact(digits[h*6+c]);assert(Number.isSafeInteger(k));add(layer,h,all,0,-1,k)}
for(let t=11;t<=19;t++){let next=new Map(),work=new Map();for(let {h,m,r,p,k} of layer.values()){if(p<0&&t>=14){for(let a=0;a<2;a++)if(z(h,m,r,a))add(work,h,m,r,a,k)}else add(work,h,m,r,p,k)}
for(let {h,m,r,p,k} of work.values()){let w=z(h,m,r,p);if(w===1){hist[t]+=k;continue}assert(w&&t<19);visited++;let best=null;actions(h,m,r,p>=0,ch=>{choices++;let c=0,e=0,sq=0,mx=0,sz=0,branches=[];for(let [x,l,u,s] of ch){let a=p<0?-1:p^s,ww=z(x,l,u,a);if(!ww)continue;sz+=ww;branches.push([x,l,u,a]);if(t>=14){let [cc,ee]=late(x,l,u,a);c+=cc;e+=ee}for(let v of a<0&&t+1===14?[mass(x,l,u,0),mass(x,l,u,1)]:[ww]){sq+=v*v;mx=Math.max(mx,v)}}assert.equal(sz,w);if(t>=14){let pair=[c,e];if(Number.isFinite(c)&&(!best||better(pair,best.pair)))best={pair,branches}}else if(!best||sq<best.sq||sq===best.sq&&mx<best.mx)best={sq,mx,branches}});assert(best,'infeasible greedy prefix');for(let [x,l,u,a] of best.branches)add(next,x,l,u,a,k)}
layer=next}
const total=hist.reduce((a,b)=>a+b,0),costSum=hist.reduce((a,b,i)=>a+b*i,0);
assert.equal(total,N);assert.deepEqual(hist.slice(17),mode==='mean'?[389564683200,575794296000,15636297600]:[391800024000,569088273600,20106979200]);
assert.equal(costSum,mode==='mean'?17283986596800:17286221937600);
assert.equal(lateCount,414159);
return {mode,total,costSum,mean:costSum/total,early:hist[17],hist:hist.map((x,i)=>[i,x]).filter(x=>x[1]),visited,choices,lateCount,lateActions,counters:counters()}}
console.log(JSON.stringify(run('mean')));
console.log(JSON.stringify(run('deadline')));
