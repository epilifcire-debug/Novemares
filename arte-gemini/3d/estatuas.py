# Fotografa um GLB com seis estatuas (3 em cima, 3 embaixo, na ordem parado, prepara, ataca, defende, dano, magia) e separa em poses/<nome>/*.webp
# Uso: python3 estatuas.py <nome> <arquivo.glb>. Antes: npm i three@0.170. Os GLB (uns 50 MB) ficam fora do repositorio.
import sys,os,base64,threading,http.server,functools,shutil,tempfile,numpy as np,cv2
from playwright.sync_api import sync_playwright
nome,arq=sys.argv[1],os.path.abspath(sys.argv[2]);AQUI=os.path.dirname(os.path.abspath(__file__));os.chdir(AQUI)
d=tempfile.mkdtemp();shutil.copy('ver.html',d);os.symlink(AQUI+'/node_modules',d+'/node_modules');os.symlink(arq,d+'/m.glb')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=d));threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.set_default_timeout(180000);g.goto(f'http://127.0.0.1:{S.server_port}/ver.html?m=m.glb');g.wait_for_function('window.pronto');g.evaluate('window.pronto')
    g.evaluate('tela(2520,2880)');i=cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('foto(90,.62)')),np.uint8),-1)
k,lab,st,ce=cv2.connectedComponentsWithStats((i[...,3]>100).astype(np.uint8));L=sorted((j for j in range(1,k) if st[j][4]>8000),key=lambda j:(st[j][1]+st[j][3]>1440+200,ce[j][0]));assert len(L)==6,[st[j] for j in L]
os.makedirs(f'poses/{nome}',exist_ok=True)
for n,j in enumerate(L):
    x,y,w,h,_=st[j];c=i[y:y+h,x:x+w].copy();c[cv2.dilate((lab[y:y+h,x:x+w]==j).astype(np.uint8),np.ones((3,3)))==0]=0
    cv2.imwrite(f'poses/{nome}/{n}-'+('parado','prepara','ataca','defende','dano','magia')[n]+'.webp',c,[cv2.IMWRITE_WEBP_QUALITY,92]);print(nome,n,w,h)
