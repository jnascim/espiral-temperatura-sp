"""Gera a página interativa e os vídeos MP4 (fundo preto e branco), usando o Chrome em modo headless.

Com um número de quadro como argumento (0 a 899), grava só um PNG por fundo.
Um segundo argumento define a altura em pixels (3840 = 4K): 3_renderizar.py 899 3840
"""
import sys,os,subprocess,tempfile,threading,re,shutil
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
import imageio_ffmpeg
OUT='saida';only=sys.argv[1] if len(sys.argv)>1 else None
ALTURA=sys.argv[2] if len(sys.argv)>2 else '1350'
CHROME=os.environ.get('CHROME','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
html=open('modelo.html',encoding='utf8').read().replace('/*DATA*/',open(OUT+'/data.json').read())
open(OUT+'/espiral_temperatura_sao_paulo.html','w',encoding='utf8').write(html)
ex=re.sub(r'<script id="ui">.*?</script>',lambda m:'<script>'+open('exportar.js',encoding='utf8').read()+'</script>',html,flags=re.S)
ff=imageio_ffmpeg.get_ffmpeg_exe();P={};ev={t:threading.Event() for t in('dark','light')};nm={'dark':'preto','light':'branco'}
class S(BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):s.send_response(200);s.send_header('Content-Type','text/html; charset=utf-8');s.end_headers();s.wfile.write(ex.encode())
    def do_POST(s):
        u=urlparse(s.path);q=parse_qs(u.query);t=q['th'][0];b=s.rfile.read(int(s.headers.get('Content-Length',0)))
        if u.path=='/frame':
            if only:open(f'{OUT}/quadro_{t}_{only}.png','wb').write(b)
            else:P[t].stdin.write(b)
        else:ev[t].set()
        s.send_response(200);s.send_header('Content-Length','0');s.end_headers()
sv=ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=sv.serve_forever,daemon=True).start()
C=[];tmp=[]
for t in ev:
    if not only:P[t]=subprocess.Popen([ff,'-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f'{OUT}/espiral_sao_paulo_fundo_{nm[t]}.mp4'],stdin=subprocess.PIPE)
    d=tempfile.mkdtemp(dir='.');tmp.append(d)
    C.append(subprocess.Popen([CHROME,'--headless=new','--no-first-run','--user-data-dir='+os.path.abspath(d),f'http://127.0.0.1:{sv.server_port}/?th={t}'+(f'&f={only}&h={ALTURA}' if only else '')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
ok=[e.wait(280) for e in ev.values()];print('ok',ok)
for p in P.values():p.stdin.close();print('ffmpeg',p.wait())
for p in C:p.terminate();p.wait()
for d in tmp:shutil.rmtree(d,ignore_errors=True)
