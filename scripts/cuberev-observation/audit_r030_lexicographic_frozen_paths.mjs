// CUBE-REV 0.30: lexicographic Bellman audit. Node.js.
// Usage: node audit_r030_lexicographic_frozen_paths.mjs /path/to/audit_r030_certificate_gaps.mjs /path/to/audit_r030_exact_triple_optimum.mjs [--row] [--min]
// Source pin: f951297abe25b90bfdfbc4c1541e97db52e93d82
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
if (!process.argv[2] || !process.argv[3]) throw Error('Supply the pinned solver and frozen path files as arguments.');
const source=readFileSync(process.argv[2],'utf8');
let s=source.slice(source.indexOf('function solveGraphClockMean('),source.indexOf('function auditRawClockConflict'));
assert(s.includes('const fact=n=>'));
s=s.replace('const fact=n=>','const A=new Float64Array(C.length),UA=new Float64Array(U.length); const fact=n=>');
let a=s.indexOf(' function cost('),b=s.indexOf(' if(trace==="oracle")',a); assert(a>=0&&b>a);
s=s.slice(0,a)+`
 function cost(h,m,r,p){let b=pop[m]-sum[h];if(b>0)r=0;if(b>=2||dup[h])p=0;let z=mass(h,m,r,p),t=2*n-2*pop[m]+sum[h];if(z<=1){if(z&&t<17)throw Error('early singleton');return [0,t===17?z:0]}if(t>=cap)return [Infinity,0];let k=key(h,m,r,p);if(C[k])return [C[k]-1,A[k]];cc++;let best=Infinity,a=0;
 actions(h,m,r,true,ch=>{let tot=z,win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,p^s);ms+=w;if(w){let [c,f]=cost(x,l,u,p^s);tot+=c;win+=f}}if(ms!==z)throw Error('known mass');if(tot<best||tot===best&&Number.isFinite(tot)&&win>a){best=tot;a=win}});C[k]=best+1;A[k]=a;return [best,a]}
 function unknown(h,m,r){if(pop[m]>sum[h])r=0;let z0=mass(h,m,r,0),z1=mass(h,m,r,1),z=z0+z1,t=2*n-2*pop[m]+sum[h];if(z<=1)return [0,t===17?z:0];if(t>=release||!z0||!z1){let [c,a]=cost(h,m,r,0),[d,b]=cost(h,m,r,1);return [c+d,a+b]}if(t>=cap)return [Infinity,0];let k=key(h,m,r,0)/2;if(U[k])return [U[k]-1,UA[k]];uc++;let best=Infinity,a=0;
 actions(h,m,r,false,ch=>{let tot=z,win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,0)+mass(x,l,u,1);ms+=w;if(w){let [c,f]=unknown(x,l,u);tot+=c;win+=f}}if(ms!==z)throw Error('unknown mass');if(tot<best||tot===best&&Number.isFinite(tot)&&win>a){best=tot;a=win}});U[k]=best+1;UA[k]=a;return [best,a]}
 return {mass,cost,unknown,gp,digits,pop,sum,greater,side,cm,caps,all,H,counters:()=>({mc,cc,uc,polyCount,detCount})};
}
`;
const minimize=process.argv.includes('--min');
if(minimize) s=s.replaceAll('win>a','win<a');
const solver=new Function(s+'return solveGraphClockMean;')();
let t=readFileSync(process.argv[3],'utf8');
t=t.slice(t.indexOf('const labels='),t.indexOf('console.log(JSON.stringify(auditCap19'));
const patch=(old,repl)=>{assert(t.includes(old),'missing '+old);t=t.replace(old,repl)};
patch('let prefixTotal=0,prefixCost=0,','let depth17=0,prefixTotal=0,prefixCost=0,');
patch('if(!Number.isFinite(u)||u!==cost(h,all,0,0)+cost(h,all,0,1)||z0!==z1)','if(!Number.isFinite(u[0])||u[0]!==cost(h,all,0,0)[0]+cost(h,all,0,1)[0]||z0!==z1)');
patch('prefixCost+=w*(11*(z0+z1)+u);','prefixCost+=w*(11*(z0+z1)+u[0]);depth17+=w*u[1];');
patch('forceCost=expected,counts=','forceCost=expected,forceCount=0,counts=');
patch('if(!Number.isFinite(val))','if(!Number.isFinite(val[0]))');
patch('forceCost+=val','forceCost+=val[0];forceCount+=val[1]');
patch('if(forceCost<opt)','if(forceCost<opt[0])');
patch('if(forceCost!==opt)','if(forceCost!==opt[0]||forceCount!==opt[1])');
patch('return {prefixTotal,prefixCost,','return {depth17,prefixTotal,prefixCost,');
const run=new Function('solver','mode',t+"return auditCap19(solver(E,6,19,14,'oracle',false,mode));");
const mode=process.argv.includes('--row')?'row':'character';
const result=run(solver,mode);
assert.equal(result.depth17,minimize?415766736000:417186000000);
assert.equal(result.targetPaths,18);assert.equal(result.forcedNodes,108);
assert.equal(result.rawBranchCounts,364);assert.equal(result.rawStateOccurrences,93530);
assert.equal(result.forcedNonoptimal,0);
console.log(JSON.stringify({objective:minimize?'min':'max',massMode:mode,...result},null,2));
