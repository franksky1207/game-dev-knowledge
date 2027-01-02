#!/usr/bin/env python3
"""Synthetic two-column math-like document; local English OCR only."""
import csv,io,json,subprocess,tempfile,hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
F=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
OUT=Path(__file__).parent
truth=[["Question A","Compute x² + y²","Token 0O1l","Value −3.5"],["Question B","Read μ = 3","Ratio 1/2","Token l1O0"]]
im=Image.new('RGB',(960,500),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype(str(F),29)
for col,lines in enumerate(truth):
    for i,line in enumerate(lines):
        d.text((48+col*480,55+i*75),line,font=font,fill='black')
im.save(OUT/'fixture.png')
def ocr(path,mode,scale=1,offset=0):
    text=subprocess.check_output(['tesseract',str(path),'stdout','-l','eng','--psm',str(mode),'tsv'],stderr=subprocess.DEVNULL,text=True)
    words=[]
    for row in csv.DictReader(io.StringIO(text),delimiter='\t'):
        if row['level']=='5' and row['text'].strip() and float(row['conf'])>=0:
            x=int(row['left'])/scale+offset;y=int(row['top'])/scale
            words.append(dict(text=row['text'],confidence=round(float(row['conf']),3),x=round(x,2),y=round(y,2),column=int(x>=480),line_key=[row[k] for k in ('block_num','par_num','line_num')]))
    return words
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    cases=[]
    for m in (3,6,11):
        cases.append(dict(label=f'whole_psm{m}',words=ocr(OUT/'fixture.png',m)))
    for scale in (1,.45):
        words=[]
        for col in (0,1):
            crop=im.crop((col*480,0,(col+1)*480,500))
            if scale!=1:crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
            fn=tmp/f'col{col}.png';crop.save(fn)
            words+=ocr(fn,6,scale,col*480)
        cases.append(dict(label=f'known_regions_scale{scale}',words=words))
for c in cases:
    c['column_switches']=sum(a['column']!=b['column'] for a,b in zip(c['words'],c['words'][1:]))
    c['text']=' '.join(w['text'] for w in c['words'])
    c['exact_critical_tokens']={v:any(w['text']==v for w in c['words']) for v in ('x²','y²','0O1l','−3.5','μ','1/2','l1O0')}
    c['confidence_median']=sorted(w['confidence'] for w in c['words'])[len(c['words'])//2]
print(json.dumps(dict(version=subprocess.check_output(['tesseract','--version'],text=True).splitlines()[0],model_sha256=hashlib.sha256(Path('/usr/share/tesseract-ocr/5/tessdata/eng.traineddata').read_bytes()).hexdigest(),truth=truth,cases=cases),ensure_ascii=False,indent=2))
