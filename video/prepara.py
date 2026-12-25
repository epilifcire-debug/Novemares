# Recorta os retratos em alta e alisa o Mordrake (pixel art -> traço liso) para a abertura.
import sys,cv2,numpy as np
sys.path.insert(0,'../arte-gemini');from corta import tira,menor
def salva(n,o):cv2.imwrite(n,(np.clip(o,0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
for n in('murilo','livia','ravi'):
    o=tira(f'../arte-gemini/{n}-retrato.jpg');salva(n+'.webp',menor(o,1296,1728))
def dobra(a):                                            # EPX/Scale2x com tolerancia: arredonda a escada do pixel
    P=np.pad(a,((1,1),(1,1),(0,0)),'edge');A,B,C,D=P[:-2,1:-1],P[1:-1,2:],P[1:-1,:-2],P[2:,1:-1]
    e=lambda x,y:np.abs(x-y).sum(2)<.16
    r=np.repeat(np.repeat(a,2,0),2,1)
    for (i,j),(x,y,p,q) in {(0,0):(C,A,D,B),(0,1):(A,B,C,D),(1,0):(D,C,B,A),(1,1):(B,D,A,C)}.items():
        m=e(x,y)&~e(x,p)&~e(y,q);r[i::2,j::2][m]=((x+y)/2)[m]
    return r
for n in('parado','golpe'):
    o=tira(f'../arte-gemini/mordrake-{n}.jpg');t=menor(o,240 if n=='parado' else 300,320 if n=='parado' else 400);v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.02);t[...,0]-=v;t[...,2]-=v
    t[...,3]=t[...,3]>.5;k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8));t[lab!=1+st[1:,4].argmax()]=0
    t[...,:3]*=t[...,3:]
    for _ in range(3):t=dobra(t)
    t=cv2.resize(t,(1296,1728),interpolation=cv2.INTER_AREA if t.shape[1]>1296 else cv2.INTER_CUBIC)
    t=cv2.bilateralFilter(t[...,:3].astype(np.float32),9,.09,6),cv2.GaussianBlur(t[...,3],(0,0),2.2)
    a=np.clip((t[1]-.5)*2.2+.5,0,1);c=t[0]/np.maximum(cv2.GaussianBlur(t[1],(0,0),.1),.35)[...,None]
    c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),4))*.5,0,1);salva(f'mordrake-{n}.webp',np.dstack([c[...,:3],a]))
# Golpes dos herois: cada celula da folha vira um recorte liso, justo na figura.
def liso(o,nat,vezes=3):
    h=o.shape[0];t=menor(o,round(o.shape[1]*nat/h),nat);t[...,3]=t[...,3]>.5
    k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8));t[lab!=1+st[1:,4].argmax()]=0;t[...,:3]*=t[...,3:]
    v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.06);t[...,0]-=v;t[...,2]-=v
    for _ in range(vezes):t=dobra(t)
    m=cv2.GaussianBlur(t[...,3],(0,0),2);c=cv2.bilateralFilter(t[...,:3].astype(np.float32),7,.09,4)
    c/=np.maximum(cv2.GaussianBlur(t[...,3],(0,0),.1),.35)[...,None];a=np.clip((m-.5)*2.2+.5,0,1)
    ys,xs=np.where(a>.05);return np.dstack([np.clip(c,0,1),a])[ys.min():ys.max()+1,xs.min():xs.max()+1]
P={'murilo':('murilo-batalha',3,2),'livia':('livia-batalha',3,2),'ravi':('ravi-batalha',4,1)}
for n,(f,c,l) in P.items():
    o=tira(f'../arte-gemini/{f}.jpg');H,W=o.shape[:2]
    for i in range(c*l):
        q=o[H*(i//c)//l:H*(i//c+1)//l,W*(i%c)//c:W*(i%c+1)//c]
        if (q[...,3]>.5).mean()<.02:continue
        r=liso(q,round(q.shape[0]/4));salva(f'p-{n}-{i}.webp',r);print(n,i,r.shape)
# Rosto serio para a luta: desce os cantos da boca e franze a testa (x,y,raio,desce).
S={'murilo':[(692,686,26,12),(778,688,24,9),(742,532,30,8),(792,534,20,6)],'livia':[(696,686,24,11),(770,690,22,8),(733,520,40,17),(690,512,40,6),(798,530,24,13),(690,550,34,4)],'ravi':[(684,683,28,17),(772,691,24,10)]}
for n,z in S.items():
    a=cv2.imread(n+'.webp',-1);y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype(np.float32);d=sum(q*np.exp(-((x-cx)**2+(y-cy)**2)/r**2) for cx,cy,r,q in z)
    cv2.imwrite(n+'-serio.webp',cv2.remap(a,x,(y-d).astype(np.float32),cv2.INTER_CUBIC),[cv2.IMWRITE_WEBP_QUALITY,93])
# Vento: 8 quadros em ciclo, so nas pontas (cabelo, capa, manga); rosto parado.
V={'murilo':[(120,1500,380,520,16),(560,320,170,110,5)],'livia':[(250,1050,230,480,20),(470,420,120,200,5)],'ravi':[(230,880,230,420,24),(1010,560,120,160,12)],'mordrake-parado':[(130,1150,200,420,20)]}
for n in('murilo','livia','ravi'):V[n+'-serio']=V[n]
for n,z in V.items():
    a=cv2.imread(n+'.webp',-1);H,W=a.shape[:2];y,x=np.mgrid[:H,:W].astype(np.float32)
    for k in range(8):
        f=k/8*2*np.pi;dx=np.zeros_like(x);dy=dx.copy()
        for cx,cy,rx,ry,am in z:
            w=np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2);dx+=w*am*np.sin(f-y/150+x/260);dy+=w*am*.4*np.cos(f-x/170)
        pm=a.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;r=cv2.remap(pm,x+dx,y+dy,cv2.INTER_LINEAR);r[...,:3]/=np.maximum(r[...,3:]/255,.01);cv2.imwrite(f'{n}-v{k}.webp',np.clip(r,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# Elmo para o close: dobro do tamanho, com a escada do pixel desfeita.
a=cv2.imread('mordrake-parado.webp',-1)[60:800,200:1100];a[...,:3]=(a[...,:3]*(a[...,3:]/255.)).astype(np.uint8);a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
for k in(17,13,9):a=cv2.merge([cv2.medianBlur(c,k) for c in cv2.split(a)])
b=cv2.GaussianBlur(a,(0,0),5);a=cv2.addWeighted(a,1.9,b,-.9,0);a[...,3]=np.clip((cv2.GaussianBlur(a[...,3],(0,0),3).astype(np.float32)-128)*3+128,0,255)
cv2.imwrite('mordrake-rosto.webp',a,[cv2.IMWRITE_WEBP_QUALITY,92])
