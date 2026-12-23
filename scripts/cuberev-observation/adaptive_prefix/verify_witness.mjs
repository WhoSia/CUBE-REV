import assert from 'node:assert/strict';
const prefix='RUUBLUFRLDFDFLDBDRFUB';
const input=[['RUUBLUFRLDFDFLDBDRFUBLRB',0],['RURBLUFRLDFDFLDBDRFUBULB',1],['RULBLUFRLDFDFLDBDRFUBRUB',1],['RUUBLBFRLDFDFLDBDRFUBRLU',1],['RUUBLUFRLBFDFLDBDRFUBRLD',1],['RUUBLUFRLDFDBLDBDRFUBRLF',1],['RUUBLUFRLDFDFLRBDRFUBDLB',1],['RUUBLUFRLDFDFLLBDRFUBRDB',1],['RUUBLUFRLDFDFLDBDRFULBBR',1]];
const labels=['UR','UF','UL','UB','DR','DF','DL','DB','FR','FL','BL','BR'];const C='URFDLB';
for(const [s,b] of input){assert.equal(s.length,24);const p=[],o=[];for(let i=0;i<24;i+=2){let pair=s.slice(i,i+2);let id=labels.indexOf(pair);let flip=0;if(id<0){id=labels.indexOf(pair[1]+pair[0]);flip=1;}assert(id>=0);p.push(id);o.push(flip);}assert.equal(new Set(p).size,12);assert.equal(o.reduce((a,b)=>a+b,0)%2,0);let inv=0;for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)inv+=p[i]>p[j];assert.equal(inv%2,1);assert.equal([...prefix].filter((x,i)=>x!==s[i]).length,b);}
const step=(S,q,r)=>S.map(([s,b])=>[s,b+Number(s[q]!==r)]).filter(([,b])=>b<=1);
const win1=S=>S.length<=1||Array.from({length:24},(_,q)=>[...C].every(r=>step(S,q,r).length<=1)).some(Boolean);
let certificate=[];for(let q=0;q<24;q++){let r=[...C].find(r=>!win1(step(input,q,r)));assert(r!==undefined);const S=step(input,q,r);for(let z=0;z<24;z++){assert([...C].some(v=>step(S,z,v).length>=2));}certificate.push(`${q}:${r}`);}
console.log('legal witness states=9, sign=odd, truthful=1, error-spent=8');console.log('all 24 first queries blocked; all 576 second-query choices checked');console.log(certificate.join(' '));
