#!/usr/bin/env python3
"""Original, isolated HTTP contract examples; no third-party libs."""
import json, threading, http.client
from http.server import HTTPServer, BaseHTTPRequestHandler
class Provider:
    def __init__(self,mode,balance):
        self.mode=mode; self.balance=balance; self.receipts={}
    def request(self,id,amount):
        if id in self.receipts:
            code=200 if self.receipts[id]==amount else 409
            b=self.balance
            result='replayed' if code==200 else 'mismatch'
        elif amount>self.balance:
            code,b,result=422,self.balance,'insufficient'
        else:
            code,b,result=200,self.balance-amount,'created'
            self.receipts[id]=amount
            if self.mode!='lie':self.balance=b
        if self.mode=='type-only-wrong':
            b+=999
        data={'status':result,'balance':b}
        if self.mode in ('additive','lie','type-only-wrong','rename'):data.update(amount=amount,version=2)
        if self.mode=='rename':data['remaining']=data.pop('balance')
        return code,data
def call(mode,initial,requests,seed_receipts=None):
    provider=Provider(mode,initial)
    provider.receipts.update(seed_receipts or {})
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_): pass
        def do_POST(self):
            inp=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            status,result=provider.request(inp['id'],inp['amount'])
            data=json.dumps(result).encode()
            self.send_response(status);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    server=HTTPServer(('127.0.0.1',0),Handler)
    t=threading.Thread(target=server.serve_forever,kwargs={'poll_interval':0.02},daemon=True);t.start()
    responses=[]
    try:
        for id,amount in requests:
            c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=2)
            c.request('POST','/purchase',json.dumps({'id':id,'amount':amount}),{'Content-Type':'application/json'})
            r=c.getresponse();responses.append((r.status,json.loads(r.read())));c.close()
        return responses,{'balance':provider.balance,'receipts':provider.receipts.copy()}
    finally:server.shutdown();server.server_close();t.join(2)
# consumer contracts are written with chosen provider state, not copied from results
cases=[('new',100,[('order',20)],[(200,{'status':'created','balance':80})],{'balance':80,'receipts':{'order':20}}),
       ('insufficient',10,[('order',20)],[(422,{'status':'insufficient','balance':10})],{'balance':10,'receipts':{}})]
flow=('response-loss-retry',100,[('order',20),('order',20),('order',99)],
      [(200,{'status':'created','balance':80}),(200,{'status':'replayed','balance':80}),
       (409,{'status':'mismatch','balance':80})],{'balance':80,'receipts':{'order':20}})
def verify(actual,expected,mode,amount):
    code,body=actual; ecode,e=expected
    if mode=='exact-old':return code==ecode and body==e
    if mode=='shape-old':return code==ecode and isinstance(body.get('status'),str) and type(body.get('balance')) is int
    if mode=='old':return code==ecode and all(body.get(k)==v for k,v in e.items())
    if mode=='new':return verify(actual,expected,'old',amount) and body.get('version')==2 and body.get('amount')==amount
versions=['old','additive','rename','lie','type-only-wrong']
checks=[]
for version in versions:
    row={}
    for label,initial,requests,expected,authority in cases+[flow]:
        actual,actual_authority=call(version,initial,requests)
        contracts={client:all(verify(a,e,client,req[1]) for a,e,req in zip(actual,expected,requests)) for client in ('exact-old','shape-old','old','new')}
        row[label]={'received':actual,'contracts':contracts,'authority':actual_authority,'functional':actual_authority==authority}
    checks.append({'provider':version,'checks':row})
matrix={row['provider']:{client:all(row['checks'][c[0]]['contracts'][client] for c in cases)
                       for client in ('exact-old','shape-old','old','new')} for row in checks}
assert matrix['additive']['old'] and matrix['additive']['new'] and not matrix['additive']['exact-old']
assert matrix['old']['old'] and not matrix['old']['new']
assert not matrix['rename']['old']
assert matrix['lie']['old'] and matrix['lie']['new']
assert not next(x for x in checks if x['provider']=='lie')['checks']['new']['functional']
assert matrix['type-only-wrong']['shape-old'] and not matrix['type-only-wrong']['old']
# Independently observed provider precondition witness: success must be per-scenario,
# not merely a matching response. A missing setup can coincidentally match old state.
setup_cases=[]
for label,actual_before,receipts,receipt_observed in [
    ('fresh-correct',10,{},True),
    ('missing-coincidence',10,{},False),
    ('missing-stale-receipt',10,{'old-order':5},False),
    ('wrong-initial',100,{},False),
    ('callback-claims-ok-but-stale',10,{'old-order':5},True)
]:
    actual,authority=call('additive',actual_before,[('order',20)],receipts)
    matched=verify(actual[0],(422,{'status':'insufficient','balance':10}),'old',20)
    # This check observes pre-state inputs passed into isolated provider; a real implementation
    # must independently read actual data store rather than trust fixture parameters.
    pre_state_readback=(actual_before==10 and not receipts)
    setup_cases.append({'scenario':label,'actual_before':{'balance':actual_before,'receipts':receipts},
                        'setup_completion_witness':receipt_observed,'pre_state_readback':pre_state_readback,
                        'matched_response':matched,'trusted_fixture':receipt_observed and pre_state_readback and matched})
assert [s['trusted_fixture'] for s in setup_cases]==[True,False,False,False,False]
assert sum(s['matched_response'] for s in setup_cases)==4
print(json.dumps({'matrix_interaction_examples':matrix,'actual_http_checks':checks,'setup_negative_controls':setup_cases},indent=2))
