#!/usr/bin/env python3
"""Small exact history witnesses, synthetic logical intervals; no external DB or checker."""
from itertools import combinations, permutations
from dataclasses import dataclass, asdict
import json
import platform
import sqlite3
import tempfile
from pathlib import Path

@dataclass(frozen=True)
class Op:
    id: str
    call: int
    ret: int|None
    kind: str
    arg: object=None
    observed: object=None

def register(state,op):
    if op.kind=='write':return op.arg,'ok'
    if op.kind=='read_snapshot':return state,(state,state)
    assert op.kind=='read';return state,state

def wallet(state,op):
    if op.kind=='debit':return (state-op.arg,'ok') if state>=op.arg else (state,'reject')
    assert op.kind=='read';return state,state

def accounts(state,op):
    if op.kind=='transfer':
        a,b=state;return (a-op.arg,b+op.arg),'ok'
    assert op.kind=='snapshot';return state,state

def key_a(state,op):
    if op.kind=='part':return state-op.arg,'ok'
    assert op.kind=='read';return state,state

def key_b(state,op):
    if op.kind=='part':return state+op.arg,'ok'
    assert op.kind=='read';return state,state

def check(history,step,initial,real_time=True):
    # Enumerate all legal completions of pending invocations, and all sequential orderings.
    # Pending may be dropped or given the output implied by the sequential model; no assertion of real commit.
    assert len({o.id for o in history})==len(history)
    assert all(o.ret is None or o.call<o.ret for o in history)
    complete=[o for o in history if o.ret is not None]; pending=[o for o in history if o.ret is None]
    total=0; real_time_candidates=0; witnesses=[]; included=set();states=set()
    for count in range(len(pending)+1):
        for subset in combinations(pending,count):
            chosen=complete+list(subset)
            for order in permutations(chosen):
                total+=1;position={o.id:i for i,o in enumerate(order)}
                if real_time and any(a.ret is not None and a.ret<b.call and position[a.id]>position[b.id]
                                     for a in order for b in order):continue
                real_time_candidates+=1
                state=initial; outputs=[]
                for op in order:
                    state,ans=step(state,op)
                    if op.ret is not None and ans!=op.observed:break
                    outputs.append({'id':op.id,'response':ans,'pending':op.ret is None})
                else:
                    w={'order':[o.id for o in order],'responses':outputs,'final_model_state':state,
                       'included_pending':sorted(o.id for o in subset)}
                    witnesses.append(w);included.add(tuple(w['included_pending']));states.add(json.dumps(state,sort_keys=True))
    return {'compatible':bool(witnesses),'candidate_permutations':total,'real_time_candidates':real_time_candidates,
            'witness_count':len(witnesses),'sample_witnesses':witnesses[:5],
            'possible_pending_inclusions':[list(i) for i in sorted(included)],
            'possible_model_end_states':[json.loads(x) for x in sorted(states)]}

def synth_cases():
    return {
        'legal_overlap_register':(register,0,[Op('W1',0,5,'write',1,'ok'),Op('W2',1,4,'write',2,'ok'),
            Op('R',2,3,'read',None,2),Op('Final',6,7,'read',None,1)],1),
        'stale_read_but_final_state_matches':(register,0,[Op('W1',0,1,'write',1,'ok'),Op('Stale',2,3,'read',None,0),
            Op('W2',4,5,'write',2,'ok'),Op('Final',6,7,'read',None,2)],2),
        'double_success_but_final_balance_looks_legal':(wallet,100,[Op('A',0,3,'debit',60,'ok'),
            Op('B',1,4,'debit',60,'ok'),Op('Final',5,6,'read',None,40)],40),
        'one_success_one_rejected':(wallet,100,[Op('A',0,3,'debit',60,'ok'),
            Op('B',1,4,'debit',60,'reject'),Op('Final',5,6,'read',None,40)],40),
        'pending_with_read_after_effect':(wallet,100,[Op('UnknownDebit',0,None,'debit',60),Op('Read',1,2,'read',None,40)],40),
        'pending_with_read_before_effect_or_dropped':(wallet,100,[Op('UnknownDebit',0,None,'debit',60),Op('Read',1,2,'read',None,100)],100),
        'joint_atomic_transfer_illegal_snapshot':(accounts,(100,100),[Op('T',0,5,'transfer',10,'ok'),
            Op('S',1,2,'snapshot',None,(90,100)),Op('Final',6,7,'snapshot',None,(90,110))],(90,110)),
    }

