"""Normalize the 59 s stereo mix, then mux the existing video, preserving its frames."""
from pathlib import Path
import json,subprocess as S,sys,os
target='../成片/从汴河到星海-人物重制.mp4'
meta=['-metadata','title=从汴河到星海','-metadata','comment=Salamander Grand Piano v3 by Alexander Holm. Piano samples were trimmed, pitched, arranged, reverberated and mixed. https://archive.org/details/SalamanderGrandPianoV3 · CC BY 3.0 https://creativecommons.org/licenses/by/3.0/']
S.run(['ffmpeg','-nostdin','-y','-v','error','-i','silent.mp4','-i','final.m4a','-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart']+meta+['movie.mp4'],check=True)
v=json.loads(S.check_output(['ffprobe','-v','error','-show_streams','-print_format','json','movie.mp4']))['streams']
assert len(v)==2 and int(v[0]['nb_frames'])==1770 and v[0]['width']==1920 and v[0]['height']==1080 and v[1]['channels']==2 and all(abs(float(s['duration'])-59)<.03 for s in v)
S.run(['ffmpeg','-nostdin','-v','error','-xerror','-i','movie.mp4','-f','null','-'],check=True)
os.replace('movie.mp4',target)
print(target,Path(target).stat().st_size)
