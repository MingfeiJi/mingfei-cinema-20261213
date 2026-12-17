"""以 Blender 5.2 的视频编辑工作区装配 27 个镜头、4 条同步声音和可编辑的歌词。
先用 splitshots.py 按镜头拆分无歌词成片。加 --vertical 处理独立的竖屏摄影机。
"""
from pathlib import Path
import bpy,sys,os,math
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from score import H,cuts
from verses import lines
T=H/'测试'
T.mkdir(exist_ok=True)
def edit(up=False,test=False):
 base=H/('测试/剪辑验证' if test else '剪辑')
 direction='竖屏' if up else '横屏'
 target=base/('花过虹桥-'+direction+'剪辑.blend')
 sub=base/(direction+'镜头')
 bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
 sc=bpy.context.scene
 sc.name='花过虹桥 · '+direction+'剪辑'
 r=sc.render
 r.resolution_x,r.resolution_y=((1080,1920) if up else (1920,1080))
 r.fps=24;r.fps_base=1.;r.resolution_percentage=100
 r.pixel_aspect_x=1.;r.pixel_aspect_y=1.
 r.use_sequencer=True
 r.filepath='//导出/花过虹桥-'+direction+'-'
 sc.frame_start=1;sc.frame_end=2160
 sc.render.film_transparent=False
 sc.view_settings.view_transform='Standard'
 sc.view_settings.look='None'
 sc.view_settings.exposure=0;sc.view_settings.gamma=1.
 sc.sequencer_colorspace_settings.name='sRGB'
 sc.sync_mode='AUDIO_SYNC'
 sc['如何导出']='先检查镜头、声音和歌词轨道。用「渲染动画」导出到同级的导出目录。'
 sc['音频']='四条剪辑分轨相加还原影片混音。第一轨已含演唱与器乐。静音该轨后只剩河声、拟音、鼓和过场。'
 sc['画面']='每个镜头独立成段。已烘焙调色、片名和镜间转场。双击文字可改歌词，重排时间请拖动片条。'
 def settings():
  if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='VIDEO'
  r.image_settings.file_format='FFMPEG'
  r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
  r.ffmpeg.ffmpeg_preset='GOOD'
  r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_channels='STEREO';r.ffmpeg.audio_bitrate=288;r.ffmpeg.audio_mixrate=48000
 settings()
 e=sc.sequence_editor_create();e.use_prefetch=False
 for i,n in enumerate(['乐曲 · 歌声与伴奏','空间 · 沿河市声','动作 · 船桨和衣袖','节奏 · 鼓与过门','画面 · '+direction,'歌词 · 可编辑'],1):e.channels[i].name=n
 for k,source in enumerate(sorted((H/'配乐'/'剪辑分轨').glob('*.wav')),1):
  a=e.strips.new_sound(source.stem,str(source),k,1)
  assert a.duration==2160
  a.color_tag='COLOR_0'+str([5,4,6,1][k-1])
  a.show_waveform=True
  a.volume=1.
  a.sound.filepath='//'+os.path.relpath(source,base)
 color={'卷轴':2,'汴河':5,'花市':1,'茶铺':3,'船边':4,'水面':6,'桥上':7,'夜市':8}
 for i,s in cuts.items():
  path=sub/(s['slug']+'.mp4')
  a=1+s['start']
  assert path.is_file()
  shot=e.strips.new_movie(s['slug'],str(path),5,a,fit_method='FIT')
  assert shot.duration==s['frames'] and shot.left_handle==a,(s['slug'],shot.duration,shot.left_handle)
  shot.filepath='//'+os.path.relpath(path,base)
  shot.color_tag='COLOR_0'+str(color[s['stage']])
  shot.blend_type='REPLACE'
  sc.timeline_markers.new(s['slug'],frame=a)
 for j,(start,end,words) in enumerate(lines,1):
  a=1+round(start*24);b=1+round(end*24)
  tx=e.strips.new_effect('%02d '%j+words,type='TEXT',channel=6,frame_start=a,length=b-a)
  tx.text=words;tx.color=(1.,.949,.833,1.)
  tx.location=((.441,.852) if up else (.793,.172)) if j==5 else ((.478,.196) if up else (.5,.093))
  tx.font_size=62 if up else 47
  tx.use_shadow=True;tx.shadow_color=(.044,.021,.017,.874)
  tx.shadow_offset=.056;tx.shadow_blur=.19
  tx.color_tag='COLOR_03'
  for frame,value in ((a,0.),(a+4,1.),(b-5,1.),(b-1,0.)):
   tx.blend_alpha=value
   tx.keyframe_insert(data_path='blend_alpha',frame=frame)
 assert len(e.strips)==27+4+len(lines)
 for s in e.strips:s.select=False
 e.active_strip=e.strips['05-天亮啦']
 sc.frame_set(397)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='SEQUENCE_EDITOR':
    space=area.spaces.active
    if space.view_type!='PREVIEW':space.show_region_ui=False
    if hasattr(space,'show_region_tool_header'):space.show_region_tool_header=False
    for region in area.regions:
     if region.type=='WINDOW':
      with bpy.context.temp_override(screen=screen,area=area,region=region):
       if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
 return target
def testedit(target):
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=True,use_scripts=False)
 scene=bpy.context.scene
 assert scene.render.ffmpeg.audio_codec=='AAC'
 strips=list(scene.sequence_editor.strips)
 for strip in strips:
  if strip.type in ('MOVIE','SOUND'):
   path=strip.filepath if strip.type=='MOVIE' else strip.sound.filepath
   assert path.startswith('//') and Path(bpy.path.abspath(path)).exists(),path
 assert len(strips)==52,len(strips)
 scene.render.resolution_percentage=50
 st=scene.render.image_settings
 if hasattr(st,'media_type'):st.media_type='IMAGE'
 st.file_format='PNG'
 for x in ([397,1689,2048] if '剪辑验证' not in str(target) else [397]):
  scene.frame_set(x);scene.render.filepath=str(T/(target.stem+'-'+str(x)+'.png'))
  bpy.ops.render.render(write_still=True)
 print('时间线复开通过',target,len(strips),flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 p=edit('--vertical' in args,'--test' in args)
 testedit(p)

