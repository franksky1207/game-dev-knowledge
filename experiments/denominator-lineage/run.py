from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import pandas as pd

# Synthetic distinct participants, categorical group labels and three independent outcome states.
p = pd.DataFrame([
    ("r1", "A", "k1", "eligible", 1),
    ("r2", "A", "k2", "eligible", 0),
    ("r3", "A", "k3", "eligible", None),
    ("r4", "B", "k4", "eligible", 1),
    ("r5", "B", "k5", "ineligible", 1),
    ("r6", None, None, "eligible", 0),
    ("r7", "B", "orphan", "unknown", None),
    ("r8", "C", "k8", "eligible", None),
], columns=["id", "group", "key", "eligibility", "result"])
p["result"] = p["result"].astype("Int64")
p["group"] = pd.Categorical(p["group"], categories=["A", "B", "C", "D"])
d = pd.DataFrame([("k1", "valid"), ("k1", "duplicated"), ("k2", "valid"), ("k3", "valid"),
                  ("k4", "valid"), ("k5", "valid"), (None, "unknown"), ("k8", "valid")],
                 columns=["key", "label"])

unsafe = p.merge(d, how="left", on="key", indicator=True)
assert len(unsafe) == 9 and unsafe.loc[unsafe.id == "r6", "_merge"].iat[0] == "both"
try:
    p.merge(d, how="left", on="key", validate="m:1")
except pd.errors.MergeError:
    duplicate_rejected = True
else:
    raise AssertionError("duplicate lookup accepted")
lookup = d[(d.label != "duplicated") & d.key.notna()].copy()
safe = p.merge(lookup, how="left", on="key", validate="m:1", indicator=True)
assert set(safe.id) == set(p.id) and safe.id.is_unique and len(safe) == 8
assert set(safe.loc[safe._merge != "both", "id"]) == {"r6", "r7"}
with sqlite3.connect(":memory:") as c:
    p[["id", "key"]].to_sql("p", c, index=False)
    d.to_sql("d", c, index=False)
    sql_null_match = c.execute("SELECT count(d.label) FROM p LEFT JOIN d ON p.key=d.key WHERE p.id='r6'").fetchone()[0]
assert sql_null_match == 0

eligible = p[p.eligibility == "eligible"]
group = eligible.groupby("group", observed=True, dropna=False).result
stats = group.agg(["size", "count", "sum"]).rename(columns={"size": "eligible", "count": "known", "sum": "default_sum"})
stats["strict_sum"] = group.sum(min_count=1)
assert int(stats.eligible.sum()) == 6 and int(stats.known.sum()) == 4
assert int(eligible.groupby("group", observed=True, dropna=True).size().sum()) == 5
# Empty category can get a 0 sum even with min_count=1; count is authoritative for display.
all_categories = eligible.groupby("group", observed=False, dropna=False).result
empty_sum = all_categories.sum(min_count=1).loc["D"]
multi = eligible.assign(wave=pd.Categorical(["X"] * len(eligible), categories=["X", "Y"]))
multi_group = multi.groupby(["group", "wave"], observed=False, dropna=False).result
multi_empty_sum = multi_group.sum(min_count=1).loc[("A", "Y")]
assert int(multi_group.size().loc[("A", "Y")]) == 0 and int(multi_empty_sum) == 0
assert int(all_categories.size().loc["D"]) == 0
assert int(stats.loc["A", "default_sum"]) == 1 and pd.isna(stats.loc["C", "strict_sum"])

def rows(frame):
    return json.loads(frame.to_json(orient="records", force_ascii=False))
def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
def membership(ids):
    return digest(sorted(ids))
known = eligible[eligible.result.notna()]
correct_rate = int(known.result.sum()) / len(known)
naive_zero_rate = int(eligible.result.fillna(0).sum()) / len(eligible)
complete_by_group = stats[stats.known > 0]
unweighted = float((complete_by_group.default_sum / complete_by_group.known).mean())
assert correct_rate == 0.5 and naive_zero_rate == 1/3 and unweighted == 0.5
# Separate subset makes unweighted versus weighted distinctly different.
groups_ab = complete_by_group.loc[["A", "B"]]
weighted_ab = int(groups_ab.default_sum.sum()) / int(groups_ab.known.sum())
unweighted_ab = float((groups_ab.default_sum / groups_ab.known).mean())
assert weighted_ab == 2/3 and unweighted_ab == .75
same_size_wrong_members = list(known.id)
same_size_wrong_members[-1] = "r5"
assert len(same_size_wrong_members) == len(known) and membership(same_size_wrong_members) != membership(known.id)
receipt = {
    "profile": "synthetic-rate-v1", "input_projected_rows_sha256": digest(rows(p)),
    "input_schema": {"group_categories": list(p.group.cat.categories), "outcome": str(p.result.dtype)},
    "lookup_sha256": digest(rows(lookup)), "membership": {
        "input": {"size": len(p), "sha256": membership(p.id)},
        "eligible": {"size": len(eligible), "sha256": membership(eligible.id)},
        "known": {"size": len(known), "sha256": membership(known.id)}},
    "excluded": {"eligibility_unknown": ["r7"], "ineligible": ["r5"],
                 "outcome_unknown": ["r3", "r8"]},
    "join": {"unmatched": ["r6", "r7"], "duplicate_policy": "reject"},
    "lineage": {"result": "direct aggregation", "eligibility": "indirect filter",
                "group": "indirect group", "key": "indirect join"},
}
result = {
    "pandas": pd.__version__, "python": ".".join(map(str,sys.version_info[:3])),
    "unsafe_join_rows": len(unsafe), "safe_join_rows": len(safe),
    "duplicate_rejected": duplicate_rejected, "pandas_null_matched": True,
    "sqlite_null_matched": bool(sql_null_match), "group_dropna_rows": 5,
    "group_keepna_rows": 6, "stats": rows(stats.reset_index()),
    "unobserved_single_category_min_count_sum": None if pd.isna(empty_sum) else int(empty_sum),
    "unobserved_multikey_category_min_count_sum": int(multi_empty_sum),
    "known_rate": correct_rate, "fill_unknown_zero_rate": naive_zero_rate,
    "A_B_weighted_rate": weighted_ab, "A_B_unweighted_mean_of_rates": unweighted_ab,
    "unchanged_row_count_masks_wrong_membership": True, "receipt": receipt,
}
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2, ensure_ascii=False))
