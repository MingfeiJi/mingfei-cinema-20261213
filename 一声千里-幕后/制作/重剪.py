"""为两支竖屏短片装配独立的剪辑时间线。
Blender 5.2 视频编辑工作区，直接读同目录的换声底片、各自的音频分轨及解说字幕。
运行时跟 -- 人物 或 -- 联映，复开检查加「复开」。手工修改请存副本。"""
from pathlib import Path
import os,csv,json,bpy,sys
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
is_story='人物' in args
nm='这一枝不卖' if is_story else '第三声从哪儿来'
dur=60 if is_story else 72
frame_total=dur*24
target=root/(nm+'-剪辑.blend')
proof=root/'检片'
proof.mkdir(exist_ok=True)
bed=['人物篇/人物解说.wav','人物篇/留出演唱.wav'] if is_story else ['分轨/01-国语旁白.wav','分轨/02-花市与船声.wav','分轨/03-联映与回响.wav']
c1=['人声 · 花娘','音乐与河声'] if is_story else ['人声 · 汴河与星空','花市与船声','联映与回响']
with (root/(nm+'-剪辑点.csv')).open(encoding='utf-8-sig') as r:
 cuts=[(int(x[0])+1,int(x[1])+1,x[-1]) for x in list(csv.reader(r))[1:]]
assert cuts[0][0]==1 and cuts[-1][1]==frame_total+1
assert all(cuts[j][1]==cuts[j+1][0] for j in range(len(cuts)-1))
def frame(t):
 h,m,s,ms=map(int,t.replace(',',':').split(':'))
 return 1+round((h*3600+m*60+s+ms/1000.)*24)
def subtitles():
 a=[]
 for s in (root/(nm+'-解说.srt')).read_text(encoding='utf-8-sig').strip().split('\n\n'):
  _,tc,text=s.splitlines();u,v=[frame(t)for t in tc.split(' --> ')]
  assert 1<=u<v<=frame_total+1
  a.append((u,v,text))
 assert len(a)==(14 if is_story else 20)
 return a
def start():
 if target.exists():raise FileExistsError('请在副本里移开原剪辑文件后重建。')
 bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
 s=bpy.context.scene;s.name=nm+' · 解说与剪辑'
 r=s.render
 r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100
 r.pixel_aspect_x=1.;r.pixel_aspect_y=1.;r.fps=24;r.fps_base=1.
 r.use_sequencer=True;r.film_transparent=False
 r.filepath='//导出/'+nm+'-重剪-'
 if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
 r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4'
 r.ffmpeg.codec='H264';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
 r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_channels='STEREO';r.ffmpeg.audio_bitrate=288;r.ffmpeg.audio_mixrate=48000
 s.sync_mode='AUDIO_SYNC';s.frame_start=1;s.frame_end=frame_total
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 s.sequencer_colorspace_settings.name='sRGB'
 s['声音']='第 1 轨是解说。替换时静音第 1 轨，把自己的声音放到新轨道。音乐轨已含演唱。'
 s['画面']='第 4 轨按段切开，共用同一条换配音底片。移动画面时同时选中对应声音和文字。'
 s['解说']='第 5 轨的文字逐句可改。镜内标注和歌词已经合在底片中。'
 e=s.sequence_editor_create();e.use_prefetch=False
 for j,label in enumerate(c1,1):e.channels[j].name=label
 if is_story:e.channels[3].name='现场口播 · 可用'
 e.channels[4].name='画面 · 镜内标注与演唱';e.channels[5].name='解说字 · 可改';e.channels[6].name='加录 · 可用'
 for j,x in enumerate(bed,1):
  src=root/'声音'/x
  u=e.strips.new_sound(src.stem,str(src),j,1);assert u.duration==frame_total,(u.duration,frame_total)
  u.show_waveform=True;u.volume=1.;u.sound.filepath='//声音/'+x
  u.color_tag='COLOR_0'+str([5,4,6][j-1])
 src=root/(nm+'-换配音.mp4')
 items=[]
 for j,(a,b,note) in enumerate(cuts,1):
  st=e.strips.new_movie('%02d · %s'%(j,note),str(src),4,1,fit_method='FIT')
  assert st.duration==frame_total
  st.right_handle=b;st.left_handle=a;st.channel=4
  st.blend_type='REPLACE';st.filepath='//'+src.name;st.color_tag='COLOR_0'+str([2,3,6,5,4,7,1,8,2,5][j-1])
  assert st.left_handle==a and st.right_handle==b and st.channel==4,(a,b,st.left_handle,st.right_handle,st.channel)
  s.timeline_markers.new(note,frame=a)
  items.append(st)
 for j,(a,b,text) in enumerate(subtitles(),1):
  t=e.strips.new_effect('%02d %s'%(j,text),type='TEXT',channel=5,frame_start=a,length=b-a)
  t.text=text;t.color=(1.,.945,.825,1.);t.font_size=52
  t.location=(.485,.205 if is_story or a<1100 or a>1200 else .257)
  t.use_shadow=True;t.shadow_color=(.018,.009,.006,.92);t.shadow_offset=.053;t.shadow_blur=.174
  t.use_outline=True;t.outline_color=(.027,.012,.007,.88);t.outline_width=.031
  t.color_tag='COLOR_03'
  for frame_nr,value in ((a,.56),(a+2,1.),(b-3,1.),(b-1,.54)):
   t.blend_alpha=value;t.keyframe_insert(data_path='blend_alpha',frame=frame_nr)
 for x in e.strips:x.select=False
 e.active_strip=items[5];s.frame_set(370)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type!='SEQUENCE_EDITOR':continue
   space=area.spaces.active
   if space.view_type!='PREVIEW':space.show_region_ui=False
   if hasattr(space,'show_region_tool_header'):space.show_region_tool_header=False
   for region in area.regions:
    if region.type=='WINDOW':
     with bpy.context.temp_override(screen=screen,area=area,region=region):
      if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
