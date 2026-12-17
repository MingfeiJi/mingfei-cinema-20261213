from pathlib import Path
import ast
base=Path.cwd();path=base/'制作/旁白.py'
ref=base/'检片/全量试音词.py'
if not ref.is_file():ref.write_text(path.read_text())
t=ref.read_text()
chosen={s.stem.split('-')[0]:int(s.stem.split('-')[-1]) for s in Path('声音/录音').glob('*.wav')}
assert len(chosen)==14
entries=ast.literal_eval('['+t.split('lines=[',1)[1].split(']\n',1)[0]+']')
s=t.split('lines=[',1)[0].replace('制作普通话讲解草轨。只用模型内置声音，输出到取样目录。','可选的普通话讲解试音。只用模型内置声音，另存「试音」，保留原始分轨。\n本次选择的 14 条音频已放在 声音/录音。重剪时无需安装模型。重新生成时，音色、语速和停顿可能变化。')
s+='lines=[\n'
count=0
for key,words in entries:
 if key in chosen:
  s+=f" ('{key}','{words}',{chosen[key]}),\n";count+=1
assert count==14
s+=']\ndef take('+t.split('def take(',1)[1].split("if __name__=='__main__'",1)[0]
s+="""if __name__=='__main__':
 speaker=os.getenv('VOICE','serena')
 for name,line,seed in lines:
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  sample=int(os.getenv('SEED',str(seed)))
  heat=.625 if seed==72369 else .68
  take(name,line,sample,speaker,float(os.getenv('HEAT',str(heat))))
"""
ast.parse(s)
path.write_text(s)
p=Path('制作/混音.py');p.write_text(p.read_text().replace('直录解说','合成解说'))
p=Path('制作/取形.py');p.write_text(p.read_text().replace('白瓷模型实拍','白瓷模型的三维镜头').replace("q.write_text(json.dumps(points,ensure_ascii=False,indent=0))","q.parent.mkdir(parents=True,exist_ok=True)\n q.write_text(json.dumps(points,ensure_ascii=False,indent=0))"))
print('精选语句',count)
