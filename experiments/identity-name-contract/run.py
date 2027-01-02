import hashlib, json, uuid, sys, unicodedata
from pathlib import Path
namespace=uuid.UUID("f15afca8-9bcc-49ae-b600-5802e8c7af22")
other=uuid.UUID("e1c25f9e-aa34-492d-abb2-6be04edb9bd6")
def id5(parts,ns=namespace):
    return str(uuid.uuid5(ns,json.dumps(parts,ensure_ascii=False,separators=(",",":"))))
def content_digest(content):
    return hashlib.sha256(content.encode()).hexdigest()
p1=("a:b","c")
p2=("a","b:c")
ambiguous=[str(uuid.uuid5(namespace,":".join(p))) for p in (p1,p2)]
structured=[id5(p) for p in (p1,p2)]
assert ambiguous[0]==ambiguous[1] and structured[0]!=structured[1]
# Normalized source keys ONLY if specific domain says canonical equivalence is an ID policy.
a="é";b="e\u0301"
assert id5([a])!=id5([b]) and id5([unicodedata.normalize("NFC",a)])==id5([unicodedata.normalize("NFC",b)])
# Same source immutable entity, edits do not change ID. Content digest/revision is separate.
source_key=["synthetic-source","primary-7"]
same_id=[id5(source_key),id5(source_key)]
content_hashes=[content_digest("first title"),content_digest("new title")]
unstable_title_ids=[id5(["first title"]),id5(["new title"])]
assert same_id[0]==same_id[1] and content_hashes[0]!=content_hashes[1] and unstable_title_ids[0]!=unstable_title_ids[1]
# UUIDv7 layout examples ONLY, not implementation or generation recommendation.
def synthetic_v7(ms,random_a,random_b):
    n=(ms<<80)|(7<<76)|(random_a<<64)|(2<<62)|random_b
    val=uuid.UUID(int=n)
    assert val.version==7
    return val
# Known synthetic event order 1,2,3 vs ID sort, including same timestamp and clock regression.
sample=[(1,synthetic_v7(1000,4095,5)),(2,synthetic_v7(1000,1,10)),(3,synthetic_v7(999,0,0))]
ordered=[seq for seq,v in sorted(sample,key=lambda x:x[1])]
assert ordered==[3,2,1]
result={"stdlib_uuid_version":"3.12","ambiguous_delimiter_ids":ambiguous,"structured_tuple_ids":structured,
        "same_namespace_name_is_deterministic":id5(source_key)==id5(source_key),
        "different_namespaces_distinct":id5(source_key)!=id5(source_key,other),
        "stable_source_ids":same_id,"edited_content_hashes":content_hashes,"unstable_title_ids":unstable_title_ids,
        "unicode_exact_names_distinct":True,"nfc_names_equal_under_explicit_contract":True,
        "synthetic_v7_event_order":[{"seq":seq,"id":str(v),"embedded_ms":v.int>>80} for seq,v in sample],
        "sort_uuid_order":ordered}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
