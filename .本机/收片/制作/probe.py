import bpy,numpy as np
print('blender',bpy.app.version, np.__version__)
a=bpy.context.preferences.addons["cycles"].preferences
a.get_devices()
print('DEV',[(j.type,j.name) for j in a.devices])
