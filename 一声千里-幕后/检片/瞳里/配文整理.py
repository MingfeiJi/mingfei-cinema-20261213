from pathlib import Path
import json,re
M=Path(__file__).resolve().parents[2];source=Path(__file__).resolve().parent/'修改前'
txt=(source/'发布文案.txt').read_text()
body,notes=txt.split('录制工作台备忘',1);memo,eye=notes.split('《眼里有灯》',1)
memo='录制工作台备忘'+memo.strip()
new="《一眼汴京》　15 秒\n\n虹桥上那盏灯，藏在她眼睛里。\n\n跟着灯走一趟。从她睫毛底下出发，穿过桥洞，看一轮月亮升到汴河上空。\n到最后一秒，先别划走。\n\n#一眼汴京 #花过虹桥 #三维动画 #Blender #清明上河图\n\n这是我想象中的汴京灯市，花娘是虚构角色。用 Blender 做了眼球、灯市倒影和运镜。人物设定、部分远景美术用 AI 辅助创作，歌声与伴奏用 ACE-Step 合成。"
main=body.strip()+'\n\n\n'+new+'\n\n\n《眼里有灯》'+eye.strip().replace('15 秒','　15 秒',1)
newnote='要用短片开场，直接取「一眼汴京/一眼汴京.mp4」。画面没有大字和角标，首尾可以接回。临时切回讲解，取「眼里有灯/眼里有灯.mp4」，上面是修前，下面是修后。'
memo=memo.replace('备忘到此','备忘　到此').replace('以下内容不用放进发布正文','以下内容不用放进发布正文\n\n'+newnote).replace('优先用《这一枝不卖》。','要讲人物故事，优先用《这一枝不卖》。')
s=main+'\n\n\n'+memo+'\n'
dest=M/'发布文案.txt'
assert dest.read_text()in (s,txt)
dest.write_text(s)
posts={}
for item in main.split('\n\n\n'):
 title,post=item.split('\n\n',1)
 title=re.fullmatch('《(.*)》　[0-9]+ 秒',title)[1]
 posts[title]=post
assert len(posts)==4 and all('ACE-Step'in p for p in posts.values())
(source.parent/'提取配文.json').write_text(json.dumps(posts,ensure_ascii=False))
print(list(posts))
