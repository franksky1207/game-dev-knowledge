"""Defensive disposable fixture: exact manifest/JSON package, field projection,
and typed spreadsheet cells. No OS extraction, network or real personal data."""
from collections import Counter
from io import BytesIO
from pathlib import Path
import hashlib,json,re,stat,sys,warnings,zipfile,zlib
import xml.etree.ElementTree as ET
import openpyxl

ARCHIVE_MAX=4096
MEMBER_MAX=1024
TOTAL_MAX=1400
ALLOWED=frozenset(("manifest.json","data.json"))
SCOPES={"stats","selected-transfer","log"}

class Reject(ValueError):pass

def encoded(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def digest(data):return hashlib.sha256(data).hexdigest()

def strict_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise Reject("duplicate-json-key")
            out[k]=v
        return out
    try:return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(Reject("invalid-number")))
    except (UnicodeError,json.JSONDecodeError,RecursionError) as e:raise Reject("json-invalid") from e

def validate_data(data):
    if type(data)!=dict or set(data)!={"schema","entries"} or type(data["schema"])!=int or data["schema"]!=1:
        raise Reject("data-shape")
    entries=data["entries"]
    if type(entries)!=list or len(entries)>8:raise Reject("entry-count")
    ids=set()
    for row in entries:
        if type(row)!=dict or set(row)!={"id","value"}:raise Reject("unknown-or-missing-field")
        key=row["id"];v=row["value"]
        if type(key)!=str or re.fullmatch(r"demo-[0-9]{1,3}",key) is None or key in ids:raise Reject("identity-invalid")
        if type(v)!=int or not 0<=v<=100:raise Reject("value-invalid")
        ids.add(key)

def load_package(raw):
    # Keep strictly defined archive shape, no unknown names used as filesystem paths.
    if len(raw)>ARCHIVE_MAX:raise Reject("container-size")
    try:
        with zipfile.ZipFile(BytesIO(raw)) as z:
            info=z.infolist()
            counts=Counter(i.filename for i in info)
            if any(i.orig_filename!=i.filename for i in info):raise Reject("ambiguous-entry-name")
            if not set(counts)<=ALLOWED:raise Reject("unexpected-entry")
            if any(c!=1 for c in counts.values()):raise Reject("duplicate-entry")
            if set(counts)!=ALLOWED:raise Reject("missing-entry")
            if sum(i.file_size for i in info)>TOTAL_MAX:raise Reject("declared-total-size")
            for i in info:
                mode=stat.S_IFMT(i.external_attr>>16)
                if i.is_dir() or (mode not in (0,stat.S_IFREG)) or i.flag_bits&1:
                    raise Reject("entry-kind")
                if i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):raise Reject("compression-kind")
                if i.file_size>MEMBER_MAX:raise Reject("declared-member-size")
            blobs={}; total=0
            for i in info:
                # No extraction; read a bounded amount of decoded bytes into local
                # memory, never interpret archive filenames as filesystem paths.
                cap=min(MEMBER_MAX,TOTAL_MAX-total)
                with z.open(i) as member:
                    blob=member.read(cap+1)
                if len(blob)>cap or len(blob)!=i.file_size:raise Reject("actual-decoded-size")
                total+=len(blob);blobs[i.filename]=blob
    except (zipfile.BadZipFile,NotImplementedError,RuntimeError,zlib.error,EOFError) as e:raise Reject("container-invalid") from e
    manifest=strict_json(blobs["manifest.json"])
    if type(manifest)!=dict or set(manifest)!={"schema","sha256","size"} or type(manifest["schema"])!=int or manifest["schema"]!=1:
        raise Reject("manifest-shape")
    data=blobs["data.json"]
    if manifest["sha256"]!=digest(data) or type(manifest["size"])!=int or manifest["size"]!=len(data):raise Reject("manifest-mismatch")
    value=strict_json(data);validate_data(value)
    return value # staged value only; no production write in this experiment

def package(data,manifest=None,extras=(),data_info=None):
    default={"schema":1,"sha256":digest(data),"size":len(data)}
    buf=BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",encoded(default if manifest is None else manifest))
        z.writestr("data.json" if data_info is None else data_info,data)
        for name,payload in extras:z.writestr(name,payload)
    return buf.getvalue()

def allowed_projection(rows,scope):
    if scope not in SCOPES:raise Reject("unknown-purpose")
    if scope=="stats":
        return {"count":len(rows),"sum":sum(row["value"] for row in rows)}
    if scope=="selected-transfer":
        return {"schema":1,"entries":[{"id":row["id"],"value":row["value"]} for row in rows]}
    if scope=="log":
        return {"event":"projected","count":len(rows)}
    raise AssertionError("unreachable")

