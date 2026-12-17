from addpacks import *
hints={'04':'解压后打开「汴河一日 / index.html」即可漫游。「Blender」里有四人转台和两段花娘表演。','08':'解压后打开「08-听见错音 / index.html」，可切换吉他实录、导入自己的录音或导出 MIDI。','09':'解压后在「09-冰环大屏」看 4K 原片。「09-日蚀线」里有渲染源码，重渲染需要支持 Metal 的 Mac。'}
def doc(n):
 f=pdfile(n)
 d=fetch(base,'补交/说明写前'+n+clockid())
 ss=parts(n,d)
 assert ftag(ss,arfile(n).name)
 if ftag(ss,f.name) or hints[n] in ss:print(n,'跳过重复');return
 a=anchorfor(n,ss)
 text='<p><b>工程与说明</b>　'+hints[n]+'</p>'
 insert=text+'<figure view-type="Card"><source path="@./'+str(f)+'" name="'+f.name+'"/></figure>'
 d2=upd(n,d,a,insert,'文档')
 sec=parts(n,d2)
 meta=ftag(sec,f.name)
 assert meta.get('token') and int(meta['size'])==f.stat().st_size and hints[n] in sec
 assert sec.index(names[n])<sec.index(hints[n])<sec.index(f.name)<sec.index(arfile(n).name)
 print(n,'说明及附件位置已核实',flush=True)
if __name__=='__main__':
 for n in ['08','04','09']:
  try:doc(n)
  except Exception:traceback.print_exc()
