#!/usr/bin/env python3
"""Original stdlib-only experiment: constraints, semantic scoring and deterministic item replay."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import gcd
from pathlib import Path
import hashlib
import json
import argparse
import random

VERSION = "slope-v1"
MIN, MAX = -4, 4
POINTS = tuple(product(range(MIN, MAX + 1), repeat=2))

def classify(a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    if not dx:
        return "vertical"
    if not dy:
        return "zero"
    if abs(dx) == abs(dy):
        return "unit"
    return "valid"

def options(a, b):
    if classify(a,b) != "valid":
        raise ValueError("invalid for this distractor family")
    f = Fraction(b[1]-a[1],b[0]-a[0])
    return {"correct": str(f), "reversed_sign": str(-f),
            "reciprocal":str(1/f), "negative_reciprocal":str(-1/f)}

def canonical(a,b):
    return tuple(sorted((a,b)))

def slope(a,b):
    return Fraction(b[1]-a[1], b[0]-a[0])

def construct_pool():
    """Construct from reduced slope p/q, positive displacement q*k, not random trial and error."""
    pool = defaultdict(set)
    for q in range(1, MAX-MIN+1):
        for p in range(MIN-MAX, MAX-MIN+1):
            if not p or gcd(abs(p),q) != 1 or abs(p) == q:
                continue
            for k in range(1, (MAX-MIN)//max(abs(p),q)+1):
                for a in POINTS:
                    b = (a[0]+q*k,a[1]+p*k)
                    if MIN <= b[0] <= MAX and MIN <= b[1] <= MAX:
                        pool[Fraction(p,q)].add(canonical(a,b))
    return pool

def stable_rng(seed, stream):
    digest = hashlib.sha256(f"{VERSION}:{seed}:{stream}".encode()).digest()
    return random.Random(int.from_bytes(digest, "big"))

def materialize(seed, pool):
    # Pick slope family first; presentation randomization independent.
    shape = stable_rng(seed,"model")
    family=shape.choice(sorted(pool))
    points=shape.choice(sorted(pool[family]))
    choices = list(options(*points).items())
    stable_rng(seed,"choice-order").shuffle(choices)
    return {"version":VERSION,"seed":seed,"points":points,
            "choices":[{"id":k,"value":v} for k,v in choices],
            "correctId":"correct"}

def score_choice(item, selected):
    ids = [v["id"] for v in item["choices"]]
    if len(selected)!=1 or selected[0] not in ids:
        return "invalid"
    return "correct" if selected[0] == item["correctId"] else "wrong"

def on_line(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1]) == (b[1]-a[1])*(p[0]-a[0])

def score_draw_line(ref, guess):
    # Independent domain validation: equal endpoints cannot describe a line.
    if guess is None or guess[0] == guess[1]:
        return "invalid"
    if any(p not in POINTS for p in guess):
        return "invalid"
    return "correct" if all(on_line(*ref,p) for p in guess) else "wrong"

def run():
    raw = list(combinations(POINTS,2))
    classes = Counter(classify(a,b) for a,b in raw)
    valid = set(canonical(a,b) for a,b in raw if classify(a,b)=="valid")
    pool = construct_pool()
    built = set.union(*pool.values())
    assert valid==built
    assert sum(len(v) for v in pool.values())==len(built)
    for a,b in built:
        assert len(set(options(a,b).values()))==4
    slope_pair_count=Counter(slope(*p) for p in valid)
    # Compare two sampling designs using 8192 independent seeded variants.
    naive=Counter()
    balanced=Counter()
    position=Counter()
    signatures=set()
    tests=Counter()
    samples=[0,1,2,3]
    for seed in range(8192):
        s=stable_rng(seed,"model")
        a,b=s.choice(sorted(valid))
        naive[str(slope(a,b))]+=1
        item=materialize(seed,pool)
        assert item==materialize(seed,pool)
        # Persist realized data so migration does not need to re-generate old questions.
        encoded=json.dumps(item,sort_keys=True)
        reloaded=json.loads(encoded)
        assert reloaded["version"]==VERSION
        assert reloaded["points"]==[list(p) for p in item["points"]]
        assert Fraction(next(v["value"] for v in item["choices"] if v["id"]=="correct"))==slope(*item["points"])
        assert len({Fraction(v["value"]) for v in item["choices"]})==4
        assert score_choice(reloaded,[])=="invalid"
        assert score_choice(reloaded,["unknown"])=="invalid"
        assert score_choice(reloaded,["correct","reciprocal"])=="invalid"
        for i,c in enumerate(item["choices"]):
            assert score_choice(reloaded,[c["id"]])==("correct" if c["id"]=="correct" else "wrong")
            tests["choice_response"]+=1
            if c["id"]=="correct": position[i]+=1
        tests["invalid_choice_response"]+=3
        # Trace, replay, semantic duplicate checks and graph input are different invariants.
        tests["replay_and_equivalence"]+=1
        balanced[str(slope(*item["points"]))]+=1
        signatures.add(tuple(item["points"]))

    graph=Counter()
    # Every legal pair yields correct with swapped endpoints, not correct for equal endpoints.
    for ref in sorted(built):
        assert score_draw_line(ref,ref)=="correct"
        assert score_draw_line(ref,ref[::-1])=="correct"
        assert score_draw_line(ref,(ref[0],ref[0]))=="invalid"
        graph["exact_and_reversed"]+=2
        graph["degenerate"]+=1
        on=[p for p in POINTS if on_line(*ref,p)]
        off=[p for p in POINTS if not on_line(*ref,p)]
        for pair in combinations(on,2):
            assert score_draw_line(ref,pair)=="correct"
            graph["all_equivalent_pairs"]+=1
        assert score_draw_line(ref,(on[0],off[0]))=="wrong"
        graph["wrong_line"]+=1
    assert score_draw_line(((0,0),(1,2)),((0,0),(5,10)))=="invalid"
    graph["outside_bounds"]+=1
    def summary(c):
        return {"min":min(c.values()),"max":max(c.values()),"histogram":dict(sorted(c.items()))}
    return {"experiment":"exact integer-grid slope variants; synthetic, not learner evidence",
            "generator":VERSION,"bounds":[MIN,MAX],"point_pairs":len(raw),
            "pair_classification":dict(classes),
            "valid_pairs":len(built),"invalid_option_family_pairs":len(raw)-len(built),
            "slope_families":len(pool),"family_pair_count":summary({str(k):v for k,v in slope_pair_count.items()}),
            "seed_sample_count":8192,"uniform_valid_pair_slope_sample":summary(naive),
            "uniform_slope_family_sample":summary(balanced),
            "balanced_distinct_point_pairs":len(signatures),
            "correct_choice_position":dict(sorted(position.items())),
            "response_checks":dict(tests),"graph_checks":dict(graph),
            "example_items":[materialize(s,pool) for s in samples]}

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args=parser.parse_args()
    data=json.dumps(run(),indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.write_text(data,encoding="utf-8")
    else:
        print(data,end="")
