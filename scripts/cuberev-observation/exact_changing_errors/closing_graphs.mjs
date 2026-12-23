// For every word w at distance 2 from the reference labelling (WLOG by row permutations and flips), list the codewords
// of the reference sector (same sign, even flip) within distance 2 of w and classify the support graph G_w.
// Checks: wrong-sign w -> disjoint cliques on the colour classes; otherwise all supports meet <=4 addresses or form a matching;
// the largest address set spanning at most one support has size >= v+1, with equality for the cliques.
const K=k=>{const r=[];for(let i=0;i<k;i++)for(let j=i+1;j<k;j++)r.push([i,j]);return r};
const graphs={octahedron_cube:K(6).filter(([a,b])=>!(b===a+1&&a%2===0)),K5:K(5),K6:K(6),K44:[0,1,2,3].flatMap(a=>[4,5,6,7].map(b=>[a,b]))};
const pop=x=>{let c=0;while(x){x&=x-1;c++}return c};
function mis(av,adj){ if(!av)return 0; let b=-1,bd=-1; for(let x=av;x;x&=x-1){const i=31-Math.clz32(x&-x),d=pop(adj[i]&av);if(d>bd){bd=d;b=i}}
  if(bd===0)return pop(av); if(bd===1){let e=0;for(let x=av;x;x&=x-1){const i=31-Math.clz32(x&-x);e+=pop(adj[i]&av)}return pop(av)-e/2}
  return Math.max(1+mis(av&~(adj[b]|1<<b),adj),mis(av&~(1<<b),adj));}
let fail=false;
for(const [name,E] of Object.entries(graphs)){
  const n=E.length,v=new Set(E.flat()).size,N=2*n,ref=E.flat(),deg=Array(v).fill(0);ref.forEach(c=>deg[c]++);
  const all=N===32?-1:(1<<N)-1;
  function near(w){const out=[],used=Array(n).fill(false),lab=[];
    const rec=(r,ms)=>{ if(ms.length>2)return; if(r===n){let inv=0,fl=0;for(let i=0;i<n;i++){fl^=lab[i][1];for(let j=0;j<i;j++)inv^=lab[j][0]>lab[i][0]?1:0}if(!inv&&!fl)out.push(ms);return}
      for(let l=0;l<n;l++)if(!used[l])for(let o=0;o<2;o++){const a=E[l][o],b=E[l][1-o],m=ms.slice();if(a!==w[2*r])m.push(2*r);if(b!==w[2*r+1])m.push(2*r+1);if(m.length>2)continue;used[l]=true;lab[r]=[l,o];rec(r+1,m);used[l]=false}};
    rec(0,[]);return out}
  const kinds={near:0,clique:0,matching:0,cover4:0};let minU=99,minOther=99,ok=true,total=0;
  for(let p=0;p<N;p++)for(let s=p+1;s<N;s++)for(let a=0;a<v;a++)if(a!==ref[p])for(let b=0;b<v;b++)if(b!==ref[s]){
    const w=ref.slice();w[p]=a;w[s]=b;total++;const L=near(w);if(L.some(m=>m.length<2)){kinds.near++;continue}
    const adj=Array(N).fill(0);let dup=false;for(const [x,y] of L){if(adj[x]>>y&1)dup=true;adj[x]|=1<<y;adj[y]|=1<<x}if(dup)ok=false;
    let U=mis(all,adj);const alpha=U;for(const [x,y] of L)U=Math.max(U,2+mis(all&~(adj[x]|adj[y]|1<<x|1<<y),adj));
    const cls=Array(v).fill(0);for(let i=0;i<N;i++)cls[w[i^1]]|=1<<i;
    const clique=cls.every((m,c)=>pop(m)===deg[c])&&[...Array(N).keys()].every(i=>adj[i]===(cls[w[i^1]]&~(1<<i)));
    if(clique){kinds.clique++;if(U!==v+1||alpha!==v)ok=false}
    else{minOther=Math.min(minOther,U);if(adj.every(m=>pop(m)<=1)&&U>=n)kinds.matching++;else if(U>=N-4)kinds.cover4++;else ok=false}
    minU=Math.min(minU,U)}
  if(minU!==v+1||!kinds.clique)ok=false;fail||=!ok;
  // budgets e<=3000 (e=2 or e>=4) at which the near-codeword branch is not covered by the claimed optimum n(e+1)+(n-v-1)[e even]
  const Lam=Math.max(...deg)-2,exc=[];for(let e=2;e<=3000;e++)if(e!==3&&(2*n-3-2*Lam)*(Math.floor(e/3)+1)+2*e+2+Lam*(e+3)>n*(e+1)+(e%2?0:n-v-1))exc.push(e);
  console.log(`${name}: n=${n} v=${v} words=${total} ${JSON.stringify(kinds)} min|U|=${minU} non-clique min|U|=${minOther} tau=${N-minU} uncovered budgets=[${exc}] ${ok?'ok':'FAIL'}`)}
process.exit(fail?1:0);
