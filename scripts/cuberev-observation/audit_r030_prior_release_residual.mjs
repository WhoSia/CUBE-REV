// Exact original-address posterior oracle for a physical four-edge residual.
import assert from 'node:assert/strict';
function auditPriorRelease() {
  const labels=['UR','UF','UL','UB'], states=[];
  function perm(p) {
    if(p.length<4) { for(let j=0;j<4;j++) if(!p.includes(j)) perm([...p,j]); return; }
    const sign=p.reduce((a,j,i)=>a+p.slice(0,i).filter(k=>k>j).length,0)%2;
    for(let m=0;m<16;m++){
      const f=p.map((_,i)=>(m>>i)&1);
      if(f.reduce((a,b)=>a+b,0)%2)continue;
      states.push({sign,word:p.map((j,i)=>f[i]?[...labels[j]].reverse().join(''):labels[j]).join('')});
    }
  }
  perm([]);
  const heavy=new Set(['FURUBULU','LUUBURFU','LURUUFUB','LUBURUFU','ULUFRUBU','RUUFBUUL','URUFUBUL','ULFURUUB']);
  const bit=i=>1n<<BigInt(i);
  const masks=Array.from({length:8},(_,q)=>Array.from('URFLB',c=>states.reduce((b,s,i)=>b|(s.word[q]===c?bit(i):0n),0n)));
  const sectors=[0,1].map(p=>states.reduce((b,s,i)=>b|(s.sign===p?bit(i):0n),0n));
  const massMemo=new Map();
  function mass(b) {
    if(!massMemo.has(b)){let a=0,h=0;for(let i=0;i<states.length;i++)if(b&bit(i)){a++;h+=Number(heavy.has(states[i].word));}massMemo.set(b,[a,h]);}
    return massMemo.get(b);
  }
  const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
  const run=(cap,mode)=>{
    const memo=new Map();
    const better=(a,b)=>mode==='lex'?(a[0]<b[0]||(a[0]===b[0]&&a[1]<b[1])):a[0]+a[1]<b[0]+b[1];
    function forced(b,d,q){return masks[q].map(m=>b&m).filter(Boolean).reduce((a,c)=>add(a,V(c,d-1)),mass(b));}
    function V(b,d){
      if((b&(b-1n))===0n)return [0,0];
      if(!d)return [Infinity,Infinity];
      const k=b.toString()+':'+d;
      if(memo.has(k))return memo.get(k);
      let best=[Infinity,Infinity];
      for(let q=0;q<8;q++)if(masks[q].filter(m=>m&b).length>1){const v=forced(b,d,q);if(better(v,best))best=v;}
      memo.set(k,best);return best;
    }
    return sectors.map(b=>Array.from({length:8},(_,q)=>forced(b,cap,q)));
  };
  if(states.length!==192||new Set(states.map(s=>s.word)).size!==192||mass(sectors[0]).join()!=='96,4'||mass(sectors[1]).join()!=='96,4')throw Error('state/weight count');
  const expected=[[12,14,12,13,13,12,12,13],[13,12,13,12,12,13,13,12]];
  const records=[];
  for(const cap of [5,8]){
    const lex=run(cap,'lex'),weighted=run(cap,'weighted');
    for(let p=0;p<2;p++)for(let q=0;q<8;q++){
      if(lex[p][q][0]!==348||lex[p][q][1]!==expected[p][q]||weighted[p][q].reduce((a,b)=>a+b)!==348+expected[p][q])throw Error('forced cost mismatch');
    }
    records.push({cap,lex,weighted:weighted.map(row=>row.map(v=>v[0]+v[1])),early:720,releaseAfterOne:721});
  }
  return {states:states.length,sectorMasses:sectors.map(mass),heavy:[...heavy],records};
}
const result=auditPriorRelease();
assert.equal(result.states,192);
console.log(JSON.stringify(result,null,2));