def main():
    result={"runtime":{"python":sys.version.split()[0],"openpyxl":openpyxl.__version__},"package":{}}
    rows=[{"id":"demo-1","value":55,"label":"FAKE_LABEL_A","privateNote":"FAKE_NOTE_A","token":"FAKE_TOKEN_A","nested":{"other":"FAKE_OTHER_A"}},
          {"id":"demo-2","value":60,"label":"FAKE_LABEL_B","privateNote":"FAKE_NOTE_B","token":"FAKE_TOKEN_B","nested":{"other":"FAKE_OTHER_B"}}]
    value=allowed_projection(rows,"selected-transfer"); data=encoded(value)
    archive=package(data)
    assert load_package(archive)==value
    result["package"]["valid"]={"accepted":True,"entries":len(value["entries"])}
    bad_cases={}
    def expect(label,blob,code):
        try:load_package(blob)
        except Reject as e:
            assert str(e)==code,(label,str(e),code)
            bad_cases[label]=str(e)
        else:raise AssertionError(label+" unexpectedly accepted")
    expect("incorrect_digest",package(data,{"schema":1,"size":len(data),"sha256":"0"*64}),"manifest-mismatch")
    expect("unexpected_entry",package(data,extras=[("unknown.txt",b"harmless")]),"unexpected-entry")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",UserWarning)
        expect("duplicated_archive_name",package(data,extras=[("data.json",data)]),"duplicate-entry")
    # No filesystem extraction at any time. Tiny negative controls only.
    expect("expanded_member_over_limit",package(b"x"*(MEMBER_MAX+1)),"declared-member-size")
    expect("expanded_total_over_limit",package(b"x"*700,{"schema":1,"size":700,"sha256":"0"*64,"pad":"y"*800}),"declared-total-size")
    info=zipfile.ZipInfo("data.json")
    info.create_system=3
    info.external_attr=(stat.S_IFLNK|0o777)<<16
    expect("non_regular_member",package(data,data_info=info),"entry-kind")
    expect("malformed_container",b"not a zip","container-invalid")
    expect("duplicate_json_key",package(b'{"schema":1,"schema":1,"entries":[]}'),"duplicate-json-key")
    expect("extra_field_cannot_become_authority",package(encoded({"schema":1,"entries":[{"id":"demo-1","value":50,"extra":"ignored?"}]})),"unknown-or-missing-field")
    expect("schema_bool_not_int",package(b'{"schema":true,"entries":[]}'),"data-shape")
    expect("out_of_range",package(encoded({"schema":1,"entries":[{"id":"demo-1","value":200}]})),"value-invalid")
    expect("duplicate_business_id",package(encoded({"schema":1,"entries":[{"id":"demo-1","value":50},{"id":"demo-1","value":51}]})),"identity-invalid")
    expect("outer_size_over_limit",b"x"*(ARCHIVE_MAX+1),"container-size")
    result["package"]["rejected"]=bad_cases

    # Purpose-specific allowlists vs blacklisting one visible direct identifier.
    weak=[{k:v for k,v in x.items() if k!="label"} for x in rows]
    stats=allowed_projection(rows,"stats");transfer=allowed_projection(rows,"selected-transfer"); log=allowed_projection(rows,"log")
    sentinel_count=lambda x: encoded(x).count(b"FAKE_")
    assert sentinel_count(weak)==6
    assert sentinel_count(stats)==sentinel_count(transfer)==sentinel_count(log)==0
    assert set(stats)=={"count","sum"} and not any("demo-" in encoded(v).decode() for v in (stats,log))
    validate_data(transfer)
    try:allowed_projection(rows,"unknown")
    except Reject:pass
    else:raise AssertionError("default allows export")
    result["purpose_projection"]={"blacklist_remove_label_still_leaks_sentinel_occurrences":sentinel_count(weak),
        "stats_sentinels":sentinel_count(stats),"selected_transfer_sentinels":sentinel_count(transfer),
        "log_sentinels":sentinel_count(log),"stats_keys":sorted(stats),"log_keys":sorted(log),
        "unknown_scope_rejected":True,"note":"Selected transfer intentionally retains authorized demo IDs and is not anonymization."}

    # Safe, harmless arithmetic text example; the workbook is never opened by an
    # Office program. Inspect serialized cell type, not execute formulas/macros.
    book=openpyxl.Workbook();s=book.active
    s["A1"]="=1+1" # default writer auto-infers formula
    s["A2"]="=1+1";s["A2"].data_type="s" # explicitly textual cell
    buf=BytesIO();book.save(buf);book.close()
    raw=buf.getvalue();book= openpyxl.load_workbook(BytesIO(raw),data_only=False)
    inferred=book.active["A1"].data_type;explicit=book.active["A2"].data_type
    assert (inferred,explicit)==("f","s")
    assert book.active["A2"].value=="=1+1";book.close()
    with zipfile.ZipFile(BytesIO(raw)) as z:
        tree=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        formula_cells=[c.attrib["r"] for c in tree.findall(".//x:c",ns) if c.find("x:f",ns) is not None]
        assert formula_cells==["A1"]
    result["spreadsheet"]={"default_cell_type":inferred,"explicit_cell_type":explicit,
        "serialized_formula_cells":formula_cells,"explicit_text_value_preserved":True,"no_spreadsheet_execution":True}
    contents=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(contents,encoding="utf-8")
    else:print(contents,end="")
if __name__=="__main__":main()
