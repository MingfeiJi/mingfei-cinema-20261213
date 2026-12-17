from packs import *
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import mimetypes
class Serve(BaseHTTPRequestHandler):
 def do_GET(self):
  url=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
  if url not in pages:self.send_error(404);return
  n,p=pages[url]; raw=zz[n].read(p)
  self.send_response(200)
  self.send_header('Content-Type',mimetypes.guess_type(p)[0] or 'application/octet-stream')
  self.send_header('Content-Length',str(len(raw)))
  self.send_header('Content-Security-Policy',"default-src 'self' 'unsafe-inline' blob: data:; connect-src 'self' blob: data:")
  self.send_header('Cache-Control','no-store')
  self.end_headers();self.wfile.write(raw)
zz={n:ZipFile(arfile(n)) for n in ['04','08']}
pages={}
for n,z in zz.items():
 pre=stems[n]+'/'+targets[n][0][1]+'/'
 for path in z.namelist():
  if path.startswith(pre) and path.endswith(('.css','.html','.js','.jpg','.mp4','.m4a','.woff2')) and ('src/'not in path or n=='04'):
   pages['/'+n+'/'+path[len(pre):]]=(n,path)
serv=ThreadingHTTPServer(('127.0.0.1',0),Serve)
serv.timeout=1
print('PID',os.getpid(),flush=True)
for n in zz:print('http://127.0.0.1:'+str(serv.server_address[1])+'/'+n+'/index.html',flush=True)
start=time.monotonic()
while time.monotonic()-start<480 and not (out/'结束试放').exists():serv.handle_request()
serv.server_close()
