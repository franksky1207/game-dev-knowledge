#!/usr/bin/env python3
"""Synthetic independent work IDs; not a cryptographic RNG or gameplay draw."""
import numpy as np, json, hashlib
from numpy.random import SeedSequence, Generator, PCG64
master=90210
names=['diagram:A','text:B','layout:C','test:D']
def sample(r):return [int(x) for x in r.integers(0,10000,size=5)]
def sequential(order):
    r=Generator(PCG64(master))
    return {n:sample(r) for n in order}
def positional(order):
    children=SeedSequence(master).spawn(len(order))
    return {n:sample(Generator(PCG64(seq))) for n,seq in zip(order,children)}
def named(order):
    # Stable versioned ID mapping within this synthetic project. Digest does not establish
    # mathematical independence or cryptographic security; SeedSequence handles entropy mixing.
    out={}
    for n in order:
        data=json.dumps(['task-stream-v1',n],ensure_ascii=False,separators=(',',':')).encode()
        words=[int.from_bytes(hashlib.sha256(data).digest()[i:i+4],'big') for i in range(0,32,4)]
        out[n]=sample(Generator(PCG64(SeedSequence([master,*words]))))
    return out
changed=['new:preview',*reversed(names)]
def match(fn):
    a,b=fn(names),fn(changed)
    return dict(matching=sum(a[k]==b[k] for k in names),before=a,after=b)
# explicit checkpoint state restores continuation, whereas restarting seed replays start
r=Generator(PCG64(master)); first=sample(r);state=json.loads(json.dumps(r.bit_generator.state));nextv=sample(r)
q=Generator(PCG64());q.bit_generator.state=state
again=sample(q)
restart=sample(Generator(PCG64(master)))
out=dict(numpy=np.__version__,generator='PCG64',shared=match(sequential),positional=match(positional),named=match(named),checkpoint=dict(first=first,next=nextv,restored=again,restart=restart))
assert out['named']['matching']==4 and out['shared']['matching']<4 and out['positional']['matching']<4 and again==nextv and restart==first and restart!=nextv
print(json.dumps(out,ensure_ascii=False,indent=2))
