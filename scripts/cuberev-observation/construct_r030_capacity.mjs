// Generalized Kraft-type constructive certificates.
export function height(k,b){
 if(!Number.isSafeInteger(k)||k<1||!Number.isSafeInteger(b)||b<2)throw Error("domain");
 let h=0,p=1;while(p<k){p*=b;h++;if(!Number.isSafeInteger(p))throw Error("unsafe power")}return h
}
export function W(k,b){if(k===0)return 0;let h=height(k,b);return k*h-(b**h-1)/(b-1)}
export function feasible(s,b){
 if(!s.length||s.some(x=>!Number.isSafeInteger(x)||x<0))return false;
 let a=[...s].sort((a,b)=>a-b),z=0;return a.every((x,i)=>(z+=x)>=W(i+1,b))
}
function tighten(s,b){
 let h=height(s.length,b),x=s.map(y=>Math.min(y,h)),target=W(s.length,b);
 if(!feasible(x,b))throw Error("clamp");
 let total=x.reduce((a,c)=>a+c,0);
 while(total>target){
  let found=false;
  for(let i=0;i<x.length;i++)if(x[i]>0){x[i]--;if(feasible(x,b)){found=true;total--;break}x[i]++}
  if(!found)throw Error("tight union invariant")
 }return x
}
function buildBase(s,b,labels){
 const k=s.length,h=height(k,b);
 if(!feasible(s,b)||s.reduce((a,c)=>a+c,0)!==W(k,b))throw Error("base");
 if(k===1)return {label:labels[0]};
 const N=b**(h-1),a=s.map(x=>h-x),hi=[],one=[],zero=[];
 a.forEach((x,i)=>{if(x<0)throw Error("negative load");(x>=2?hi:x===1?one:zero).push(i)});
 if(hi.length+one.length<N||hi.length>N)throw Error("positive load count");
 const groups=hi.concat(one.slice(0,N-hi.length)).map(i=>[i]);
 const extra=one.slice(N-hi.length);
 if(extra.length>N-hi.length)throw Error("extra ones");
 extra.forEach((i,j)=>groups[hi.length+j].push(i));
 let j=0;for(const i of zero){while(j<N&&groups[j].length>=b)j++;if(j===N)throw Error("group capacity");groups[j].push(i)}
 const parent=groups.map(g=>h-g.reduce((z,i)=>z+a[i],0));
 const tree=buildBase(parent,b,Array.from({length:N},(_,i)=>i));
 function lift(t){
  if("label" in t){
   const g=groups[t.label];if(g.length===1)return {label:labels[g[0]]};
   const receiver=a[g[1]]===1?g[1]:g[0];
   return {service:labels[receiver],children:g.map(i=>({label:labels[i]}))}
  }
  return {service:labels[groups[t.service][0]],children:t.children.map(lift)}
 }return lift(tree)
}
export function construct(s,b){
 if(!feasible(s,b))return null;
 const base=tighten(s,b);
 return {base,tree:buildBase(base,b,Array.from({length:s.length},(_,i)=>i))}
}
export function verify(c,s,b){
 if(!c)return false;const n=s.length,depth=Array(n).fill(-1),credit=Array(n).fill(0);
 function visit(t,d){
  if("label" in t){
   const i=t.label;if(!Number.isInteger(i)||i<0||i>=n||depth[i]!==-1)throw Error("label");
   depth[i]=d;return new Set([i])
  }
  if(!t.children||t.children.length<2||t.children.length>b)throw Error("arity");
  const desc=new Set();for(const child of t.children)for(const i of visit(child,d+1))desc.add(i);
  if(!desc.has(t.service))throw Error("non-descendant credit");
  credit[t.service]++;return desc
 }
 const desc=visit(c.tree,0);
 return desc.size===n&&Math.max(...depth)===height(n,b)&&depth.every((d,i)=>d-credit[i]===c.base[i]&&c.base[i]<=s[i])
}
export function envelope(d,b){
 if(!d.length||d.some(x=>!Number.isSafeInteger(x)||x<0))throw Error("depth");
 let z=0,T=height(d.length,b);
 [...d].sort((a,b)=>b-a).forEach((x,i)=>{z+=x;T=Math.max(T,Math.ceil((z+W(i+1,b))/(i+1)))});
 return T
}
export function audit(){
 const counts={};for(const b of [2,3,4,5]){
  let count=0;for(let n=1;n<=20;n++){
   const h=height(n,b),total=W(n,b);
   function go(a,start,rem){
    if(a.length===n){if(rem===0&&feasible(a,b)){if(!verify(construct(a,b),a,b))throw Error("base witness");count++}return}
    for(let i=start;i<=h&&i*(n-a.length)<=rem;i++){
     if(rem-i>(n-a.length-1)*h||total-rem+i<W(a.length+1,b))continue;
     go([...a,i],i,rem-i)
    }
   }go([],0,total)
  }counts[b]=count
 }
 if(JSON.stringify(counts)!==JSON.stringify({2:590,3:96,4:55,5:35}))throw Error("base census");
 let seed=20261130;const rnd=n=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed%n};
 let larger=0,deadlines=0;
 for(const b of [2,3,4,5,8])for(const n of [31,64,100,257])for(let it=0;it<10;it++){
  const s=Array.from({length:n},(_,i)=>height(i+1,b));
  for(let j=0;j<4*n;j++){let a=rnd(n),c=rnd(n);if(s[a]>=s[c]+2){s[a]--;s[c]++}}
  for(let j=0;j<3;j++)s[rnd(n)]+=rnd(3);
  if(!verify(construct(s,b),s,b))throw Error("large witness");larger++;
  const d=Array.from({length:n},()=>rnd(12)),T=envelope(d,b),v=d.map(x=>T-x);
  if(!verify(construct(v,b),v,b))throw Error("deadline witness");
  const previous=T-1;
  if(previous>=height(n,b)&&feasible(d.map(x=>previous-x),b))throw Error("nonoptimal deadline");deadlines++
 }
 return {counts,baseVectors:Object.values(counts).reduce((a,b)=>a+b,0),larger,deadlines}
}

console.log(JSON.stringify(audit(),null,2));
