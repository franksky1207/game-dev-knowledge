#!/usr/bin/env python3
"""Synthetic historical timezone cases. No scheduling of real events."""
from datetime import datetime,date,timedelta,timezone
import calendar,json,sys
from pathlib import Path
from zoneinfo import ZoneInfo
UTC=timezone.utc
ny=ZoneInfo('America/New_York')
def iso(d):return d.isoformat()
def valid_instants(local,z):
    # Dedup by instant not datetime equality in same time zone.
    inst={}
    for fold in (0,1):
        a=local.replace(tzinfo=z,fold=fold)
        u=a.astimezone(UTC); rt=u.astimezone(z)
        if rt.replace(tzinfo=None)==local:inst[iso(u)]=iso(rt)
    return inst
gap=datetime(2026,3,8,2,30)
fold=datetime(2026,11,1,1,30)
gaps=[]
for f in (0,1):
    a=gap.replace(tzinfo=ny,fold=f)
    gaps.append(dict(request=iso(a),roundtrip=iso(a.astimezone(UTC).astimezone(ny))))
f0=fold.replace(tzinfo=ny,fold=0);f1=fold.replace(tzinfo=ny,fold=1)
periods=[]
for d in (date(2026,3,7),date(2026,10,31)):
    start=datetime.combine(d,datetime.min.time()).replace(hour=9,tzinfo=ny)
    civil=start+timedelta(days=1); elapsed=(start.astimezone(UTC)+timedelta(hours=24)).astimezone(ny)
    periods.append(dict(start=iso(start),civil_next=iso(civil),utc_24h_next=iso(elapsed),civil_delta_seconds=(civil.astimezone(UTC)-start.astimezone(UTC)).total_seconds(),python_same_tz_delta=(civil-start).total_seconds()))
# Monthly day 31: skip vs clamp-to-month-last; anchored versus iterative clamp.
anchor=31; iterative=31; months=[]
for m in range(1,7):
    last=calendar.monthrange(2026,m)[1]
    iterative=min(last,iterative)
    months.append(dict(month=m,skip=anchor if anchor<=last else None,anchored_clamp=min(last,anchor),iterated_clamp=iterative))
zonefile=next((p for p in [Path('/usr/share/zoneinfo/tzdata.zi'),Path('/usr/share/lib/zoneinfo/tzdata.zi')] if p.exists()),None)
result=dict(python=sys.version.split()[0],tzdata=zonefile.read_text().splitlines()[0] if zonefile else 'unknown',gap_valid=valid_instants(gap,ny),gap_roundtrips=gaps,fold_valid=valid_instants(fold,ny),fold_same_tz_equal=f0==f1,fold_same_tz_seconds=(f1-f0).total_seconds(),fold_utc_seconds=(f1.astimezone(UTC)-f0.astimezone(UTC)).total_seconds(),fold_python_dict_size=len({f0:1,f1:2}),daily=periods,monthly=months)
assert not result['gap_valid'] and len(result['fold_valid'])==2 and result['fold_utc_seconds']==3600 and result['fold_python_dict_size']==1
assert [p['civil_delta_seconds'] for p in periods]==[23*3600,25*3600]
assert months[2]['anchored_clamp']==31 and months[2]['iterated_clamp']==28
print(json.dumps(result,ensure_ascii=False,indent=2))
