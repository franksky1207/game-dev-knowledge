#!/usr/bin/env python3
"""Bounded benign JSON fixture: contrast generators, actual target line arcs, independent semantic oracle."""
import copy
import json
import platform
import random
import string
import sys
from collections import Counter

SEEDS=[{'version':1,'kind':'practice','quota':10,'shuffle':False,'entries':[{'id':'A','points':4}]},
       {'version':1,'kind':'quiz','quota':12,'shuffle':False,'entries':[{'id':'A','points':3},{'id':'B','points':5}]}]
FIELDS={'version','kind','quota','shuffle','entries'}
# Added after observing a coverage gap, based on a legal v2 shuffle configuration, not a failing witness.
RISK_SEED={'version':2,'kind':'quiz','quota':12,'shuffle':True,'entries':[{'id':'A','points':3},{'id':'B','points':5}]}

def candidate(raw,planted=True):
    # Synthetic validator with two deliberately planted *semantic* omissions.
    try:
        obj=json.loads(raw)
    except (ValueError,UnicodeDecodeError):
        return False
    if not isinstance(obj,dict) or set(obj)!=FIELDS:
        return False
    if type(obj['version']) is not int or obj['version'] not in (1,2):
        return False
    if obj['kind'] not in ('practice','quiz'):
        return False
    if type(obj['quota']) is not int or not 0<=obj['quota']<=50:
        return False
    if type(obj['shuffle']) is not bool or (obj['shuffle'] and obj['kind']!='quiz'):
        return False
    if not isinstance(obj['entries'],list) or not 1<=len(obj['entries'])<=6:
        return False
    seen=set();total=0
    for item in obj['entries']:
        if not isinstance(item,dict) or set(item)!={'id','points'}:
            return False
        if not isinstance(item['id'],str) or item['id'] not in 'ABCDEF' or len(item['id'])!=1:
            return False
        if type(item['points']) is not int or not 0<=item['points']<=20:
            return False
        if item['id'] in seen:
            if not planted or not (obj['version']==2 and obj['shuffle']):
                return False
        seen.add(item['id']);total+=item['points']
    if obj['kind']=='quiz' and (not planted or obj['version']==1) and total>obj['quota']:
        return False
    return True

def oracle(raw):
    # Separate representation: parse, gather fields, independent aggregate/set policy.
    try: d=json.loads(raw)
    except (ValueError,UnicodeDecodeError):return False,'parse'
    if not isinstance(d,dict) or set(d)!=FIELDS:return False,'shape'
    v,k,q,s,items=(d[x] for x in ('version','kind','quota','shuffle','entries'))
    if type(v)!=int or v not in {1,2}:return False,'version'
    if not isinstance(k,str) or k not in {'practice','quiz'}:return False,'kind'
    if type(q)!=int or q not in range(51):return False,'quota-type'
    if type(s)!=bool or (k=='practice' and s):return False,'shuffle'
    if type(items)!=list or len(items) not in range(1,7):return False,'entries'
    if not all(type(x)==dict and set(x)=={'id','points'} for x in items):return False,'item-shape'
    ids=[x['id'] for x in items];pts=[x['points'] for x in items]
    if not all(type(x)==str and x in set('ABCDEF') for x in ids):return False,'id'
    if not all(type(x)==int and x in range(21) for x in pts):return False,'points'
    if len(set(ids))!=len(ids):return False,'duplicate-id'
    if k=='quiz' and sum(pts)>q:return False,'quota-total'
    return True,None

def measure(raw):
    # Actual CPython line events for the target, not oracle events or manual coverage labels.
    seen=set();prev=None
    def tracer(frame,event,arg):
        nonlocal prev
        if frame.f_code is not candidate.__code__:return None
        if event=='line':
            line=frame.f_lineno
            if prev is not None:seen.add((prev,line))
            prev=line
        return tracer
    sys.settrace(tracer)
    try:actual=candidate(raw)
    finally:sys.settrace(None)
    expected,why=oracle(raw)
    return actual,expected,why,seen

