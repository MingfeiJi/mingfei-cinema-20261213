from pathlib import Path
import bpy,sys
s=bpy.context.scene
print('frame',s.frame_start,s.frame_end,s.use_preview_range,s.frame_preview_start,s.frame_preview_end,s.frame_current)
for z in s.sequence_editor.strips:
 if z.type=='SOUND':print(z.name,z.left_handle,z.right_handle,z.duration,z.sound.filepath)
print(bpy.ops.sound.mixdown.__doc__.split('(')[1][:164])
s.frame_set(1);s.use_preview_range=False
d=Path(bpy.data.filepath).parent/'检片/试听.wav'
if d.exists():d.unlink()
r=bpy.ops.sound.mixdown('EXEC_DEFAULT',filepath=str(d),check_existing=False,container='WAV',codec='PCM',format='F32',split_channels=False)
print('mix',r,flush=True)
import time
for i in range(260):
 if d.is_file() and d.stat().st_size>=1440*2000*8:break
 if i in [0,3,9,25,87]:print(i,d.stat().st_size if d.is_file() else '-')
 time.sleep(.06)
print(i,'size',d.stat().st_size,flush=True)
