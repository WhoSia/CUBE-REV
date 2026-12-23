// R = n for simple colour graphs with n >= 3 edges, known sign, even orientation sum. Exact integers (weights times 6).
// Lower: the word "one extra flip" has n legal states missing disjoint address pairs. Upper: explicit covers of cost <= n for every answer word.
const G={triangle:[[0,1],[0,2],[1,2]],path3:[[0,1],[1,2],[2,3]],star3:[[0,1],[0,2],[0,3]],matching3:[[0,1],[2,3],[4,5]],star4:[[0,1],[0,2],[0,3],[0,4]],C4:[[0,1],[1,2],[2,3],[0,3]],
 matching4:[[0,1],[2,3],[4,5],[6,7]],star4edge:[[0,1],[0,2],[0,3],[0,4],[5,6]],star5:[[0,1],[0,2],[0,3],[0,4],[0,5]],K4minus:[[0,1],[0,2],[0,3],[1,2],[1,3]],K4:[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]],star6:[[0,1],[0,2],[0,3],[0,4],[0,5],[0,6]]};
const perms=n=>n?perms(n-1).flatMap(p=>[...Array(n).keys()].map(i=>[...p.slice(0,i),n-1,...p.slice(i)])):[[]];
const odd=p=>p.reduce((s,x,i)=>s+p.slice(i+1).filter(y=>y<x).length,0)%2, pop=f=>f?1+pop(f&(f-1)):0;
function check(E,parity=true){const n=E.length,N=2*n,base=E.flat(),W=[],need=(c,m)=>{if(!c)throw Error(m)};
 for(const p of perms(n))if(!odd(p))for(let f=0;f<1<<n;f++)if(!parity||pop(f)%2===0)W.push(p.flatMap((l,i)=>f>>i&1?[E[l][1],E[l][0]]:E[l]));
 // positions act transitively on states, so the state next to w may be taken to be the base state
 const diff=(u,v)=>u.flatMap((x,i)=>x!==v[i]?[i]:[]),key=new Set(W.map(String));
 const ph=base.slice();[ph[0],ph[1]]=[ph[1],ph[0]];need(!key.has(String(ph)),'phantom legal');
 for(let i=0;i<n;i++){const y=ph.slice();[y[2*i],y[2*i+1]]=[y[2*i+1],y[2*i]];need(key.has(String(y))&&String(diff(ph,y))===String([2*i,2*i+1]),'lower')}
 need(W.every(v=>[0].includes(diff(base,v).length)||diff(base,v).length>=3),'distance');                       // gives t=1/2 everywhere when no state is within 1 of w
 need(6+2*N<=6*n,'cost w legal');                                                                               // s_u=1, t=1/3
 let words=0;const colours=[...new Set(base)],all=[...colours,-1];                                              // -1: a colour that never occurs
 for(let a=0;a<N;a++)for(const s of all)if(s!==base[a]){const w=base.slice();w[a]=s;words++;const two=W.map(v=>diff(w,v)).filter(D=>D.length===2);
  const x=two.length?[...Array(N).keys()].find(i=>i!==a&&two.every(D=>D.includes(i))):[...Array(N).keys()].find(i=>i!==a);need(x!==undefined,'no common address');
  const t=Array(N).fill(2);t[a]=6;t[x]=4;need(t.reduce((p,q)=>p+q)<=6*n,'cost');for(const v of W)need(diff(w,v).reduce((p,i)=>p+t[i],0)>=6,'cover')}
 return {n,states:W.length,words_next_to_state:words}}
for(const[k,E]of Object.entries(G))console.log(k,JSON.stringify(check(E)),'R = n');
for(const[m,f]of[['odd orientation allowed',()=>check(G.star4,false)],['two edges',()=>check([[0,1],[0,2]])]]){let bad=false;try{f()}catch(e){bad=e.message}if(!bad)throw Error('control passed: '+m);console.log('control rejected ('+m+'):',bad)}
