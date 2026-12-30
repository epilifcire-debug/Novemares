# Todo mundo do mapa, dos modelos por codigo (rainha.html e povo.html), sem pixel. Antes: npm i three@0.170
# ../../site/art/gente.webp = quadro de 96x108 (32x36 no jogo): 8 passos + parado x 4 direcoes (frente, direita, costas, esquerda), 8 pessoas por coluna, na ordem de PESSOAS (mapa.js)
# ../../site/art/rostos.webp = rosto de 180x180 para as conversas, 8 por linha
import os,base64,threading,http.server,numpy as np,cv2
from PIL import Image
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=S.serve_forever,daemon=True).start()
W,A=96,108;U=1.17/96                                      # 1 px do quadro em unidades do modelo
ORDEM=['rainha','guarda','moca','menino','estal1','anc2','pesc','estal2','anc3','lenhador','estal3','anc4','mineiro','estal4','sentinela']
def reduz(b,w,h,rec=None):                                # contorno escuro e fino, borda lisa
    q=cv2.imdecode(np.frombuffer(base64.b64decode(b),np.uint8),-1).astype(np.float32)/255
    if rec:q=q[rec[1]:rec[3],rec[0]:rec[2]]
    a=q[...,3:];k=q.shape[0]/h;p=q[...,:3]*a;e=cv2.dilate(a[...,0],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*round(k*.8)+1,)*2))[...,None];e=e*.8+a*.2;p=p+(e-a).clip(0)*np.float32([.13,.07,.13])
    p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA);e=cv2.resize(e,(w,h),interpolation=cv2.INTER_AREA);return np.dstack([np.clip(p/np.maximum(e,.01)[...,None],0,1),e])
def grava(n,m):Image.fromarray(cv2.cvtColor((m*255).round().astype(np.uint8),cv2.COLOR_BGRA2RGBA)).save(f'../../site/art/{n}.webp',quality=74,alpha_quality=60,method=6)
if __name__=='__main__':
    G=np.zeros((8*4*A,18*W,4),np.float32);C=np.zeros((360,1440,4),np.float32)
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);e=[]
        for n,q in enumerate(ORDEM):
            g=b.new_page();g.on('pageerror',lambda x:e.append(str(x)));g.goto(f'http://127.0.0.1:{S.server_port}/'+('rainha.html' if q=='rainha' else 'povo.html?q='+q));g.wait_for_function('window.pronto')
            R=np.concatenate([np.concatenate([reduz(g.evaluate('a=>quadro(...a)',[k,a,W/2*U,A/2*U,10]),W,A) for k in[i/8 for i in range(8)]+[-1]],1) for a in(90,0,270,180)])
            for l in range(4):
                for k in range(9):x=R[l*A:l*A+A,k*W:k*W+W,3];assert max(x[0].max(),x[-1].max(),x[:,0].max(),x[:,-1].max())<.1,(q,l,k)
            G[n%8*4*A:(n%8+1)*4*A,n//8*9*W:(n//8+1)*9*W]=R
            y=round((1.085-(.62 if q=='menino' else .80))*700)-165                                             # 700 px por unidade; cabeca no meio
            C[n//8*180:n//8*180+180,n%8*180:n%8*180+180]=reduz(g.evaluate('quadro(-1,72,.585,.585,6)'),180,180,(409-165,max(0,y),409+165,max(0,y)+330));g.close()
        assert not e,e
    grava('gente',G);grava('rostos',C)
