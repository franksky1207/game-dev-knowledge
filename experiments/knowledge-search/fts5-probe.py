#!/usr/bin/env python3
"""Compare derived FTS5 index vs current lexical candidate search. No dependencies."""
import importlib.util, json, sqlite3, statistics, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('search', ROOT/'tools/search-knowledge.py')
s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
REF='3993eca837d2fe41870b04450b3f38b9ee6d77ca'
pairs=s.corpus(ROOT,REF)
sections=[c for p,t in pairs for c in s.chunks(p,t)]
qs=json.loads((Path(__file__).parent/'holdout74.json').read_text())
# Reuse prior independent annotations. Corpus changed; negatives may no longer be absent.
def timed(fn):
    t=time.perf_counter(); v=fn(); return v,round((time.perf_counter()-t)*1000,3)
def text_tokens(v): return ' '.join(s.tokens(v))
def fresh(db):
    db.execute("CREATE VIRTUAL TABLE search USING fts5(path UNINDEXED, line UNINDEXED, heading, body)")
    db.executemany("INSERT INTO search VALUES(?,?,?,?)",[(c['path'],c['line'],text_tokens(c['heading']),text_tokens(s.body_clean(c['text']))) for c in sections])
    db.commit()
def query(db,q):
    terms=sorted(set(s.tokens(q)))
    # Quote literal pre-tokenized terms so query syntax is not user supplied.
    expr=' OR '.join('"'+v.replace('"','""')+'"' for v in terms)
    if not expr:return []
    rows=db.execute("SELECT path,line,bm25(search,0,0,3,1) AS score FROM search WHERE search MATCH ? ORDER BY score,path,CAST(line AS INTEGER)",(expr,))
    seen=set(); result=[]
    for p,l,score in rows:
        if p not in seen: result.append(p); seen.add(p)
        if len(result)==5:break
    return result
def evaluate(rank):
    rows=[]
    for q in qs:
        result,ms=timed(lambda:rank(q['query']))
        rel=set(q['relevant'])
        rr=next((1/(i+1) for i,p in enumerate(result) if p in rel),0)
        rows.append(dict(query=q['query'],results=result,relevant=sorted(rel),rr=rr,ms=ms))
    positive=[r for r in rows if r['relevant']]
    return dict(top1=sum(r['rr']==1 for r in positive),hit3=sum(r['rr']>=1/3 for r in positive),mrr=round(statistics.mean(r['rr'] for r in positive),4),median_ms=statistics.median(r['ms'] for r in rows),rows=rows)
base,build_ms=timed(lambda:s.BM25(sections,title_weight=3))
with tempfile.TemporaryDirectory() as td:
    path=Path(td)/'derived.sqlite'
    db=sqlite3.connect(path)
    _,fts_build_ms=timed(lambda:fresh(db))
    db.execute("INSERT INTO search(search) VALUES('integrity-check')");db.commit();db.close()
    bytes_=path.stat().st_size
    db,open_ms=timed(lambda:sqlite3.connect(f'file:{path}?mode=ro',uri=True))
    a=evaluate(lambda q:[d['path'] for _,d in base.rank(q)])
    b=evaluate(lambda q:query(db,q)); db.close()
# Demonstrate actual external-content drift, separate from above self-contained index.
d=sqlite3.connect(':memory:')
d.executescript("CREATE TABLE content(id INTEGER PRIMARY KEY, txt TEXT); INSERT INTO content VALUES(1,'alpha'); CREATE VIRTUAL TABLE idx USING fts5(txt,content='content',content_rowid='id');")
def count(q):return d.execute(q).fetchone()[0]
fault={'plain_select':count('SELECT count(*) FROM idx'),'match_before_rebuild':count("SELECT count(*) FROM idx WHERE idx MATCH 'alpha'")}
try:
    d.execute("INSERT INTO idx(idx,rank) VALUES('integrity-check',1)");fault['external_integrity_detected']=False
except sqlite3.DatabaseError as exc: fault['external_integrity_detected']=True;fault['error']=str(exc)
d.execute("INSERT INTO idx(idx) VALUES('rebuild')")
fault['match_after_rebuild']=count("SELECT count(*) FROM idx WHERE idx MATCH 'alpha'")
d.execute("INSERT INTO idx(idx,rank) VALUES('integrity-check',1)")
assert fault['plain_select']==1 and fault['match_before_rebuild']==0 and fault['external_integrity_detected'] and fault['match_after_rebuild']==1
print(json.dumps(dict(ref=REF,sqlite=sqlite3.sqlite_version,documents=len(pairs),sections=len(sections),python_build_ms=build_ms,fts_build_ms=fts_build_ms,fts_open_ms=open_ms,fts_bytes=bytes_,python=a,fts5=b,external_content_fault=fault),ensure_ascii=False,indent=2))
