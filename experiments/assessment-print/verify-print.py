from pathlib import Path
import json,argparse
from importlib.metadata import version
import fitz
from PIL import Image, ImageDraw
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
TEMP=None
ITEMS=[
 (1,2,False,5),(2,4,True,4),(3,3,False,7),(4,2,True,6),
 (5,5,False,5),(6,3,True,3),(7,18,True,10),(8,2,False,5)]
CSS='''
@page { size: A4; margin: 15mm 16mm 15mm; }
* { box-sizing:border-box; }
html { font-family:"Noto Sans CJK TC","Noto Sans",sans-serif; color:#162730; }
body { margin:0; font-size:11pt; line-height:1.55; }
header { border-bottom:1.5pt solid #255d6a;margin-bottom:5mm;padding-bottom:3mm; }
h1 { font-size:20pt;margin:0; }
h2 { font-size:13pt;font-weight:700;margin:0 0 2mm; break-after:avoid; color:#164655; }
h3 {font-size:12pt;margin:0 0 2mm;break-after:avoid;}
p { margin:0 0 2mm; widows:3;orphans:3; }
article { border-bottom:.6pt solid #aec0c5;padding:2mm 0 3mm;margin-bottom:3mm; }
figcaption { font-size:10pt;color:#344951; }
figure { margin:2mm 0 2mm; }
figure svg { display:block;width:80mm;height:44mm; }
.response-line { height:7mm;border-bottom:.6pt dotted #728a8d; }
.meta { color:#344951;font-size:10pt; }
.key { background:#edf2f3; padding:2mm; }
.keep article { break-inside:avoid; }
.segmented article:not(.long) { break-inside:avoid; }
.segmented article.long .task-block, .segmented figure { break-inside:avoid; }
'''
def figure(q):
    # Same data drives text alternative and SVG labels. No answer label.
    return f'''<figure><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 150" role="img" aria-label="座標平面：A位於原點，B位於橫軸正向，C在B點上方。">
    <rect width="280" height="150" fill="#eef6f7"/><g stroke="#93a9ad" stroke-width="1" fill="none"><path d="M30 15V128H265 M30 100H265 M70 15V128 M110 15V128 M150 15V128 M190 15V128 M230 15V128"/></g>
    <path d="M30 128L190 128L190 44Z" fill="#bee0e1" stroke="#206475" stroke-width="2"/><g fill="#162730" font-size="12"><text x="15" y="143">A</text><text x="197" y="143">B</text><text x="197" y="45">C</text></g></svg><figcaption>Q{q:02d}-圖：題目的座標關係示意。</figcaption></figure>'''
def render(mode,teacher=False):
    a=['<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><title>可列印圖文練習驗證</title><style>',CSS,'</style></head>',f'<body class="{mode}"><header><h1>圖文推理練習</h1><p class="meta">版面技術樣本 ｜ '+('教師核對版' if teacher else '學生作答版')+' ｜ 紙張 A4</p></header><main>']
    for q,n,fig,lines in ITEMS:
        a.append(f'<article class="{"long" if q==7 else ""}"><h2>Q{q:02d}-題　圖文推理 {q}</h2>')
        if q==7 and mode=="segmented":
            a.append('<div class="task-block">')
        for i in range(n):
            a.append(f'<p>資料 {i+1}：請依指定條件整理已知量，再描述兩個變數之間的關係。說明推理過程，並檢查結論是否符合圖示與文字條件。</p>')
            if i==1 and fig:a.append(figure(q))
            if q==7 and mode=="segmented" and i in [5,11]:
                a.append('</div><div class="task-block"><h3>Q07-續　下一小題</h3>')
        if q==7 and mode=="segmented":
            a.append('</div><div class="task-block"><h3>Q07-續　作答區</h3>')
        a.append(f'<p class="meta">Q{q:02d}-作答</p>')
        a.extend('<div class="response-line" aria-hidden="true"></div>' for _ in range(lines))
        a.append(f'<p class="meta">Q{q:02d}-完</p>')
        if q==7 and mode=="segmented":a.append('</div>')
        if teacher:a.append(f'<p class="key">Q{q:02d}-解答　私人驗證碼 KEY-TOKEN-{q:02d}；本頁為版面技術樣本，非正式題庫。</p>')
        a.append('</article>')
    return ''.join(a)+'</main></body></html>'
def inspect(path):
    doc=fitz.open(path)
    ptext=[p.get_text() for p in doc]
    marker={}
    for q,n,fig,lines in ITEMS:
        labels=['題','作答','完']+(['圖'] if fig else [])
        marker[str(q)]={x:[i+1 for i,t in enumerate(ptext) if f'Q{q:02d}-{x}' in t] for x in labels}
    assert all(len(v)==1 for item in marker.values() for v in item.values()),marker
    overflow=[]
    for i,p in enumerate(doc):
        for block in p.get_text('blocks'):
            # text only; 15mm/16mm margin nominal; allow 3pt rounding tolerance.
            if block[6]==0 and (block[0]<42 or block[1]<39 or block[2]>p.rect.width-42 or block[3]>p.rect.height-39):
                overflow.append([i+1,tuple(round(x,2) for x in block[:4]),block[4][:35]])
    reader=PdfReader(path)
    root=reader.trailer['/Root']
    def walk(x, seen):
        obj=x.get_object() if hasattr(x,'get_object') else x
        if isinstance(obj,list):
            for v in obj:yield from walk(v,seen)
        elif isinstance(obj,dict):
            oid=(x.idnum,x.generation) if hasattr(x,'idnum') else id(obj)
            if oid in seen:return
            seen.add(oid)
            yield obj
            if '/K' in obj:yield from walk(obj['/K'],seen)
    structure=list(walk(root.get('/StructTreeRoot'),set()))
    tags=[str(obj.get('/S')) for obj in structure if '/S' in obj]
    alts=[str(obj.get('/Alt')) for obj in structure if '/Alt' in obj]
    key_count=sum(t.count('KEY-TOKEN-') for t in ptext)
    return dict(pages=len(doc),markers=marker,split_short=sum(x['題']!=x['完'] for k,x in marker.items() if k!='7'),split_figures=sum(x['題']!=x['圖'] for x in marker.values() if '圖'in x),long_continuation_pages=[i+1 for i,t in enumerate(ptext) if 'Q07-續'in t],text_overflow=overflow,answer_key_count=key_count,tagged='/StructTreeRoot'in root,language=str(root.get('/Lang')),title_count=tags.count('/H1'),h2_count=tags.count('/H2'),h3_count=tags.count('/H3'),figure_count=tags.count('/Figure'),alt_count=len(alts),alt_content=alts[:1])
