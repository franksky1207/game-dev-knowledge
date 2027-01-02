from PIL import Image,ImageDraw,ImageFont
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
from io import BytesIO
import subprocess,json,re
from pathlib import Path
import sympy as S
import matplotlib
from itertools import combinations

X=S.Symbol('x')
# Original authored formulas. Semantic values come from explicit independent ASTs, never from OCR text.
CASES=[
 ('power',r'x^{2}',X**2),
 ('double',r'2x',2*X),
 ('subscript',r'x_{2}',None),
 ('suffix',r'x2',None),
 ('frac_whole',r'\frac{1}{x+1}',1/(X+1)),
 ('frac_partial',r'\frac{1}{x}+1',1/X+1),
 ('root_whole',r'\sqrt{x+1}',S.sqrt(X+1)),
 ('root_partial',r'\sqrt{x}+1',S.sqrt(X)+1),
 ('neg_square',r'-x^2',-X**2),
 ('square_neg',r'(-x)^2',(-X)**2),
 ('ratio_nested',r'\frac{1}{\frac{x}{2}}',2/X),
 ('ratio_other',r'\frac{\frac{1}{x}}{2}',1/(2*X)),
 ('division_alt',r'1/(x+1)',1/(X+1)),
 ('power_alt_markup',r'x^2',X**2),
]
def png(formula, dpi=180):
    buffer=BytesIO()
    math_to_image('$'+formula+'$',buffer,prop=FontProperties(size=28),dpi=dpi,format='png',color='black')
    buffer.seek(0)
    im=Image.open(buffer).convert('RGBA')
    bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im)
    out=Image.new('RGB',(bg.width+36,bg.height+36),'white')
    out.paste(bg.convert('RGB'),(18,18));return out

def ocr(im,psm):
    b=BytesIO(); im.save(b,format='PNG')
    r=subprocess.run(['tesseract','stdin','stdout','-l','eng','--psm',str(psm)],input=b.getvalue(),capture_output=True,check=True)
    return ' '.join(r.stdout.decode().split())

def main():
    out={'matplotlib':matplotlib.__version__,'sympy':S.__version__,
         'tesseract':subprocess.run(['tesseract','--version'],capture_output=True,check=True,text=True).stdout.splitlines()[0],
         'cases':[],'different_semantic_collisions':[],'visual_same_markup_aliases':[],'structure_loss_counterexamples':[]}
    images=[]
    for name,latex,expr in CASES:
        im=png(latex); images.append(im)
        out['cases'].append({'name':name,'authored_latex':latex,'PSM7':ocr(im,7),'PSM6':ocr(im,6),
                             'image_size':im.size,'value_at_3':None if expr is None else str(expr.subs(X,3))})
    # Deliberately unsafe flattening as a controlled counterexample, not a recognizer.
    def flatten(latex):
        return re.sub(r'[{}^_()]','',re.sub(r'\\(?:frac|sqrt)','',latex))
    for i,j in combinations(range(len(CASES)),2):
        a,b=CASES[i],CASES[j]
        if images[i].tobytes()==images[j].tobytes() and images[i].size==images[j].size:
            out['visual_same_markup_aliases'].append([a[0],b[0]])
        if a[2] is not None and b[2] is not None and a[2].subs(X,3)!=b[2].subs(X,3):
            if flatten(a[1])==flatten(b[1]):
                out['structure_loss_counterexamples'].append({'pair':[a[0],b[0]],'flattened':flatten(a[1]),
                    'values':[str(a[2].subs(X,3)),str(b[2].subs(X,3))]})
            for mode in ['PSM7','PSM6']:
                if out['cases'][i][mode]==out['cases'][j][mode]:
                    out['different_semantic_collisions'].append({'pair':[a[0],b[0]],'mode':mode,'recognized':out['cases'][i][mode]})
    assert len(out['structure_loss_counterexamples'])>=4
    font=ImageFont.truetype('DejaVuSans.ttf',16)
    header=ImageFont.truetype('DejaVuSans.ttf',22)
    canvas=Image.new('RGB',(930,80+120*len(CASES)),'#f7f8f9');d=ImageDraw.Draw(canvas)
    d.text((16,15),'Authored formula / generic OCR text (Tesseract 5.5.0)',fill='black',font=header)
    for i,(record,im) in enumerate(zip(out['cases'],images)):
        y=66+i*120
        d.rounded_rectangle((8,y,920,y+112),radius=6,fill='white')
        if im.width>320 or im.height>104:
            im=im.copy();im.thumbnail((310,104))
        canvas.paste(im,(20,y+(112-im.height)//2))
        d.text((355,y+12),record['name'],fill='#192739',font=font)
        d.text((355,y+40),'PSM7: '+repr(record['PSM7']),fill='#334155',font=font)
        d.text((355,y+65),'PSM6: '+repr(record['PSM6']),fill='#334155',font=font)
    canvas.save(Path(__file__).with_name('comparison.png'))
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
