from pathlib import Path
import json, tempfile, sys
from decimal import Decimal
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
import pyarrow.compute as pc

def schema(rev, unit, newer=False):
    fields = [
        pa.field("id", pa.string(), nullable=False),
        pa.field("amount", pa.int64(), metadata={b"unit": unit.encode()}),
        pa.field("score", pa.int64()),
    ]
    if newer:
        fields.append(pa.field("note", pa.string()))
    return pa.schema(fields, metadata={b"revision": rev.encode()})

s1 = schema("v1", "cent")
s2 = schema("v2", "cent", True)
s3 = schema("v2", "dollar", True)
with tempfile.TemporaryDirectory() as folder:
    paths = [str(Path(folder)/n) for n in ["old.parquet","new.parquet","wrong-unit.parquet"]]
    for path, s, rows in [
        (paths[0],s1,[{"id":"a","amount":100,"score":None}]),
        (paths[1],s2,[{"id":"b","amount":200,"score":1,"note":None},
                     {"id":"c","amount":300,"score":0,"note":"observed"}]),
        (paths[2],s3,[{"id":"d","amount":3,"score":1,"note":"new producer"}]),
    ]:
        pq.write_table(pa.Table.from_pylist(rows,schema=s),path)
    files=[pq.read_schema(p) for p in paths]
    old_first=ds.dataset(paths[:2],format="parquet").to_table()
    new_first=ds.dataset(paths[:2][::-1],format="parquet").to_table()
    assert "note" not in old_first.column_names and "note" in new_first.column_names
    merged=pa.unify_schemas(files[:2])
    explicit=ds.dataset(paths[:2],format="parquet",schema=merged).to_table()
    assert explicit.to_pylist()[0]["note"] is None and explicit.to_pylist()[1]["note"] is None
    bad_unify=pa.unify_schemas([files[1],files[2]])
    reverse_unify=pa.unify_schemas([files[2],files[1]])
    assert bad_unify.field("amount").metadata[b"unit"]==b"cent"
    assert reverse_unify.field("amount").metadata[b"unit"]==b"dollar"
    assert files[1].equals(files[2]) and not files[1].equals(files[2],check_metadata=True)
    naive=ds.dataset(paths[1:],format="parquet",schema=bad_unify).to_table()
    assert pc.sum(naive["amount"]).as_py()==503
    # Strict producer contracts distinguish source field absence, observed null, and unit semantics.
    contracts={"v1":s1,"v2":s2}
    def gate(path, physical):
        rev=physical.metadata[b"revision"].decode()
        expected=contracts[rev]
        if not physical.equals(expected,check_metadata=True):
            raise ValueError("source schema or metadata does not match producer revision")
        return [{**r, "note_state":("source_absent" if "note" not in physical.names else
                  "observed_null" if r.get("note") is None else "value")} for r in pq.read_table(path).to_pylist()]
    approved=gate(paths[0],files[0])+gate(paths[1],files[1])
    try:
        gate(paths[2],files[2])
    except ValueError:
        unit_rejected=True
    else:
        raise AssertionError("mismatched unit accepted")
    # safe type conversion catches actual data overflow, not source business semantics.
    convert_failures={}
    for name,array,target in [
        ("int_overflow",pa.array([256],type=pa.int64()),pa.uint8()),
        ("fraction_truncation",pa.array([Decimal("1.23")],type=pa.decimal128(6,2)),pa.decimal128(6,1)),
    ]:
        try:
            pc.cast(array,target,safe=True)
        except pa.ArrowInvalid:
            convert_failures[name]=True
        else:raise AssertionError(name)
    assert pc.cast(pa.array([255],type=pa.int64()),pa.uint8(),safe=True).to_pylist()==[255]
    result={
      "pyarrow":pa.__version__,
      "old_first_columns":old_first.column_names,"new_first_columns":new_first.column_names,
      "explicit_projected_rows":explicit.to_pylist(),
      "same_type_ignores_metadata_by_default":True,"unit_metadata_first_schema":True,
      "incorrect_naive_amount_sum":pc.sum(naive["amount"]).as_py(),
      "mixed_unit_intended_sum_if_explicit_conversion_to_cents":800,
      "approved_rows":approved,"wrong_unit_rejected":unit_rejected,
      "safe_cast_rejects":convert_failures,
    }
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(result,indent=2,ensure_ascii=False))
