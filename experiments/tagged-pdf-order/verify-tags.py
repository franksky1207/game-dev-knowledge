from pathlib import Path
import json
from collections import Counter
from PIL import Image, ImageChops
from hashlib import sha256
from pypdf import PdfReader
base=Path(__file__).parent
rows=[]
for mode in ('semantic','css-reordered','visual-only'):
    r=PdfReader(base/(mode+'.pdf')); root=r.trailer['/Root']
    elements=[]; headings=[]
    def walk(x,h=None):
        if hasattr(x,'get_object'): x=x.get_object()
        if isinstance(x,list):
            for item in x: walk(item,h)
        elif isinstance(x,dict):
            typ=str(x.get('/S'))
            if typ!='None': elements.append(typ)
            if typ.startswith('/H') and typ[2:].isdigit():
                h={'role':typ,'mcids':[]}
                headings.append(h)
            if '/K' in x: walk(x['/K'],h)
        elif isinstance(x,int) and h is not None: h['mcids'].append(x)
    walk(root['/StructTreeRoot']['/K'])
    text='\n'.join(p.extract_text() for p in r.pages)
    order=sorted(('FIRST','SECOND'),key=text.index)
    assert len(r.pages)==1
    assert bool(root['/MarkInfo']['/Marked'])
    assert root['/Lang']=='zh-Hant'
    counts=Counter(elements)
    if mode=='visual-only':
        assert counts['/H1']==counts['/H2']==counts['/TH']==0
        assert len(headings)==0
    else:
        assert counts['/H1']==1 and counts['/H2']==2 and counts['/TH']==2
        assert [x['mcids'] for x in headings]==([[1],[3],[6]] if mode=='semantic' else [[1],[6],[3]])
    assert order==(['SECOND','FIRST'] if mode=='css-reordered' else ['FIRST','SECOND'])
    rows.append(dict(mode=mode,lang=root['/Lang'],marked=bool(root['/MarkInfo']['/Marked']),counts=counts,heading_mcids=headings,text_order=order,text=text))
a=Image.open(base/'semantic-1.png').convert('RGB');b=Image.open(base/'visual-only-1.png').convert('RGB')
assert ImageChops.difference(a,b).getbbox() is None
for row in rows:
    image_path=base/(row['mode']+'-1.png');row['raster_sha256']=sha256(image_path.read_bytes()).hexdigest()
rows[2]['raster_pixel_identical_to_semantic']=True
(base/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print([(x['mode'],x['counts'],x['heading_mcids'],x['text_order']) for x in rows])
