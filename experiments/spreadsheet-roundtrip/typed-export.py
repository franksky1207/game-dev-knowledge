"""Original small typed interchange profile, no real Office or external data."""
import csv, decimal, io, json
from openpyxl import Workbook,load_workbook
rows=[
 {'id':'00123','kind':'present','raw':'0.00'},
 {'id':'00456','kind':'missing','raw':None},
 {'id':'00078','kind':'absent','raw':None},
 {'id':'00009','kind':'text','raw':'NA'},
 {'id':'01234','kind':'text','raw':''},
 {'id':'9999999999999999999','kind':'present','raw':'0.1234567890123456789'},
]
# Value classification is authoritative, not inferred from display string.
headers=['id','kind','raw']
kinds={'present','missing','absent','text'}
def decode(entries):
    values=[]
    for item in entries:
        if not isinstance(item['id'],str) or not item['id'].isdigit():raise ValueError('identity-type')
        k,v=item['kind'],item['raw']
        if k not in kinds:raise ValueError('kind')
        if k in ('missing','absent'):
            if v not in (None,''):raise ValueError('nonempty-missing')
            v=None
        elif k=='text':
            if v is None:v='' # specific contract: empty text not missing when kind='text'
            if not isinstance(v,str):raise ValueError('text-type')
        elif k=='present':
            if not isinstance(v,str):raise ValueError('exact-decimal-type')
            decimal.Decimal(v)
            # keep exact author representation as string; calculation may use separate display numeric
        values.append({'id':item['id'],'kind':k,'raw':v})
    if len({x['id'] for x in values})!=len(values):raise ValueError('duplicate')
    return values
def emit_xlsx(entries):
    w=Workbook();s=w.active;s.append(headers)
    for i,item in enumerate(entries,2):
        for j,k in enumerate(headers,1):
            c=s.cell(i,j,value=item[k]);c.number_format='@'
            if item[k] is not None:c.data_type='s'
    out=io.BytesIO();w.save(out);w.close();return out.getvalue()
def read_xlsx(data):
    w=load_workbook(io.BytesIO(data),data_only=False);output=[]
    for rr in list(w.active.iter_rows())[1:]:
        if any(c.data_type=='f' for c in rr):w.close();raise ValueError('unexpected-formula')
        output.append(dict(zip(headers,[c.value for c in rr])))
    w.close();return decode(output)
def emit_csv():
    f=io.StringIO();writer=csv.DictWriter(f,fieldnames=headers);writer.writeheader();writer.writerows(rows);return f.getvalue()
def read_csv(s):return decode(list(csv.DictReader(io.StringIO(s))))
def modify_xlsx(buf,change):
    w=load_workbook(io.BytesIO(buf));change(w.active);out=io.BytesIO();w.save(out);w.close();return out.getvalue()
def attempt(name,f):
    try:
        decoded=f()
        return {'name':name,'status':'same' if decoded==rows else 'different','decoded':decoded}
    except ValueError as e:return {'name':name,'status':'rejected','reason':str(e)}

xlsx=emit_xlsx(rows)
tests=[attempt('typed-xlsx',lambda:read_xlsx(xlsx)),attempt('typed-csv',lambda:read_csv(emit_csv())),
 attempt('id-accidentally-numeric',lambda:read_xlsx(modify_xlsx(xlsx,lambda s:setattr(s['A2'],'value',123)))),
 attempt('precise-decimal-converted-to-number',lambda:read_xlsx(modify_xlsx(xlsx,lambda s:setattr(s['C7'],'value',0.1234567890123457)))),
 attempt('unexpected-formula',lambda:read_xlsx(modify_xlsx(xlsx,lambda s:setattr(s['C5'],'value','=1+2')))),
 attempt('changed-valid-text-id',lambda:read_xlsx(modify_xlsx(xlsx,lambda s:setattr(s['A2'],'value','123')))),
 attempt('changed-literal-null-state',lambda:read_xlsx(modify_xlsx(xlsx,lambda s:setattr(s['B6'],'value','missing'))))]
assert [x['status'] for x in tests]==['same','same','rejected','rejected','rejected','different','different']
print(json.dumps({'scope':'original typed profile, exact synthetic values strings for authority, no universal spreadsheets or actual Office reader, source rows comparison separate from validation', 'cases':tests},ensure_ascii=False,indent=2))
