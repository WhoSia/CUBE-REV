// Raw threshold control using the existing literal-state decision-tree enumerator.
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
const s=readFileSync(process.argv[2],'utf8');
const a=s.indexOf('function auditRawGraphClock('),b=s.indexOf('function auditGraphClockControls(',a);
assert(a>=0&&b>a);
const raw=new Function(s.slice(a,b)+'return auditRawGraphClock;')();
for(let n=2;n<=4;n++)for(const kind of ['star','matching']){
 const E=Array.from({length:n},(_,i)=>kind==='star'?[0,i+1]:[2*i,2*i+1]);
 const known=kind==='star'?2*n-3:n-1,unknown=kind==='star'?2*n-2:n-1;
 const r=raw(E,known,0),r0=raw(E,known-1,0);
 assert(r.costs.every(Number.isFinite)&&r0.costs.every(x=>!Number.isFinite(x)));
 const u=raw(E,unknown,2*n+1),u0=raw(E,unknown-1,2*n+1);
 assert(Number.isFinite(u.clock)&&!Number.isFinite(u0.clock));
 console.log(JSON.stringify({n,kind,known,unknown,states:r.states}));
}
console.log('PASS: star/matching threshold controls');
