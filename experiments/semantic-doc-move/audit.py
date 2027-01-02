"""Original fixture: real Pandoc JSON AST, not a general Markdown rewriter."""
import json, subprocess, hashlib, posixpath, urllib.parse, sys
from copy import deepcopy
def parse(text):
    p=subprocess.run(['pandoc','-f','markdown','-t','json'],input=text,text=True,capture_output=True,check=True)
    return json.loads(p.stdout)['blocks']
def fp(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inventory(files):
    sections={}; targets={}; issues=[]
    for name,raw in files.items():
        current=None
        for node in parse(raw):
            if node['t']=='Header' and node['c'][0]==1:
                _, attr, title=node['c']; identifier=attr[0]
                if not identifier or identifier in sections:
                    issues.append({'type':'duplicate-or-empty-id','id':identifier,'file':name});current=None;continue
                current={'id':identifier,'file':name,'title':title,'body':[]}
                sections[identifier]=current;targets[(name,identifier)]=identifier
            elif current is not None:
                current['body'].append(node)
            else:issues.append({'type':'unowned-block','file':name})
    def canonical(node,origin):
        if isinstance(node,list):return [canonical(n,origin) for n in node]
        if not isinstance(node,dict):return node
        node=deepcopy(node)
        if node.get('t')=='Link':
            target=node['c'][2][0];p=urllib.parse.urlsplit(target)
            if not p.scheme and p.fragment and not p.netloc:
                dest=posixpath.normpath(posixpath.join(posixpath.dirname(origin),p.path)) if p.path else origin
                key=(dest,p.fragment)
                if key not in targets:issues.append({'type':'bad-local-anchor','from':origin,'target':target})
                else:node['c'][2][0]='semantic-id:'+targets[key]
        return {k:canonical(v,origin) for k,v in node.items()}
    rows={}
    for identifier,sec in sections.items():
        body=canonical(sec['body'],sec['file'])
        rows[identifier]={'file':sec['file'],'titleHash':fp(sec['title']),'bodyHash':fp(body),'nodes':[n['t'] for n in body]}
    return rows,issues
def compare(before,after):
    a,ai=inventory(before);b,bi=inventory(after)
    ids=a.keys()&b.keys()
    return {'missing':sorted(a.keys()-b.keys()),'added':sorted(b.keys()-a.keys()),'move':sorted(k for k in ids if a[k]['file']!=b[k]['file']),'titleChange':sorted(k for k in ids if a[k]['titleHash']!=b[k]['titleHash']),'bodyChange':sorted(k for k in ids if a[k]['bodyHash']!=b[k]['bodyHash']),'beforeIssues':ai,'afterIssues':bi,'beforeNodes':{k:a[k]['nodes'] for k in a},'afterNodes':{k:b[k]['nodes'] for k in b}}
policy='''# 正式規則 {#policy}

產出上限 12 小時；倍率 $x^2$。

|門檻|數值|
|---|---:|
|甲|40|

```md
# 這不是標題 {#fake}
[不是連結](missing.md#fake)
```

[參考案例](examples.md#examples)
'''
examples='''# 例子 {#examples}

[規則](rules.md#policy)

這是本庫測試用例。
'''
before={'rules.md':policy,'examples.md':examples}
after={'authority/rules.md':policy.replace('正式規則','現行權威規則').replace('(examples.md#examples)','(../examples.md#examples)'),'examples.md':examples.replace('(rules.md#policy)','(authority/rules.md#policy)')}
broken={**after,'examples.md':examples}
numeric={**after,'authority/rules.md':after['authority/rules.md'].replace('12 小時','21 小時')}
missing={'examples.md':after['examples.md']}
duplicated={**after,'copy.md':after['authority/rules.md']}
formatting={**before,'rules.md':policy.replace('# 正式規則 {#policy}','正式規則 {#policy}\n======================').replace('產出上限','產出上限') }
results={k:compare(before,v) for k,v in {'moved_renamed':after,'broken_link':broken,'changed_number':numeric,'lost_section':missing,'duplicate_identity':duplicated,'formatting_only':formatting}.items()}
assert results['moved_renamed']['bodyChange']==[]
assert results['moved_renamed']['move']==['policy']
assert results['moved_renamed']['titleChange']==['policy']
assert results['moved_renamed']['afterIssues']==[]
assert results['broken_link']['afterIssues'][0]['type']=='bad-local-anchor'
assert results['changed_number']['bodyChange']==['policy']
assert results['changed_number']['beforeNodes']==results['changed_number']['afterNodes']
assert results['lost_section']['missing']==['policy']
assert any(x['type']=='duplicate-or-empty-id' for x in results['duplicate_identity']['afterIssues'])
assert not results['formatting_only']['bodyChange']
assert not results['formatting_only']['titleChange']

# Component-level proposals are not actual merged documents; verify any produced candidate again.
def triage(base,current,incoming):
    b,bi=inventory(base);l,li=inventory(current);r,ri=inventory(incoming)
    if bi or li or ri:return {'invalidInput':True}
    out={'adopt':[],'same':[],'conflicts':[],'onlyCurrent':[]}
    for id in sorted(set(b)|set(l)|set(r)):
        # structural add/remove/reidentity must have explicit policy; do not guess.
        if not all(id in x for x in (b,l,r)):
            out['conflicts'].append([id,'structure'])
            continue
        for component in ('file','titleHash','bodyHash'):
            bv,lv,rv=b[id][component],l[id][component],r[id][component]
            if rv==bv and lv!=bv:out['onlyCurrent'].append([id,component])
            elif rv==bv:pass
            elif lv==rv:out['same'].append([id,component])
            elif lv==bv:out['adopt'].append([id,component])
            else:out['conflicts'].append([id,component])
    return out

incoming_number={**before,'rules.md':before['rules.md'].replace('12 小時','21 小時')}
local_number={**before,'rules.md':before['rules.md'].replace('12 小時','13 小時')}
triages={'move_vs_body':triage(before,after,incoming_number),'same_section_conflict':triage(before,local_number,incoming_number)}
assert ['policy','file'] in triages['move_vs_body']['onlyCurrent']
assert ['policy','bodyHash'] in triages['move_vs_body']['adopt']
assert ['policy','bodyHash'] in triages['same_section_conflict']['conflicts']
# Handcrafted candidate of approved move+number change; demonstrate semantic validation of both.
triages['resolved_candidate']=compare(before,numeric)
assert triages['resolved_candidate']['afterIssues']==[] and triages['resolved_candidate']['bodyChange']==['policy']
# Independent section adds/removes can break final cross-links.
base_no_links={'rules.md':'# 規則 {#policy}\n\n必要規則。\n','examples.md':'# 例子 {#examples}\n\n原案例。\n'}
local_remove={'examples.md':base_no_links['examples.md']}
incoming_link={**base_no_links,'examples.md':base_no_links['examples.md']+'\n[新引用](rules.md#policy)\n'}
bad_merge={'examples.md':incoming_link['examples.md']}
triages['individually_valid_but_broken_merge']={'local':inventory(local_remove)[1], 'incoming':inventory(incoming_link)[1], 'combined':inventory(bad_merge)[1]}
assert not triages['individually_valid_but_broken_merge']['local'] and not triages['individually_valid_but_broken_merge']['incoming']
assert triages['individually_valid_but_broken_merge']['combined']
print(json.dumps({'pandoc':subprocess.check_output(['pandoc','--version'],text=True).splitlines()[0],'scope':'synthetic full H1 section body AST hash, stable global explicit IDs by fixture convention, local relative fragment links canonicalized only if target actually exists', 'results':results,'triages':triages},ensure_ascii=False,indent=2))
