#!/usr/bin/env python3
"""Original deterministic stream-time fixture; no external runner."""
import copy,json
WINDOW=10; LATE=5
def new():
 return {'source_wm':{'A':-1000,'B':-1000},'idle':[],'global_wm':-1000,'seen':{},'windows':{},'emits':[],'late':[],'conflicts':[]}
def emit(s,key,kind):
 w=s['windows'][key];w['rev']+=1
 s['emits'].append({'window':key,'rev':w['rev'],'sum':w['sum'],'kind':kind})
def advance(s):
 active=[wm for source,wm in s['source_wm'].items() if source not in s['idle']]
 if not active:return
 s['global_wm']=max(s['global_wm'],min(active))
 for key in sorted(s['windows'],key=int):
  w=s['windows'][key];end=int(key)+WINDOW
  if not w['final'] and s['global_wm']>=end:
   if w['rev']==0:emit(s,key,'on-time')
   if s['global_wm']>=end+LATE:emit(s,key,'final');w['final']=True
def step(s,op):
 kind=op[0]
 if kind=='watermark':
  _,arrival,source,ts=op
  assert ts>=s['source_wm'][source]
  s['source_wm'][source]=ts;advance(s);return
 if kind=='idle':
  _,arrival,source=op
  if source not in s['idle']:s['idle'].append(source)
  advance(s);return
 _,arrival,source,id,ts,value=op
 event=[source,ts,value]
 if id in s['seen']:
  if s['seen'][id]!=event:s['conflicts'].append(id)
  return
 s['seen'][id]=event
 if source in s['idle']:s['idle'].remove(source);advance(s)
 key=str(ts//WINDOW*WINDOW);end=int(key)+WINDOW
 if s['global_wm']>=end+LATE:
  s['late'].append(id);return
 w=s['windows'].setdefault(key,{'sum':0,'rev':0,'final':False})
 assert not w['final']
 w['sum']+=value
 if s['global_wm']>=end:emit(s,key,'late-correction' if w['rev'] else 'late-first')
def run(ops,start=None):
 s=new() if start is None else copy.deepcopy(start)
 for op in ops:step(s,op)
 return s
OPS=[
 ('event',1,'A','a1',2,4),
 ('event',2,'B','b1',5,5),
 ('watermark',3,'A',12),
 ('watermark',4,'B',9),
 ('watermark',5,'B',10), # window first emit 9
 ('event',20,'B','late1',8,3), # correction to 12
 ('event',21,'A','a1',2,4), # exact duplicate
 ('event',22,'A','boundary',10,7), # belongs window 10-20
 ('watermark',23,'A',15),
 ('watermark',24,'B',15), # final 12
 ('event',25,'B','late2',9,2), # side output
 ('event',26,'A','a1',2,999), # ID conflict
 ('watermark',27,'A',25),
 ('watermark',28,'B',25)]
full=run(OPS)
assert full['windows']['0']['sum']==12 and full['late']==['late2'] and full['conflicts']==['a1']
assert full['windows']['10']['sum']==7
snapshot=json.loads(json.dumps(run(OPS[:5])))
restored=run(OPS[5:],snapshot)
assert restored==full
broken=copy.deepcopy(snapshot);broken['seen']={}
missing_dedup=run(OPS[5:],broken)
assert missing_dedup['windows']['0']['sum']==16
unique={}
for op in OPS:
 if op[0]=='event':unique.setdefault(op[3],op)
def sums(mode):
 ans={}
 for op in unique.values():
  time=op[4] if mode=='event' else op[1]
  key=str(time//WINDOW*WINDOW);ans[key]=ans.get(key,0)+op[5]
 return ans
event_offline=sums('event')
processing=sums('processing')
assert event_offline['0']==14 and processing['0']==9
# Sink receives cumulative revisions in reverse order and duplicate. Upsert only newer rev per key.
def upsert(panes):
 out={}
 for p in panes:
  key=p['window']
  if key in out and out[key]['rev']==p['rev']:
   if out[key]!=p:raise ValueError('same revision conflict')
  elif key not in out or out[key]['rev']<p['rev']:out[key]=p
 return out
panes=full['emits']
sink=upsert(list(reversed(panes))+panes)
assert sink['0']['sum']==12 and sink['10']['sum']==7
blind_sum=sum(p['sum'] for p in panes if p['window']=='0')
assert blind_sum==33
idle_ops=[('event',1,'A','a',1,1),('watermark',2,'A',30),('watermark',3,'B',9)]
held=run(idle_ops)
with_idle=run([('idle',4,'B'),('event',5,'B','old',7,10)],held)
without_idle=run([('event',5,'B','old',7,10)],held)
assert held['global_wm']==9 and with_idle['global_wm']==30 and with_idle['late']==['old'] and without_idle['windows']['0']['sum']==11
print(json.dumps({'policy':{'window':WINDOW,'allowed_lateness':LATE,'boundary':'[start,end), cleanup wm>=end+LATE'},
 'ops':OPS,'final_online':full,'full_event_time_no_late_cut':event_offline,'processing_time_by_arrival':processing,
 'snapshot_replay_equal':restored==full,'snapshot_missing_dedup_window0_total':missing_dedup['windows']['0']['sum'],
 'sink_upsert':sink,'blind_sum_of_cumulative_window0':blind_sum,
 'idle_example':{'stalled_global':held['global_wm'],'idle_then_return':with_idle,'no_idle_late_arrival':without_idle}},indent=2))
