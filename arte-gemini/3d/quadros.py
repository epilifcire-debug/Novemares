# Anima o Murilo 3D e grava em pixel (128 px de altura): sprites/<movimento>.png (tira) e murilo-movimentos.gif. Antes: npm i three@0.170
import os,base64,threading,http.server,math,numpy as np,cv2
from PIL import Image
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('sprites',exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=S.serve_forever,daemon=True).start()
g_='guarda';M={                                             # movimento -> [(pose de, pose para, quanto, milissegundos)]; numero = movimento da Tripo
 'parado':[(g_,'respira',(1-math.cos(k*math.pi/3))/2,150) for k in range(6)],
 'corre':[(1,k/16,None,70) for k in range(8)],
 'golpe':[(g_,g_,0,200),(g_,'arma',.5,70),(g_,'arma',1,220),('arma','desce',.6,40),('arma','desce',1,40),('desce','corta',1,240),('corta','volta',1,110),('volta',g_,.5,80)],
 'defende':[(g_,g_,0,200),(g_,'defende',.6,70),(g_,'defende',1,700),(g_,'defende',.4,80)],
 'dano':[(g_,g_,0,250),(g_,'apanha',.7,50),(g_,'apanha',1,330),(g_,'apanha',.5,90),(g_,'apanha',.2,90)],
 'magia':[(g_,g_,0,200),(g_,'magia',.5,80),(g_,'magia',1,800),(g_,'magia',.5,90)]}
def pequeno(b):
    q=cv2.imdecode(np.frombuffer(base64.b64decode(b),np.uint8),-1).astype(np.float32)/255;a=q[...,3:];p=cv2.resize(q[...,:3]*a,(256,256),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(256,256),interpolation=cv2.INTER_AREA)
    p/=np.maximum(a,.01)[...,None];p=np.clip(p+(p-cv2.GaussianBlur(p,(0,0),1.2))*.8,0,1);return p,a>.5
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.goto(f'http://127.0.0.1:{S.server_port}/anima.html?m=murilo-animado.glb');g.wait_for_function('window.pronto');g.evaluate('window.pronto')
    Q={n:[pequeno(g.evaluate('a=>typeof a[0]=="number"?foto(a[0],a[1],45,1,.72):pose(a[0],a[1],a[2],45,1,.72)',list(q[:3]))) for q in l] for n,l in M.items()};assert not e,e
# uma paleta so para todos os quadros, senao a cor pisca
T=np.concatenate([p[a] for l in Q.values() for p,a in l]).astype(np.float32);cv2.setRNGSeed(1);_,_,C=cv2.kmeans(T[::7],44,None,(3,30,.001),2,cv2.KMEANS_PP_CENTERS)
def quadro(p,a):
    z=np.zeros((256,256,4),np.uint8);b=cv2.dilate(a.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0;z[b]=(33,18,33,255);z[a,:3]=(C[((p[a][:,None]-C[None])**2).sum(2).argmin(1)]*255).round();return z
F={n:[quadro(*x) for x in l] for n,l in Q.items()}
for n,l in F.items():
    assert not any(q[0].any() or q[-1].any() or q[:,0].any() or q[:,-1].any() for q in l),n+' saiu do quadro'
    cv2.imwrite(f'sprites/{n}.png',np.concatenate(l,1))
# amostra: os seis lado a lado, cada um no seu ritmo
passo=40;dur={n:sum(q[3] for q in l) for n,l in M.items()};total=4800;G=[]
def em(n,t):
    t%=dur[n]+(500 if n not in('parado','corre') else 0)
    for q,f in zip(M[n],F[n]):
        if t<q[3]:return f
        t-=q[3]
    return F[n][0]
for t in range(0,total,passo):
    L=[]
    for n in M:
        f=em(n,t)[40:236,32:240];c=np.full((196,208,3),(74,52,44),np.uint8);c[172:]=(58,40,34);m=f[...,3]>0;c[m]=f[m][:,:3];c=cv2.resize(c,None,fx=2,fy=2,interpolation=0);cv2.putText(c,{'parado':'PARADO','corre':'CORRE','golpe':'GOLPE','defende':'DEFENDE','dano':'LEVA DANO','magia':'MAGIA'}[n],(12,28),0,.65,(210,225,240),2,cv2.LINE_AA);L.append(c)
    G.append(Image.fromarray(np.concatenate([np.concatenate(L[:3],1),np.concatenate(L[3:],1)])[...,::-1]))
P=G[0].quantize(200);G=[x.quantize(palette=P,dither=0) for x in G];G[0].save('murilo-movimentos.gif',save_all=True,append_images=G[1:],duration=passo,loop=0,optimize=False)
