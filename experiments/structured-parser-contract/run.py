from pathlib import Path
import json, math, tomllib, sys
import yaml
from jsonschema import Draft202012Validator

def unique(pairs):
    result={}
    for key,val in pairs:
        if type(key) is not str or key in result:raise ValueError("duplicate or non-string mapping key")
        result[key]=val
    return result
def reject_const(_):raise ValueError("JSON nonfinite extension")
def finite_num(text):
    val=float(text)
    if not math.isfinite(val):raise ValueError("nonfinite converted number")
    return val
def strict_json(text):
    return json.loads(text,object_pairs_hook=unique,parse_constant=reject_const,parse_float=finite_num)
class DataLoader(yaml.SafeLoader):
    def construct_mapping(self,node,deep=False):
        pairs=[]
        for key,value in node.value:
            # Explicit profile: ordinary string-key mapping only; no merge semantics inferred.
            if key.tag=="tag:yaml.org,2002:merge":
                raise ValueError("merge key not part of profile")
            pairs.append((self.construct_object(key,deep=deep),self.construct_object(value,deep=deep)))
        return unique(pairs)
def strict_yaml(text):return yaml.load(text,Loader=DataLoader)

schema={"type":"object","required":["cap"],"properties":{"cap":{"type":"integer","minimum":0,"maximum":100}},"additionalProperties":False}
v=Draft202012Validator(schema)
duplicate_json='{"cap": 1000, "cap": 10}'
escaped_dup_json=r'{"cap": 1000, "\u0063ap": 10}'
duplicate_yaml='cap: 1000\ncap: 10\n'
assert json.loads(duplicate_json)==json.loads(escaped_dup_json)==yaml.safe_load(duplicate_yaml)=={"cap":10}
# Post-parse validation cannot discover the duplicate.
assert v.is_valid(json.loads(duplicate_json)) and v.is_valid(yaml.safe_load(duplicate_yaml))
def rejected(fn,text):
    try:fn(text)
    except (ValueError,yaml.YAMLError):return True
    return False
rejections={
  "json_duplicate":rejected(strict_json,duplicate_json),
  "json_escaped_duplicate":rejected(strict_json,escaped_dup_json),
  "json_nested_duplicate":rejected(strict_json,'{"a":{"cap":1,"cap":2}}'),
  "json_nan":rejected(strict_json,'{"x":NaN}'),
  "json_overflow":rejected(strict_json,'{"x":1e9999}'),
  "yaml_duplicate":rejected(strict_yaml,duplicate_yaml),
  "yaml_implicitly_same_bool_keys":rejected(strict_yaml,'yes: a\ntrue: b\n'),
  "yaml_merge":rejected(strict_yaml,'base: &a {cap: 3}\nitem: {<<: *a, cap: 4}'),
  "toml_duplicate":rejected(tomllib.loads,'cap=1000\ncap=10\n')
}
assert all(rejections.values())
y=yaml.safe_load('flag: yes\nid: 00123\ndate: 2026-01-02\n')
assert y["flag"] is True and y["id"]==83 and str(y["date"])=="2026-01-02" and type(y["date"]) is not str
q=strict_yaml('flag: "yes"\nid: "00123"\ndate: "2026-01-02"\n')
assert all(type(x) is str for x in q.values())
strings_v=Draft202012Validator({"type":"object","required":["flag","id","date"],
    "properties":{key:{"type":"string"} for key in ("flag","id","date")}})
assert not strings_v.is_valid(y) and strings_v.is_valid(q)
assert v.is_valid(strict_json('{"cap":10}')) and v.is_valid(strict_yaml('cap: 10'))
assert math.isnan(json.loads('{"x":NaN}')["x"]) and math.isinf(json.loads('{"x":1e9999}')["x"])
collision=yaml.safe_load('yes: a\ntrue: b\n')
assert collision=={True:"b"}
result={"pyyaml":yaml.__version__,"legacy_json_and_yaml_duplicate_overwritten":True,
        "post_parse_schema_valid":True,"legacy_yaml_scalar_types":{k:type(val).__name__ for k,val in y.items()},
        "legacy_yaml_scalar_values":{k:str(val) for k,val in y.items()},"yaml_boolean_key_collision":True,
        "legacy_json_nan_and_exponent_overflow_nonfinite":True,"strict_boundary_rejections":rejections,
        "quoted_scalar_strings":q,"scalar_schema_rejects_unquoted_conversion":True,"valid_positive_profile":True}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