def contact_sheet(paths):
    thumb_w=250; margin=12
    rows=[]
    for label,path in paths:
        doc=fitz.open(path)
        images=[]
        for p in doc:
            pix=p.get_pixmap(matrix=fitz.Matrix(.7,.7),alpha=False)
            img=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
            img.thumbnail((thumb_w,360))
            images.append(img)
        rows.append((label,images))
    width=(thumb_w+margin)*max(len(x) for _,x in rows)+margin
    height=(390+margin)*len(rows)+margin
    sheet=Image.new('RGB',(width,height),'#dce6e8')
    draw=ImageDraw.Draw(sheet)
    for row,(label,imgs) in enumerate(rows):
        y=row*(390+margin)+margin
        draw.text((margin,y),label,fill='#162730')
        for j,img in enumerate(imgs):
            sheet.paste(img,(margin+j*(thumb_w+margin),y+20))
    sheet.save(TEMP/'assessment-print.preview.jpg',quality=86,optimize=True)
def main():
    global TEMP
    parser=argparse.ArgumentParser()
    parser.add_argument('--chrome',required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    TEMP=args.output_dir
    TEMP.mkdir(parents=True,exist_ok=True)
    results={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.chrome,args=['--no-sandbox'])
        browser_version=browser.version
        for mode,teacher in [('auto',False),('keep',False),('segmented',False),('segmented',True)]:
            name=mode+('-teacher' if teacher else '-student')
            h=render(mode,teacher)
            assert ('KEY-TOKEN-' in h)==teacher
            page=browser.new_page()
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('**/*',lambda route:route.abort())
            page.set_content(h,wait_until='load')
            page.evaluate('document.fonts.ready')
            path=TEMP/(name+'.pdf')
            page.pdf(path=path,prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
            page.close()
            result=inspect(path)
            result['js_errors']=errors
            result['source_key_absent']=not ('KEY-TOKEN-' in h)
            assert result['answer_key_count']==(len(ITEMS) if teacher else 0),result
            assert not result['text_overflow'],result
            assert result['tagged'] and result['h2_count']==8 and result['alt_count']>=4,result
            results[name]=result
        hidden=browser.new_page()
        hidden_html='<h1>Student example</h1><p style="color:white;background:white">WHITE-KEY-TEST</p><p style="display:none">HIDDEN-KEY-TEST</p>'
        hidden.set_content(hidden_html)
        hidden_path=TEMP/'hidden-negative.pdf'
        hidden.pdf(path=hidden_path,print_background=True)
        with fitz.open(hidden_path) as pdf:
            hidden_text=pdf[0].get_text()
        hidden_negative={'white_in_source': 'WHITE-KEY-TEST' in hidden.content(),'display_none_in_source':'HIDDEN-KEY-TEST' in hidden.content(),'white_in_pdf_text':'WHITE-KEY-TEST' in hidden_text,'display_none_in_pdf_text':'HIDDEN-KEY-TEST' in hidden_text}
        hidden.close()
        assert hidden_negative=={'white_in_source':True,'display_none_in_source':True,'white_in_pdf_text':True,'display_none_in_pdf_text':False},hidden_negative
        browser.close()
    assert results['segmented-student']['split_short']==0
    assert results['segmented-student']['split_figures']==0
    assert results['segmented-student']['long_continuation_pages']
    contact_sheet([(x,TEMP/(x+'.pdf')) for x in results])
    with fitz.open(TEMP/'segmented-student.pdf') as doc:
        imgs=[]
        for p in (doc[6],doc[7]):
            pix=p.get_pixmap(matrix=fitz.Matrix(1.4,1.4),alpha=False)
            imgs.append(Image.frombytes('RGB',[pix.width,pix.height],pix.samples))
        detail=Image.new('RGB',(sum(x.width for x in imgs)+16,imgs[0].height),'#dce6e8')
        detail.paste(imgs[0],(0,0));detail.paste(imgs[1],(imgs[0].width+16,0))
        detail.save(TEMP/'assessment-print.detail.jpg',quality=86,optimize=True)
    final={'chromium':browser_version,'playwright':version('playwright'),'pypdf':version('pypdf'),'pymupdf':version('PyMuPDF'),'mode_results':results,'hidden_answer_negative':hidden_negative}
    (TEMP/'assessment-print.results.json').write_text(json.dumps(final,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({name:{k:r[k] for k in ['pages','split_short','split_figures','long_continuation_pages','alt_count','answer_key_count']} for name,r in results.items()},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
