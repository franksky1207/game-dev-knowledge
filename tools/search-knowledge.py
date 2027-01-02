#!/usr/bin/env python3
"""Dependency-free exploratory lexical search (not a semantic answer engine)."""
import argparse, collections, hashlib, json, math, re, subprocess, unicodedata
from pathlib import Path

CJK = r"\u3400-\u9fff\uf900-\ufaff\U00020000-\U0003134f"
RUNS = re.compile(rf"[{CJK}]+|[a-z0-9]+", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
LINK = re.compile(r"\[([^\]\n]+)\]\([^\n]*?\)")
URL = re.compile(r"https?://[^\s<>]+")

def norm(s):
    return unicodedata.normalize("NFKC", s).casefold()

def body_clean(s):
    return URL.sub(" ", LINK.sub(r"\1", s))

def tokens(s, chinese=2):
    for m in RUNS.finditer(norm(s)):
        v=m.group()
        if v.isascii():
            yield v
        elif len(v)<chinese:
            yield v
        else:
            for i in range(len(v)-chinese+1):
                yield v[i:i+chinese]

def git(repo, *args):
    return subprocess.check_output(["git","-C",str(repo),*args], text=True)

def corpus(repo, ref=None):
    if ref:
        ref=git(repo,"rev-parse","--verify","--end-of-options",ref+"^{commit}").strip()
        files=git(repo,"ls-tree","-r","--name-only","-z",ref,"--","knowledge").split("\0")
        pairs=((f,git(repo,"show",f"{ref}:{f}")) for f in files if f.endswith(".md") and Path(f).name!="README.md")
    else:
        pairs=((p.relative_to(repo).as_posix(),p.read_text(encoding="utf-8")) for p in sorted((repo/"knowledge").rglob("*.md")) if p.name!="README.md" and not p.is_symlink())
    return [(p.removeprefix("knowledge/").removesuffix(".md"),v) for p,v in pairs]

def chunks(p, source):
    headings=[]; pieces=[]; first=1; buf=[]; fence=None
    def flush():
        if buf and "".join(buf).strip():
            pieces.append(dict(path=p,heading=" / ".join(x[1] for x in headings),line=first,text="\n".join(buf)))
    for i,line in enumerate(source.splitlines(),1):
        f=re.match(r"^\s{0,3}(`{3,}|~{3,})",line)
        if f:
            if fence is None: fence=f.group(1)
            elif f.group(1)[0]==fence[0] and len(f.group(1))>=len(fence): fence=None
            buf.append(line); continue
        m=HEADING.match(line) if fence is None else None
        if m:
            flush(); buf=[]; depth=len(m[1]); headings=[x for x in headings if x[0]<depth]; headings.append((depth,m[2])); first=i
        else: buf.append(line)
    flush()
    return pieces

def full_docs(pairs):
    return [dict(path=p,heading=s.splitlines()[0].lstrip("# "),line=1,text=s) for p,s in pairs]

class BM25:
    def __init__(self, items, title_weight=1, chinese=2):
        self.items=items; self.chinese=chinese; self.terms=[]; self.length=[]; self.df=collections.Counter()
        for d in items:
            body=list(tokens(body_clean(d["text"]), chinese)); title=list(tokens(d["heading"], chinese))
            counts=collections.Counter(body); counts.update({t:c*title_weight for t,c in collections.Counter(title).items()})
            self.terms.append(counts); self.df.update(counts.keys()); self.length.append(sum(counts.values()))
        self.avg=sum(self.length)/max(1,len(items))
    def rank(self, query, limit=5):
        q=set(tokens(query,self.chinese)); n=len(self.items); scores=[]
        for i,counts in enumerate(self.terms):
            denom=1.2*(.25+.75*self.length[i]/max(1,self.avg))
            s=sum(math.log(1+(n-self.df[t]+.5)/(self.df[t]+.5))*2.2*counts[t]/(counts[t]+denom) for t in q if counts[t])
            if s>0:
                scores.append((s,self.items[i]))
        return unique(sorted(scores,key=lambda x:(-x[0],x[1]["path"],x[1]["line"])),limit)

def unique(ranked, limit):
    seen=set(); out=[]
    for score,d in ranked:
        if d["path"] not in seen:
            out.append((score,d)); seen.add(d["path"])
        if len(out)>=limit: break
    return out

def exact(docs, query, limit=5):
    # literal whitespace-separated phrases; OR of terms, ranked by distinct phrase coverage.
    qs=list(dict.fromkeys(norm(query).split()))
    hits=[]
    for d in docs:
        hay=norm(body_clean(d["text"]))
        s=sum(t in hay for t in qs)
        if s: hits.append((s,d))
    return sorted(hits,key=lambda x:(-x[0],x[1]["path"]))[:limit]

def evaluate(pairs, queries):
    docs=full_docs(pairs); sect=[c for p,s in pairs for c in chunks(p,s)]
    variants={
        "literal_file":lambda q:exact(docs,q),
        "bigram_file":BM25(docs).rank,
        "bigram_section":BM25(sect).rank,
        "bigram_section_title3":BM25(sect,title_weight=3).rank,
        "trigram_section_title3":BM25(sect,title_weight=3,chinese=3).rank,
    }
    results={}
    for name,rank in variants.items():
        rows=[]
        for case in queries:
            matches=rank(case["query"]); targets=set(case["relevant"])
            paths=[d["path"] for _,d in matches]
            rr=next((1/(i+1) for i,p in enumerate(paths) if p in targets),0)
            rows.append(dict(query=case["query"],kind=case["kind"],relevant=sorted(targets),results=paths,first_section=matches[0][1]["line"] if matches else None,rank1_score=round(matches[0][0],4) if matches else None,rr=rr,recall5=len(set(paths)&targets)/len(targets) if targets else None))
        pos=[x for x in rows if x["relevant"]]; neg=[x for x in rows if not x["relevant"]]
        results[name]=dict(top1=sum(x["rr"]==1 for x in pos),hit3=sum(x["rr"]>=1/3 for x in pos),mrr=round(sum(x["rr"] for x in pos)/len(pos),4),recall5=round(sum(x["recall5"] for x in pos)/len(pos),4),neg_returned=sum(bool(x["results"]) for x in neg),rows=rows)
    return dict(files=len(docs),sections=len(sect),positive_queries=sum(bool(q["relevant"]) for q in queries),negative_queries=sum(not q["relevant"] for q in queries),variants=results)

def evidence_excerpt(source, matched_line, query, max_lines):
    """Return an exact source line window, not generated or normalized prose."""
    lines=source.splitlines()
    start=max(0, min(len(lines)-1, matched_line-1))
    if not lines: return 0,0,[]
    # Use the same fence-aware section boundaries as retrieval.
    stop=next((c["line"]-1 for c in chunks("source",source) if c["line"]>matched_line),len(lines))
    qt=set(tokens(query))
    # Focus on lexical overlap. This scores raw lines, not answerability.
    best=max(range(start,stop),key=lambda i:(len(qt & set(tokens(body_clean(lines[i])))), -i))
    first=max(start,min(best-max_lines//2,stop-max_lines))
    last=min(stop,first+max_lines)
    return first+1,last,lines[first:last]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("query",nargs="?"); ap.add_argument("--repo",type=Path,default=Path.cwd()); ap.add_argument("--ref"); ap.add_argument("--evaluate",type=Path); ap.add_argument("--limit",type=int,default=5); ap.add_argument("--evidence-lines",type=int,default=0,help="Show exact bounded source line windows for candidates (not a generated answer).")
    a=ap.parse_args()
    if not 1<=a.limit<=50: ap.error("limit must be 1..50")
    if not 0<=a.evidence_lines<=20: ap.error("evidence-lines must be 0..20")
    pairs=corpus(a.repo,a.ref)
    if a.evaluate:
        print(json.dumps(evaluate(pairs,json.loads(a.evaluate.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2))
    elif a.query:
        sources=dict(pairs)
        for score,d in BM25([c for p,s in pairs for c in chunks(p,s)],title_weight=3).rank(a.query,a.limit):
            qt=set(tokens(a.query)); dt=set(tokens(body_clean(d["text"])+ " " + d["heading"]))
            coverage=len(qt&dt)/max(1,len(qt))
            print(f"{score:6.3f} overlap={coverage:.0%} knowledge/{d['path']}.md:{d['line']} {d['heading']}")
            if a.evidence_lines:
                source=sources[d['path']]
                lo,hi,excerpt=evidence_excerpt(source,d['line'],a.query,a.evidence_lines)
                # This is a decoded UTF-8 text fingerprint; not a git blob SHA.
                digest=hashlib.sha256(source.encode("utf-8")).hexdigest()
                print(f"  exact source window {lo}–{hi} / text SHA256 {digest}")
                for i,line in enumerate(excerpt,lo):print(f"  {i:5d} | {line}")
        print("Lexical candidates only; verify cited sections and source evidence. A match does not establish an answer.")
    else: ap.error("supply a query or --evaluate")
if __name__=="__main__": main()