def actual_snapshot_history():
    with tempfile.TemporaryDirectory() as d:
        path=str(Path(d)/'snapshot.sqlite')
        writer=sqlite3.connect(path,isolation_level=None);reader=None
        try:
            mode=writer.execute('PRAGMA journal_mode=WAL').fetchone()[0]
            assert mode=='wal'
            writer.execute('CREATE TABLE kv(v INTEGER)');writer.execute('INSERT INTO kv VALUES(0)')
            reader=sqlite3.connect(path,isolation_level=None)
            value=lambda conn:conn.execute('SELECT v FROM kv').fetchone()[0]
            # Logical monotonic event indices reflect these actual call boundaries.
            reader.execute('BEGIN DEFERRED') # snapshot transaction invoke at 0
            before=value(reader) # snapshot established by actual read
            writer.execute('BEGIN IMMEDIATE');writer.execute('UPDATE kv SET v=1');writer.execute('COMMIT') # 2..3
            after=value(reader) # 4..5, inside same snapshot
            try:reader.execute('UPDATE kv SET v=9')
            except sqlite3.OperationalError as e:upgrade=e.sqlite_errorname
            else:raise AssertionError('stale snapshot unexpectedly writes')
            reader.execute('ROLLBACK') # transaction observed full snapshot response at 6 (write attempt rejected)
            fresh=value(reader) # independent read 7..8
            assert (before,after,fresh)==(0,0,1) and upgrade=='SQLITE_BUSY_SNAPSHOT'
            # The actual read transaction was intentionally snapshot-scoped, not latest query semantics.
            correct=[Op('Snapshot',0,6,'read_snapshot',None,(before,after)),Op('Writer',2,3,'write',1,'ok'),Op('Fresh',7,8,'read',None,fresh)]
            wrong=[Op('FirstQuery',0,1,'read',None,before),Op('Writer',2,3,'write',1,'ok'),
                   Op('SecondQueryAsStandalone',4,5,'read',None,after),Op('Fresh',7,8,'read',None,fresh)]
            c=check(correct,register,0);w=check(wrong,register,0)
            assert c['compatible'] and not w['compatible']
            # BEGIN DEFERRED alone does not establish read snapshot; compare actual lazy start.
            reader.execute('BEGIN DEFERRED')
            writer.execute('BEGIN IMMEDIATE');writer.execute('UPDATE kv SET v=2');writer.execute('COMMIT')
            deferred_read=value(reader);reader.execute('COMMIT');assert deferred_read==2
            return {'sqlite':sqlite3.sqlite_version,'mode':mode,'snapshot_read_before_writer':before,
                    'same_snapshot_after_writer_commit':after,'stale_snapshot_upgrade_error':upgrade,
                    'fresh_read_after_snapshot_end':fresh,'deferred_begin_without_prior_read_after_write':deferred_read,
                    'transaction_model':c,'wrong_standalone_query_model':w,
                    'case_limit':'actual overlapping transactions in two local connections, logical ordered driver events; rejected upgrade recorded separately, no crash/concurrent CPU scheduling'}
        finally:
            if reader is not None:reader.close()
            writer.close()

def main():
    cases={}
    for name,(step,initial,history,expected_final) in synth_cases().items():
        r=check(history,step,initial);without_real=check(history,step,initial,False)
        last_observed=history[-1].observed
        cases[name]={'history':[asdict(o) for o in history],'initial_state':initial,
                     'looks_correct_last_observation':last_observed==expected_final,'linearizable':r,
                     'ignoring_real_time_compatible':without_real['compatible']}
    assert cases['legal_overlap_register']['linearizable']['compatible']
    assert not cases['stale_read_but_final_state_matches']['linearizable']['compatible'] and cases['stale_read_but_final_state_matches']['ignoring_real_time_compatible']
    assert not cases['double_success_but_final_balance_looks_legal']['linearizable']['compatible']
    assert cases['one_success_one_rejected']['linearizable']['compatible']
    assert cases['pending_with_read_after_effect']['linearizable']['possible_pending_inclusions']==[['UnknownDebit']]
    assert cases['pending_with_read_before_effect_or_dropped']['linearizable']['possible_pending_inclusions']==[[],['UnknownDebit']]
    assert not cases['joint_atomic_transfer_illegal_snapshot']['linearizable']['compatible']
    # Deliberate invalid partition: split a logical atomic transfer/snapshot into independent keys,
    # allowing a different ordering in each partition, which cannot certify the joint object.
    a=check([Op('TA',0,5,'part',10,'ok'),Op('SA',1,2,'read',None,90),Op('FA',6,7,'read',None,90)],key_a,100)
    b=check([Op('TB',0,5,'part',10,'ok'),Op('SB',1,2,'read',None,100),Op('FB',6,7,'read',None,110)],key_b,100)
    assert a['compatible'] and b['compatible']
    print(json.dumps({'python':platform.python_version(),'scope':'synthetic bounded operation histories, exact sequential spec and known logical real-time edges; no implementation benchmark',
                     'cases':cases,'joint_operation_bad_partition':{'A':a,'B':b},'actual_sqlite_snapshot':actual_snapshot_history()},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
