"""为桌面取片与飞书下载分别查到原件。不保存下载地址中的私有令牌。"""
from assets import *
from roundtrip import report,digest
import hashlib,collections,functools
root=Path('/Users/temptrip/Movies/鸣飞放映室-20261213')
def confirm():
 records=json.loads(report.read_text())
 refs=json.loads(Path('可用位置.json').read_text())
 rev,doc=fresh('delivery-final-'+time.strftime('%m%d-%H%M%S'))
 assert '一声千里 · 39 秒三作联映 · 4K.mp4' in doc[:594]
 files=re.findall(r'<source\s[^>]*name="(.*?)"',doc)
 listed=[html.unescape(q) for q in files];numbers=collections.Counter(listed)
 assert len(records)==38 and all(numbers[q]==1 for q in records)
 assert all(re.search(' id="'+re.escape(l.split('#')[-1])+'"',doc) for l in refs.values())
 assert len(refs)==16
 def names(label):
  return {html.unescape(n) for _,n in re.findall('<source path="@(.*?)" name="(.*?)"',Path(label+'.xml').read_text()) }
 archive=names('legacy')|names('retake')
 assert len(archive)==12
 sizes=collections.defaultdict(list)
 for base in root.iterdir():
  if base.name.startswith('.') or base.is_symlink():continue
  if base.is_file():sizes[base.stat().st_size].append(base);continue
  for top,ds,fs in os.walk(base,followlinks=False):
   ds[:]=[q for q in ds if not q.startswith('.') and not q.startswith('重剪') and q not in ('检片','试音','帧','取形')]
   for f in fs:
    item=Path(top)/f
    if item.is_symlink() or item.suffix not in ('.mp4','.html','.zip'):continue
    sizes[item.stat().st_size].append(item)
 results=[]
 for name in listed:
  if name not in records:continue
  r=records[name]
  tag=ftag(name,doc)[0]
  assert hashlib.sha256(re.search('token="([^"]+)"',tag)[1].encode()).hexdigest()==r['id_digest']
  assert 'size="'+str(r['size'])+'"' in tag
  candidates=sizes[r['size']]
  live=name not in archive
  sha=r['sha256']
  local=[p for p in candidates if digest(p)==sha]
  if live:
   assert local,('取片目录还没有同一原件',name,candidates)
  paths=[str(p.relative_to(root)) for p in local]
  out=dict(文档名=name,当前交付=live,字节=r['size'],SHA256=sha,本机对应=paths)
  if local and name.endswith('.mp4'):
   meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',local[0]]))['streams']
   v=meta[0];out['视频']=[v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['duration']]
  results.append(out)
  print('已验',name,'取片',len(paths),flush=True)
 assert len(results)==38
 result=dict(链接=url,版本=rev,当前=sum(x['当前交付']for x in results),首版与前期=len(archive),附件=len(results),图片=doc.count('<img'),站内跳转=len(re.findall('href="[^"]*#dox',doc)),字节=sum(q['字节']for q in results),校验=results)
 print({k:v for k,v in result.items() if k!='校验'},flush=True)
 Path('放映室核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':confirm()
