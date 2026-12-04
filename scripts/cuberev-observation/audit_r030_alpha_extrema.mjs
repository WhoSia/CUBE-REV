// CUBE-REV 0.30: lexicographic Bellman audit. Node.js.
// Usage: node audit_r030_alpha_extrema.mjs /path/to/audit_r030_certificate_gaps.mjs [--character] [--min]
// Source pin: f951297abe25b90bfdfbc4c1541e97db52e93d82
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
if (!process.argv[2]) throw Error('Supply the pinned existing solver file as argument.');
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
 return {mass,cost,unknown,gp,digits,pop,sum,all,H,counters:()=>({mc,cc,uc,polyCount,detCount})};
}
`;
const minimize=process.argv.includes('--min');
if(minimize) s=s.replaceAll('win>a','win<a');
const solver=new Function(s+'return solveGraphClockMean;')();
const E=['UR','UF','UL','UB','DR','DF','DL','DB','FR','FL','BL','BR'].map(l=>[...l].map(c=>'URFDLB'.indexOf(c)));
const mode=process.argv.includes('--character')?'character':'row';
const {mass,cost,unknown,digits,sum,all,H,counters}=solver(E,6,19,14,'oracle',false,mode);
const fact=n=>n<2?1:n*fact(n-1);let total=0,costSum=0,earlyCount=0,hist=0;
for(let h=0;h<H;h++)if(sum[h]===11){let z=mass(h,all,0,0)+mass(h,all,0,1);if(!z)continue;let w=fact(11);for(let c=0;c<6;c++)w/=fact(digits[h*6+c]);let [c,count]=unknown(h,all,0);assert(Number.isFinite(c));hist++;total+=w*z;costSum+=w*(11*z+c);earlyCount+=w*count;}
const roots=[cost(0,all,0,0),cost(0,all,0,1)];
assert.equal(total,980995276800);assert.equal(hist,1362);assert.equal(costSum,17253524534400);const expected=minimize?415766736000:417186000000;assert.equal(earlyCount,expected);assert.deepEqual(roots,[[8626762267200,expected/2],[8626762267200,expected/2]]);
console.log(JSON.stringify({mode,minimize,total,costSum,earlyCount,hist,roots,counters:counters()},null,2));