def encode(x):return json.dumps(x,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode()
ALPHABET=bytes(string.ascii_letters+string.digits+'{}[]":, -+_\\','ascii')

def byte_mutate(raw,rng):
    a=bytearray(raw)
    for _ in range(rng.randint(1,3)):
        action=rng.randrange(3);idx=rng.randrange(len(a)+1)
        if action==0 and a:a.pop(min(idx,len(a)-1))
        elif action==1 and a:a[min(idx,len(a)-1)]=rng.choice(ALPHABET)
        else:a.insert(idx,rng.choice(ALPHABET))
    return bytes(a[:512])

def grammar_mutate(raw,rng):
    try:d=json.loads(raw)
    except (ValueError,UnicodeDecodeError):d=None
    if not isinstance(d,dict):d=copy.deepcopy(rng.choice(SEEDS))
    else:d=copy.deepcopy(d)
    for _ in range(rng.randint(1,3)):
        action=rng.randrange(12)
        if action==0:d['version']=rng.choice([1,2,3,None])
        elif action==1:d['kind']=rng.choice(['practice','quiz','other'])
        elif action==2:d['quota']=rng.choice([0,1,5,10,20,50,51,-1,None])
        elif action==3:d['shuffle']=rng.choice([True,False,None])
        elif action==4:
            if isinstance(d.get('entries'),list):d['entries'].append({'id':rng.choice('ABCDEF'),'points':rng.choice([0,1,5,10,20])})
            else:d['entries']=[]
        elif action==5:
            if isinstance(d.get('entries'),list) and d['entries']:d['entries'].append(copy.deepcopy(rng.choice(d['entries'])))
        elif action==6:
            if isinstance(d.get('entries'),list) and d['entries']:d['entries'].pop(rng.randrange(len(d['entries'])))
        elif action==7:
            if isinstance(d.get('entries'),list) and d['entries']:
                item=rng.choice(d['entries'])
                if isinstance(item,dict):item['points']=rng.choice([0,1,5,10,20,21,-1,None,True])
        elif action==8:
            if isinstance(d.get('entries'),list) and d['entries']:
                item=rng.choice(d['entries'])
                if isinstance(item,dict):item['id']=rng.choice(['A','B','C','?',None])
        elif action==9:
            if d:d.pop(rng.choice(sorted(d)))
        elif action==10:d['extra']=rng.choice([0,False,'x'])
        else:d=copy.deepcopy(rng.choice(SEEDS))
    return encode(d)[:512]

def shrink(raw,why):
    # Deliberately small, preserves the same semantic mismatch reason; not globally shortest.
    doc=json.loads(raw)
    def keep(x):
        b=encode(x);a,e,r,_=measure(b);return a and not e and r==why
    changed=True
    while changed:
        changed=False
        for i in range(len(doc.get('entries',[]))):
            proposed=copy.deepcopy(doc);proposed['entries'].pop(i)
            if keep(proposed):doc=proposed;changed=True;break
    for i in range(len(doc.get('entries',[]))):
        for points in [0,1]:
            if points<doc['entries'][i]['points']:
                proposed=copy.deepcopy(doc);proposed['entries'][i]['points']=points
                if keep(proposed):doc=proposed
    if doc.get('quota',0)>0:
        proposed=copy.deepcopy(doc);proposed['quota']=0
        if keep(proposed):doc=proposed
    assert keep(doc)
    return doc

def run(strategy,seed,budget=600):
    rng=random.Random(seed);initial=[encode(x) for x in SEEDS+([RISK_SEED] if strategy=='grammar_risk_seed_feedback' else [])];corpus=list(initial);features=set();counts=Counter();faults=Counter();first={}
    for i in range(budget):
        if i<len(initial):raw=initial[i]
        elif strategy=='random_ascii':raw=bytes(rng.choice(ALPHABET) for _ in range(rng.randint(1,150)))
        elif strategy.startswith('byte_'):raw=byte_mutate(rng.choice(corpus if strategy.endswith('feedback') else initial),rng)
        else:raw=grammar_mutate(rng.choice(corpus if strategy.endswith('feedback') else initial),rng)
        a,e,why,arcs=measure(raw);new=arcs-features;features |= arcs
        assert candidate(raw,planted=False)==e
        if new and strategy.endswith('feedback') and raw not in corpus:corpus.append(raw)
        if why!='parse':counts['parsed']+=1
        if a:counts['accepted']+=1
        if a!=e:
            assert a and not e and why in ('duplicate-id','quota-total')
            faults[why]+=1
            if not new:counts['semantic_failures_without_novel_arc']+=1
            if why not in first:first[why]={'execution':i+1,'original':json.loads(raw),'had_new_arc':bool(new),'shrunk':shrink(raw,why)}
    return {'strategy':strategy,'seed':seed,'budget':budget,'actual_target_line_arcs':len(features),
            'feedback_corpus_size':len(corpus),'parsed':counts['parsed'],'accepted':counts['accepted'],
            'faults':dict(faults),'no_novel_arc_faults':counts['semantic_failures_without_novel_arc'],'first_witnesses':first}

if __name__=='__main__':
    strategies=['random_ascii','byte_static','byte_feedback','grammar_static','grammar_feedback','grammar_risk_seed_feedback']
    rows=[run(s,seed) for s in strategies for seed in range(6)]
    totals={}
    for s in strategies:
        rs=[r for r in rows if r['strategy']==s]
        totals[s]={'executions':sum(r['budget'] for r in rs),'parsed':sum(r['parsed'] for r in rs),
                   'arc_range':[min(r['actual_target_line_arcs'] for r in rs),max(r['actual_target_line_arcs'] for r in rs)],
                   'runs_detecting_duplicate':sum('duplicate-id' in r['faults'] for r in rs),'runs_detecting_quota':sum('quota-total' in r['faults'] for r in rs),
                   'semantic_failures_without_novel_arc':sum(r['no_novel_arc_faults'] for r in rs),
                   'faults_total':dict(sum((Counter(r['faults']) for r in rs),Counter()))}
    print(json.dumps({'python':platform.python_version(),'scope':'original bounded JSON fixture, actual CPython line arcs only, not native libFuzzer or general parser security','risk_seed':RISK_SEED,'corrected_candidate_agrees_every_execution':True,'totals':totals,'runs':rows},ensure_ascii=False,indent=2))
