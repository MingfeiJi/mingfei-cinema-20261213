"""Verify preview.mp4 on its own pixels & decoded AAC. Local, bounded-memory, no network.

The original performance log is not read by the animation or the detector.
It is used here to recover the expected note onsets and key positions independently.
Run after render.py. If mix.wav is absent, the mixer alone is rerun for correlation.
"""
import os, sys, json, hashlib, math, re, wave
from pathlib import Path
import subprocess as sp
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np
from scipy.signal import correlate
root=Path(__file__).resolve().parent.parent
os.chdir(root)
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
movie=Path('preview.mp4')
poster=Path('poster.jpg')
plan=json.loads(Path('src/timing.json').read_text())
perf=json.loads(Path('src/truth.json').read_text())
score=json.loads(Path('src/reference.js').read_text().split('=',1)[1].strip().strip(';'))
fps=plan['FPS']
sr=plan['sampleRate']
N=plan['frames']
def cue(name): return next(q for q in plan['cuts'] if q['name']==name)
def run(cmd): return sp.check_output(cmd)
def probe(name):
    return json.loads(run(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,pix_fmt,width,height,avg_frame_rate,nb_frames,channels,sample_rate,color_space,color_transfer,color_primaries:format=duration,size:format_tags=artist,comment,title',
        '-of','json',str(name)]))
