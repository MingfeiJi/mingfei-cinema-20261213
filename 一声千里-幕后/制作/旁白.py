"""可选的普通话讲解试音。只用模型内置声音，另存「试音」，保留原始分轨。
本次选择的 14 条音频已放在 声音/录音。重剪时无需安装模型。重新生成时，音色、语速和停顿可能变化。
请安装 mlx-audio 0.6.10 和 soundfile ，用 MODEL 指定本机下载的模型目录。
模型为 mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit，版本 41d3337e8b7f2843a75841595fc14e4b9a7a4b96。
"""
from pathlib import Path
import sys,os,json,datetime
import soundfile as sf,numpy as np
import mlx.core as mx
from mlx_audio.tts.utils import load_model
base=Path(__file__).resolve().parent.parent
cache=base/'试音';cache.mkdir(exist_ok=True)
m=load_model(Path(os.getenv('MODEL','model')).resolve())
mx.set_cache_limit(150*1024*1024)
lines=[
 ('初见','先记住这双眼睛。这是她在第一版里的样子。',28421),
 ('同机位','同一个机位，再走近一次。',28421),
 ('定脸','对着三个角度的图，先把眼睛、鼻底和下巴的位置定准。',28421),
 ('因果','那她为什么要回头呢？',28421),
 ('回应','先动的是眼睛，然后才是肩膀。',72369),
 ('敲船','船上敲了两下。第三声，会从哪儿传来呢？',72369),
 ('对听','你听，哪一个音变了？',28421),
 ('星河','五条谱线，变成了四十六万八千个光点。',72369),
 ('探测器','顺着镜头，飞进星空。',28421),
 ('还记得','还记得船上那两声吗？',72369),
 ('留意','看左下角。',72369),
 ('等花','她卖了一天的花，唯独这一枝不卖。',72369),
 ('雕塑','接着，用素胎检查轮廓。',72369),
 ('网格','看这些金线。她一眨眼，金线就跟着动。',72369),
]
def take(name,text,seed,voice,temp):
 f=cache/f'{name}-{voice}-{seed}.wav'
 if f.exists():return
 mx.random.seed(seed)
 feeling='请用清晰标准的普通话自然叙述。像一位资深纪录片解说员，语气安静、亲切，保持明亮的共鸣。语速自然匀速，专业配音棚录音。'
 x=m.generate_custom_voice(text=text,speaker=voice,language='chinese',instruct=feeling,temperature=temp,max_tokens=149,verbose=False,top_k=38,top_p=.92,repetition_penalty=1.05)
 seq=[];rate=24000
 for t in x:
  rate=t.sample_rate
  seq.append(np.array(t.audio).squeeze())
 a=np.concatenate(seq)
 assert len(a)>6000 and np.isfinite(a).all()
 sf.write(f,a,rate,subtype='PCM_24')
 print(datetime.datetime.now().strftime('%H:%M:%S'),name,voice,seed,len(a)/rate,round(float(abs(a).max()),3),flush=True)
 mx.clear_cache()
if __name__=='__main__':
 speaker=os.getenv('VOICE','serena')
 for name,line,seed in lines:
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  sample=int(os.getenv('SEED',str(seed)))
  heat=.625 if seed==72369 else .68
  take(name,line,sample,speaker,float(os.getenv('HEAT',str(heat))))
