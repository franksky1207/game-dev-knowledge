"""Procedural sine/noise calibration only. No music, no audio files retained."""
import math, subprocess, tempfile, wave, json,sys
from pathlib import Path
import numpy as np
SR=48000
N=48000
# Seeded nonmusical wide-band low-level noise marker aids delay estimation.
t=np.arange(N)/SR
rng=np.random.default_rng(32)
sig=.25*np.sin(2*np.pi*440*t)+.06*rng.uniform(-1,1,N)
# periodic pilot + random markers: not a music composition.
source=np.rint(sig*32767).astype('<i2')
def run(args):
    return subprocess.check_output(args,stderr=subprocess.DEVNULL)
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    inp=root/'reference.wav'
    with wave.open(str(inp),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(source.tobytes())
    res={}
    for fmt in ['m4a','aac']:
        out=root/f'derived.{fmt}'
        subprocess.check_call(['ffmpeg','-hide_banner','-loglevel','error','-i',str(inp),'-c:a','aac','-b:a','128k',str(out)])
        dec=np.frombuffer(run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(out),'-f','f32le','-ac','1','-ar',str(SR),'-']),dtype='<f4')
        # correlation of reference random noise marker via differencing to reduce tone ambiguity, 0..2048 search.
        refs=np.diff(source[:12000].astype(float)/32768)
        best=(-1,None)
        for delay in range(2049):
            if len(dec)<delay+12000:break
            v=np.diff(dec[delay:delay+12000].astype(float));r=float(np.dot(refs,v)/(np.linalg.norm(refs)*np.linalg.norm(v)))
            if r>best[0]:best=(r,delay)
        delay=best[1]
        res[fmt]={'encoded_bytes':out.stat().st_size,'decoded_samples':len(dec),'alignment_delay_samples':delay,'marker_correlation':round(best[0],6),'samples_after_expected_tail':len(dec)-delay-N,
        'first_packet':json.loads(run(['ffprobe','-v','error','-select_streams','a:0','-show_packets','-read_intervals','%+#1','-of','json',str(out)]))['packets'][0]}
        # avoid directory variable metadata, only package sample fields.
    if '--browser' in sys.argv:
        browser=json.loads(subprocess.check_output(['node',str(Path(__file__).resolve().parent/'browser-decode.cjs'),str(inp),str(root/'derived.m4a'),str(root/'derived.aac')]))
        (Path(__file__).resolve().parent/'browser-results.json').write_text(json.dumps(browser,indent=2)+'\n')
        print('browser',json.dumps(browser,indent=2))
    result={'source_samples':N,'source_sample_rate':SR,'ffmpeg':run(['ffmpeg','-version']).decode().splitlines()[0],'results':res}
    (Path(__file__).resolve().parent/'codec-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
