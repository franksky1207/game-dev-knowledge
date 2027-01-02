"""Original synthetic migration fixture. Uses existing Python/SQLite/jsonschema.
No application data, no network, no package installation.
"""
import copy, importlib.metadata, json, sqlite3, sys, tempfile
from contextlib import closing
from decimal import Decimal, localcontext
from pathlib import Path
from jsonschema import Draft202012Validator as Validator

META="https://json-schema.org/draft/2020-12/schema"

def example_schema(additional=True, extra=False, required_extra=False):
    properties={"name":{"type":"string"}}
    if extra: properties["tone"]={"type":"string","default":"warm"}
    return {"$schema":META,"type":"object","properties":properties,
            "required":["name"]+["tone"]*required_extra,"additionalProperties":additional}

def schema(version):
    account_properties={"balance":{"type":"string","maxLength":32,
        "pattern":r"^(0|[1-9][0-9]*)(\.[0-9]+)?$"}} if version==1 else {
        "minor":{"type":"integer","minimum":0,"maximum":9007199254740991}}
    disp={"volume":{"type":"integer","minimum":0,"maximum":100}}
    return {"$schema":META,"type":"object","required":["schemaVersion","account","display","extensions"],
            "additionalProperties":False,
            "properties":{"schemaVersion":{"const":version},
                "account":{"type":"object","properties":account_properties,"required":list(account_properties),
                           "additionalProperties":False},
                "display":{"type":"object","properties":disp,"required":["volume"] if version==2 else [],
                           "additionalProperties":False},
                "extensions":{"type":"object","additionalProperties":True}}}

V1=Validator(schema(1))
V2=Validator(schema(2))

def old_doc(balance,volume=None,extensions=None):
    x={"schemaVersion":1,"account":{"balance":balance},
       "display":{} if volume is None else {"volume":volume},
       "extensions":extensions or {}}
    V1.validate(x)
    return x

def convert(doc):
    V1.validate(doc)
    with localcontext() as ctx:
        ctx.prec=64
        minor=Decimal(doc["account"]["balance"])*100
        if minor!=minor.to_integral_value() or not 0<=minor<=9007199254740991:
            raise ValueError("non-representable exact minor units")
    out=copy.deepcopy(doc)
    out["account"]={"minor":int(minor)}
    # Missing means default; explicit 0 is a genuine preference.
    out["display"].setdefault("volume",70)
    out["schemaVersion"]=2
    V2.validate(out)
    return out

def encoded(doc):return json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def connection(path):return sqlite3.connect(path,isolation_level=None)
def baseline(path,docs):
    with closing(connection(path)) as db:
        db.execute("CREATE TABLE docs(id TEXT PRIMARY KEY,value TEXT NOT NULL)")
        db.execute("PRAGMA user_version=1")
        db.executemany("INSERT INTO docs VALUES(?,?)",[(str(i),encoded(x)) for i,x in enumerate(docs)])

def export(path):
    with closing(connection(path)) as db:
        return {"version":db.execute("PRAGMA user_version").fetchone()[0],
                "rows":db.execute("SELECT id,value FROM docs ORDER BY id").fetchall()}

def verified(path,expected):
    data=export(path)
    assert data["version"]==expected
    for _,row in data["rows"]:(V1 if expected==1 else V2).validate(json.loads(row))
    return data

