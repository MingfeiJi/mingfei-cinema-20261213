"""制作普通话讲解草轨。只用模型内置声音，输出到取样目录。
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
 ('眼睛','先记住这双眼睛。'),
 ('从前','这是她在第一版里的样子。'),
 ('花摊','同一个机位，再走近一次。'),
 ('转面','先画三个角度，定下眼睛、鼻底和下巴的位置。'),
 ('素胎','再把这张脸，一点一点塑出来。'),
 ('贴合','看这些金线，眼皮合上，它们也跟着动了。'),
 ('回头','可她为什么会回头？'),
 ('视线','先动的是眼睛。然后，肩膀才跟上来。'),
 ('疑问','船上敲了两下。第三声，会从哪儿传来呢？'),
 ('听琴','听，第二遍，有一个音变了。'),
 ('谱线','这五条谱线，拆开来，是四十六万八千个光点。'),
 ('光圈','它们在镜头里，转成了一圈冰。'),
 ('等候','还记得那两下敲船的声音吗？'),
 ('回光','看，左下角。'),
 ('眨眼','注意看，眼皮一合，金线也跟着弯了。'),
 ('光带','跟着它，穿过镜头，飞进星空。'),
 ('重来','这是第一次，镜头走到花摊前。'),
 ('一枝','她卖了一天的花，唯独这一枝不卖。'),
 ('等人','船一过桥，满城的灯就亮了。原来，这枝花在等一个人。'),
 ('原点','虹桥边，那个卖花的姑娘，你还记得吗？'),
 ('方法','我对着三视图，在电脑里重塑了她的脸。'),
 ('重逢','那束光，最后落在了她手里的花上。'),
 ('光响','第三声呢？'),
 ('转影','我让这五根谱线，卷进了太空。'),
 ('行舟','听听看。第一遍，第二遍。'),
 ('初见','先记住这双眼睛。这是她在第一版里的样子。'),
 ('同机位','同一个机位，再走近一次。'),
 ('定脸','对着三个角度的图，先把眼睛、鼻底和下巴的位置定准。'),
 ('塑形','捏好素胎，再让她眨个眼。'),
 ('细网','看见了吗？眼皮一合，金线也跟着弯了。'),
 ('因果','那她为什么要回头呢？'),
 ('回应','先动的是眼睛，然后才是肩膀。'),
 ('敲船','船上敲了两下。第三声，会从哪儿传来呢？'),
 ('对听','你听，哪一个音变了？'),
 ('星河','五条谱线，变成了四十六万八千个光点。'),
 ('探测器','顺着镜头，飞进星空。'),
 ('还记得','还记得船上那两声吗？'),
 ('留意','看左下角。'),
 ('等花','她卖了一天的花，唯独这一枝不卖。'),
 ('过桥','船一过桥，满城的灯就亮了。'),
 ('揭晓','原来，这枝花在等一个人。'),
 ('面部','对照三视图，先把眼睛、鼻底和下巴的位置定准。'),
 ('快眨眼','这一眨眼，金线也跟着动了。'),
 ('故事','留意她的肩膀。'),
 ('几声','船上，是谁在敲？'),
 ('起笔','先记住这双眼睛。咱们倒回第一版看看。'),
 ('机位','同一条街，同一个机位。'),
 ('定点','先看三视图，眼睛、鼻子，还有下巴，都得对上。'),
 ('起模','再到布兰德里，把这张脸一点点捏出来。'),
 ('素胚','先用素胎，看清轮廓。'),
 ('雕塑','接着，用素胎检查轮廓。'),
 ('网格','看这些金线。她一眨眼，金线就跟着动。'),
 ('转头','接下来，她为什么突然回头了？'),
 ('声音','她先循着声音看过去，肩膀才跟着转。'),
 ('两下','船上敲了两下，可第三声，来自天上。'),
 ('伏笔','船上敲了两下。可要是还有第三声呢？'),
 ('听听','听听看，哪个音弹低了？'),
 ('光点','再把这五根谱线，拆成四十六万八千个光点。'),
 ('星点','接下来，五线谱散成了四十多万颗星星。'),
 ('星星','这五条线，一共用了四十六万八千个光点。'),
 ('越过','跟着它们，穿过探测器的镜头。'),
 ('回音','两下船声，你还记得吗？'),
 ('角落','留意左下角。'),
 ('最后','听，第三声。'),
 ('慢一点','先把这张脸塑出来。'),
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
 speaker=os.getenv('VOICE','ryan')
 seed=int(os.getenv('SEED','82734'))
 for name,line in lines:
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  take(name,line,seed,speaker,float(os.getenv('HEAT','.68')))
