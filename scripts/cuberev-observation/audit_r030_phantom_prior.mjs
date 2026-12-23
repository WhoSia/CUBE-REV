import assert from 'node:assert/strict';
// All 36 states are equiprobable within their respective group; no future errors.
const root=[4,4,4,4,4,4], c=n=>n*(n-1)/2;
const count=s=>s.reduce((a,n)=>a+c(n),0);
const mass=(s,w)=>s.reduce((a,n,i)=>a+c(n)*w[i],0);
function optimal(w){const memo=new Map(),policy=new Map();function dp(s){if(count(s)<=1)return 0;const k=s.join('');if(memo.has(k))return memo.get(k);let best=Infinity,choice=-1;for(let i=0;i<6;i++)if(s[i]>=2){const t=[...s];t[i]--;const v=mass(s,w)+dp(t);if(v<best){best=v;choice=i;}}memo.set(k,best);policy.set(k,choice);return best;}const cost=dp(root);return {cost,policy,nodes:memo.size};}
function schedule(policy){let s=[...root],q=[];while(count(s)>1){const i=policy.get(s.join(''));assert(i>=0&&s[i]>=2);q.push(i);s[i]--;}return q;}
function evaluate(q,w){let s=[...root],z=0;for(const i of q){z+=mass(s,w);s[i]--;}assert.equal(count(s),1);return z;}
function simulate(q){const states=[];for(let g=0;g<6;g++)for(let a=0;a<4;a++)for(let b=a+1;b<4;b++)states.push({g,a,b});return states.map(({g,a,b})=>{const next=Array(6).fill(0);for(let i=0;i<q.length;i++){const j=q[i],v=next[j]++;if(j===g&&(a===v||b===v))return {g,depth:i+1};}return {g,depth:q.length};});}
const uniform=[1,1,1,1,1,1],biased=[9,1,1,1,1,1];const u=optimal(uniform),b=optimal(biased),qu=schedule(u.policy),qb=schedule(b.policy);
for(const [name,w,o,q] of [['uniform',uniform,u,qu],['biased',biased,b,qb]]){assert.equal(q.length,17);const trials=simulate(q);assert.equal(Math.max(...trials.map(t=>t.depth)),17);assert.equal(trials.reduce((a,t)=>a+t.depth*w[t.g],0),o.cost);console.log(JSON.stringify({name,weight:w,optimal_numerator:o.cost,denominator:mass(root,w),mean:o.cost/mass(root,w),nodes:o.nodes,schedule:q,worst:17}));}
console.log(JSON.stringify({uniform_policy_biased:evaluate(qu,biased)/mass(root,biased),biased_policy_uniform:evaluate(qb,uniform)/mass(root,uniform),uniform_policy_biased_regret:(evaluate(qu,biased)-b.cost)/mass(root,biased),biased_policy_uniform_regret:(evaluate(qb,uniform)-u.cost)/mass(root,uniform)}));
