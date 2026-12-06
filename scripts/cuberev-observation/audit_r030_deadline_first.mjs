// Exact deadline-first objective, existing normalized mass/action recurrence.
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
const source=readFileSync(process.argv[2],'utf8');
const release=Number(process.argv[3]??14),cap=Number(process.argv[4]??17);
assert([14,16,17].includes(release)&&[17,19].includes(cap));
assert(cap!==19||release===14);
let s=source.slice(source.indexOf('function solveGraphClockMean('),source.indexOf('function auditRawClockConflict'));
const a=s.indexOf(' function cost('),b=s.indexOf(' if(trace==="oracle")',a);
assert(a>=0&&b>a);
if(cap===17){
s=s.slice(0,a)+`
 function cost(h,m,r,p){let b=pop[m]-sum[h];if(b>0)r=0;if(b>=2||dup[h])p=0;let z=mass(h,m,r,p),t=2*n-2*pop[m]+sum[h];if(z<=1)return z;if(t>=cap)return 0;let k=key(h,m,r,p);if(C[k])return C[k]-1;cc++;let best=0;
 actions(h,m,r,true,ch=>{let win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,p^s);ms+=w;if(w)win+=cost(x,l,u,p^s)}if(ms!==z)throw Error('known mass');best=Math.max(best,win)});C[k]=best+1;return best}
 function unknown(h,m,r){if(pop[m]>sum[h])r=0;let z0=mass(h,m,r,0),z1=mass(h,m,r,1),z=z0+z1,t=2*n-2*pop[m]+sum[h];if(z<=1)return z;if(t>=release||!z0||!z1)return cost(h,m,r,0)+cost(h,m,r,1);if(t>=cap)return 0;let k=key(h,m,r,0)/2;if(U[k])return U[k]-1;uc++;let best=0;
 actions(h,m,r,false,ch=>{let win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,0)+mass(x,l,u,1);ms+=w;if(w)win+=unknown(x,l,u)}if(ms!==z)throw Error('unknown mass');best=Math.max(best,win)});U[k]=best+1;return best}
 return {mass,cost,unknown,gp,digits,pop,sum,all,H,counters:()=>({mc,cc,uc,polyCount,detCount})};
}
`;
}else{
s=s.slice(0,a)+`
 function cost(h,m,r,p){let b=pop[m]-sum[h];if(b>0)r=0;if(b>=2||dup[h])p=0;let z=mass(h,m,r,p),t=2*n-2*pop[m]+sum[h];if(z<=1){if(z&&t<17)throw Error('early singleton');return [0,t===17?z:0]}if(t>=cap)return [Infinity,0];let k=key(h,m,r,p);if(C[k])return [C[k]-1,A[k]];cc++;let best=Infinity,a=0;
 actions(h,m,r,true,ch=>{let tot=z,win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,p^s);ms+=w;if(w){let [c,f]=cost(x,l,u,p^s);tot+=c;win+=f}}if(ms!==z)throw Error('known mass');if(Number.isFinite(tot)&&(win>a||win===a&&tot<best)){best=tot;a=win}});C[k]=best+1;A[k]=a;return [best,a]}
 function unknown(h,m,r){if(pop[m]>sum[h])r=0;let z0=mass(h,m,r,0),z1=mass(h,m,r,1),z=z0+z1,t=2*n-2*pop[m]+sum[h];if(z<=1)return [0,t===17?z:0];if(t>=release||!z0||!z1){let [c,a]=cost(h,m,r,0),[d,b]=cost(h,m,r,1);return [c+d,a+b]}if(t>=cap)return [Infinity,0];let k=key(h,m,r,0)/2;if(U[k])return [U[k]-1,UA[k]];uc++;let best=Infinity,a=0;
 actions(h,m,r,false,ch=>{let tot=z,win=0,ms=0;for(const [x,l,u,s] of ch){let w=mass(x,l,u,0)+mass(x,l,u,1);ms+=w;if(w){let [c,f]=unknown(x,l,u);tot+=c;win+=f}}if(ms!==z)throw Error('unknown mass');if(Number.isFinite(tot)&&(win>a||win===a&&tot<best)){best=tot;a=win}});U[k]=best+1;UA[k]=a;return [best,a]}
 return {mass,cost,unknown,gp,digits,pop,sum,all,H,counters:()=>({mc,cc,uc,polyCount,detCount})};
}
`;
assert(s.includes('const fact=n=>'));s=s.replace('const fact=n=>','const A=new Float64Array(C.length),UA=new Float64Array(U.length); const fact=n=>');
}
const solver=new Function(s+'return solveGraphClockMean;')();
const E=['UR','UF','UL','UB','DR','DF','DL','DB','FR','FL','BL','BR'].map(l=>[...l].map(c=>'URFDLB'.indexOf(c)));
const mode=process.argv.includes('--character')?'character':'row';
const {mass,cost,unknown,digits,sum,all,H,counters}=solver(E,6,cap,release,'oracle',false,mode);
const fact=n=>n<2?1:n*fact(n-1);let total=0,win=0,hist=0,costSum=0;
for(let h=0;h<H;h++)if(sum[h]===11){let z=mass(h,all,0,0)+mass(h,all,0,1);if(!z)continue;let w=fact(11);for(let c=0;c<6;c++)w/=fact(digits[h*6+c]);assert(Number.isSafeInteger(w));total+=w*z;let v=unknown(h,all,0);if(cap===17)win+=w*v;else{assert(Number.isFinite(v[0]));costSum+=w*(11*z+v[0]);win+=w*v[1]}hist++}
const roots=[cost(0,all,0,0),cost(0,all,0,1)];
assert.equal(total,980995276800);assert.equal(hist,1362);
if(cap===17){
 assert.deepEqual(roots,[236393942400,236393942400]);
 assert.equal(win,release===17?472124822400:472787884800);
 assert.equal(unknown(0,all,0),win);
}else{
 assert.deepEqual(roots,[[8658553780800,236390616000],[8658553780800,236390616000]]);
 assert.equal(costSum,17317107561600);assert.equal(win,472781232000);
}
console.log(JSON.stringify({release,cap,mode,total,win,hist,roots,costSum:cap===19?costSum:null,counters:counters()}));
