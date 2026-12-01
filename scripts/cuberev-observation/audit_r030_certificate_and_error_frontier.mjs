// A 17-read edge certificate with known sign, and short-support success frontiers.
function auditCertificate(){
 const labels=["UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"];
 const singles=["UR","UF","UL","UB","DR","DF","FR"];
 const observed=["R","U","L","B","D","D","F"];
 const resolved=labels.filter(x=>!singles.includes(x)),sol=[];
 function dfs(a,flip,sign){
  let i=a.length;if(i===singles.length){if(!flip)sol.push({assignment:a.map(j=>singles[j]),sign});return}
  for(let j=0;j<singles.length;j++)if(!a.includes(j)&&singles[j].includes(observed[i])){
   let f=singles[j].indexOf(observed[i])^singles[i].indexOf(observed[i]);
   dfs([...a,j],flip^f,a.reduce((p,k)=>p^(k>j),sign))
  }
 }
 dfs([],0,0);
 if(sol.length!==2||sol.filter(s=>s.sign===0).length!==1||sol[0].assignment.join()!==singles.join())throw Error("certificate");
 const colors=[..."URFDLB"],opp={U:"D",D:"U",R:"L",L:"R",F:"B",B:"F"},key=s=>[...s].sort().join("");
 const pairs=new Set();let automorphisms=0;
 function gen(p){
  if(p.length===6){
   const m=Object.fromEntries(colors.map((c,i)=>[c,p[i]]));
   if(colors.every(c=>m[opp[c]]===opp[m[c]])){
    automorphisms++;let a=resolved.map(x=>key([...x].map(c=>m[c]).join("")));
    for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++)pairs.add([a[i],a[j]].sort().join("|"))
   }return
  }
  for(let c of colors)if(!p.includes(c))gen([...p,c])
 }
 gen([]);
 for(let i=0;i<labels.length;i++)for(let j=i+1;j<labels.length;j++)if(!pairs.has([key(labels[i]),key(labels[j])].sort().join("|")))throw Error("prefix coverage");
 if(automorphisms!==48||pairs.size!==66)throw Error("coverage count");
 return {singles,observed,resolved,solutions:sol,automorphisms,coveredPairs:pairs.size}
}
function auditOneMove(){
 const slots=[];
 for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
  const p=[x,y,z],n=p.filter(Boolean).length;if(n<2)continue;
  for(let a=0;a<3;a++)if(p[a])slots.push({p,a,n,normal:[0,1,2].map(i=>i===a?p[a]:0)})
 }
 const key=(p,n)=>p.join(",")+";"+n.join(","),idx=new Map(slots.map((s,i)=>[key(s.p,s.normal),i]));
 const E=slots.flatMap((s,i)=>s.n===2?[i]:[]),C=slots.flatMap((s,i)=>s.n===3?[i]:[]);
 const solved=slots.map(s=>String(s.a*2+Number(s.p[s.a]>0))).join(""),states=[];
 for(let a=0;a<3;a++)for(let face of [-1,1])for(let k=1;k<=3;k++){
  function rot(p){let q=p.slice(),i=(a+1)%3,j=(a+2)%3;for(let l=0;l<k;l++){let x=q[i];q[i]=-q[j];q[j]=x;}return q}
  const p=slots.map(s=>s.p[a]===face?idx.get(key(rot(s.p),rot(s.normal))):idx.get(key(s.p,s.normal)));
  const inv=p.slice();p.forEach((j,i)=>inv[j]=i);states.push(inv.map(i=>solved[i]).join(""))
 }
 if(new Set(states).size!==18)throw Error("moves");
 const result={};
 for(let mode of ["edge","corner","paired"]){
  const qs=mode==="paired"?E.flatMap(i=>C.map(j=>[i,j])):(mode==="edge"?E:C).map(i=>[i]);
  const partitions=qs.map(q=>{const m=new Map();states.forEach((s,i)=>{const r=q.map(j=>s[j]).join("");m.set(r,(m.get(r)||0)|(1<<i))});return [...m.values()]});
  const memo=new Map();
  function solve(b,d){
   if(!b)return 0;if(!d||!(b&(b-1)))return 1;
   let k=b+":"+d;if(memo.has(k))return memo.get(k);
   let best=1;
   for(let P of partitions){let ch=P.map(m=>m&b).filter(Boolean);if(ch.length<2)continue;
    best=Math.max(best,ch.reduce((s,c)=>s+solve(c,d-1),0))
   }
   memo.set(k,best);return best
  }
  result[mode]=Array.from({length:7},(_,d)=>solve((1<<18)-1,d))
 }
 if(JSON.stringify(result)!==JSON.stringify({edge:[1,4,7,10,13,16,18],corner:[1,6,12,17,18,18,18],paired:[1,9,17,18,18,18,18]}))throw Error("success frontier");
 return result
}
const result={certificate:auditCertificate(),success:auditOneMove()};console.log(JSON.stringify(result,null,2));
