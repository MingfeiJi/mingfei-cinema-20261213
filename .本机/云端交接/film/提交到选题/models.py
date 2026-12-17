from packs import *
def adjusted():
 targets['04'].extend([(b,'设定')]+[(b,'制作/'+module+'.py')for module in 'cast_export lens loom countenance coiffe petals silk workwear sleeves fingers'.split()])
 opening['04']+='\n「设定」含人物三视图。「制作」含人物导出脚本，重新导出会替换漫游中的人物数据，请在副本执行。模型副本已去掉原制作电脑的用户目录。'
 case=arfile('04')
 stage=out/'04模型交付版.zip'
 with ZipFile(stage,'w',allowZip64=True) as z:
  fs={}
  for top,folder in targets['04']:
   src=top/folder
   orig={x[66:]:x[:64] for x in (top/'SHA256SUMS.txt').read_text().splitlines()}
   for p in ([src] if src.is_file() else sorted(src.rglob('*'))):
    if not p.is_file():continue
    k=str(p.relative_to(top))
    if any(z.startswith('.') or z=='__pycache__' for z in Path(k).parts):continue
    assert not p.is_symlink() and p.resolve().is_relative_to(top) and sha(p)==orig[k]
    if p.suffix=='.blend':p=out/'模型副本'/p.name
    assert k not in fs and p.stat().st_size
    fs[k]=sha(p)
    z.write(p,stems['04']+'/'+k,compress_type=ZIP_STORED if p.suffix.lower() in ('.mp4','.mov','.jpg','.png','.m4a','.blend') else ZIP_DEFLATED,compresslevel=4)
  assert fs[masters['04']]==rd('../roundtrip')[names['04']]['sha256']
  z.writestr(stems['04']+'/先读我.txt','《汴河一日》\n\n请先完整解压，保留同层目录。\n'+opening['04']+'\n\n操作与实测记录见「汴河一日/验收.md」。\n在线交付文档\n'+room+'#'+points['04']+'\n')
  z.writestr(stems['04']+'/SHA256SUMS.txt',''.join(h+'  '+k+'\n' for k,h in fs.items()))
 with ZipFile(stage) as z:
  for k,h in fs.items():assert hashlib.sha256(z.read(stems['04']+'/'+k)).hexdigest()==h
 assert sum(p.endswith('.blend')for p in fs)==3
 stage.replace(case)
 save('补交/分包校验04',dict(size=case.stat().st_size,file=case.name,files=len(fs),sha256=sha(case),original_files=fs))
 print('04组装完毕',len(fs),case.stat().st_size)
if __name__=='__main__':adjusted()