def migrate(path,fail=None):
    with closing(connection(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            current=db.execute("PRAGMA user_version").fetchone()[0]
            rows=db.execute("SELECT id,value FROM docs ORDER BY id").fetchall()
            if current==2:
                for _,row in rows:V2.validate(json.loads(row))
                db.execute("COMMIT");return "already-current"
            if current!=1:raise ValueError("unsupported schema version")
            for i,(key,row) in enumerate(rows):
                new=convert(json.loads(row))
                db.execute("UPDATE docs SET value=? WHERE id=?",(encoded(new),key))
                if i==0 and fail=="after-first-row":raise RuntimeError("injected")
            db.execute("PRAGMA user_version=2")
            if fail=="after-version-header":raise RuntimeError("injected")
            db.execute("COMMIT")
            return "migrated"
        except BaseException:
            db.execute("ROLLBACK")
            raise

def backup(source,dest):
    src=connection(source);out=connection(dest)
    try:src.backup(out)
    finally:out.close();src.close()

def old_write(path):
    # Old-version writer must validate the version inside its own write transaction,
    # not just read it before a later write.
    with closing(connection(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            if db.execute("PRAGMA user_version").fetchone()[0]!=1:
                raise ValueError("old writer cannot safely write new schema")
            key,row=db.execute("SELECT id,value FROM docs ORDER BY id LIMIT 1").fetchone()
            doc=json.loads(row);V1.validate(doc)
            doc["display"]["volume"]=30
            db.execute("UPDATE docs SET value=? WHERE id=?",(encoded(doc),key))
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK");raise

def main():
    result={"runtime":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                       "jsonschema":importlib.metadata.version("jsonschema")}}
    old={"name":"測試"}; new={"name":"測試","tone":"cool"}
    old_open=Validator(example_schema(True))
    old_closed=Validator(example_schema(False))
    new_optional=Validator(example_schema(False,True))
    new_required=Validator(example_schema(False,True,True))
    old_before=copy.deepcopy(old)
    checks={"new_optional_reader_accepts_old":new_optional.is_valid(old),
            "new_required_reader_accepts_old_despite_default":new_required.is_valid(old),
            "default_did_not_mutate_old":old==old_before and "tone" not in old,
            "old_open_reader_accepts_new":old_open.is_valid(new),
            "old_closed_reader_accepts_new":old_closed.is_valid(new)}
    assert checks=={"new_optional_reader_accepts_old":True,
        "new_required_reader_accepts_old_despite_default":False,"default_did_not_mutate_old":True,
        "old_open_reader_accepts_new":True,"old_closed_reader_accepts_new":False}
    # Being able to read is not equivalently safe when editing and serializing.
    old_reconstructed={"name":"更新"} # old writer discarded unknown future tone
    old_preserved={**new,"name":"更新"} # preserves field only with explicit semantics
    checks["whitelist_rewrite_lost_future_field"]=old_reconstructed.get("tone") is None
    checks["path_update_retains_future_field"]=old_preserved["tone"]=="cool"
    assert new_optional.is_valid(old_reconstructed) # validates but loses meaningful data
    result["compatibility"]=checks
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        docs=[old_doc("12.30",0,{"future-view":{"labels":["甲","乙"],"size":7}}),
              old_doc("3.1000",None,{"unknown":{"enabled":False}}),
              old_doc("90071992547409.91",100)]
        orig=t/"original.db";baseline(orig,docs);original=verified(orig,1)
        old_backup=t/"backup.db";backup(orig,old_backup)
        assert verified(old_backup,1)==original
        cases={}
        for fault in ("after-first-row","after-version-header"):
            attempt=t/(fault+".db");backup(orig,attempt)
            try:migrate(attempt, fault)
            except RuntimeError:pass
            else:raise AssertionError("fault missing")
            assert verified(attempt,1)==original
            assert migrate(attempt)=="migrated";newdata=verified(attempt,2)
            assert migrate(attempt)=="already-current";assert verified(attempt,2)==newdata
            cases[fault]={"old_rows_and_version_retained":True,"retry_final_version":2,"retry_current_noop":True}
        result["atomic_rollback"]=cases
        assert migrate(orig)=="migrated"
        current=verified(orig,2)
        newdocs=[json.loads(row) for _,row in current["rows"]]
        assert [d["account"]["minor"] for d in newdocs]==[1230,310,9007199254740991]
        assert [d["display"]["volume"] for d in newdocs]==[0,70,100]
        assert [d["extensions"] for d in newdocs]==[d["extensions"] for d in docs]
        try:old_write(orig)
        except ValueError:pass
        else:raise AssertionError("old writer unexpectedly succeeded")
        assert verified(orig,2)==current
        assert verified(old_backup,1)==original
        restored=t/"restored.db";backup(old_backup,restored)
        assert verified(restored,1)==original
        result["migration"]={"documents":len(newdocs),"exact_minor":[d["account"]["minor"] for d in newdocs],
            "explicit_zero_missing_default_and_hundred":[d["display"]["volume"] for d in newdocs],
            "extensions_equal":True,"old_writer_refused_no_mutation":True,
            "backup_restore_old_rows_and_version_equal":True}
        lossy=[]
        for amount in ["0.005","90071992547409.92"]:
            path=t/"bad.db";path.unlink(missing_ok=True)
            baseline(path,[docs[0],old_doc(amount)])
            before=verified(path,1)
            try:migrate(path)
            except ValueError:pass
            else:raise AssertionError("lossy migration accepted")
            assert verified(path,1)==before
            lossy.append({"input":amount,"rejected_without_partial_conversion":True})
        result["nonrepresentable_legacy_data"]=lossy

        future=t/"future.db";backup(orig,future)
        with closing(connection(future)) as db:db.execute("PRAGMA user_version=3")
        before=export(future)
        try:migrate(future)
        except ValueError:pass
        else:raise AssertionError("future version accepted")
        assert export(future)==before
        result["future_version"]={"unsupported_version_unchanged":True}

        # Negative control: version header updated in separately committed step;
        # pretending the remaining migration completed leads to inconsistent state.
        broken=t/"broken.db";backup(old_backup,broken)
        with closing(connection(broken)) as db:db.execute("PRAGMA user_version=2")
        try:verified(broken,2)
        except Exception as e:assert e.__class__.__name__=="ValidationError"
        else:raise AssertionError("split version marker expected invalid schemas")
        data=export(broken)
        assert data["version"]==2 and data["rows"]==original["rows"]
        result["negative_split_version_marker"]={"header_version":2,"actual_record_version":1,
            "semantic_validation_rejected":True}
    report=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(report,encoding="utf-8")
    else:print(report,end="")
if __name__=="__main__":main()
