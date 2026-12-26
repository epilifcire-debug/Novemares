# Fotografa o GLB em varios angulos e converte para o pixel do jogo, com a cor da arte original. Antes: npm i three@0.170 (nesta pasta).
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys,base64,threading,http.server,functools,numpy as np,cv2
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H));threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.goto(f'http://127.0.0.1:{S.server_port}/ver.html?m=murilo-v2.glb');g.wait_for_function('window.pronto');g.evaluate('window.pronto')
    F=[cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('a=>foto(a)',a)),np.uint8),1) for a in(90,0,45,270)]
    P=[cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('a=>foto(a[0],1,0,a[1])',[a,-35])),np.uint8),1) for a in(20,70)]
fundo=np.array([220,220,220])
def masc(i):return (np.abs(i.astype(int)-fundo).max(2)>6).astype(np.uint8)
A='murilo-%s.png';art=[cv2.imread(A%n) for n in('frente','lado-direita')]
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def fundo_art(i):return (np.abs(i.astype(int)-np.array([219,219,219])).max(2)>6)
ra,rf=lab(art[0])[fundo_art(art[0])],lab(F[0])[masc(F[0])>0]
# acerta a cor pela arte original: casa a distribuicao de cada canal
Q=np.linspace(0,100,33);T=[(np.percentile(rf[:,c],Q),np.percentile(ra[:,c],Q)) for c in range(3)]
def cor(i):
    l=lab(i)
    for c in range(3):l[...,c]=np.interp(l[...,c],*T[c])
    return np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2BGR),0,1)
def pixel(i,alto=128):
    m=masc(i);ys,xs=np.where(m);c=cor(i)[ys.min():ys.max()+1,xs.min():xs.max()+1];m=m[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32);w=round(c.shape[1]*alto/c.shape[0])
    q=cv2.resize(c*m[...,None],(w,alto),interpolation=3);a=cv2.resize(m,(w,alto),interpolation=3);q/=np.maximum(a,.01)[...,None];q=np.clip(q+(q-cv2.GaussianBlur(q,(0,0),1.2))*.9,0,1)
    a=np.pad(a>.5,2);q=np.pad(q,((2,2),(2,2),(0,0)))
    px=q[a].astype(np.float32);cv2.setRNGSeed(1);_,lb,ce=cv2.kmeans(px,36,None,(3,30,.001),2,cv2.KMEANS_PP_CENTERS);q[a]=ce[lb[:,0]]
    b=cv2.dilate(a.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0;o=np.full(q.shape,.86,np.float32);o[b]=(.13,.07,.13);o[a]=q[a]
    return cv2.resize((o*255).astype(np.uint8),None,fx=5,fy=5,interpolation=0)
def orig(i):
    m=fundo_art(i);ys,xs=np.where(m);c=i[ys.min():ys.max()+1,xs.min():xs.max()+1];return cv2.resize(c,(round(c.shape[1]*660/c.shape[0]),660),interpolation=3)
R=[]
for t,i in(('ARTE',orig(art[0])),('3D',pixel(F[0])),('ARTE',orig(art[1])),('3D',pixel(F[1])),('3D 45',pixel(F[2]))):
    z=np.full((740,560,3),219,np.uint8);h,w=i.shape[:2];w=min(w,560);z[60:60+h,(560-w)//2:(560-w)//2+w]=i[:,:w];cv2.putText(z,t,(20,40),0,1.1,(40,40,40),2);R.append(z)
cv2.imwrite('comparacao.png',np.concatenate(R,1));cv2.imwrite('por-baixo.png',np.concatenate(P,1))
