"""Original synthetic geometric fixtures, no external assets."""
import hashlib
import io
import itertools
import json
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageOps, ImageEnhance
from scipy.fft import dctn
import PIL, scipy

def sha(data): return hashlib.sha256(data).hexdigest()

def lum(img, size):
    return np.asarray(img.convert("L").resize(size, Image.Resampling.LANCZOS), dtype=np.float64)

def features(img):
    v = lum(img, (8, 8))
    g = lum(img, (9, 8))
    f = dctn(lum(img, (32, 32)), norm="ortho")[:8,:8]
    # Simplified, original versions: not bit compatible with an upstream product.
    return {'mean8': v > v.mean(), 'edge8': g[:,1:] > g[:,:-1],
            'dct8': f > np.median(f)}

def dist(x,y): return int(np.count_nonzero(x!=y))
def encode(img,fmt='PNG', **kwargs):
    s=io.BytesIO();img.save(s,format=fmt,**kwargs);return s.getvalue()

def im_from(bytes_): return Image.open(io.BytesIO(bytes_)).convert('RGBA')
def normalized_rgb(img,bg):
    return Image.alpha_composite(Image.new('RGBA',img.size,bg),img).convert('RGB')

base=Image.new('RGBA',(128,128),(0,0,0,0))
draw=ImageDraw.Draw(base)
draw.ellipse((13,19,80,86),fill=(213,59,39,255))
draw.rectangle((48,59,104,102), fill=(47,120,215,255))
draw.polygon([(60,14),(94,18),(109,49),(72,48)],fill=(233,203,70,255))

# Exact grayscale remapping per pixel guarantees same luminance while changing hues.
gray=base.convert('L')
hue=base.copy()
hue.putdata([(l,l,l,a) for l,a in zip(gray.get_flattened_data(),base.getchannel('A').get_flattened_data())])
# An alpha-only variant changes what is visible, while raw RGB remains the same.
alpha=base.copy();alpha.putalpha(ImageChops.invert(base.getchannel('A')))
# Transparent source pixels may carry different irrelevant RGB values (once rendered).
hidden=base.copy()
hidden.putdata([(12,250,165,0) if a==0 else (r,g,b,a) for r,g,b,a in base.get_flattened_data()])
# Source bytes differ because of compression, dimensions and formats.
images={
    'base':base,
    'same_pixels_png_level0': im_from(encode(base,compress_level=0)),
    'same_pixels_png_level9': im_from(encode(base,compress_level=9)),
    'scaled_to_256':base.resize((256,256), Image.Resampling.LANCZOS),
    'same_luminance_gray':hue,
    'alpha_inverted_only':alpha,
    'hidden_rgb_diff':hidden,
    'shifted_8px':ImageChops.offset(base,8,0),
    'flipped':ImageOps.mirror(base),
    'cropped':base.crop((12,8,116,108)),
    'jpeg75_composite_light':Image.open(io.BytesIO(encode(normalized_rgb(base,'white'),'JPEG',quality=75))).convert('RGBA'),
}
ref=features(base)
ref_render=features(normalized_rgb(base,'white'))
ref_dark=features(normalized_rgb(base,'black'))
rows={}
for name,img in images.items():
    pix=sha(img.size[0].to_bytes(4,'big')+img.size[1].to_bytes(4,'big')+img.tobytes())
    raw=features(img)
    light=features(normalized_rgb(img,'white')); dark=features(normalized_rgb(img,'black'))
    rows[name]={'size':img.size,'same_rgba_pixel_hash':pix==sha(base.size[0].to_bytes(4,'big')+base.size[1].to_bytes(4,'big')+base.tobytes()),
        'raw_gray_hamming':{k:dist(raw[k],ref[k]) for k in raw},
        'on_white_hamming':{k:dist(light[k],ref_render[k]) for k in light},
        'on_black_hamming':{k:dist(dark[k],ref_dark[k]) for k in dark},
        'render_equal_white':img.size==base.size and normalized_rgb(img,'white').tobytes()==normalized_rgb(base,'white').tobytes(),
        'render_equal_black':img.size==base.size and normalized_rgb(img,'black').tobytes()==normalized_rgb(base,'black').tobytes()}
# Chain effect: threshold-neighbors not equivalence classes.
chain=[np.array([int(i<j) for i in range(64)]) for j in [0,4,8]]
chain_result=[dist(x,y) for x,y in itertools.combinations(chain,2)]
baseline_bytes=encode(base,compress_level=0);alt_bytes=encode(base,compress_level=9)
assert sha(baseline_bytes)!=sha(alt_bytes)
assert rows['same_luminance_gray']['raw_gray_hamming']==dict.fromkeys(ref,0)
assert rows['alpha_inverted_only']['raw_gray_hamming']==dict.fromkeys(ref,0)
assert rows['hidden_rgb_diff']['render_equal_white'] and rows['hidden_rgb_diff']['render_equal_black']
assert not rows['hidden_rgb_diff']['same_rgba_pixel_hash']
assert chain_result==[4,8,4]
print(json.dumps({'tools':{'Pillow':PIL.__version__,'SciPy':scipy.__version__,'numpy':np.__version__},'byte_sizes':[len(baseline_bytes),len(alt_bytes)],'rows':rows,'chain_0_4_8_distances':chain_result},ensure_ascii=False,indent=2))