def verify():
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=True,use_scripts=False)
 s=bpy.context.scene
 assert s.render.ffmpeg.audio_codec=='AAC' and s.frame_end==frame_total and s.render.fps==24
 seq=list(s.sequence_editor.strips)
 video=sorted([x for x in seq if x.type=='MOVIE'],key=lambda x:x.left_handle)
 text=sorted([x for x in seq if x.type=='TEXT'],key=lambda x:x.left_handle)
 wav=[x for x in seq if x.type=='SOUND']
 assert [(i.left_handle,i.right_handle)for i in video]==[(a,b) for a,b,_ in cuts]
 assert [(i.left_handle,i.right_handle,i.text)for i in text]==subtitles()
 assert len(wav)==len(bed) and all(i.duration==frame_total for i in wav)
 paths=set()
 for x in video+wav:
  path=x.filepath if x.type=='MOVIE'else x.sound.filepath
  assert path.startswith('//')
  u=Path(bpy.path.abspath(path));assert u.is_file() and root in u.resolve().parents,path
  paths.add(path)
 assert all(x.channel==4 for x in video)
 report={'工程':target.name,'画格':frame_total,'画面段':len(video),'可改解说':len(text),'音轨':len(wav),'相对路径':sorted(paths)}
 s.render.resolution_percentage=50
 v=s.render.image_settings
 if hasattr(v,'media_type'):v.media_type='IMAGE'
 v.file_format='PNG'
 sample=[20,139,216,370,505,704,767,1202,1315] if is_story else [20,139,216,370,505,725,793,982,1184,1421,1660]
 for k in sample:
  s.frame_set(k);s.render.filepath=str(proof/(nm+'-时间线-%04d.png'%k))
  bpy.ops.render.render(write_still=True)
 report['复开帧序号']=sample
 if '听音' in args:
  import time
  mix_file=proof/(nm+'-时间线.wav')
  s.frame_set(1)
  if mix_file.is_file():mix_file.unlink()
  bpy.ops.sound.mixdown('EXEC_DEFAULT',filepath=str(mix_file),check_existing=False,container='WAV',codec='PCM',format='F32',split_channels=False)
  # Blender 后台任务会在主调用返回后写完文件。读完全部采样才能关闭场景。
  for i in range(420):
   if mix_file.is_file() and mix_file.stat().st_size>=dur*48000*8:
    time.sleep(.24)
    break
   time.sleep(.1)
  assert mix_file.stat().st_size>=dur*48000*8
 (proof/(nm+'-时间线.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print('复开通过',nm,len(video),len(text),len(wav),flush=True)
if __name__=='__main__':
 if '复开' not in args:start()
 verify()
