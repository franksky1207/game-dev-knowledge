import sqlite3,json,sys
from pathlib import Path
END=10**9
c=sqlite3.connect(":memory:")
c.executescript("""
CREATE TABLE state(revision INTEGER NOT NULL);
INSERT INTO state VALUES(1);
CREATE TABLE fact(entity TEXT NOT NULL, v_from INTEGER, v_to INTEGER,
  k_from INTEGER, k_to INTEGER, value INTEGER NOT NULL, reason TEXT NOT NULL,
  CHECK(v_from<v_to), CHECK(k_from<k_to), UNIQUE(entity,v_from,k_from));
CREATE TRIGGER prevent_overlap BEFORE INSERT ON fact
WHEN EXISTS(SELECT 1 FROM fact f WHERE f.entity=NEW.entity
  AND f.v_from<NEW.v_to AND NEW.v_from<f.v_to
  AND f.k_from<NEW.k_to AND NEW.k_from<f.k_to)
BEGIN SELECT RAISE(ABORT,'overlapping effective/known rectangles'); END;
""")
c.execute("INSERT INTO fact VALUES(?,?,?,?,?,?,?)",("p",1,END,1,END,10,"original"))
c.commit()
def asof(valid,known):
    rows=c.execute("""SELECT value FROM fact WHERE entity='p'
        AND v_from<=? AND ?<v_to AND k_from<=? AND ?<k_to""",(valid,valid,known,known)).fetchall()
    assert len(rows)<=1
    return rows[0][0] if rows else None
def correct(expected,seq,lo,hi,value,reason,fail=False):
    with c:
        c.execute("BEGIN IMMEDIATE")
        current=c.execute("SELECT revision FROM state").fetchone()[0]
        if current!=expected or seq<=current or lo>=hi:raise ValueError("stale revision or invalid interval")
        prev=c.execute("""SELECT rowid,v_from,v_to,value FROM fact WHERE entity='p'
            AND k_to=? AND v_from<? AND ?<v_to""",(END,hi,lo)).fetchall()
        # Explicit policy for this example: edit only covered intervals; no silent fill of gap.
        covered=sum(min(hi,b)-max(lo,a) for _,a,b,_ in prev)
        if covered!=hi-lo:raise ValueError("unexpected validity gap")
        for rowid,a,b,old_value in prev:
            c.execute("UPDATE fact SET k_to=? WHERE rowid=?",(seq,rowid))
            if fail:raise RuntimeError("synthetic interruption after close")
            for start,end in [(a,min(b,lo)),(max(a,hi),b)]:
                if start<end:c.execute("INSERT INTO fact VALUES(?,?,?,?,?,?,?)",("p",start,end,seq,END,old_value,"retained segment"))
        c.execute("INSERT INTO fact VALUES(?,?,?,?,?,?,?)",("p",lo,hi,seq,END,value,reason))
        c.execute("UPDATE state SET revision=?",(seq,))
assert asof(12,15)==10
# Sequence numbers 20,25 model 'knowledge time' positions, not device clocks.
correct(1,20,10,END,12,"retroactive authorized correction")
correct(20,25,32,END,15,"future policy starts")
probe={f"valid_{v}_known_{k}":asof(v,k) for v,k in
       [(9,15),(9,20),(10,19),(10,20),(12,15),(12,21),(31,25),(32,24),(32,25),(33,26)]}
assert probe=={"valid_9_known_15":10,"valid_9_known_20":10,
               "valid_10_known_19":10,"valid_10_known_20":12,
               "valid_12_known_15":10,"valid_12_known_21":12,
               "valid_31_known_25":12,"valid_32_known_24":12,
               "valid_32_known_25":15,"valid_33_known_26":15}
try:correct(20,26,11,13,99,"stale old report")
except ValueError:stale=True
else:raise AssertionError("stale accepted")
before=c.execute("SELECT * FROM fact ORDER BY k_from,v_from").fetchall()
try:correct(25,27,11,13,99,"fail after close",fail=True)
except RuntimeError:rollback=True
else:raise AssertionError("failpoint ignored")
assert before==c.execute("SELECT * FROM fact ORDER BY k_from,v_from").fetchall()
assert c.execute("SELECT revision FROM state").fetchone()[0]==25
try:
    with c:c.execute("INSERT INTO fact VALUES(?,?,?,?,?,?,?)",("p",11,13,27,END,99,"bad overlap"))
except sqlite3.IntegrityError:overlap_reject=True
else:raise AssertionError("invalid overlap accepted")
correct(25,28,11,13,14,"second retro correction narrow interval")
assert [asof(v,28) for v in (10,11,12,13,32)]==[12,14,14,12,15]
assert asof(12,15)==10 and asof(12,21)==12
correct(28,35,31,34,16,"authorized correction crossing two active segments")
assert [asof(v,34) for v in (30,31,32,33,34)]==[12,12,15,15,15]
assert [asof(v,35) for v in (30,31,32,33,34)]==[12,16,16,16,15]
# Independently count each legal cell among bounded dates/known sequence in this finite fixture.
expected_history={k: [10 if v<10 or k<20 else (16 if 31<=v<34 and k>=35 else (15 if v>=32 and k>=25 else (14 if 11<=v<13 and k>=28 else 12))) for v in range(1,42)] for k in range(1,41)}
assert all(asof(v,k)==expected_history[k][v-1] for k in expected_history for v in range(1,42))
result={"sqlite":sqlite3.sqlite_version,"boundary_probes":probe,"stale_rejected":stale,"rollback_preserves_history":rollback,
        "overlap_rejected":overlap_reject,"narrow_correction_probes":[asof(v,28) for v in (10,11,12,13,32)],
        "original_report_at_15":asof(12,15),"corrected_as_known_21":asof(12,21),"corrected_as_known_28":asof(12,28),
        "cross_two_segment_probes":[asof(v,35) for v in (30,31,32,33,34)],
        "independent_cells_checked":40*41,"history":c.execute("SELECT * FROM fact ORDER BY k_from,v_from").fetchall()}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
