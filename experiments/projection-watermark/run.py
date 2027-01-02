#!/usr/bin/env python3
"""Real SQLite projection frontiers for original contiguous application events."""
import hashlib,itertools,json,sqlite3,tempfile
from pathlib import Path
EVENTS=[(1,'a1','set','a'),(2,'a2','append','b'),(3,'a3','upper',''),(4,'a4','append','!')]
def connect(db):
 return sqlite3.connect(db,isolation_level=None)
def init(db):
 c=connect(db)
 c.executescript("CREATE TABLE events(seq INTEGER PRIMARY KEY,id TEXT UNIQUE,op TEXT,payload TEXT); CREATE TABLE proj(cursor INTEGER,body TEXT); INSERT INTO proj VALUES(0,'');")
 c.close()
def reduce(body,event,v=1):
 _,_,op,payload=event
 if op=='set':return payload
 if op=='upper':return body.upper()
 if op=='append':return body+(payload if v==1 else '['+payload+']')
 raise ValueError('unknown')
def state(db):
 c=connect(db);r=c.execute('SELECT cursor,body FROM proj').fetchone()
 count=c.execute('SELECT count(*) FROM events').fetchone()[0]
 c.close();return {'cursor':r[0],'body':r[1],'events':count}
def receive(db,event,mode='safe',split_fault=False):
 c=connect(db)
 try:
  c.execute('BEGIN IMMEDIATE')
  existing=c.execute('SELECT seq,id,op,payload FROM events WHERE seq=? OR id=?',(event[0],event[1])).fetchall()
  if existing and existing!=[event]:
   c.execute('ROLLBACK');return 'conflict'
  if not existing:c.execute('INSERT INTO events VALUES(?,?,?,?)',event)
  cursor,body=c.execute('SELECT cursor,body FROM proj').fetchone()
  if mode=='max-arrival':
   if event[0]>cursor:body=reduce(body,event);cursor=event[0]
  else:
   while True:
    item=c.execute('SELECT seq,id,op,payload FROM events WHERE seq=?',(cursor+1,)).fetchone()
    if not item:break
    body=reduce(body,item);cursor+=1
  if split_fault:
   c.execute('UPDATE proj SET body=?',(body,))
   c.execute('COMMIT')
   # simulates failure after derived body persisted but before checkpoint, not OS death
   return 'injected-cut'
  c.execute('UPDATE proj SET cursor=?,body=?',(cursor,body))
  c.execute('COMMIT')
  return 'ok'
 finally:c.close()
def prefix(version,events,initial=''):
 x=initial
 for e in events:x=reduce(x,e,version)
 return x
def digest(events):
 return hashlib.sha256(json.dumps(events,separators=(',',':')).encode()).hexdigest()
results=[]
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)
 for n,order in enumerate(itertools.permutations(EVENTS)):
  case={'order':[e[0] for e in order]}
  for mode in ('safe','max-arrival'):
   db=path/f'{n}-{mode}.db'; init(db);steps=[]
   for e in order:
    receive(db,e,mode);receive(db,e,mode) # same revision, exact duplicate
    steps.append(state(db)) # close/reopen between calls
   before=state(db)
   conflict=receive(db,(2,'a2','append','WRONG'),mode)
   assert conflict=='conflict' and state(db)==before
   case[mode]={'steps':steps,'final':before,'passed':before=={'cursor':4,'body':'AB!','events':4}}
  assert case['safe']['passed']
  results.append(case)
 gap=path/'gap.db';init(gap);receive(gap,EVENTS[2]);gap_state=state(gap)
 assert gap_state=={'cursor':0,'body':'','events':1}
 cut=path/'split.db';init(cut);receive(cut,EVENTS[0]);assert receive(cut,EVENTS[1],split_fault=True)=='injected-cut'
 before=state(cut);receive(cut,EVENTS[1]);after=state(cut)
 assert before=={'cursor':1,'body':'ab','events':2}
 assert after=={'cursor':2,'body':'abb','events':2}
snap={'cursor':2,'reducer_version':1,'prefix_digest':digest(EVENTS[:2]),'body':prefix(1,EVENTS[:2])}
full1=prefix(1,EVENTS);full2=prefix(2,EVENTS)
naive_mixed=prefix(2,EVENTS[2:],snap['body'])
assert full1=='AB!' and full2=='A[B][!]' and naive_mixed=='AB[!]'
# Genuine version mismatch should trigger rebuild, not corrupt trusted projection with latest reducer.
print(json.dumps({'sqlite':sqlite3.sqlite_version,'schedules':results,
 'final_correct':{m:sum(r[m]['passed'] for r in results) for m in ('safe','max-arrival')},
 'missing_prefix':gap_state,'split_projection_checkpoint':{'before_retry':before,'after_retry':after},
 'snapshot_version':{'snapshot_v1':snap,'full_v1':full1,'full_v2':full2,'unsafe_mixed':naive_mixed,'compatible':snap['reducer_version']==2}},indent=2))
