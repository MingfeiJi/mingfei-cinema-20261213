"""《一眼汴京》的剪辑工程。4 段画面，2 轨声音，第 4 轨可选歌词。文件路径相对于 .blend。
在本包目录执行
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python 制作/环剪.py -- 复开
加入「横屏」使用 4K 时间线。若需重建，在副本中移开原剪辑，省略「复开」。
"""
from pathlib import Path
import bpy,csv,sys,hashlib,json,os,time
M=Path(__file__).resolve().parents[1]
T=M/'检片'/'瞳里';T.mkdir(parents=True,exist_ok=True)
L=M/'一眼汴京';dest=L/'循环剪辑.blend'
args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
wide='横屏'in args
w,h=(3840,2160)if wide else(1080,1920)
folder=L
if wide:
 T=T/'横向';T.mkdir(parents=True,exist_ok=True)
 dest=L/'循环剪辑-4K.blend';folder=L/'横屏'
videos=['01-灯在眼底','02-越过虹桥','03-一城月色','04-回眸']
audio=['演唱','倒影与过门']
loc=[1,43,117,257,361]
def frame(t):
 a,b,c,d=map(int,t.replace(',',':').split(':'))
 return 1+round((a*3600+b*60+c+d/1000.)*24)
sub=[]
for item in (L/'一眼汴京.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
 _,tc,txt=item.splitlines();a,b=map(frame,tc.split(' --> '))
 assert 1<=a<b<=361 and (not sub or a>=sub[-1][1])
 sub.append((a,b,txt))
def setup():
 if dest.is_file():raise FileExistsError('保留原剪辑，在副本中移开现有工程再试。')
 bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
 s=bpy.context.scene;s.name='一眼汴京 · 从虹桥到她眼中'
 r=s.render;r.filepath='//导出/一眼汴京-'+('4K-'if wide else '竖屏-')
 r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
 r.pixel_aspect_x=r.pixel_aspect_y=1.;r.fps=24;r.fps_base=1.
 r.use_sequencer=True;r.film_transparent=False
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
 r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
 r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_channels='STEREO';r.ffmpeg.audio_bitrate=288;r.ffmpeg.audio_mixrate=48000
 s.frame_start=1;s.frame_end=360;s.sync_mode='AUDIO_SYNC'
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 s.sequencer_colorspace_settings.name='sRGB'
 s['循环']='首镜的第一帧来自眼部工程第 105 帧，末镜的最后一帧来自第 104 帧。两格之间的相机轨迹连续。'
 s['改字']='第 4 轨默认关闭。打开轨道可见歌词，双击单条修改。'
 s['声音']='第一轨含演唱和歌曲伴奏。第二轨为水声、灯与过门。要换配乐，可同时静音两轨，保留 15 秒时长。'
 e=s.sequence_editor_create();e.use_prefetch=False
 for i,k in enumerate(('歌声与伴奏','水声、灯与过门','灯市 · 四段','歌词 · 点亮显示','旁白 · 可用'),1):e.channels[i].name=k
 strips=[]
 for i,title in enumerate(videos):
  p=folder/(title+'.mp4')
  u=e.strips.new_movie(title,str(p),3,loc[i],fit_method='FIT')
  assert (u.left_handle,u.right_handle,u.duration)==(loc[i],loc[i+1],loc[i+1]-loc[i]),(title,u.duration)
  u.filepath='//'+p.relative_to(L).as_posix();u.color_tag='COLOR_0'+str((5,3,4,5)[i]);u.blend_type='REPLACE'
  s.timeline_markers.new(title[3:],frame=loc[i]);strips.append(u)
 for i,title in enumerate(audio):
  p=L/(title+'.wav');u=e.strips.new_sound(title,str(p),i+1,1)
  u.sound.filepath='//'+p.name;u.volume=1.;u.show_waveform=True;u.color_tag='COLOR_0'+str(i+1)
  assert u.duration==360
 for j,(a,b,txt)in enumerate(sub):
  u=e.strips.new_effect(txt,type='TEXT',channel=4,frame_start=a,length=b-a)
  u.text=txt;u.location=(.5,.138)if wide else(.484,.216);u.color=(1.,.955,.84,1.);u.font_size=73 if wide else 55;u.color_tag='COLOR_03'
  u.use_shadow=True;u.shadow_color=(.013,.015,.026,.93);u.shadow_offset=.033;u.shadow_blur=.181
  u.use_outline=True;u.outline_color=(.018,.011,.019,.68);u.outline_width=.025
  for k,y in ((a,0.),(a+3,1.),(b-4,1.),(b-1,0.)):
   u.blend_alpha=y;u.keyframe_insert(data_path='blend_alpha',frame=k)
 e.channels[4].mute=True
 for st in e.strips:st.select=False
 e.active_strip=strips[0];s.frame_set(7)
 for sc in bpy.data.screens:
  for area in sc.areas:
   if area.type!='SEQUENCE_EDITOR':continue
   space=area.spaces.active
   if space.view_type!='PREVIEW':space.show_region_ui=False
   if hasattr(space,'show_region_tool_header'):space.show_region_tool_header=False
   for region in area.regions:
    if region.type=='WINDOW':
     with bpy.context.temp_override(screen=sc,area=area,region=region):
      if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
def inspect():
 bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=True,use_scripts=False)
 s=bpy.context.scene
 assert s.frame_end==360 and s.render.ffmpeg.audio_codec=='AAC' and s.render.fps==24
 e=s.sequence_editor
 clips=sorted([u for u in e.strips if u.type=='MOVIE'],key=lambda u:u.left_handle)
 words=sorted([u for u in e.strips if u.type=='TEXT'],key=lambda u:u.left_handle)
 music=sorted([u for u in e.strips if u.type=='SOUND'],key=lambda u:u.channel)
 assert [(u.left_handle,u.right_handle,u.text)for u in words]==sub and e.channels[4].mute
 assert [(u.left_handle,u.right_handle,u.name) for u in clips]==[(loc[i],loc[i+1],k)for i,k in enumerate(videos)]
 assert all(u.duration==360 and u.volume==1. for u in music) and len(music)==2
 sources=[]
 for u in clips+music:
  path=u.filepath if u.type=='MOVIE'else u.sound.filepath
  assert path.startswith('//')and Path(bpy.path.abspath(path)).is_file()
  assert Path(bpy.path.abspath(path)).resolve().parent==(folder if u.type=='MOVIE' else L)
  sources.append(path)
 table={'文件名':dest.name,'工程SHA256':hashlib.sha256(dest.read_bytes()).hexdigest(),'相对路径':sources,'画面段':len(clips),'声音轨':len(music),'歌词':len(words),'歌词默认隐藏':bool(e.channels[4].mute),'帧数':360,'回读帧':[1,19,40,42,43,45,95,116,117,186,256,257,283,308,359,360]}
 assert (s.render.resolution_x,s.render.resolution_y)==(w,h)
 s.render.resolution_percentage=25 if wide else 50
 v=s.render.image_settings
 if hasattr(v,'media_type'):v.media_type='IMAGE'
 v.file_format='PNG'
 for k in table['回读帧']:
  s.frame_set(k);s.render.filepath=str(T/('环-%04d.png'%k))
  bpy.ops.render.render(write_still=True)
 e.channels[4].mute=False;s.frame_set(19);s.render.filepath=str(T/'环-有字.png')
 bpy.ops.render.render(write_still=True);e.channels[4].mute=True;s.frame_set(1)
 mon=T/'环-听音.wav'
 if mon.is_file():mon.unlink()
 bpy.ops.sound.mixdown('EXEC_DEFAULT',filepath=str(mon),check_existing=False,container='WAV',codec='PCM',format='F32',split_channels=False)
 for _ in range(215):
  if mon.is_file()and mon.stat().st_size>=15*48000*8:time.sleep(.22);break
  time.sleep(.11)
 assert mon.stat().st_size>=15*48000*8
 (T/'环-时间线.json').write_text(json.dumps(table,ensure_ascii=False,indent=1))
 print('时间线核过',len(clips),len(words),len(music),len(table['回读帧']),flush=True)
if __name__=='__main__':
 if '复开' not in args:setup()
 inspect()
