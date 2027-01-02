#!/usr/bin/env python3
"""Only run with existing python-dateutil; no install required by core probe."""
import hashlib,inspect,json,importlib.metadata
from datetime import datetime
from dateutil.rrule import rrule, DAILY, MONTHLY
from dateutil.tz import gettz, datetime_exists
dist=importlib.metadata.distribution('python-dateutil')
zone=gettz('America/New_York')
daily=[dict(local=d.isoformat(),exists=datetime_exists(d)) for d in rrule(DAILY,count=3,dtstart=datetime(2026,3,7,2,30,tzinfo=zone))]
monthly=[d.isoformat() for d in rrule(MONTHLY,count=4,dtstart=datetime(2026,1,31))]
print(json.dumps(dict(version=dist.version,license=dist.metadata.get('License-Expression'),iter_source_text_sha256=hashlib.sha256(inspect.getsource(rrule._iter).encode()).hexdigest(),daily=daily,monthly=monthly),indent=2))
