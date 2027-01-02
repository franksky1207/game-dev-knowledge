#!/usr/bin/env python3
import importlib.util,json,statistics
from pathlib import Path
R=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('s',R/'tools/search-knowledge.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
REF='2cf64075af9dfe0c0d640f7edf5987043cf7b207'
pairs=s.corpus(R,REF);model=s.BM25([c for p,t in pairs for c in s.chunks(p,t)],title_weight=3)
# Illustrative glossary of common domain variants, not learned or calibrated.
groups=[
('清冊','清單','manifest'),('回滾','回退','版本倒退','rollback'),('索引','index'),('字元','字符','codepoint'),('切片','分塊','區塊','chunk'),('圖集','atlas'),('雜湊','hash'),('欄位','字段','field'),('錨點','anchor'),('斷線','失聯','offline'),
('碰撞','collision'),('內插','插值','interpolation'),('權限','授權','permission'),('交易','事務','transaction'),('音訊','音頻','audio'),('規格','契約','contract')
]
def expand(q):
    hit=[g for g in groups if any(s.norm(t) in s.norm(q) for t in g)]
    return q+' '+' '.join(dict.fromkeys(t for g in hit for t in g if s.norm(t) not in s.norm(q)))
files=('holdout.json','holdout74.json','holdout-jan3.json','holdout-jan3-later.json')
results=[]
for name in files:
    rows=[]
    for q in json.loads((R/'experiments/knowledge-search'/name).read_text()):
        rel=set(q['relevant']); base=[d['path'] for _,d in model.rank(q['query'])];expanded=expand(q['query']);alt=[d['path'] for _,d in model.rank(expanded)]
        def info(r):return dict(paths=r,rr=next((1/(i+1) for i,x in enumerate(r) if x in rel),0))
        rows.append(dict(query=q['query'],expanded=expanded,relevant=sorted(rel),baseline=info(base),expansion=info(alt)))
    pos=[x for x in rows if x['relevant']]
    results.append(dict(file=name,positive=len(pos),summary={m:dict(top1=sum(x[m]['rr']==1 for x in pos),hit3=sum(x[m]['rr']>=1/3 for x in pos),mrr=round(statistics.mean(x[m]['rr'] for x in pos),4)) for m in ('baseline','expansion')},rows=rows))
print(json.dumps(dict(ref=REF,documents=len(pairs),groups=groups,results=results),ensure_ascii=False,indent=2))
