#!/usr/bin/env python3
"""Original SQLite invariant fixtures. No external DB engines or generated arbitrary SQL."""
import collections,json,random,sqlite3
rng=random.Random(20270103)
def bag(rows):return collections.Counter(map(tuple,rows))
def query(c,s):return c.execute(s).fetchall()
PREDICATES=['x>1','x=y','x BETWEEN 0 AND 2','x IN (1,NULL)','NOT (x=0)']
def py_pred(x,y,p):
 if p=='x>1':return None if x is None else x>1
 if p=='x=y':return None if x is None or y is None else x==y
 if p=='x BETWEEN 0 AND 2':return None if x is None else 0<=x<=2
 if p=='x IN (1,NULL)':return True if x==1 else None
 if p=='NOT (x=0)':return None if x is None else x!=0
 raise ValueError(p)
counts=collections.Counter();first={}
for i in range(8):
 c=sqlite3.connect(':memory:')
 c.execute('CREATE TABLE t(id INTEGER PRIMARY KEY, category TEXT, x INTEGER, y INTEGER, active INTEGER NOT NULL)')
 data=[(j,['a','b','a'][j%3],rng.choice([None,-1,0,1,2,3]),rng.choice([None,0,1,2]),rng.choice([0,1])) for j in range(40)] if i<7 else []
 c.executemany('INSERT INTO t VALUES(?,?,?,?,?)',data)
 c.execute('CREATE INDEX idx_x ON t(x)')
 base='SELECT category,x FROM t WHERE active=1'
 for p in PREDICATES:
  expected=bag(query(c,base))
  yes=base+' AND ('+p+')';no=base+' AND NOT ('+p+')';unknown=base+' AND ('+p+') IS NULL'
  assert bag(query(c,yes+' UNION ALL '+no+' UNION ALL '+unknown))==expected
  counts['tlp_valid']+=1
  # independent Python 3VL and bag, not invoking SQL pred for expected.
  truth=bag((cat,x) for _,cat,x,y,a in data if a==1 and py_pred(x,y,p) is True)
  assert bag(query(c,yes))==truth
  counts['python_truth']+=1
  # Two bad transformations and a COUNT() mistaken for true-only count.
  for label,sql in [('missing_null',yes+' UNION ALL '+no),('distinct_union',yes+' UNION '+no+' UNION '+unknown)]:
   if bag(query(c,sql))!=expected:
    counts[label]+=1; first.setdefault(label,{'case':i,'predicate':p,'expected_rows':sum(expected.values()),'actual_rows':len(query(c,sql))})
  n=query(c,'SELECT COUNT(*) FROM t WHERE active=1 AND ('+p+')')[0][0]
  alt=query(c,'SELECT COALESCE(SUM(CASE WHEN ('+p+') THEN 1 ELSE 0 END),0) FROM t WHERE active=1')[0][0]
  assert n==alt==sum(truth.values())
  counts['norec_like_valid']+=1
  wrong=query(c,'SELECT COUNT('+p+') FROM t WHERE active=1')[0][0]
  if wrong!=n:
   counts['count_predicate_wrong']+=1;first.setdefault('count_predicate_wrong',{'case':i,'predicate':p,'expected':n,'actual':wrong})
  # actual plan variation with and without forced index: compare bag, not incidental order.
  a='SELECT category,x FROM t INDEXED BY idx_x WHERE active=1 AND ('+p+')'
  b='SELECT category,x FROM t NOT INDEXED WHERE active=1 AND ('+p+')'
  assert bag(query(c,a))==bag(query(c,b))==truth
  counts['plan_equal']+=1
  planA=query(c,'EXPLAIN QUERY PLAN '+a);planB=query(c,'EXPLAIN QUERY PLAN '+b)
  if planA!=planB:counts['different_plan']+=1;first.setdefault('plan_example',{'case':i,'predicate':p,'indexed':planA,'not_indexed':planB})
  # Predicate-based mutation of rows: independently compare stable ids then rollback.
  ids={row[0] for row in query(c,'SELECT id FROM t WHERE active=1 AND ('+p+')')}
  c.execute('SAVEPOINT mutation')
  affected={row[0] for row in query(c,'UPDATE t SET category="updated" WHERE active=1 AND ('+p+') RETURNING id')}
  assert ids==affected
  c.execute('ROLLBACK TO mutation');c.execute('RELEASE mutation')
  counts['update_match']+=1
  # Verify the rollback actually restored all rows.
  assert query(c,'SELECT id,category,x,y,active FROM t ORDER BY id')==data
 c.close()
# Same total count and distinct values, but different multiplicities: actual DB result.
c=sqlite3.connect(':memory:')
left=query(c,"SELECT 'a' UNION ALL SELECT 'a' UNION ALL SELECT 'b'")
right=query(c,"SELECT 'a' UNION ALL SELECT 'b' UNION ALL SELECT 'b'")
c.close()
same_cardinality_and_set=len(left)==len(right) and set(left)==set(right)
assert same_cardinality_and_set and bag(left)!=bag(right)
print(json.dumps({'SQLite':sqlite3.sqlite_version,'seed':20270103,'datasets':8,'predicates':PREDICATES,'counts':dict(counts),'first_counterexamples':first,'bag_counterexample':{'left':left,'right':right,'same_count_and_distinct':same_cardinality_and_set,'same_bag':bag(left)==bag(right)}},indent=2))
