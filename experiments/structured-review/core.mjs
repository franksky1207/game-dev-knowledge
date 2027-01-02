// Synthetic stable identities, explicit ancestor and field preconditions, not a general merge framework.
export const initial=()=>({docId:'doc-alpha',title:'舊標題',path:'old/lesson',order:['p1','p2'],blocks:{p1:{revision:1,text:'例題：正確資料。',min:1,max:10},p2:{revision:1,text:'備註：正確資料。',min:1,max:10}},nextRev:2});
export const clone=structuredClone;
const values=s=>Object.fromEntries(Object.entries(s.blocks).map(([id,b])=>[id,{text:b.text,min:b.min,max:b.max}]));
const fieldEqual=(a,b)=>Object.is(a,b);
function occurrences(text,q){let start=0,out=[];while(true){const i=text.indexOf(q,start);if(i===-1)return out;out.push(i);start=i+1;}}
export function propose(d,source){
 if(d.docId!==source.docId)return {state:'wrong-document'};
 const b=d.blocks[source.blockId];if(!b)return{state:'source-missing'};
 const candidates=occurrences(b.text,source.quote);
 if(candidates.length!==1)return {state:candidates.length?'ambiguous':'unlocated',count:candidates.length};
 const at=candidates[0],before=b.text,proposed=before.slice(0,at)+source.replacement+before.slice(at+source.quote.length);
 // Matching string after any revision change is a candidate; explicit review still required.
 return {state:source.originalText===before&&source.revision===b.revision?'verified-source':'review-candidate',docId:d.docId,blockId:source.blockId,revision:b.revision,current:before,proposed};
}
export function acceptAnchor(d,proposal,decision){
 if(!['verified-source','review-candidate'].includes(proposal.state)||decision!=='accept')return 'not-authorized';
 if(d.docId!==proposal.docId||d.blocks[proposal.blockId]?.revision!==proposal.revision||d.blocks[proposal.blockId].text!==proposal.current)return 'stale-preview';
 d.blocks[proposal.blockId].text=proposal.proposed;d.blocks[proposal.blockId].revision=d.nextRev++;return 'applied';
}
export function edit(d,id,patch){Object.assign(d.blocks[id],patch);d.blocks[id].revision=d.nextRev++;}
export function stageMerge(base,local,incoming){
 if([local.docId,incoming.docId].some(x=>x!==base.docId))return {state:'wrong-document'};
 // Scope for fixture: both fields needed to prove invariant, all changed blocks must exist.
 const plan={state:'preview',docId:base.docId,edits:[],conflicts:[],expected:{},allChangedIds:[]};
 for(const id of Object.keys(base.blocks)){
  const b=base.blocks[id],l=local.blocks[id],r=incoming.blocks[id];
  if(!l||!r){plan.conflicts.push({id,kind:'delete-or-missing',requiresSeparateDecision:true});continue}
  const changed=['text','min','max'].filter(k=>!fieldEqual(r[k],b[k]));
  if(!changed.length)continue;
  plan.expected[id]=l.revision;plan.allChangedIds.push(id);
  for(const k of changed){
   if(fieldEqual(l[k],r[k]))continue; // shared result, not new edit
   if(fieldEqual(l[k],b[k]))plan.edits.push({id,field:k,value:r[k],source:'incoming'});
   else plan.conflicts.push({id,field:k,base:b[k],current:l[k],incoming:r[k],kind:'concurrent-value'});
  }
 }
 return plan;
}
export function commitMerge(d,plan,choices={}){
 if(plan.state!=='preview'||d.docId!==plan.docId)return {state:'invalid'};
 if(plan.allChangedIds.some(id=>d.blocks[id]?.revision!==plan.expected[id]))return {state:'stale-preview'};
 const fields=clone(plan.edits);
 for(const conflict of plan.conflicts){
  if(conflict.requiresSeparateDecision)return {state:'structural-conflict'};
  const choice=choices[conflict.id+':'+conflict.field];
  if(!['keep-current','accept-incoming'].includes(choice))return {state:'unresolved',conflict};
  if(choice==='accept-incoming')fields.push({id:conflict.id,field:conflict.field,value:conflict.incoming,source:choice});
 }
 const next=clone(d);const actualChanges=fields.map(f=>({id:f.id,field:f.field,before:d.blocks[f.id][f.field],after:f.value,source:f.source,expectedRevision:plan.expected[f.id]}));for(const f of fields)next.blocks[f.id][f.field]=f.value;
 for(const id of plan.allChangedIds)if(next.blocks[id].min>next.blocks[id].max)return {state:'invariant-conflict',id};
 const changed=new Set(fields.map(f=>f.id));for(const id of changed)next.blocks[id].revision=next.nextRev++;
 Object.assign(d,next);
 return {state:'committed',audit:{selected:choices,changed:actualChanges,revisionByBlock:Object.fromEntries([...changed].map(id=>[id,d.blocks[id].revision]))},values:values(d)};
}
