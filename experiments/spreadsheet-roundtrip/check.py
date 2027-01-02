import csv,io,json,zipfile,datetime,decimal,xml.etree.ElementTree as ET
import openpyxl,pandas as pd
from openpyxl import Workbook,load_workbook
from openpyxl.utils.datetime import WINDOWS_EPOCH,MAC_EPOCH,to_excel,from_excel
from openpyxl.cell._writer import _set_attributes

def jsonable(value):
    if isinstance(value,(datetime.datetime,datetime.date,datetime.time,datetime.timedelta,decimal.Decimal)):return str(value)
    return value
w=Workbook();s=w.active
cases={
 'A1':('identity-as-num',1234567890123456789,'@'),
 'A2':('identity-as-text','1234567890123456789','@'),
 'A3':('leading-zero-id','00123','@'),
 'A4':('numeric-displayed-leading-zero',123,'00000'),
 'A5':('explicit-empty','',None),
 'A6':('missing',None,None),
 'A7':('formula-distinct','=1+2',None),
 'A8':('literal-equals','=1+2','@'),
 'A9':('date-serial-59',59,'yyyy-mm-dd'),
 'A10':('date-serial-60',60,'yyyy-mm-dd'),
 'A11':('decimal-authority',decimal.Decimal('0.1234567890123456789'),None),
 'A12':('exact-decimal-text','0.1234567890123456789','@'),
 'A13':('true-zero',0,None),
 'A14':('literal-NA','NA','@'),
}
for coordinate,(_,value,fmt) in cases.items():
    c=s[coordinate];c.value=value
    if fmt:c.number_format=fmt
    if coordinate=='A8':c.data_type='s'
buf=io.BytesIO();w.save(buf);w.close()
normal=load_workbook(io.BytesIO(buf.getvalue()),data_only=False)
cached=load_workbook(io.BytesIO(buf.getvalue()),data_only=True)
with zipfile.ZipFile(io.BytesIO(buf.getvalue())) as z:
    root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    cells={c.attrib['r']:c for c in root.findall('.//s:c',ns)}
rows=[]
for pos,(label,value,fmt) in cases.items():
    c=normal.active[pos];row=cells.get(pos)
    rows.append({'cell':pos,'case':label,'inputType':type(value).__name__,'input':jsonable(value),'loadedType':type(c.value).__name__,'loaded':jsonable(c.value),'cellType':c.data_type,'numberFormat':c.number_format,'cached':jsonable(cached.active[pos].value),'xmlType':row.attrib.get('t') if row is not None else None,'xmlValue':row.findtext('s:v',default=None,namespaces=ns) if row is not None else None,'xmlFormula':row.findtext('s:f',default=None,namespaces=ns) if row is not None else None})
assert normal.active['A1'].value!=cases['A1'][1]
assert normal.active['A2'].value==cases['A2'][1]
assert normal.active['A3'].value=='00123' and normal.active['A4'].value==123
assert normal.active['A5'].value is None and normal.active['A6'].value is None
assert normal.active['A7'].data_type=='f' and cached.active['A7'].value is None
assert normal.active['A8'].data_type=='s' and cached.active['A8'].value=='=1+2'
assert normal.active['A9'].value==normal.active['A10'].value
assert normal.active['A13'].value==0 and normal.active['A14'].value=='NA'
normal.close();cached.close()
# Same date serials shift by epoch; preserve the explicitly stated date/time convention.
date=datetime.date(2027,1,3)
epochs={'windows1900':to_excel(date,WINDOWS_EPOCH),'mac1904':to_excel(date,MAC_EPOCH),'difference':to_excel(date,WINDOWS_EPOCH)-to_excel(date,MAC_EPOCH)}
assert epochs['difference']==1462
sio=io.StringIO();csv.writer(sio).writerows([['id','state','value'],['00123','blank',''],['00456','unknown',None],['00078','literal','NA'],['00009','value','0']]);text=sio.getvalue()
rows_csv=list(csv.reader(io.StringIO(text)))
default=pd.read_csv(io.StringIO(text))
typed=pd.read_csv(io.StringIO(text),dtype=str,keep_default_na=False)
assert int(default['id'][0])==123
assert pd.isna(default['value'][2]) and typed['value'][2]=='NA'
assert typed['id'][0]=='00123'
assert rows_csv[1][2]==rows_csv[2][2]=='' # distinguish blank vs unknown only via explicit state field
def clean_record(df):
    return [{k:None if pd.isna(v) else (v.item() if hasattr(v,'item') else v) for k,v in row.items()} for row in df.to_dict('records')]
print(json.dumps({'openpyxl':openpyxl.__version__,'pandas':pd.__version__,'xlsxRows':rows,'dateEpochs':epochs,'csvRaw':rows_csv,'pandasDefault':clean_record(default),'pandasTyped':clean_record(typed),'scope':'synthetic workbook and CSV bytes in memory, actual library read/write and OOXML XML; no Excel/Office GUI formula execution or external data'},ensure_ascii=False,indent=2))
