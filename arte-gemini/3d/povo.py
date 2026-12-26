# Folhas da rainha (rainha.html) e do guarda, da sentinela e do lenhador (povo.html), em sprites/<nome>.png: parado na 9a coluna; 8 passos x 4 direcoes, quadro 64x72, pes a 6 px do fim. O art/gente.py encaixa tudo em site/art/gente.png. Antes: npm i three@0.170
import os,base64,threading,http.server,numpy as np,cv2
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=S.serve_forever,daemon=True).start()
W,A=64,72;U=1.17/64                                       # 1 px do quadro em unidades do modelo
def pequeno(b):
    q=cv2.imdecode(np.frombuffer(base64.b64decode(b),np.uint8),-1).astype(np.float32)/255;a=q[...,3:];p=cv2.resize(q[...,:3]*a,(W,A),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(W,A),interpolation=cv2.INTER_AREA);p/=np.maximum(a,.01)[...,None]
    p=np.clip(p+(p-cv2.GaussianBlur(p,(0,0),1))*.7,0,1);a=a>.5;b=cv2.dilate(a.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0;f=np.zeros((A,W,4),np.float32);f[b]=(.13,.07,.13,1);f[a,:3]=p[a];return f
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);e=[]
    for n in('rainha','guarda','sentinela','lenhador'):
        g=b.new_page();g.on('pageerror',lambda x:e.append(str(x)));g.goto(f'http://127.0.0.1:{S.server_port}/'+('rainha.html' if n=='rainha' else 'povo.html?q='+n));g.wait_for_function('window.pronto')
        F=lambda k,a:pequeno(g.evaluate('a=>quadro(...a)',[k,a,W/2*U,A/2*U,10]))
        R=np.concatenate([np.concatenate([F(k,a) for k in[i/8 for i in range(8)]+[-1]],1) for a in(90,0,270,180)])
        for l in range(4):
            for k in range(9):q=R[l*A:l*A+A,k*W:k*W+W,3];assert not(q[0].any() or q[-1].any() or q[:,0].any() or q[:,-1].any()),(n,l,k)
        cv2.imwrite(f'sprites/{n}.png',(R*255).round().astype(np.uint8));cv2.imwrite(f'/tmp/{n}.png',cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('quadro(-1,60,.55,.62,10)')),np.uint8),-1));g.close()
    assert not e,e
