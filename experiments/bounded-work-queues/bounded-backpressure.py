#!/usr/bin/env python3
"""Real asyncio queues plus exact toy service-tick scheduling. No external services."""
import asyncio
import asyncio.queues
from collections import deque
import hashlib
import json
from pathlib import Path
import platform

N=20; SIZE=65536; CAP=4

async def queue_case(eager):
    q=asyncio.Queue(maxsize=CAP); built={}; admitted=[]; done=[]; first_block=asyncio.Event()
    start_consumption=asyncio.Event(); finish_item=asyncio.Event(); consumer_active=asyncio.Event()
    active=[]
    def allocate(i):
        chunk=bytearray(SIZE);built[i]=chunk
        if len(built)==(N if eager else CAP+1):first_block.set()
        return chunk
    async def put(i):
        chunk=allocate(i);await q.put((i,chunk));admitted.append(i)
    async def sequence():
        for i in range(N):await put(i)
    async def consumer():
        await start_consumption.wait()
        for _ in range(N):
            i,chunk=await q.get();active.append(i);consumer_active.set()
            await finish_item.wait();assert len(chunk)==SIZE
            done.append(i);active.remove(i);del built[i];q.task_done()
    wt=asyncio.create_task(consumer())
    producers=[asyncio.create_task(put(i)) for i in range(N)] if eager else [asyncio.create_task(sequence())]
    await first_block.wait()
    def snapshot():
        return {'queue_size':q.qsize(),'allocated_payload_count':len(built),'allocated_payload_bytes':len(built)*SIZE,
                'already_admitted':len(admitted),'active_workers':len(active),'completed':len(done),
                'producer_tasks_not_done':sum(not x.done() for x in producers)}
    stalled=snapshot()
    assert stalled['queue_size']==CAP and stalled['allocated_payload_count']==(N if eager else CAP+1)
    start_consumption.set();await consumer_active.wait();await asyncio.sleep(0)
    one_inflight=snapshot()
    assert one_inflight['queue_size']==CAP and one_inflight['allocated_payload_count']==(N if eager else CAP+2)
    finish_item.set();await asyncio.gather(*producers);await q.join();await wt
    assert len(done)==N and not built
    return {'eager':eager,'stalled':stalled,'one_inflight':one_inflight,'drained':snapshot()}

async def join_case():
    q=asyncio.Queue(1);await q.put('job');item=await q.get();assert item=='job'
    task=asyncio.create_task(q.join());await asyncio.sleep(0)
    before={'queue_size':q.qsize(),'join_done':task.done()}
    q.task_done();await task
    assert before=={'queue_size':0,'join_done':False}
    return {'after_get_before_complete':before,'after_acknowledgment':{'queue_size':q.qsize(),'join_done':task.done()}}

# One server, exact integer service units, no overhead. Slices model tasks that legally yield at boundaries.
def arrivals(kind):
    if kind=='sustained_overload':
        # High arrivals alone saturate service rate for 64 ticks; 4 long jobs are also waiting.
        high=[(t,'H',f'H{t}',1) for t in range(64)]
        low=[(0,'L',f'L{i}',8) for i in range(4)]
    else:
        # Bursty high arrivals with idle gaps; total work less than 64 ticks.
        high=[(t,'H',f'H{t}',1) for t in range(64) if t%16<8]
        low=[(t,'L',f'L{i}',6) for i,t in enumerate([0,16,32,48])]
    return sorted(high+low,key=lambda row:(row[0],row[1],row[2]))

def pct(values,p):
    if not values:return None
    values=sorted(values);return values[(len(values)*p+99)//100-1]

def schedule(kind,policy,horizon=64):
    specs=arrivals(kind);jobs={r[2]:{'arrival':r[0],'kind':r[1],'id':r[2],'cost':r[3],
                                       'remaining':r[3],'first':None,'completed':None} for r in specs}
    by_time={}
    for j in jobs.values():by_time.setdefault(j['arrival'],[]).append(j)
    queues={'H':deque(),'L':deque()};active=None;turn=0;work={'H':0,'L':0};idle=0
    service=[]
    for t in range(horizon):
        for j in by_time.get(t,[]):queues[j['kind']].append(j)
        if active is None:
            ready=[k for k,q in queues.items() if q]
            if not ready:idle+=1;service.append('.');continue
            if policy=='strict_priority':group='H' if queues['H'] else 'L'
            elif policy=='fifo':group=min(ready,key=lambda k:(queues[k][0]['arrival'],queues[k][0]['id']))
            elif policy=='count_round_robin':
                group=('H','L')[turn%2];turn+=1
                if not queues[group]:group=ready[0]
            elif policy=='weighted_cooperative_3H1L':
                group=('H','H','H','L')[turn%4];turn+=1
                if not queues[group]:group=ready[0]
            else:raise AssertionError(policy)
            active=queues[group].popleft()
        if active['first'] is None:active['first']=t
        active['remaining']-=1;work[active['kind']]+=1;service.append(active['kind'])
        if active['remaining']==0:
            active['completed']=t+1;active=None
        elif policy=='weighted_cooperative_3H1L':
            queues[active['kind']].appendleft(active);active=None
    # Report unfinished backlog and age, not just censored latency among completed jobs.
    summary={}
    for group in ['H','L']:
        selected=[j for j in jobs.values() if j['kind']==group]
        completed=[j for j in selected if j['completed'] is not None]
        unfinished=[j for j in selected if j['completed'] is None]
        latency=[j['completed']-j['arrival'] for j in completed]
        summary[group]={'offered_jobs':len(selected),'offered_work':sum(j['cost'] for j in selected),
                        'completed':len(completed),'started':sum(j['first'] is not None for j in selected),
                        'work_done':work[group],'unfinished':len(unfinished),'oldest_unfinished_age':max((horizon-j['arrival'] for j in unfinished), default=None),
                        'unfinished_work':sum(j['remaining'] for j in unfinished),
                        'completed_latency_p95':pct(latency,95),'completed_latency_max':max(latency,default=None),
                        'max_started_wait':max((j['first']-j['arrival'] for j in selected if j['first'] is not None),default=None)}
        assert summary[group]['offered_work']==work[group]+summary[group]['unfinished_work']
    assert sum(work.values())+idle==horizon
    return {'horizon':horizon,'by_class':summary,'service_sequence':''.join(service),'idle':idle}

async def main():
    source_hash=hashlib.sha256(Path(asyncio.queues.__file__).read_bytes()).hexdigest()
    policies=['strict_priority','fifo','count_round_robin','weighted_cooperative_3H1L']
    comparisons={k:{p:schedule(k,p) for p in policies} for k in ['sustained_overload','bursty_underload']}
    a=comparisons['sustained_overload'];assert a['strict_priority']['by_class']['L']['started']==0
    assert a['weighted_cooperative_3H1L']['by_class']['L']['work_done']==16
    b=comparisons['bursty_underload'];assert all(not m['by_class']['H']['unfinished'] and not m['by_class']['L']['unfinished'] for m in b.values())
    out={'runtime':platform.python_version(),'asyncio_queue_source_sha256':source_hash,
         'queue_awaited_producer':await queue_case(False),'queue_eager_producer':await queue_case(True),'queue_join':await join_case(),
         'model_assumptions':'integer ticks 1 service unit per tick, no context overhead; no admission control in finite model; cooperative variant yields only at legal one-unit boundaries',
         'scheduler':comparisons}
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':asyncio.run(main())
