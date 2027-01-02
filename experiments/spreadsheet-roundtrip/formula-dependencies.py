"""Original formula reference/cache fixture; no arbitrary formula evaluation."""
import io,json,zipfile,xml.etree.ElementTree as ET
from openpyxl import Workbook, load_workbook
from openpyxl.formula.translate import Translator
from openpyxl.formula.tokenizer import Tokenizer
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def save(w):
    f=io.BytesIO();w.save(f);w.close();return f.getvalue()
def raw_cache_inject(raw,input_value,cached):
    source=zipfile.ZipFile(io.BytesIO(raw));out=io.BytesIO()
    # Deliberately construct stale cache in own fixture only, not production manipulation.
    with zipfile.ZipFile(out,'w') as dest:
        for file in source.infolist():
            data=source.read(file.filename)
            if file.filename=='xl/worksheets/sheet1.xml':
                root=ET.fromstring(data)
                c={el.attrib['r']:el for el in root.findall('.//s:c',NS)}
                c['B2'].find('s:v',NS).text=str(input_value)
                c['B4'].find('s:v',NS).text=str(cached)
                data=ET.tostring(root,encoding='utf-8')
            dest.writestr(file,data)
    source.close();return out.getvalue()
def author_workbook():
    w=Workbook();s=w.active;s.append(['stable ID','units']);s.append(['r-a',1]);s.append(['r-b',2]);s.append(['total','=SUM(B2:B3)']);return w
w=author_workbook();raw=save(w)
stale=raw_cache_inject(raw,10,3)
cached=load_workbook(io.BytesIO(stale),data_only=True)
formula=load_workbook(io.BytesIO(stale),data_only=False)
# The intended, known sum only; not evaluating an arbitrary formula string.
expected=cached.active['B2'].value+cached.active['B3'].value
assert formula.active['B4'].value=='=SUM(B2:B3)' and cached.active['B4'].value==3 and expected==12
stale_result={'formula':formula.active['B4'].value,'cached':cached.active['B4'].value,'independentExpected':expected,'matches':False}
cached.close();formula.close()
w=load_workbook(io.BytesIO(raw));s=w.active
s.insert_rows(2)
assert s['A3'].value=='r-a' and s['A4'].value=='r-b' and s['A5'].value=='total'
assert s['B5'].value=='=SUM(B2:B3)' # old reference left behind
naive=s['B5'].value
# Independently inspect known range token, resolve stable IDs against final logical placement.
token=[t.value for t in Tokenizer(naive).items if t.subtype=='RANGE'];assert token==['B2:B3']
sum_old_range=sum(s[k].value or 0 for k in ['B2','B3'])
expected_ids={s.cell(i,1).value:i for i in range(1,s.max_row+1)}
start,end=expected_ids['r-a'],expected_ids['r-b']
corrected='=SUM(B'+str(start)+':B'+str(end)+')'
assert corrected=='=SUM(B3:B4)'
s['B5']=corrected
final=load_workbook(io.BytesIO(save(w)),data_only=False)
assert final.active['B5'].value==corrected
movement={'movedTotalCell':'B5','unupdatedFormula':naive,'actualOldRangeIds':[final.active[k].value for k in ['A2','A3']], 'oldRangeKnownSum':sum_old_range, 'correctedFormulaFromStableIds':corrected,'knownExpected':3,'readback':final.active['B5'].value}
final.close()
# Relative translation is suitable for copying a formula displacement; not proof all dependencies were updated.
translated=Translator('=SUM(B2:B3)',origin='B4').translate_formula('B5')
assert translated==corrected
print(json.dumps({'scope':'true OOXML XML cache fault injection, true openpyxl row movement, known independent integer calculation only (not a spreadsheet formula engine)', 'staleCache':stale_result,'move':movement,'relativeTranslator':translated},ensure_ascii=False,indent=2))
