#!/usr/bin/env python3
"""Bounded real Python work benchmark: paired order, negative/positive controls."""
import hashlib, json, math, os, random, resource, statistics, subprocess, sys, time, tracemalloc
DATA=json.dumps([{'id':i,'tag':str(i%31),'value':i*3,'name':f'item-{i}'} for i in range(12000)],separators=(',',':'))
EXPECTED=sum(i*3 for i in range(12000) if i%31==0)
def work(mode):
    rows=json.loads(DATA)
    if mode=='double_parse':
        extra=json.loads(DATA) # deliberately held until return
        assert len(extra)==len(rows)
    if mode=='wait':time.sleep(.004)
    return sum(row['value'] for row in rows if row['tag']=='0')
def one(mode,loops=3):
    cpu=time.process_time_ns();wall=time.perf_counter_ns()
    for _ in range(loops):assert work(mode)==EXPECTED
    return {'wall_ms':(time.perf_counter_ns()-wall)/1e6/loops,'cpu_ms':(time.process_time_ns()-cpu)/1e6/loops}
def median(nums):return statistics.median(nums)
def summarize(rows,field):
    ratios=[r['B'][field]/r['A'][field] for r in rows]
    # Descriptive bootstrap resample PAIRS, not individual timings.
    r=random.Random(71);n=len(ratios)
    samples=sorted(median([r.choice(ratios) for _ in range(n)]) for j in range(2000))
    return {'A_median':median([r['A'][field] for r in rows]),'B_median':median([r['B'][field] for r in rows]),
        'paired_median_ratio':median(ratios),'descriptive_bootstrap_95':[samples[49],samples[1949]],
        'B_slower_count':sum(x>1 for x in ratios)}
if len(sys.argv)>1 and sys.argv[1]=='mem':
    mode=sys.argv[2]
    # Independent fresh process, absolute Python allocation peak (DATA built before tracing).
    tracemalloc.start();assert work(mode)==EXPECTED
    now,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    print(json.dumps({'python_alloc_peak':peak,'after_return':now,'process_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
    sys.exit()
r=random.Random(20270103)
cases={}
for mode in ('baseline','double_parse','wait'):
    # Warm both implementations equally; no timings from warmup.
    for _ in range(3):assert work('baseline')==work(mode)==EXPECTED
    rows=[]
    orders=['AB','BA']*8;r.shuffle(orders)
    for order in orders:
        observed={}
        for key in order:observed[key]=one('baseline' if key=='A' else mode)
        rows.append({'order':order,**observed})
    cases[mode]={'pairs':rows,'wall':summarize(rows,'wall_ms'),'cpu':summarize(rows,'cpu_ms')}
mem={}
for mode in ('baseline','double_parse','wait'):
    mem[mode]=json.loads(subprocess.check_output([sys.executable,__file__,'mem',mode]))
print(json.dumps({'Python':sys.version.split()[0],'rows':12000,'data_bytes':len(DATA.encode()),'data_sha256':hashlib.sha256(DATA.encode()).hexdigest(),
 'expected':EXPECTED,'loops_per_timing':3,'warmups_per_mode':3,'order_seed':20270103,'cases':cases,'memory_separate_fresh_processes':mem},indent=2))
