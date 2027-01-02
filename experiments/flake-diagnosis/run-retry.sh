#!/bin/sh
set -eu
: "${PLAYWRIGHT_PATH:?Set installed playwright package absolute path (no new install required)}"
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp "$here/retry.spec.cjs" "$work/"
cd "$work"
rc=0
node "$PLAYWRIGHT_PATH/cli.js" test retry.spec.cjs --workers=1 --retries=2 --reporter=json --output=artifacts > report.json || rc=$?
python - "$rc" <<'PY'
import json,sys
r=json.load(open('report.json'))
tests=[]
for suite in r['suites']:
    for spec in suite['specs']:
        for t in spec['tests']:
            tests.append({'name':spec['title'],'outcome':t['status'],'attempts':[{k:v[k] for k in ('retry','status','workerIndex')} for v in t['results']]})
assert {t['name']: t['outcome'] for t in tests}=={'stable':'expected','first-failure-then-pass':'flaky','always-fail':'unexpected','not-executed':'skipped'}
assert int(sys.argv[1])==1
print(json.dumps({'runner':'Playwright Test','exit':int(sys.argv[1]),'stats':{k:r['stats'][k] for k in ('expected','skipped','unexpected','flaky')},'tests':tests},indent=2))
PY
