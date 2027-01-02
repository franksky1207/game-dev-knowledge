import {createHash} from 'node:crypto';import assert from 'node:assert/strict';import fs from 'node:fs';
const H=s=>createHash('sha256').update(s).digest('hex'), cp=s=>Array.from(s);
const byId=(d,id)=>d.find(b=>b.id===id);
const base=[{id:'a',text:'前段 🧪 說明：同詞但不同語境。'},{id:'b',text:'結果 👍🏼 目標：正確資料；已確認。'},{id:'c',text:'補註 目標：正確資料；待複核。'}];
const quote='正確資料',block=byId(base,'b'),chars=cp(block.text),start=cp(block.text.slice(0,block.text.indexOf(quote))).length,end=start+cp(quote).length;
const ticket={id:'b',fingerprint:H(block.text),start,end,exact:quote,prefix:chars.slice(start-3,start).join(''),suffix:chars.slice(end,end+4).join('')};
function findMatches(text,exact){const cs=cp(text),xs=cp(exact),ret=[];for(let i=0;i<=cs.length-xs.length;i++)if(xs.every((ch,j)=>cs[i+j]===ch))ret.push(i);return ret;}
function locate(doc,t){const b=byId(doc,t.id);if(!b)return {status:'source-missing'};
 const cs=cp(b.text);
 if(H(b.text)===t.fingerprint && cs.slice(t.start,t.end).join('')===t.exact)return {status:'same-revision',id:b.id,start:t.start};
 const candidates=findMatches(b.text,t.exact).filter(i=>cs.slice(Math.max(0,i-cp(t.prefix).length),i).join('')===t.prefix&&cs.slice(i+cp(t.exact).length,i+cp(t.exact).length+cp(t.suffix).length).join('')===t.suffix);
 // After version changes, candidates are review suggestions, never an automatic correction ticket.
 if(candidates.length===1)return {status:'review-candidate',id:b.id,start:candidates[0]};
 return {status:candidates.length?'ambiguous':'unlocated',candidates:candidates.length};
}
const modify=text=>base.map(x=>x.id==='b'?{id:'b',text}:x);
const cases={
 same:locate(base,ticket),
 reordered:locate([base[2],base[1],base[0]],ticket),
 inserted:locate(modify('另外新增一段。'+block.text),ticket),
 repeated:locate(modify(block.text+' '+block.text),ticket),
 changedQuote:locate(modify(block.text.replace(quote,'已更正資料')),ticket),
 deletedBlock:locate(base.filter(b=>b.id!=='b'),ticket),
 changedContext:locate(modify(block.text.replace('已確認','待修改')),ticket)
};
assert.equal(cases.same.status,'same-revision');
assert.equal(cases.reordered.status,'same-revision');
assert.equal(cases.inserted.status,'review-candidate');
assert.equal(cases.repeated.status,'ambiguous');
assert.equal(cases.changedQuote.status,'unlocated');
assert.equal(cases.deletedBlock.status,'source-missing');
assert.equal(cases.changedContext.status,'unlocated');
const rawOffset=block.text.indexOf(quote),codePointOffset=ticket.start;
const rawUsingWrongCodePointOffset=block.text.slice(codePointOffset,codePointOffset+quote.length);
assert.notEqual(rawOffset,codePointOffset);assert.notEqual(rawUsingWrongCodePointOffset,quote);
const unicode={utf16Offset:rawOffset,codePointOffset,rawWrong:rawUsingWrongCodePointOffset,graphemeOffset:[...new Intl.Segmenter('zh',{granularity:'grapheme'}).segment(block.text.slice(0,rawOffset))].length};
const out={scope:'Original structured-block model, exact quotes and context only; no fuzzy matching, external annotation libraries or automatic correction',ticket,cases,unicode};
fs.writeFileSync(process.argv[2]??'results.json',JSON.stringify(out,null,2)+'\n');console.log(out);
