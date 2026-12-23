// Control for CubeModel.lean: a geometric 3x3x3 simulator, independent of cubie coordinates, against the Lean tables.
// Every state on random face-turn walks must be legal under the Lean definition; four illegal edits must not be.
import {readFileSync} from 'node:fs';
const src=readFileSync(new URL('./CubeModel.lean',import.meta.url),'utf8');
const table=n=>JSON.parse(src.match(new RegExp(`def ${n}[^\\[]*(\\[\\[[\\s\\S]*?\\]\\])`))[1]);
const E=table('edgeLabels'),C=table('cornerLabels');
const N=[[0,1,0],[1,0,0],[0,0,1],[0,-1,0],[-1,0,0],[0,0,-1]]; // U R F D L B outward normals
const add=(...v)=>v.reduce((a,b)=>a.map((x,i)=>x+b[i])),key=(p,f)=>p.join()+'|'+f.join();
const addr=(T)=>T.flatMap(l=>{const p=add(...l.map(c=>N[c]));return l.map(c=>key(p,N[c]))});
const EA=addr(E),CA=addr(C);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const rot=(n,v)=>{const d=dot(n,v),c=cross(n,v);return n.map((x,i)=>d*x-c[i]+0)}; // clockwise quarter turn about n
const solved=()=>{const m=new Map();for(const T of [E,C])for(const l of T){const p=add(...l.map(c=>N[c]));for(const c of l)m.set(key(p,N[c]),c)}return m};
const turn=(m,f)=>{const o=new Map(m);for(const [k,c] of m){const [p,q]=k.split('|').map(s=>s.split(',').map(Number));if(dot(p,N[f])===1)o.set(key(rot(N[f],p),rot(N[f],q)),c)}return o};
const inv=a=>a.reduce((s,x,i)=>s+a.slice(0,i).filter(y=>y>x).length,0)%2;
function legal(ew,cw){const dec=(w,T,k)=>{const P=[],O=[];for(let r=0;r<T.length;r++){let hit=null;for(let l=0;l<T.length;l++)for(let o=0;o<k;o++)if([...Array(k).keys()].every(a=>T[l][(a+o)%k]===w[k*r+a]))hit=[l,o];if(!hit)return null;P.push(hit[0]);O.push(hit[1])}return new Set(P).size===T.length?[P,O]:null};
  const e=dec(ew,E,2),c=dec(cw,C,3);if(!e||!c)return false;const s=a=>a.reduce((x,y)=>x+y,0);return s(e[1])%2===0&&s(c[1])%3===0&&inv(e[0])===inv(c[0])}
let seed=7;const rnd=n=>(seed=(seed*1103515245+12345)%2147483648,Math.floor(seed/65536)%n);
let ok=true,seen=0;const kinds=new Set();
for(let w=0;w<200;w++){let m=solved();for(let t=0;t<40;t++){m=turn(m,rnd(6));const ew=EA.map(a=>m.get(a)),cw=CA.map(a=>m.get(a));ok&&=legal(ew,cw);seen++;kinds.add(ew.join('')+cw.join(''));
  if(t===39){const f=ew.slice();[f[0],f[1]]=[f[1],f[0]];const tw=cw.slice();[tw[0],tw[1],tw[2]]=[tw[1],tw[2],tw[0]];const sw=ew.slice();[sw[0],sw[1],sw[2],sw[3]]=[sw[2],sw[3],sw[0],sw[1]];const mir=cw.slice();[mir[1],mir[2]]=[mir[2],mir[1]];
    ok&&=!legal(f,cw)&&!legal(ew,tw)&&!legal(sw,cw)&&!legal(ew,mir)}}}
let m=solved();for(let i=0;i<4;i++)m=turn(m,1);ok&&=[...solved()].every(([k,c])=>m.get(k)===c);
console.log(`${ok?'PASS':'FAIL'} turns=${seen} distinct states=${kinds.size} illegal edits rejected=${4*200}`);process.exit(ok?0:1);
