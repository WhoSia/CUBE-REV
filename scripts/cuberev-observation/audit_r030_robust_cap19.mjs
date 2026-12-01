// Verifies frozen one-turn paths against the existing signed Bellman oracle,
// and independently compares every guided successor mass with literal assignments.
import { readFileSync } from "node:fs";
const source=readFileSync(new URL("./audit_r030_certificate_gaps.mjs",import.meta.url),"utf8");
const start=source.indexOf("function solveGraphClockMean("),end=source.indexOf("function auditRawClockConflict",start);
if(start<0||end<0)throw Error("solver boundary");
const solver=new Function(source.slice(start,end)+"return solveGraphClockMean;")();

const labels=["UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"],colors="URFDLB",E=labels.map(l=>[...l].map(c=>colors.indexOf(c)));
const paths=[
[0,2,4,6,9,10,13,14,16,19,20,1,3,5,15,21,22],
[0,2,4,6,9,10,13,14,16,19,20,1,3,7,15,21,22],
[0,2,4,6,9,10,13,14,16,19,20,1,5,7,15,21,22],
[0,2,4,6,8,10,13,14,16,19,20,3,5,7,15,21,23],
[0,2,4,6,8,11,13,14,16,19,20,3,5,7,15,21,23],
[0,2,4,6,8,10,13,14,17,19,20,3,5,7,15,21,22],
[0,2,4,6,8,10,13,14,16,18,20,5,7,15,19,21,22],
[0,2,4,6,9,10,13,14,17,18,20,5,7,11,15,21,22],
[0,2,4,6,9,11,13,14,16,19,20,5,7,15,17,21,22],
[0,2,4,6,8,11,12,15,16,19,20,3,5,7,13,21,22],
[0,2,4,6,9,10,13,14,16,19,20,3,5,7,11,21,22],
[0,2,4,6,8,11,12,15,16,19,20,3,5,7,9,21,22],
[0,2,4,6,9,10,13,14,16,18,21,3,5,7,15,19,22],
[0,2,4,6,8,11,12,15,17,18,21,1,5,7,13,19,22],
[0,2,4,6,8,10,13,15,16,19,20,3,5,7,11,21,23],
[0,2,4,6,8,10,13,14,16,18,20,3,5,11,19,21,22],
[0,2,4,6,9,10,13,14,16,19,20,3,5,7,15,22,23],
[0,2,4,6,9,10,13,15,16,19,20,3,5,7,21,22,23]];
function auditCap19(oracle){
const {mass,cost,unknown,gp,pop,sum,digits,greater,side,cm,caps,all,H}=oracle;
const vec={U:[0,1,0],D:[0,-1,0],R:[1,0,0],L:[-1,0,0],F:[0,0,1],B:[0,0,-1]};
const norm=labels.flatMap(l=>[...l].map(c=>({p:vec[l[0]].map((x,i)=>x+vec[l[1]][i]),n:vec[c]})));
const key=(p,n)=>p.join(',')+';'+n.join(','),idx=new Map(norm.map((s,i)=>[key(s.p,s.n),i]));
const targets=[];
for(const face of colors)for(let k=1;k<=3;k++){
 const axis=vec[face].findIndex(Boolean),sgn=vec[face][axis];function rot(p){let q=p.slice(),i=(axis+1)%3,j=(axis+2)%3;for(let t=0;t<k;t++){let x=q[i];q[i]=-q[j];q[j]=x}return q}
 let word=Array(24);norm.forEach((s,i)=>{let dest=s.p[axis]===sgn?idx.get(key(rot(s.p),rot(s.n))):i;word[dest]=E[i>>1][i&1]});targets.push({face,k,word})
}
const canonical=l=>[...l].sort().join(""),labelID=new Map(labels.map((l,i)=>[canonical(l),i]));
function normState(word,mask){
 let h=0,m=all,r=0,p=0,blanks=[],singleRows=[];
 const ids=Array.from({length:12},(_,i)=>labelID.get(canonical(colors[word[2*i]]+colors[word[2*i+1]])));
 for(let i=0;i<12;i++){
  let bits=(mask>>(2*i))&3,id=ids[i];
  if(bits===3){m^=1<<id;r^=Number(E[id][0]!==word[2*i])}
  else if(bits){let ss=bits===1?0:1,c=word[2*i+ss];r^=ss;h+=gp[c];singleRows.push({i,c,ss,id})}
  else blanks.push({i,id});
 }
 singleRows.sort((a,b)=>a.c-b.c||a.i-b.i);let rows=[...singleRows,...blanks];for(let i=0;i<rows.length;i++)for(let j=0;j<i;j++)p^=Number(rows[j].id>rows[i].id);
 if(!mass(h,m,r,p))throw Error("target lost");
 return {h,m,r,p,rows,singleRows}
}
// Literal row assignment with physical orientations and global sign, independent
// of the residual histogram and all its coordinate transports.
function raw(word,mask,q,sign){
 let counts=Array.from({length:6},()=>[0,0]),a=[],arr=[];
 function dfs(i,used,flip,parity){
  if(i===12){if(!flip)counts[q===null?0:arr[q]][parity^sign]++;return}
  for(let j=0;j<12;j++)if(!(used>>j&1))for(let f=0;f<2;f++){
   let u=E[j][f],v=E[j][f^1];if((mask>>(2*i)&1)&&word[2*i]!==u||(mask>>(2*i+1)&1)&&word[2*i+1]!==v)continue;
   let p=a.reduce((p,l)=>p^Number(l>j),parity);a.push(j);arr.push(u,v);dfs(i+1,used|1<<j,flip^f,p);a.pop();arr.pop();arr.pop()
  }
 }
 dfs(0,0,0,0);return counts
}
let prefixTotal=0,prefixCost=0,maxPrefixMass=0,maxTargetMass=0;const fact=n=>n<2?1:n*fact(n-1);let prefix=0,forced=0,rawCounts=0,forcedNonoptimal=0,maxForcedRegret=0,rawBranches=0;
for(let h=0;h<H;h++)if(sum[h]===11&&(mass(h,all,0,0)+mass(h,all,0,1))){prefix++;let z0=mass(h,all,0,0),z1=mass(h,all,0,1),w=fact(11);for(let c=0;c<6;c++)w/=fact(digits[h*6+c]);let u=unknown(h,all,0);if(!Number.isFinite(u)||u!==cost(h,all,0,0)+cost(h,all,0,1)||z0!==z1)throw Error("prefix not lossless");prefixTotal+=w*(z0+z1);prefixCost+=w*(11*(z0+z1)+u);maxPrefixMass=Math.max(maxPrefixMass,z0,z1)}
if(prefix!==1362)throw Error("prefix count");
for(let j=0;j<targets.length;j++){
 const {face,k,word}=targets[j],path=paths[j];let mask=0;
 if(path.length!==17||new Set(path).size!==17||path.slice(0,4).join()!=="0,2,4,6"||path.slice(0,11).some((q,i)=>(q>>1)!==i))throw Error("path");
 for(let t=0;t<17;t++){
  const q=path[t];
  if(t>=11){
   const {h,m,r,p,rows,singleRows}=normState(word,mask),known=t>=14;
   if(t===11)maxTargetMass=Math.max(maxTargetMass,mass(h,m,r,0),mass(h,m,r,1));
   const i=q>>1,ss=q&1,j=rows.findIndex(x=>x.i===i),ch=[];
   if(j<0)throw Error("repeat");
   if(j>=singleRows.length){for(let c=0;c<6;c++)if(digits[h*6+c]<caps[m*6+c])ch.push([h+gp[c],m,r^ss,(greater[h*6+c]+j-singleRows.length)&1,c])}
   else {let c=rows[j].c;if(ss===rows[j].ss)throw Error("repeat singleton");for(let z=m&cm[c];z;){let bit=z&-z;z^=bit;let l=31-Math.clz32(bit);ch.push([h-gp[c],m^bit,r^side[c][l],(j+pop[m&(bit-1)])&1,E[l][1-side[c][l]]])}}
   let literal=raw(word,mask,q,k%2),expected=known?mass(h,m,r,p):mass(h,m,r,0)+mass(h,m,r,1),total=0,forceCost=expected,counts=Array.from({length:6},()=>[0,0]);
   for(let [x,l,u,d,c] of ch){
    let a=mass(x,l,u,p^d),b=mass(x,l,u,p^d^1);counts[c]=[a,b];rawBranches+=Number(a+b>0);
    let w=known?a:a+b;total+=w;if(!w)continue;
    let val=known?cost(x,l,u,p^d):unknown(x,l,u);if(!Number.isFinite(val))throw Error("off-path infeasible "+[face,k,t,q,c]);forceCost+=val
   }
   if(JSON.stringify(counts)!==JSON.stringify(literal)||total!==expected)throw Error("literal branch mass mismatch "+[face,k,t,q]);
   rawCounts+=literal.flat().reduce((a,b)=>a+b,0);forced++;
   let opt=known?cost(h,m,r,p):unknown(h,m,r);
   if(forceCost<opt)throw Error("forced below optimum");
   if(forceCost>opt){forcedNonoptimal++;maxForcedRegret=Math.max(maxForcedRegret,forceCost-opt)}
  }
  mask|=1<<q
 }
 const z=normState(word,mask);if(mass(z.h,z.m,z.r,z.p)!==1||raw(word,mask,null,k%2)[0][0]!==1)throw Error("terminal");
}
if(prefixTotal!==980995276800||prefixCost!==17253524534400)throw Error("mean regression");
return {prefixTotal,prefixCost,maxPrefixMass,maxTargetMass,uniformRegretBound:2*maxTargetMass/490497638400,prefixHistograms:prefix,targetPaths:paths.length,forcedNodes:forced,rawBranchCounts:rawBranches,rawStateOccurrences:rawCounts,forcedNonoptimal,maxForcedRegret}
}

console.log(JSON.stringify(auditCap19(solver(E,6,19,14,"oracle")),null,2));
