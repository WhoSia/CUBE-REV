// Train on four anchor families, test on two unseen anchor families.
import {readFileSync} from 'node:fs';
import {strict as assert} from 'node:assert';
const code=readFileSync(process.argv[2],'utf8').replace(/^import .*;\n/m,'');
const result=[];
for(let i=0;i<6;i++)new Function('assert','process','console',code)(assert,{argv:['node','audit',String(i)]},{log:s=>result.push(JSON.parse(s))});
const data=result.flatMap(x=>x.training.map(r=>({...r,anchor:x.anchorIndex})));
const train=data.filter(x=>x.anchor<4),test=data.filter(x=>x.anchor>=4);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
let w=Array(10).fill(0);
for(let e=0;e<400;e++)for(let r of train)for(let q of r.qs)if(q.ok){let err=dot(w,q.f)-q.regret;w=w.map((v,i)=>v-.01*(err*q.f[i]+.001*v))}
let pw=Array(10).fill(0),pairs=0;
for(let e=0;e<100;e++)for(let r of train){let ok=r.qs.filter(q=>q.ok);for(let a of ok)for(let b of ok)if(a.c<b.c-1e-9){let d=a.f.map((v,i)=>v-b.f[i]),g=(b.c-a.c)/(1+Math.exp(-dot(pw,d)));pw=pw.map((v,i)=>v-.02*(g*d[i]+.0001*v));if(!e)pairs++}}
function evalSet(rs,rank,k,baseline){let cost=0,actual=0,evaluated=0,rejected=0,match=0,teacher=0,base=0,baseActual=0,teacherActual=0;for(let r of rs){const b=r.qs.find(x=>x.q===r.baseQ);assert(b.ok);let t=r.qs.filter(x=>x.ok).reduce((a,b)=>a.c<b.c?a:b);let order=r.qs.slice().sort((a,b)=>rank(a)-rank(b));let pool=order.slice(0,k);if(baseline&&!pool.includes(b))pool.push(b);evaluated+=pool.length;rejected+=pool.filter(x=>!x.ok).length;let valid=pool.filter(x=>x.ok);if(!valid.length)valid=[b];let a=valid.reduce((x,y)=>x.c<y.c||x.c===y.c&&x.global<=y.global?x:y);cost+=Math.round(36*a.c);actual+=a.truth;teacher+=Math.round(36*t.c);base+=Math.round(36*b.c);baseActual+=b.truth;teacherActual+=t.truth;match+=Math.abs(a.c-t.c)<1e-9;if(baseline)assert(a.c<=b.c+1e-9)}return {records:rs.length,cost,actual,evaluated,rejected,match,teacher,base,baseActual,teacherActual}}
const methods={regression:q=>dot(w,q.f),pairwise:q=>dot(pw,q.f),weighted_gini:q=>q.f[4],unweighted_gini:q=>q.f[2]};
const reports={};for(let [name,rank] of Object.entries(methods)){reports[name]={};for(let k of [1,2,4])reports[name][k]=evalSet(test,rank,k,true)}
reports.direct=evalSet(test,methods.regression,1,false);
console.log(JSON.stringify({trainRecords:train.length,testRecords:test.length,pairs,anchorStats:result.map(x=>x.stats),reports,weights:w.map(x=>+x.toFixed(6)),pairWeights:pw.map(x=>+x.toFixed(6))}));