meta=probe(movie)
v,a=meta['streams']
assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert v['width']==1080 and v['height']==1920 and fps==30
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==N
assert abs(float(meta['format']['duration'])-N/fps)<1/fps
assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==sr==44100
assert all(v[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
raw=movie.read_bytes()
assert 0<raw.index(b'moov')<raw.index(b'mdat')
del raw
credits=str(meta['format']['tags'])
for attribution in ['Alexander Holm','CC BY 3.0','采样模拟','可达鸭','鸣飞']:
    assert attribution in credits
cover=probe(poster)['streams'][0]
assert (cover['width'],cover['height'])==(1080,1920)
assert plan['posterFrame']<cue('mask')['frame']
ff=['ffmpeg','-nostdin','-hide_banner','-v','error','-threads','1','-i',str(movie),'-filter_threads','1']
# Check the actual JPEG against its intended opening frame too. Decoding the JPEG
# instead of comparing compressed bytes keeps this robust to ffmpeg point versions.
def thumbnail(cmd,extra):
    vals=run(cmd+['-vf',extra+'scale=270:480','-frames:v','1','-pix_fmt','rgb24',
                   '-threads:v','1','-f','rawvideo','-'])
    return np.frombuffer(vals,np.uint8).astype('float32')
jpeg=thumbnail(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(poster),'-filter_threads','1'],'')
frame=thumbnail(ff,'select=eq(n\\,'+str(plan['posterFrame'])+'),')
jpeg_mae=round(float(np.mean(np.abs(jpeg-frame))),3)
assert jpeg_mae<4,jpeg_mae
# Audio. Reconstruct the local master only if absent.
mix=Path('.cache/mix.wav')
if not mix.exists(): sp.check_call([sys.executable,'src/render.py','mix'])
with wave.open(str(mix),'rb') as f:
    assert f.getnchannels()==2 and f.getframerate()==sr and f.getnframes()==N*sr//fps
    buf=f.readframes(f.getnframes())
pcm=np.frombuffer(buf,'<i2').reshape((-1,2)).mean(axis=1)/32768
dec=np.frombuffer(run(ff+['-map','0:a','-ac','2','-ar',str(sr),'-threads:a','1','-f','f32le','-']),'<f4').reshape((-1,2))
assert len(dec)>=len(pcm) and len(dec)-len(pcm)<2048
assert np.isfinite(dec).all() and np.max(np.abs(dec))<1
mono=dec.mean(axis=1)
def sync(t):
    a=round((t-.015)*sr)
    length=round(.38*sr)
    lo=a-round(sr*.095)
    target=pcm[a:a+length]
    span=mono[lo:a+length+round(sr*.095)]
    lag=int(np.argmax(correlate(span,target,'valid',method='fft')))
    seg=span[lag:lag+length]
    return {'offsetSamples':int(lo+lag-a),'correlation':round(float(np.corrcoef(target,seg)[0,1]),6)}
alignment=[dict(name=q['name'],**sync(q['events'][0]['at'])) for q in plan['cuts']]
assert min(q['correlation'] for q in alignment)>.95 and max(abs(q['offsetSamples']) for q in alignment)<sr*.01,alignment
loudness=sp.run(['ffmpeg','-nostdin','-loglevel','info','-threads','1','-i',str(movie),'-vn',
   '-filter_threads','1','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
lufs=float(re.search(r'I:\s+(-?[\d.]+) LUFS',loudness)[1])
peak=float(re.search(r'Peak:\s+(-?[\d.]+) dBFS',loudness)[1])
assert peak<-.7 and -18<lufs<-12
def peak_bin(spectrum,n):
    lo=math.ceil(240*n/sr)
    k=int(lo+np.argmax(spectrum[lo:math.floor(1150*n/sr)]))
    x,y,z=np.log(np.maximum(1e-9,spectrum[k-1:k+2]))
    f=(k+.5*(x-z)/(x-2*y+z))*sr/n
    return float(f)
def attack(t):
    # The loudest sustained pitch can be the preceding note under the pedal.
    # Keep its raw value and also measure the positive spectral change at every attack.
    # The search band and two windows are identical for every event.
    n=32768
    d=round(.178*sr)
    def spectrum(start):
        segment=mono[start:start+d]
        return np.abs(np.fft.rfft(segment*np.hanning(d),n=n))
    after=spectrum(round((t+.052)*sr))
    before=spectrum(max(0,round((t-.19)*sr)))
    raw=peak_bin(after,n)
    freq=peak_bin(np.maximum(0,after-before),n)
    return raw,freq,round(69+12*math.log2(freq/440))
# Reconstruct notes strictly from the log, source identity and edit in/out points.
def expected(cut):
    for i,r in enumerate(perf):
        if not cut['start']<=r['t']<cut['end']: continue
        orig=cut['bank']=='original'
        midi=score[i]['m'] if orig else r['m']
        at=cut['frame']/fps + r['t'] - cut['start']
        blind=cut['name']=='mask'
        yield dict(name=cut['name'],position=i+1,midi=midi,expectedAt=round(at,6),
                   blind=blind,red=(not blind and not orig and midi!=score[i]['m']))
events=[]
for q in plan['cuts']:
    batch=list(expected(q))
    assert len(batch)==len(q['events'])
    for check,detected in zip(batch,q['events']):
        t=check['expectedAt']
        check['detectedAt']=round(detected['at'],6)
        check['estimatedHz']=round(detected['hz'],2)
        assert check['midi']==detected['pitch'] and check['position']==detected['index']+1
        assert abs(t-detected['at'])<.0335
        raw,freq,midi=attack(t)
        check.update(sustainedPeakHz=round(raw,2),attackPeakHz=round(freq,2),decodedMidi=midi)
        events.append(check)
bad_pitch=[e for e in events if e['midi']!=e['decodedMidi']]
print('Decoded melody',len(events)-len(bad_pitch),'/',len(events),bad_pitch,flush=True)
print('Alignment',alignment,flush=True)
print('Loudness',lufs,'LUFS',peak,'dBTP',flush=True)
# Decode and discard frames one by one. No screenshot of the source page is used for QC.
# Sample key colours, the masked two bars, the reveal ink and the two note markers.
def rect(frame,x1,y1,x2,y2):
    return frame[y1//4:y2//4,x1//4:x2//4]
def red_pixels(img):
    r,g,b=img.astype('int16').transpose((2,0,1))
    return int(((r-g>58)&(r-b>60)&(r>128)&(g<146)&(r-g>1.6*(g-b))).sum())
def xy(m):
    # Sample below the black keys and above the pitch caption for whites.
    steps=[0,.5,1,1.5,2,3,3.5,4,4.5,5,5.5,6]
    offset=steps[m%12]+7*(m//12-6)
    return int(410+82*offset),1356 if offset%1 else 1500
mids=[m for m in range(55,94) if 22<xy(m)[0]<1058]
# Probe the score from the encoded pixels as well as the keys. These are measured
# portrait locations, independent of the JS drawing routines. The loop spends no
# extra video pass on this test, and the hidden pass needs only the count ring.
positions={69:2.5,72:1.5,74:1,75:.5,76:.5,77:0,79:-.5}
def marks(pic,e):
    i=e['position']-1
    if e['name']=='finale': return
    if e['name'] in ('listen','mask'):
        x=(308,449,590,731,872)[i%5]
        y=(548,850)[i//5]
        number_y=y+229
        gap=30.2
        r0,r1=29,45
    else:
        x=(216,308,450,570,674,779,884)[i-3]
        y=550 if e['name'] in ('singleGood','compareGood') else 894
        number_y=y+(192 if i==5 else 194)
        gap=25.8
        r0,r1=(25,42) if i==5 else (22,37)
    note_y=round(y+gap*positions[e['midi']])
    px=rect(pic,x-8,note_y-8,x+8,note_y+8).astype(float)
    r,g,b=px.mean(axis=(0,1))
    if not e['blind']:
        e['coloredNotehead']=bool(r>110 and r-b>75 and r-g>38)
    gy,gx=np.ogrid[-12:13,-12:13]
    r,g,b=pic[number_y//4-12:number_y//4+13,x//4-12:x//4+13].astype(float).transpose(2,0,1)
    radius=4*np.sqrt(gx**2+gy**2)
    # Only the painted circumference is measured, ignoring the printed number inside.
    e['coloredRingPixels']=int(((radius>r0)&(radius<r1)&(r-b>60)&(r-g>23)&(r>108)&(g<194)).sum())
check_frames={round((e['expectedAt']+.131)*fps):e for e in events}
strips=[]
red_title=[];red_note=[];flat_score=[];diff=[]
prev=None
with sp.Popen(ff+['-map','0:v:0','-an','-vf','crop=1080:1600:0:0,scale=270:400',
    '-pix_fmt','rgb24','-threads:v','1','-f','rawvideo','-'],stdout=sp.PIPE) as pipe:
    for i in range(N):
        size=270*400*3
        raw=pipe.stdout.read(size)
        assert len(raw)==size
        pic=np.frombuffer(raw,np.uint8).reshape((400,270,3))
        if i in check_frames: marks(pic,check_frames[i])
        strip=[]
        for m in mids:
            x,y=xy(m)
            strip.append(rect(pic,x-10,y-8,x+10,y+8).mean(axis=(0,1)))
        strips.append(strip)
        red_title.append(red_pixels(rect(pic,416,275,555,389)))
        red_note.append(red_pixels(rect(pic,378,853,485,949)))
        score_region=rect(pic,78,516,932,1030)
        flat_score.append(int((score_region.mean(axis=-1)<86).sum()))
        if prev is not None:
            diff.append(round(float(np.mean(np.abs(pic.astype('int16')-prev))),4))
        prev=pic
    assert pipe.wait()==0
bands=np.stack(strips)
r,g,b=bands.transpose((2,0,1))
lit=(r-b>77)&(r>128)
red=(r-g>80)&(r-g>1.42*(g-b))&(r>135)
mask_start=cue('mask')['frame']
mask_end=cue('singleGood')['frame']
assert not lit[mask_start:mask_end].any(),np.argwhere(lit[mask_start:mask_end])
assert max(red_title[:270])==0
reveal=next(i for i,v in enumerate(red_title) if v>60)
reveal_flat=next(i for i,v in enumerate(red_note) if v>20)
assert 275<=reveal<=282 and 314<=reveal_flat<=318,(reveal,reveal_flat)
assert max(flat_score[mask_start:242])<min(flat_score[7:108])*.4,(max(flat_score[mask_start:242]),min(flat_score[7:108]))
def first_light(event):
    at=event['expectedAt']
    k=round(at*fps)
    m=event['midi']
    j=mids.index(m)
    at_probe=round((at+.131)*fps)
    found=[mids[q] for q in np.nonzero(lit[at_probe])[0]]
    red_seen=[mids[q] for q in np.nonzero(red[at_probe])[0]]
    ok=found==([] if event['blind'] else [m]) and red_seen==([m] if event['red'] else [])
    event.update(keyProbeFrame=at_probe,keyRead=found,correctKeyAndColor=ok)
    if not event['blind']:
        j0=next((i for i in range(max(0,k-1),k+6) if lit[i,j] and (not event['red'] or red[i,j])),None)
        event['firstKeyFrame']=j0
        event['firstKeyMs']=None if j0 is None else round((j0/fps-at)*1000,2)
    return ok
bad_keys=[e for e in events if not first_light(e)]
print('Read key lights',len(events)-len(bad_keys),'/',len(events),bad_keys,flush=True)
bad_marks=[e for e in events if e['name']!='finale' and (not e.get('coloredNotehead',True) or e.get('coloredRingPixels',0)<8)]
print('Score marks missing',bad_marks,flush=True)
assert not bad_keys and not bad_pitch and not bad_marks
assert not np.any(lit.sum(axis=1)>1)
red_runs=np.count_nonzero(np.diff(red.any(axis=1).astype(int),prepend=0)==1)
assert red_runs==2
latencies=[e['firstKeyMs'] for e in events if not e['blind']]
assert all(d is not None and abs(d)<1000/fps for d in latencies),latencies
summary={
    'rawPeakMatches':sum(round(69+12*math.log2(e['sustainedPeakHz']/440))==e['midi'] for e in events),
    'resolvedAttacks':len(events)-len(bad_pitch),
    'audioEvents':len(events),'hiddenNotes':sum(e['blind'] for e in events),
    'keyLit':len(latencies),'wrongRed':int(red_runs),'hiddenPassFramesNoKey':mask_end-mask_start,
    'visibleTitle6Frame':reveal,'visibleRedNoteFrame':reveal_flat,'posterFrame':plan['posterFrame'],
    'posterMeanAbsPixelDiff':jpeg_mae,
    'minKeyDelayMs':min(latencies),'medianKeyDelayMs':round(float(np.median(latencies)),2),
    'maxKeyDelayMs':max(latencies),'maxAbsoluteKeyOffsetMs':max(abs(t) for t in latencies),
    'litNoteheads':sum(e.get('coloredNotehead',False) for e in events),
    'countCircles':sum(e.get('coloredRingPixels',0)>=8 for e in events),'loudnessLUFS':lufs,'truePeakDbTP':peak,
    'maxAlignmentSamples':max(abs(q['offsetSamples']) for q in alignment),
    'minCorrelation':min(q['correlation'] for q in alignment),
    'visibleKeyAreasTested':len(mids),
    'meanClipFrameDiff':round(float(np.mean(diff)),3),'maxClipFrameDiff':max(diff),
    'maxMaskedScoreDarkPixels':max(flat_score[mask_start:242]),'minOpenScoreDarkPixels':min(flat_score[7:108])
}
assert summary['audioEvents']==37 and summary['hiddenNotes']==10 and summary['keyLit']==27
assert summary['meanClipFrameDiff']>0
print(summary,flush=True)
report={'movieSHA256':sha(movie),'coverSHA256':sha(poster),'info':meta,'faststart':True,'summary':summary,
        'sourcePCMSHA256Matches':hashlib.sha256(buf).hexdigest()==plan['mixSHA256'],
        'aacAlignment':alignment,'events':events}
Path('src/verification.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')

