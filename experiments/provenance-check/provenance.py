#!/usr/bin/env python3
"""Synthetic manifest review example; not a license engine or signature verifier."""
import copy, hashlib, json
def digest(data):return hashlib.sha256(data.encode()).hexdigest()
payloads={"raw":"generated geometry A","thumbnail":"derived preview","bundle":"release list"}
base={"raw":{"sha256":digest(payloads["raw"]),"source":{"type":"synthetic-fixture","revision":"1"},"rights":"review-record-1","approved":True,"dependencies":[]},
      "thumbnail":{"sha256":digest(payloads["thumbnail"]),"source":{"type":"transform","revision":"r1"},"rights":"review-record-2","approved":True,"dependencies":[["raw",digest(payloads["raw"])]]},
      "bundle":{"sha256":digest(payloads["bundle"]),"source":{"type":"build","revision":"b1"},"rights":"review-record-3","approved":True,"dependencies":[["thumbnail",digest(payloads["thumbnail"])]]}}
def check(manifest, data, deliverable="bundle"):
    reasons=[];done=set();visiting=set()
    def visit(id, parent=None, expected=None):
        if id not in manifest or id not in data:
            reasons.append(f"missing {id}");return
        a=manifest[id]
        if expected and a["sha256"]!=expected:reasons.append(f"dependency-revision {parent}->{id}")
        if id in visiting:reasons.append(f"cycle {id}");return
        if id in done:return
        visiting.add(id)
        if digest(data[id])!=a["sha256"]:reasons.append(f"digest {id}")
        if not a.get("source",{}).get("revision"):reasons.append(f"unresolved-source {id}")
        if not a.get("rights"):reasons.append(f"rights-unreviewed {id}")
        if a.get("approved") is not True:reasons.append(f"review-missing {id}")
        for dep,hashv in a.get("dependencies",[]):visit(dep,id,hashv)
        visiting.remove(id);done.add(id)
    visit(deliverable)
    return sorted(set(reasons))
def scenario(name, modify):
    m=copy.deepcopy(base);d=payloads.copy();modify(m,d)
    issues=check(m,d)
    return {"case":name,"accepted_by_local_integrity_gate":not issues,"issues":issues}
def regenerated_parent(m,d):
    d["raw"]="other original";m["raw"]["sha256"]=digest(d["raw"])
def missing_rights(m,d): m["raw"]["rights"]=None
def fake_review_same_bytes(m,d):m["raw"]["rights"]="fabricated-but-present"
cases=[
("as_declared",lambda m,d:None),
("body_changed",lambda m,d:d.update(raw="modified")),
("parent_changed_and_rehashed",regenerated_parent),
("missing_parent",lambda m,d:d.pop("raw")),
("unresolved_source",lambda m,d:m["raw"]["source"].pop("revision")),
("missing_rights",missing_rights),
("missing_review",lambda m,d:m["raw"].update(approved=False)),
("cycle",lambda m,d:m["raw"]["dependencies"].append(["bundle",m["bundle"]["sha256"]])),
("fabricated_rights_string",fake_review_same_bytes),
]
print(json.dumps([scenario(*case) for case in cases],indent=2))
