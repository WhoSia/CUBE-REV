// IID HTM walk from solved cube; exact word multiplicities, no samples.
function walkAudit(maxT=4){
 const slots=[];
 for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
  const p=[x,y,z],n=p.filter(Boolean).length;if(n<2)continue;
  for(let a=0;a<3;a++)if(p[a])slots.push({p,a,n,normal:[0,1,2].map(i=>i===a?p[a]:0)})
 }
 const key=(p,n)=>p.join(',')+';'+n.join(','),idx=new Map(slots.map((s,i)=>[key(s.p,s.normal),i]));
 const E=slots.flatMap((s,i)=>s.n===2?[i]:[]),C=slots.flatMap((s,i)=>s.n===3?[i]:[]);
 const moves=[];
 for(let a=0;a<3;a++)for(let face of [-1,1])for(let k=1;k<=3;k++){
  function rot(p){let q=p.slice(),i=(a+1)%3,j=(a+2)%3;for(let l=0;l<k;l++){let x=q[i];q[i]=-q[j];q[j]=x;}return q}
  const p=slots.map(s=>s.p[a]===face?idx.get(key(rot(s.p),rot(s.normal))):idx.get(key(s.p,s.normal)));
  if(new Set(p).size!==48)throw Error('move');
  const inv=p.slice();p.forEach((j,i)=>inv[j]=i);moves.push({inv,sign:k%2})
 }
 const solved=slots.map(s=>String(s.a*2+Number(s.p[s.a]>0))).join('');
 const proj=(s,ids)=>ids.map(i=>s[i]).join('');
 let states=new Map([[solved,{n:1,p:0}]]),out=[];
 function oneStepCost(states,mode){
  const arr=[...states.keys()],qs=mode==='paired'?E.flatMap(i=>C.map(j=>[i,j])):(mode==='edge'?E:C).map(i=>[i]);
  const partitions=qs.map(q=>{const m=new Map();arr.forEach((s,i)=>{const r=q.map(j=>s[j]).join('');m.set(r,(m.get(r)||0)|(1<<i))});return [...m.values()]});
  const mem=new Map();
  function solve(b){if(!(b&(b-1)))return [0,0];if(mem.has(b))return mem.get(b);
   let worst=Infinity,sum=Infinity;for(const P of partitions){const ch=P.map(x=>x&b).filter(Boolean);if(ch.length<2)continue;
    const v=ch.map(solve);worst=Math.min(worst,1+Math.max(...v.map(x=>x[0])));sum=Math.min(sum,b.toString(2).replace(/0/g,'').length+v.reduce((s,x)=>s+x[1],0))}
   mem.set(b,[worst,sum]);return [worst,sum]}
  const [worst,total]=solve((1<<arr.length)-1);return {worst,total,mean:total/arr.length}
 }
 for(let t=0;t<=maxT;t++){
  const N=18**t,em=[new Map(),new Map()],cm=[new Map(),new Map()],p=[0,0];
  function inc(m,k,n){m.set(k,(m.get(k)||0)+n)}
  for(const [s,v] of states){p[v.p]+=v.n;inc(em[v.p],proj(s,E),v.n);inc(cm[v.p],proj(s,C),v.n)}
  if(p[0]+p[1]!==N||p[0]-p[1]!==(-6)**t)throw Error('mass');
  let leak=0,tv=0,mi=0,history=0,cornerAmbiguous=0,edgeAmbiguous=0,maxCornerFiber=0;
  const ec=[new Map(),new Map()],cc=[new Map(),new Map()],massProducts=[0,0];
  for(const [s,v] of states){
   const e=proj(s,E),c=proj(s,C),k=v.p,x=v.n/N,prod=em[k].get(e)*cm[k].get(c),q=prod/(N*p[k]);
   massProducts[k]+=prod;leak+=q;tv+=Math.max(0,x-q);mi+=x*Math.log2(x/q);history+=x*Math.log2(v.n);
   inc(ec[k],e,1);inc(cc[k],c,1)
  }
  for(const m of cc)for(const n of m.values()){cornerAmbiguous+=Number(n>1);maxCornerFiber=Math.max(maxCornerFiber,n)}
  for(const m of ec)for(const n of m.values())edgeAmbiguous+=Number(n>1);
  out.push({t,words:N,states:states.size,edge:em.reduce((s,m)=>s+m.size,0),corner:cm.reduce((s,m)=>s+m.size,0),sector:p,massProducts,miBits:mi,tv,offSupport:1-leak,historyBits:history,cornerAmbiguous,edgeAmbiguous,maxCornerFiber,...(t===1?{queryCost:Object.fromEntries(['edge','corner','paired'].map(m=>[m,oneStepCost(states,m)]))}:{})});
  if(t===maxT)break;
  let next=new Map();for(const [s,v] of states)for(const m of moves){let w=m.inv.map(i=>s[i]).join(''),k=v.p^m.sign,z=next.get(w);if(z){if(z.p!==k)throw Error('parity');z.n+=v.n}else next.set(w,{n:v.n,p:k})}
  states=next
 }
 const expected=[[1,1,1],[18,18,18],[262,262,262],[3502,3502,3136],[46741,46309,31136]];
 for(const a of out)if([a.states,a.edge,a.corner].join()!==expected[a.t].join())throw Error('support regression');
 return out
}
const result=walkAudit();console.log(JSON.stringify(result,null,2));