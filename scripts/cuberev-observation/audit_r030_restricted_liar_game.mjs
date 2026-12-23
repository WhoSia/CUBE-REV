import assert from 'node:assert/strict';
// Fraknói et al., arXiv:2104.01664v4 §6: exact bounded binary game, one lie.
const k=16,memo=new Map();
function win(a,b,t){if(a+b<=1)return true;if(!t||(t+1)*a+b>2**t)return false;const key=[a,b,t].join(',');if(memo.has(key))return memo.get(key);for(let u=0;u<=Math.min(k,a);u++)for(let v=0;v<=Math.min(k-u,b);v++)if(win(u,v+a-u,t-1)&&win(a-u,b-v+u,t-1)){memo.set(key,true);return true;}memo.set(key,false);return false;}
assert(!win(10,44,6));assert(win(10,44,7));const opt=[];for(let u=0;u<=10;u++)for(let v=0;v<=Math.min(44,k-u);v++)if(win(u,v+10-u,6)&&win(10-u,44-v+u,6))opt.push([u,v]);assert.deepEqual(opt,[[7,9]]);assert(!win(2,46,6));console.log(JSON.stringify({k,state:[10,44],optimalDepth:7,optimalQueries:opt,conjecturedQuery:[8,6],conjecturedNoChild:[2,46],noChildSolvableWithin6:false,memoStates:memo.size}));
