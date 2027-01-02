#!/usr/bin/env python3
"""Self-contained fixture with real files and reads; no external test frameworks."""
import json, tempfile
from pathlib import Path
BASE={'catalog.json':'{"lang":"tw"}','regions/tw.json':'TW','regions/en.json':'EN',
      'assets/a.css':'a','assets/b.css':'b','common.json':'{"plain":"base"}',
      'rate.json':'10','docs/README.md':'guide'}
# API logs file reads, lookups that miss, and directory enumerations separately.
class IO:
    def __init__(self,root):
        self.root=root; self.files=set(); self.misses=set(); self.dirs=set()
    def read(self,p):
        f=self.root/p
        if not f.is_file(): self.misses.add(p); return None
        self.files.add(p); return f.read_text()
    def names(self,p):
        self.dirs.add(p); return sorted(f.name for f in (self.root/p).glob('*.css'))
    def evidence(self):
        return {'files':sorted(self.files),'misses':sorted(self.misses),'dirs':sorted(self.dirs)}

# Deliberately simplified product functions: runtime lookups and absence are real inputs.
def locale(io):
    lang=json.loads(io.read('catalog.json'))['lang']
    return io.read('regions/'+lang+'.json') or 'missing'
def season(io):
    return (io.read('flags/season.txt') or 'normal')
def gallery(io):
    return io.names('assets')
def quote(io):
    return int(io.read('rate.json'))*2
def plain(io):
    return json.loads(io.read('common.json'))['plain']
def independent(io):
    return 'fixed'
tests={'locale':locale,'season':season,'gallery':gallery,'quote':quote,'plain':plain,'independent':independent}
static={'locale':{'catalog.json'},'season':set(),'gallery':set(),'quote':{'rate.json'},'plain':{'common.json'},'independent':set()}
# External unknown rule configuration is not consumed by this toy app; conservatively expand if changed.
changes=[
    ('language-index',{'catalog.json':'{"lang":"en"}'}),
    ('regional-data',{'regions/tw.json':'TW2'}),
    ('inactive-region',{'regions/en.json':'EN2'}),
    ('new-optional-file',{'flags/season.txt':'winter'}),
    ('new-directory-member',{'assets/c.css':'c'}),
    ('renamed-directory-member',{'assets/a.css':None,'assets/c.css':'a'}),
    ('directory-content-same-name',{'assets/b.css':'b2'}),
    ('delete-regional-data',{'regions/tw.json':None}),
    ('rate',{'rate.json':'11'}),
    ('common',{'common.json':'{"plain":"new"}'}),
    ('docs-only',{'docs/README.md':'new guide'}),
    ('unknown-config',{'build/settings.json':'different'}),
]
def suite(path, data):
    for p in path.rglob('*'):
        if p.is_file(): p.unlink()
    for p,v in data.items():
        p=path/p
        p.parent.mkdir(parents=True,exist_ok=True); p.write_text(v)
    observed={}; evidence={}
    for name,test in tests.items():
        io=IO(path); observed[name]=test(io); evidence[name]=io.evidence()
    return observed,evidence
def select(changed,evidence,strategy):
    found=set()
    if strategy=='full': return set(tests)
    if strategy=='conservative' and any(p.startswith('build/') for p in changed):return set(tests)
    for t,e in evidence.items():
        s=static[t]
        if strategy in ('trace-positive','conservative'):s=s|set(e['files'])
        if strategy=='conservative':
            s=s|set(e['misses'])
            if any(c.startswith(d+'/') for c in changed for d in e['dirs']):found.add(t)
        if set(changed)&s:found.add(t)
    return found
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    original,evidence=suite(root,BASE)
    rows=[]
    for label,patch in changes:
        new=BASE.copy()
        for p,v in patch.items():
            if v is None:new.pop(p)
            else:new[p]=v
        observed,_=suite(root,new)
        # Run ALL tests once per changed fixture for independent selection labels
        affected={t for t in tests if original[t]!=observed[t]}
        selections={}
        for strategy in ('static','trace-positive','conservative','full'):
            selected=select(patch,evidence,strategy)
            selections[strategy]={'selected':sorted(selected),'missed':sorted(affected-selected),'surplus':sorted(selected-affected)}
        rows.append({'change':label,'patch':patch,'observably_changed':sorted(affected),'selection':selections})
totals={}
for s in ('static','trace-positive','conservative','full'):
    totals[s]={k:sum(len(row['selection'][s][k]) for row in rows) for k in ('selected','missed','surplus')}
assert totals['conservative']['missed']==0
assert totals['static']['missed']>0
assert totals['trace-positive']['missed']>0
# Second fixture: non-file context is a dependency too. No global OS env mutation.
context_rows=[]
with tempfile.TemporaryDirectory() as td:
    root=Path(td); files={'desktop.txt':'wide','mobile.txt':'narrow'}
    def render(data,variant):
        for p,v in data.items():(root/p).write_text(v)
        io=IO(root); result=io.read(variant+'.txt')
        return result,io.evidence()
    baseline,trace=render(files,'desktop')
    for label,variant,patch in [('context-only','mobile',{}),
                                ('active-edit','desktop',{'desktop.txt':'wide2'}),
                                ('inactive-edit','desktop',{'mobile.txt':'narrow2'}),
                                ('context-and-new-active','mobile',{'mobile.txt':'narrow2'})]:
        actual,_=render(files|patch,variant)
        changed=set(patch)
        positive_only=bool(changed&set(trace['files']))
        contextual=positive_only or variant!='desktop'
        context_rows.append({'case':label,'actual_output':actual,'changed_observable':actual!=baseline,
                             'positive_trace_selected':positive_only,'trace_plus_context_selected':contextual})
assert sum(r['changed_observable'] and not r['positive_trace_selected'] for r in context_rows)==2
assert not any(r['changed_observable'] and not r['trace_plus_context_selected'] for r in context_rows)
print(json.dumps({'baseline':original,'evidence':evidence,'cases':rows,'totals':totals,'context_cases':context_rows},indent=2,ensure_ascii=False))
