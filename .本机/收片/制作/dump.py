if os.getenv("DEBUG"):
 print("intended",person.socket(58),person.plane(58,310))
 bpy.context.view_layer.update()
 for o in bpy.data.objects:
  if not o.type=='MESH' or '花' not in o.name:continue
  print(o.name,o.matrix_world.translation,[ (k.name,k.value) for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else '')
  if any(c in o.name for c in ['面部连续','虹膜','球结','睑缘']):
   ar=np.array([o.matrix_world@v.co for v in o.data.vertices])
   xl=ar[:,0]/person.unit;dos=-ar[:,1]/person.unit;ys=319.-(person.eyeLevel-ar[:,2])*(-1.)/person.unit
   ids=np.where((abs(xl-58.)<.83)&(ys<350.)&(ys>282.))[0]
   if len(ids)>0:
    print(np.round(np.c_[xl[ids],dos[ids],ys[ids]][:56],2))
