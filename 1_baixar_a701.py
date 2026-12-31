"""Baixa só os CSVs da estação A701 de dentro dos ZIPs anuais do INMET (via HTTP Range)."""
import io,os,zipfile,requests
from concurrent.futures import ThreadPoolExecutor
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;s.s=requests.Session();r=s.s.get(u,headers={'Range':'bytes=0-0'},timeout=20);s.n=int(r.headers['Content-Range'].split('/')[1])
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):
        s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def readinto(s,b):
        if s.p>=s.n:return 0
        e=min(s.p+len(b),s.n)-1
        r=s.s.get(s.u,headers={'Range':f'bytes={s.p}-{e}'},timeout=30);assert r.status_code==206
        b[:len(r.content)]=r.content;s.p+=len(r.content);return len(r.content)
def go(y):
    try:
        z=zipfile.ZipFile(io.BufferedReader(R(f'https://portal.inmet.gov.br/uploads/dadoshistoricos/{y}.zip'),262144))
        ns=[n for n in z.namelist() if '_A701_' in n.upper()]
        for n in ns: open(f'dados/a701/{y}.csv','wb').write(z.read(n))
        return y,len(z.namelist()),ns
    except Exception as e:return y,repr(e)
os.makedirs('dados/a701',exist_ok=True)
with ThreadPoolExecutor(5) as p:
    for r in p.map(go,range(2006,2027)):print(r,flush=True)
