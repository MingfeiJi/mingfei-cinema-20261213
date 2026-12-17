"""Inspect the released MP4, then render just the critical one-second window three ways."""
from pathlib import Path
import subprocess as sp
import json,sys,hashlib
import numpy as np
def run(*args):
    return sp.check_output(list(map(str,args)))
def read(path,*args):
    return run('ffmpeg','-v','error','-xerror','-threads','2','-i',path,'-filter_threads','1',*args,'pipe:1')
def video(path):
    data=read(path,'-an','-vf','scale=320:180,crop=320:136:0:22','-pix_fmt','gray','-f','rawvideo')
    return np.frombuffer(data,np.uint8).reshape(-1,136,320)
def audio(path):
    return read(path,'-vn','-ar','48000','-ac','2','-f','s16le')
def check():
    src=Path("preview.mp4")
    meta=json.loads(run('ffprobe','-v','error','-show_format','-show_streams','-of','json',src))
    v,a=meta['streams']
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['r_frame_rate'])==(1920,1080,'h264','yuv420p','24/1')
    assert (v['color_space'],v['color_transfer'],v['color_primaries'])==('bt709',)*3
    assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
    assert abs(float(a['duration'])-float(v['duration']))<1/24
    assert float(meta['format']['duration'])==56.
    with src.open('rb') as f:prefix=f.read(2000000)
    assert 0<prefix.index(b'moov')<prefix.index(b'mdat')
    print(f"1080p H.264 / AAC | faststart | {src.stat().st_size/1000000:.1f} MB")
    y=video(src)
    assert len(y)==1344
    # Match the poster to an actual movie frame. A custom --poster can move this frame.
    still=video('poster.jpg')
    assert len(still)==1
    differences=[]
    for start in range(0,len(y),32):
        differences.extend(abs(y[start:start+32].astype(np.int16)-still).mean(axis=(1,2)))
    best=int(np.argmin(differences))
    print('poster frame',best,'at',round(best/24,3),'s / grayscale error',round(differences[best],3))
    assert differences[best]<4.
    assert (y[552:660].mean()>20 and y[660:768].mean()>12)
    print('night means',np.round([y[552:660].mean(),y[660:768].mean()],2))
    # Check the delivered frame, not the light source. Follow each contact on
    # the front annulus for a few frames around the corresponding piano note.
    answer=[]
    for t,x,vpos in [(49.35,381,741),(49.82,559,729),(50.96,871,597)]:
        c,r=round(x/6),round(vpos/6)
        f=round(24*t)
        window=y[f-4:f+4,r-2:r+3,c-2:c+3]
        gain=float(window[3:6].max())-float(window[:2].max())
        answer.append(gain)
    print('last three glints, luma gain',answer)
    assert min(answer)>10
    delta=np.concatenate([np.abs(np.diff(y[k:k+33].astype(np.int16),axis=0)).mean(axis=(1,2))
                          for k in range(0,len(y),32)])
    assert (delta[31:-55]>0).all()
    print('decoded frames',len(y),' / differences across boundaries',np.round(delta[np.array([132,276,420,552,660,768,960,1104])-1],2))
    print('largest picture changes at frames',np.argsort(-delta)[:10]+1)
    print('mean luma by second',np.round(y.reshape(56,-1).mean(axis=1),1))
    wav=np.frombuffer(audio(src),dtype=np.int16).astype(float)/32768
    assert abs(len(wav)/96000-56)<.023
    rms=lambda v: round(10*np.log10(np.mean(v**2)+1.e-12),2)
    print('PCM peak',round(20*np.log10(np.max(np.abs(wav))),2),'RMS',rms(wav),'27-28.5s RMS',rms(wav[27*96000:round(28.5*96000)]))
    assert np.max(np.abs(wav))<.9999 and rms(wav[27*96000:round(28.5*96000)])<-48
    # Demodulate D5, A5 and E5 at the three final accents so picture-only
    # changes cannot mask a shifted or missing audio track.
    mono=wav.reshape(-1,2).mean(axis=1)
    size=4320
    gains=[]
    for sec,key in [(49.35,74),(49.82,81),(50.96,76)]:
        frequency=440*2**((key-69)/12)
        window=np.hanning(size)*np.exp(2j*np.pi*frequency*np.arange(size)/48000)
        def level(start):
            s=round(start*48000)
            return abs(np.dot(window,mono[s:s+size]))
        gains.append(20*np.log10((level(sec+.012)+1.e-8)/(level(sec-.119)+1.e-8)))
    print('last three notes, gain in dB',np.round(gains,2))
    assert min(gains)>3.
def variants():
    sp.run(['make'],check=True)
    sp.run(['clang++','-std=c++17','checks.cpp','-o','.build/test'],check=True)
    sp.run(['.build/test'],check=True)
    audio_hashes=[]
    images=[]
    for name,options in [('normal',[]),('dolly',['--camera','1.35']),('sun',['--light','6'])]:
        path=Path('.build')/(name+'.mp4')
        sp.run([sys.executable,'render.py','--start','33.75','--end','34.75','--width','640','--samples','2','--out',str(path),*options],check=True)
        y=video(path).astype(float)
        assert len(y)==24
        images.append(y)
        audio_hashes.append(hashlib.sha256(audio(path)).hexdigest())
    assert len(set(audio_hashes))==1
    print('Identical stereo PCM across three renders:',audio_hashes[0])
    for i in [1,2]:
        change=np.abs(images[i]-images[0]).mean(axis=(1,2))
        assert (change>1).all()
        print('mean absolute luma difference',round(change.mean(),3))
if __name__=='__main__':
    if '--variants' not in sys.argv:check()
    if '--master' not in sys.argv:variants()
