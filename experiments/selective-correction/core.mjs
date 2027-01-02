// Original local model. Stable IDs and per-field revisions are not a general CRDT.
export const make=()=>({order:['a','b','c'],rows:{a:{title:{value:'old A',rev:1},score:{value:7,rev:1}},b:{title:{value:'old B',rev:1},score:{value:8,rev:1}},c:{title:{value:'old C',rev:1},score:{value:9,rev:1}}},nextRev:2});
export const clone=structuredClone;
export const read=(s,id,field)=>s.rows[id]?.[field]??null;
export function write(s,id,field,value){const prev=read(s,id,field);if(!prev)throw Error('missing target');s.rows[id][field]={value,rev:s.nextRev++};return clone(s.rows[id][field]);}
export function apply(s,changes){
 const keys=new Set();
 for(const c of changes){const k=JSON.stringify([c.id,c.field]);if(keys.has(k)||read(s,c.id,c.field)?.rev!==c.expect)return {status:'conflict',changes:[]};keys.add(k);}
 const ops=changes.map(c=>({id:c.id,field:c.field,before:clone(read(s,c.id,c.field)),after:write(s,c.id,c.field,c.value)}));
 return {status:'applied',changes:ops};
}
export function correction(s,changes){return apply(s,changes.map(({id,field,value})=>({id,field,value,expect:read(s,id,field).rev})));}
export function undo(s,event){return apply(s,event.changes.map(c=>({id:c.id,field:c.field,expect:c.after.rev,value:c.before.value})));}
export function snap(s){return Object.fromEntries(Object.entries(s.rows).map(([id,obj])=>[id,Object.fromEntries(Object.entries(obj).map(([k,v])=>[k,v.value]))]));}
