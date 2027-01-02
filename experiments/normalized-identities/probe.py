#!/usr/bin/env python3
"""Synthetic exact identity vs loose query keys. Not confusable detection."""
import json, sqlite3, unicodedata as u
cases=[
("canonical", "Café","Cafe\u0301"),
("full-width","A12","Ａ１２"),
("math-script","x","𝑥"),
("math-exponent","x²","x2"),
("circled","①","1"),
("ligature","ﬀ","ff"),
("roman","Ⅳ","IV"),
("case-fold","Straße","STRASSE"),
("different-script","a","а"),
("variation-selector","✈","✈️"),
]
fold=lambda s:u.normalize("NFKC",s).casefold()
db=sqlite3.connect(":memory:")
db.execute("CREATE TABLE exact(id TEXT PRIMARY KEY, raw TEXT NOT NULL, search_key TEXT NOT NULL)")
out=[]
for i,(name,x,y) in enumerate(cases):
    db.executemany("INSERT INTO exact VALUES(?,?,?)",[(f"{i}-{j}",v,fold(v)) for j,v in enumerate((x,y))])
    out.append(dict(case=name,source=[x,y],nfc_equal=u.normalize("NFC",x)==u.normalize("NFC",y),nfkc_casefold_equal=fold(x)==fold(y),source_distinct=x!=y,ids=db.execute("SELECT id FROM exact WHERE search_key=? AND id LIKE ? ORDER BY id",(fold(x),f"{i}-%")).fetchall()))
db.execute("CREATE TABLE wrong(key TEXT PRIMARY KEY, val TEXT)")
fault=[]
for name,x,y in cases:
    db.execute("DELETE FROM wrong")
    db.execute("INSERT OR REPLACE INTO wrong VALUES(?,?)",(fold(x),x))
    db.execute("INSERT OR REPLACE INTO wrong VALUES(?,?)",(fold(y),y))
    fault.append(dict(case=name,remaining=db.execute("SELECT count(*) FROM wrong").fetchone()[0]))
print(json.dumps(dict(unicode=u.unidata_version,sqlite=sqlite3.sqlite_version,cases=out,lossy_authority=fault,stable_id_count=db.execute("SELECT count(*) FROM exact").fetchone()[0]),ensure_ascii=False,indent=2))
