#!/usr/bin/env python3
"""Real subprocess termination at deterministic business commit barriers."""
import json, os, select, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
def conn(db, sync='FULL'):
    c=sqlite3.connect(db,isolation_level=None,timeout=2)
    c.execute('PRAGMA synchronous='+sync)
    c.execute('PRAGMA wal_autocheckpoint=0')
    return c
def setup(db,journal,sync):
    c=conn(db,sync)
    actual=c.execute('PRAGMA journal_mode='+journal).fetchone()[0]
    assert actual.lower()==journal.lower()
    c.executescript('CREATE TABLE account(balance INTEGER); INSERT INTO account VALUES(100); CREATE TABLE receipt(id TEXT PRIMARY KEY, amount INTEGER NOT NULL);')
    if journal=='WAL': c.execute('PRAGMA wal_checkpoint(TRUNCATE)')
    c.close()
def state(db):
    c=conn(db)
    s={'balance':c.execute('SELECT balance FROM account').fetchone()[0],
       'receipts':c.execute('SELECT id,amount FROM receipt ORDER BY id').fetchall(),
       'integrity':c.execute('PRAGMA integrity_check').fetchone()[0]}
    c.close();return s
def command(c,amount=20,split=False,hit=lambda x:None):
    c.execute('BEGIN IMMEDIATE')
    row=c.execute('SELECT amount FROM receipt WHERE id=?',('order',)).fetchone()
    if row:
        c.execute('COMMIT')
        return 'replayed' if row[0]==amount else 'mismatch'
    hit('begin')
    c.execute('UPDATE account SET balance=balance-?',(amount,))
    if split:
        c.execute('COMMIT'); c.execute('BEGIN IMMEDIATE')
    hit('debit')
    c.execute('INSERT INTO receipt VALUES(?,?)',('order',amount))
    hit('receipt')
    c.execute('COMMIT')
    hit('commit')
    return 'created'
def worker(db,sync,split,stage):
    c=conn(db,sync)
    def hit(at):
        if at==stage:
            print(at,flush=True)
            # Parent controls cut, no time-based race
            if sys.stdin.readline()!='continue\n': raise RuntimeError('barrier closed')
    result=command(c,split=split,hit=hit)
    print(result,flush=True)
    c.close()
def call(db,sync,split,stage):
    p=subprocess.Popen([sys.executable,__file__,'worker',str(db),sync,str(int(split)),stage],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        if not select.select([p.stdout],[],[],5)[0]:raise RuntimeError('barrier timeout')
        marker=p.stdout.readline().strip()
        if marker!=stage:raise RuntimeError(f'unexpected barrier {marker}')
    except BaseException:
        p.kill();p.communicate(timeout=5);raise
    return p
def chop(p):
    p.kill();p.communicate(timeout=5)
    assert p.returncode==-9
def resume(db,sync):
    c=conn(db,sync); result=command(c); same=command(c); mismatch=command(c,99); c.close()
    return [result,same,mismatch]
if len(sys.argv)>1:
    worker(sys.argv[2],sys.argv[3],bool(int(sys.argv[4])),sys.argv[5]);sys.exit()
rows=[]
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for journal,sync,split in [('WAL','FULL',False),('WAL','NORMAL',False),('DELETE','FULL',False),('WAL','FULL',True)]:
        for cut in ['begin','debit','receipt','commit']:
            db=root/f'{journal}-{sync}-{int(split)}-{cut}.db'; setup(db,journal,sync)
            p=call(db,sync,split,cut);chop(p)
            before=state(db); replay=resume(db,sync);after=state(db)
            rows.append({'journal':journal,'sync':sync,'split':split,'cut':cut,'exit':p.returncode,'after_kill':before,'replay':replay,'after_retry':after})
            if not split:
                assert before['balance']==(80 if cut=='commit' else 100)
                assert len(before['receipts'])==(1 if cut=='commit' else 0)
                assert after['balance']==80 and len(after['receipts'])==1
            assert replay[1:]==['replayed','mismatch']
            assert before['integrity']==after['integrity']=='ok'
    # backup while writer remains open and committed WAL frames are not checkpointed
    db=root/'live.db';setup(db,'WAL','FULL')
    p=call(db,'FULL',False,'commit')
    try:
        assert (root/'live.db-wal').stat().st_size>0
        shutil.copyfile(db,root/'naive.db')
        c=conn(db); backup=conn(root/'backup.db');c.backup(backup);backup.close();c.close()
        copy_result={'source_live':state(db),'naive_main_only':state(root/'naive.db'),'backup_api':state(root/'backup.db')}
        assert copy_result['source_live']['balance']==80
        assert copy_result['naive_main_only']['balance']==100
        assert copy_result['backup_api']==copy_result['source_live']
    finally:chop(p)
print(json.dumps({'sqlite':sqlite3.sqlite_version,'python':sys.version.split()[0],'cases':rows,'backup_live_wal':copy_result},indent=2))
