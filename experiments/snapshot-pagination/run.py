import sqlite3, tempfile, json, sys
from pathlib import Path
def get(c, sql, args=()):return [r[0] for r in c.execute(sql,args)]
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/"data.db"
    a=sqlite3.connect(path,isolation_level=None)
    b=sqlite3.connect(path,isolation_level=None)
    a.execute("PRAGMA journal_mode=WAL")
    a.execute("CREATE TABLE item(id TEXT PRIMARY KEY,score INTEGER NOT NULL)")
    # Same ordered metric values with distinct insertion order and tied score.
    rows=[("b",10),("a",10),("c",20),("d",30),("e",40)]
    a.executemany("INSERT INTO item VALUES(?,?)",rows)
    q="SELECT id FROM item ORDER BY score LIMIT 1"
    tie1=get(a,q)
    a.execute("CREATE INDEX score_tie_desc ON item(score, id DESC)")
    forced=get(a,"SELECT id FROM item INDEXED BY score_tie_desc ORDER BY score LIMIT 1")
    assert tie1==forced==["b"]  # first row happens to agree with original insertion
    a.execute("CREATE INDEX score_tie_asc ON item(score,id ASC)")
    forced_asc=get(a,"SELECT id FROM item INDEXED BY score_tie_asc ORDER BY score LIMIT 1")
    assert forced_asc==["a"] and forced!=forced_asc
    fixed_desc=get(a,"SELECT id FROM item INDEXED BY score_tie_desc ORDER BY score,id LIMIT 1")
    fixed_asc=get(a,"SELECT id FROM item INDEXED BY score_tie_asc ORDER BY score,id LIMIT 1")
    assert fixed_asc==fixed_desc==["a"]
    unordered1=get(a,"SELECT id FROM item NOT INDEXED")
    a.execute("PRAGMA reverse_unordered_selects=ON")
    unordered2=get(a,"SELECT id FROM item NOT INDEXED")
    a.execute("PRAGMA reverse_unordered_selects=OFF")
    assert unordered1==unordered2[::-1]
    page1=get(a,"SELECT id FROM item ORDER BY score,id LIMIT 2")
    a.execute("BEGIN")
    frozen1=get(a,"SELECT id FROM item ORDER BY score,id LIMIT 2")
    b.execute("INSERT INTO item VALUES('x',5)")
    b.execute("INSERT INTO item VALUES('y',25)")
    frozen2=get(a,"SELECT id FROM item ORDER BY score,id LIMIT 2 OFFSET 2")
    a.execute("COMMIT")
    live2=get(a,"SELECT id FROM item ORDER BY score,id LIMIT 2 OFFSET 2")
    keyset2=get(a,"SELECT id FROM item WHERE (score,id) > (?,?) ORDER BY score,id LIMIT 2",(10,"b"))
    assert page1==frozen1==["a","b"] and frozen2==["c","d"]
    assert live2==["b","c"] and keyset2==["c","y"]
    # A later update moves row previously seen to beyond cursor: keyset itself not snapshot.
    b.execute("UPDATE item SET score=35 WHERE id='a'")
    all_after=get(a,"SELECT id FROM item WHERE (score,id) > (?,?) ORDER BY score,id",(10,"b"))
    assert "a" in all_after
    a.close(); b.close()
with tempfile.TemporaryDirectory() as folder:
    p=Path(folder)/"wal.db"
    a=sqlite3.connect(p,isolation_level=None); b=sqlite3.connect(p,isolation_level=None)
    a.execute("PRAGMA journal_mode=WAL"); a.execute("CREATE TABLE x(v)")
    a.execute("INSERT INTO x VALUES(0)")
    assert a.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()==(0,0,0)
    a.execute("BEGIN")
    assert a.execute("SELECT count(*) FROM x").fetchone()[0]==1
    for i in range(1,17):b.execute("INSERT INTO x VALUES(?)",(i,))
    held_checkpoint=b.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
    held_bytes=Path(str(p)+"-wal").stat().st_size
    assert held_checkpoint[1]==16 and held_checkpoint[2]==0
    frozen_count=a.execute("SELECT count(*) FROM x").fetchone()[0]
    live_count=b.execute("SELECT count(*) FROM x").fetchone()[0]
    assert frozen_count==1 and live_count==17
    a.execute("COMMIT")
    released_checkpoint=b.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    released_bytes=Path(str(p)+"-wal").stat().st_size
    assert released_checkpoint==(0,0,0) and released_bytes==0
    a.close(); b.close()
out={"sqlite":sqlite3.sqlite_version,"unordered_forward":unordered1,"unordered_reverse":unordered2,
     "tie_forced_index_desc":forced,"tie_forced_index_asc":forced_asc,
     "total_order_index_desc":fixed_desc,"total_order_index_asc":fixed_asc,
     "initial_page":page1,"snapshot_second_page":frozen2,"live_offset_second_page":live2,
     "live_keyset_second_page":keyset2,"keyset_after_mutation":all_after,
     "held_snapshot":{"checkpoint":held_checkpoint,"wal_bytes":held_bytes,"frozen_count":frozen_count,"live_count":live_count},
     "released_snapshot":{"checkpoint":released_checkpoint,"wal_bytes":released_bytes}}
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
path.write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
