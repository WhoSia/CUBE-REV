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

// Pairwise ranking on independent synthetic triplets; no evaluation-query training.
const D=100,H=8,TRAIN=4096;
const ids=rows.map(r=>r[0]);
const feat=(a,b,u,v)=>{let f=new Float64Array(D);for(let i=0;i<80;i++)f[i]=Math.abs(u[i]-v[i])/4;for(let i=0;i<20;i++)f[80+i]=+(a[ids[i]]!==b[ids[i]]);return f};
const summary=f=>{let z=new Float64Array(8);for(let i=0;i<80;i++){z[0]+=f[i]/80;z[1]=Math.max(z[1],f[i]);z[2]+=f[i]*f[i]/80;z[3]+=f[i]>0?1/80:0}for(let i=80;i<100;i++){z[4]+=f[i]/20;z[i<92?5:6]+=f[i]/(i<92?12:8)}z[7]=z[0]*z[4];return z};
// Independently seeded secondary evaluation cohort; reserve before training.
let testSeed=987654321;const trand=n=>{testSeed=(Math.imul(testSeed,1664525)+1013904223)>>>0;return testSeed%n};
const extraKeys=new Set(queries.map(x=>key(x.s)));let extra=0;
while(extra<16){let s=compose(moves[trand(18)],B.a[3502+trand(B.a.length-3502)].s),k=key(s);if(!B.map.has(k)&&!extraKeys.has(k)){extraKeys.add(k);queries.push({s,kind:'new_depth5'});extra++}}
const held=new Set([...corpus,...queries.map(x=>x.s)].map(key));
const samples=[];let trainAnchors=new Set();
while(samples.length<TRAIN){
 let a=scramble(14);if(held.has(key(a)))continue;
 let p=B.a[19+rand(3483)].s,n=B.a[3502+rand(B.a.length-3502)].s;
 let x=compose(p,a),y=compose(n,a);if(held.has(key(x))||held.has(key(y)))continue;
 let u=embed(a),fp=feat(a,x,u,embed(x)),fn=feat(a,y,u,embed(y));samples.push([fp,fn,summary(fp),summary(fn)]);trainAnchors.add(key(a));
}
let w=new Float64Array(D);w.fill(1/D);
const dot=(a,b)=>{let v=0;for(let i=0;i<a.length;i++)v+=a[i]*b[i];return v};
const sigmoid=x=>1/(1+Math.exp(-Math.max(-40,Math.min(40,x))));
let A=Array.from({length:H},()=>Float64Array.from({length:8},()=>((rand(10001)/10000)-.5)*.8)),bias=new Float64Array(H),out=Float64Array.from({length:H},()=>((rand(10001)/10000)-.5)*.8);
function forward(x){let h=A.map((a,i)=>Math.tanh(dot(a,x)+bias[i]));return [dot(out,h),h]}
function net(x){return forward(x)[0]}
function step(p,n){let [sp,hp]=forward(p),[sn,hn]=forward(n),g=sigmoid(sp-sn),lr=.04;for(let j=0;j<H;j++){let old=out[j],gp=g*old*(1-hp[j]*hp[j]),gn=-g*old*(1-hn[j]*hn[j]);out[j]-=lr*g*(hp[j]-hn[j]);bias[j]-=lr*(gp+gn);for(let k=0;k<8;k++)A[j][k]-=lr*(gp*p[k]+gn*n[k])}}
function losses(){let l=0,m=0,acc=0,accN=0;for(let [p,n,x,y] of samples){let d=dot(w,p)-dot(w,n),e=net(x)-net(y);l+=Math.log1p(Math.exp(d));m+=Math.log1p(Math.exp(e));acc+=d<0;accN+=e<0}return [l/TRAIN,m/TRAIN,acc,accN].map(x=>Math.round(x*1e6)/1e6)}
const before=losses();
for(let epoch=0;epoch<12;epoch++)for(let k=0;k<TRAIN;k++){let [p,n,x,y]=samples[rand(TRAIN)],g=sigmoid(dot(w,p)-dot(w,n));for(let i=0;i<D;i++)w[i]=Math.max(0,w[i]-.012*(g*(p[i]-n[i])+.002*w[i]));step(x,y)}
const after=losses();
let results={};for(let {s,kind} of queries){
 let u=embed(s),truth=new Set;for(let a of B.a){if(a.d>3)break;let i=lookup.get(key(compose(a.s,s)));if(i!==undefined)truth.add(i)}
 let score={hamming:[],landmark:[],learned:[],neural:[]};
 for(let i=0;i<corpus.length;i++){let f=feat(s,corpus[i],u,V[i]),g=summary(f);score.hamming.push([g[4],i]);score.landmark.push([g[0],i]);score.learned.push([dot(w,f),i]);score.neural.push([net(g),i])}
 let r=results[kind]??={queries:0,truth:0};r.queries++;r.truth+=truth.size;
 for(let sc of Object.values(score))sc.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
// Fixed equal rank sum; no test-selected mixing weight.
const ranks=new Int32Array(corpus.length);for(let name of ['landmark','neural'])score[name].forEach((x,j)=>ranks[x[1]]+=j);
score.fusion=Array.from(ranks,(x,i)=>[x,i]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
for(let [name,sc] of Object.entries(score)){let v=r[name]??=[0,0,0];for(let j=0;j<3;j++){let k=[64,256,1024][j];v[j]+=sc.slice(0,k).filter(x=>truth.has(x[1])).length}}
}
console.log(JSON.stringify({train:TRAIN,trainAnchors:trainAnchors.size,epochs:12,before,after,results,weights:Array.from(w).map(x=>Math.round(x*1e5)/1e5),network:{hidden:A.map(x=>Array.from(x,v=>Math.round(v*1e6)/1e6)),bias:Array.from(bias,v=>Math.round(v*1e6)/1e6),out:Array.from(out,v=>Math.round(v*1e6)/1e6)}}));
