export const clone=structuredClone;
export const initial=()=>({revision:3,rows:[{id:'a',score:50},{id:'b',score:50}],note:null,range:{min:1,max:10},'class/~ID':{'~1':'literal-token','score':1}});
// Limited original reference for known synthetic paths and test/replace only.
// Not a general JSON Patch parser or security boundary.
export function tokens(path){if(!path.startsWith('/'))throw Error('bad pointer');return path.slice(1).split('/').map(t=>t.replace(/~1/g,'/').replace(/~0/g,'~'))}
export function location(d,path){const t=tokens(path);let o=d;for(let i=0;i<t.length-1;i++){if(!Object.hasOwn(o,t[i]))throw Error('absent');o=o[t[i]];}const k=t.at(-1);if(!Object.hasOwn(o,k))throw Error('absent');return [o,k]}
export function limited(d,patch){for(const p of patch){const[o,k]=location(d,p.path);if(p.op==='test'){if(JSON.stringify(o[k])!==JSON.stringify(p.value))throw Error('test-failed');}else if(p.op==='replace'){o[k]=clone(p.value)}else throw Error('not-supported')}return d;}
export function stage(d,p,expected){if(d.revision!==expected)return {status:'stale'};try{const next=limited(clone(d),p);if(next.range.min>next.range.max)return {status:'invalid-business-invariant'};return {status:'ready',expected,doc:next};}catch{return {status:'invalid-test'}}}
export function commit(d,staged){if(staged.status!=='ready'||d.revision!==staged.expected)return 'not-committed';const rev=d.revision+1;Object.assign(d,clone(staged.doc));d.revision=rev;return 'committed';}
export function mergePatchForFixture(target,p){
 if(!p||Array.isArray(p)||typeof p!=='object')return clone(p);
 const out=target&&typeof target==='object'&&!Array.isArray(target)?clone(target):{};
 for(const [k,v]of Object.entries(p)){if(v===null)delete out[k];else out[k]=mergePatchForFixture(out[k],v)}
 return out;
}
