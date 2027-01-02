from pathlib import Path
from pypdf import PdfReader
from hashlib import sha256
import json
base=Path(__file__).parent
rows=[]
for mode in ('tags-only','outline'):
    r=PdfReader(base/(mode+'.pdf'));root=r.trailer['/Root']
    def flatten_outline(items,depth=0):
        out=[]
        for item in items:
            if isinstance(item,list):out.extend(flatten_outline(item,depth+1))
            else:out.append(dict(title=item.title,depth=depth,page=r.get_destination_page_number(item)+1))
        return out
    outline=flatten_outline(r.outline)
    named={name:r.get_destination_page_number(dest)+1 for name,dest in r.named_destinations.items()}
    links=[]
    for i,p in enumerate(r.pages):
        for ref in p.get('/Annots',[]):
            a=ref.get_object()
            if a.get('/Subtype')=='/Link':
                links.append(dict(page=i+1,destination=a['/Dest'],target_page=named[a['/Dest']],struct_parent=int(a['/StructParent'])))
    images=[sha256((base/f'{mode}-{i}.png').read_bytes()).hexdigest() for i in (1,2)]
    assert bool(root['/MarkInfo']['/Marked']) and len(r.pages)==2
    assert named=={'/first-example':1,'/second-example':2}
    assert [(e['page'],e['target_page']) for e in links]==[(1,2),(2,1)]
    if mode=='tags-only':assert not outline
    else:assert [(e['title'],e['depth'],e['page']) for e in outline]==[('第一章 基礎',0,1),('案例',1,1),('第二章 實證',0,2),('案例',1,2)]
    rows.append(dict(mode=mode,marked=True,outline=outline,named=named,links=links,raster_sha256=images))
assert rows[0]['raster_sha256']==rows[1]['raster_sha256']
(base/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(rows)
