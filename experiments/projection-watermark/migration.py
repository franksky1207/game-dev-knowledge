#!/usr/bin/env python3
"""Original event migration + context/split-boundary negative controls."""
import copy,json,sqlite3,tempfile
from fractions import Fraction
from pathlib import Path
# Fixed old contract: revision1 price in major units as decimal string, currency explicitly stored;
# v2 minor units; v3 naming and metadata shape. No implicit modern defaults.
def v1_to_v2(e):
    if set(e)!= {'rev','id','price','currency'} or e['rev']!=1:raise ValueError('v1 invalid')
    minor=Fraction(e['price'])*100
    if minor.denominator!=1 or minor<0:raise ValueError('outside historical minor-unit contract')
    return {'rev':2,'id':e['id'],'amountCents':int(minor),'currency':e['currency']}
def v2_to_v3(e):
    if set(e)!= {'rev','id','amountCents','currency'} or e['rev']!=2 or type(e['amountCents'])!=int:raise ValueError('v2 invalid')
    return {'rev':3,'id':e['id'],'money':{'minor':e['amountCents'],'currency':e['currency']}}
def v3(e):
    if set(e)!= {'rev','id','money'} or e['rev']!=3 or set(e['money'])!= {'minor','currency'} or type(e['money']['minor'])!=int or e['money']['minor']<0:raise ValueError('v3 invalid')
    if e['money']['currency'] not in ('TWD','USD'):raise ValueError('unknown currency')
    return e
def upcast(e):
    e=copy.deepcopy(e)
    if e['rev']==1:e=v1_to_v2(e)
    if e['rev']==2:e=v2_to_v3(e)
    return v3(e)
def totals(events):
    d={}
    for e in events:
        m=e['money'];d[m['currency']]=d.get(m['currency'],0)+m['minor']
    return d
history=[
 {'rev':1,'id':'old1','price':'1.25','currency':'USD'},
 {'rev':2,'id':'mid2','amountCents':170,'currency':'TWD'},
 {'rev':3,'id':'new3','money':{'minor':205,'currency':'USD'}},
 {'rev':1,'id':'old4','price':'0.01','currency':'TWD'}]
raw=json.dumps(history,sort_keys=True)
up=[upcast(e) for e in history]
assert totals(up)=={'USD':330,'TWD':171}
assert [upcast(e) for e in up]==up and json.dumps(history,sort_keys=True)==raw
bad=[{'rev':1,'id':'x','price':'0.001','currency':'USD'},
     {'rev':1,'id':'x','price':'1.25'},
     {'rev':2,'id':'x','amountCents':True,'currency':'USD'},
     {'rev':4,'id':'future','money':{'minor':5,'currency':'USD'}}]
rejected=[]
for e in bad:
    try: upcast(e)
    except (ValueError,KeyError):rejected.append(e)
assert rejected==bad
direct_reject=[]
for e in history:
    try:v3(e)
    except (ValueError,KeyError):direct_reject.append(e['id'])
assert direct_reject==['old1','mid2','old4']
# Old revision uses explicit prior currency-change event to interpret context-dependent charge.
legacy=[('setCurrency','USD'),('charge','1.25'),('setCurrency','TWD'),('charge','1.00')]
def context_project(events,initial=None,unsafe_default=False):
    ctx=initial; totals={}
    for kind,data in events:
        if kind=='setCurrency':ctx=data
        else:
            if ctx is None:
                if not unsafe_default:raise ValueError('missing historical context')
                ctx='TWD'
            totals[ctx]=totals.get(ctx,0)+int(Fraction(data)*100)
    return totals,ctx
full,ctx=context_project(legacy)
prefix,prefix_ctx=context_project(legacy[:1])
with_context=context_project(legacy[1:],prefix_ctx)
missing_rejected=False
try:context_project(legacy[1:])
except ValueError:missing_rejected=True
without_unsafe=context_project(legacy[1:],unsafe_default=True)
assert full=={'USD':125,'TWD':100} and with_context[0]==full and missing_rejected
assert without_unsafe[0]=={'TWD':225}
# One stored event seq1 upcasts into two logical effects. Persisted cursor must cover ALL outputs.
parent_event={'seq':1,'id':'bundle','effects':[('debit',20),('grant',1)]}
def split_case(path,unsafe):
    c=sqlite3.connect(path,isolation_level=None)
    c.executescript('CREATE TABLE model(balance INTEGER,items INTEGER,cursor INTEGER); INSERT INTO model VALUES(100,0,0);')
    c.execute('BEGIN IMMEDIATE')
    c.execute('UPDATE model SET balance=balance-20')
    if unsafe:
        # Fault: parent event checkpoint claims fully handled after first derived child.
        c.execute('UPDATE model SET cursor=1')
        c.execute('COMMIT')
    else:
        # Injected abort at same boundary when parent is one atomic unit.
        c.execute('ROLLBACK')
    c.close()
    c=sqlite3.connect(path,isolation_level=None)
    before=c.execute('SELECT balance,items,cursor FROM model').fetchone()
    if before[2]<parent_event['seq']:
        c.execute('BEGIN IMMEDIATE')
        c.execute('UPDATE model SET balance=balance-20,items=items+1,cursor=1')
        c.execute('COMMIT')
    after=c.execute('SELECT balance,items,cursor FROM model').fetchone()
    c.close()
    return {'before_replay':before,'after_replay':after}
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    grouped=split_case(root/'grouped.db',False)
    unsafe=split_case(root/'unsafe.db',True)
assert grouped['after_replay']==(80,1,1) and unsafe['after_replay']==(80,0,1)
print(json.dumps({'sqlite':sqlite3.sqlite_version,'mixed_history':history,'upcast':up,'totals_minor':totals(up),'direct_old_rejections':direct_reject,
    'rejected_unknown_or_invalid':rejected,'context':{'full':full,'snapshot_context':prefix_ctx,'with_context':with_context[0],'missing_rejected':missing_rejected,'unsafe_modern_default':without_unsafe[0]},
    'parent_event_multi_output':{'event':parent_event,'atomic_group':grouped,'unsafe_early_cursor':unsafe}},indent=2))
