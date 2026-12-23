import assert from 'node:assert/strict';
const labels=['UR','UF','UL','UB','DR','DF','DL','DB','FR','FL','BL','BR'];
const baseline='UFURULUBDRDFDLDBFRFLBLBR';
function legalEven(s){const p=[];let flips=0;for(let i=0;i<24;i+=2){const row=s.slice(i,i+2);let id=labels.indexOf(row);if(id<0){id=labels.indexOf(row[1]+row[0]);flips++;}if(id<0)return false;p.push(id);}if(new Set(p).size!==12||flips%2)return false;let cycles=0,seen=new Set();for(let i=0;i<12;i++)if(!seen.has(i)){cycles++;let j=i;while(!seen.has(j)){seen.add(j);j=p[j];}}return (12-cycles)%2===0;}
assert(!legalEven(baseline));
let groups={};for(let i=0;i<24;i++)(groups[baseline[i^1]]??=[]).push(i);
assert.equal(Object.keys(groups).length,6);
let repairs=[];for(const [color,addr] of Object.entries(groups)){assert.equal(addr.length,4);for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){const a=addr[i],b=addr[j];let s=[...baseline];assert.notEqual(s[a],s[b]);[s[a],s[b]]=[s[b],s[a]];s=s.join('');assert(legalEven(s));repairs.push({color,a,b,s});}}
assert.equal(new Set(repairs.map(x=>x.s)).size,36);
let count=0;for(let a=0;a<=3;a++)for(let b=0;b<=3-a;b++)for(let c=0;c<=3-a-b;c++)for(let d=0;d<=3-a-b-c;d++){let w=[a,b,c,d],alive=0;for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)alive+=Number(w[i]+w[j]<=1);assert(alive>=3);count++;}
console.log('explicit solved-corner sector: 36 distinct legal repairs; six disjoint K4 supports');
console.log('all '+count+' local count vectors of total <=3 retain >=3 repairs');
console.log(JSON.stringify(groups));
