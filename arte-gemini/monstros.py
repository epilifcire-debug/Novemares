# Chefes e monstros comuns vindos do Gemini. Chefes: quadro 0 parado, quadro 1 golpe (quando ha dois). Densidade 3 na tela.
import cv2,numpy as np
from corta import tira,menor,grava
E=2                                                     # chefes com 3 pontos por ponto do jogo (era 1,5), sem pixel
def limpa(arq,larg,vira=False):
    o=tira(arq+'.jpg');larg*=E;t=menor(o,larg,round(o.shape[0]*larg/o.shape[1]))
    v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.02);t[...,0]-=v;t[...,2]-=v
    k,lab,st,_=cv2.connectedComponentsWithStats((t[...,3]>.5).astype(np.uint8));m=cv2.dilate((lab==1+st[1:,4].argmax()).astype(np.uint8),np.ones((3,3),np.uint8));t[m==0]=0
    return t[:,::-1] if vira else t
def monta(nome,larg,*poses,chao=None):
    fr=[limpa(a,larg,v) for a,v,*_ in poses]
    for i,p in enumerate(poses):                        # (arquivo, espelha, largura, puxa): pose que veio menor que a outra
        if len(p)>2:
            g=limpa(p[0],p[2],p[1]);H=max(g.shape[0],fr[0].shape[0]);fr=[np.pad(f,((H-f.shape[0],0),(p[3]*E,0),(0,0))) for f in fr];g=np.pad(g,((H-g.shape[0],0),(0,max(0,fr[0].shape[1]-g.shape[1])),(0,0)));fr[i]=g[:,:fr[0].shape[1]]
    if chao is None:                                    # encosta os pes das duas poses na mesma linha
        base=[np.nonzero((f[...,3]>.5).any(1))[0].max() for f in fr];fr=[np.roll(f,max(base)-b,0) for f,b in zip(fr,base)]
    a=np.any([f[...,3]>.5 for f in fr],0);ys,xs=np.nonzero(a);w=-(-(xs.max()+1-xs.min())//6)*6;h=-(-(ys.max()+1-ys.min())//6)*6;y1=ys.max()+1;x0=max(0,min(xs.min(),a.shape[1]-w))
    im=np.clip(np.concatenate([np.pad(f,((h,0),(0,0),(0,0)))[y1:y1+h,x0:x0+w] for f in fr],1),0,1)
    grava(f'../site/art/{nome}.webp',im);print(f'{nome}:[{w/3:g},{h/3:g},{len(fr)},3]')
# A arte dos comuns nasceu em pixel: dobra tres vezes arredondando os degraus (scale2x, com folga de cor) e reduz lisa
def alisa(im,k):
    p=im.copy();p[...,:3]*=p[...,3:]
    for _ in range(3):
        q=np.pad(p,((1,1),(1,1),(0,0)),'edge');A,B,C,D=q[:-2,1:-1],q[1:-1,2:],q[1:-1,:-2],q[2:,1:-1]   # cima, direita, esquerda, baixo
        ig=lambda a,b:(np.abs(a-b).max(-1)<.13)[...,None];o=np.repeat(np.repeat(p,2,0),2,1)
        o[::2,::2]=np.where(ig(C,A)&~ig(C,D)&~ig(A,B),(A+C)/2,p);o[::2,1::2]=np.where(ig(A,B)&~ig(A,C)&~ig(B,D),(A+B)/2,p)
        o[1::2,::2]=np.where(ig(D,C)&~ig(D,B)&~ig(C,A),(C+D)/2,p);o[1::2,1::2]=np.where(ig(B,D)&~ig(B,A)&~ig(D,C),(B+D)/2,p);p=o
    p=cv2.GaussianBlur(p,(0,0),2.6);p=cv2.resize(p,(round(im.shape[1]*k),round(im.shape[0]*k)),interpolation=cv2.INTER_AREA);p[...,:3]/=np.maximum(p[...,3:],1e-3);return p
# Folha 2x2 dos comuns: parado, golpe / dano, morte. n = pixels da arte na folha; D = densidade; vira = poses espelhadas; pulo = altura da pose de golpe
def folha(nome,n,D,vira=(),pulo=0):
    o=tira(f'm-{nome}.jpg');T=o.shape[0]/n;c=((np.arange(n)+.5)*T).astype(int)
    t=np.mean([o[c+dy][:,c+dx] for dy in(-1,0,1) for dx in(-1,0,1)],0)        # so o miolo de cada pixel, sem a borda do jpg
    v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.06)*(t[...,3]<.98);t[...,0]-=v;t[...,2]-=v;t[...,3]=t[...,3]>.5
    k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8),connectivity=8)
    for q in range(1,k):
        if st[q,4]<3:t[lab==q]=0
    m=n//2;fr=[]
    for i,(y,x) in enumerate(((0,0),(0,1),(1,0),(1,1))):
        f=t[y*m:y*m+m,x*m:x*m+m];f=f[:,::-1] if i in vira else f;ys,xs=np.nonzero(f[...,3]);g=np.zeros((m,m*2,4),np.float32)
        f=f[ys.min():ys.max()+1,xs.min():xs.max()+1];b=m-(pulo if i==1 else 0);x0=m-round(np.median(xs)-xs.min());g[b-f.shape[0]:b,x0:x0+f.shape[1]]=f;fr.append(g)
    ys,xs=np.nonzero(np.any([f[...,3] for f in fr],0));r=max(m-xs.min(),xs.max()+1-m);r=-(-r//3)*3;h=-(-(m-ys.min())//3)*3
    im=np.concatenate([alisa(f[m-h:,m-r:m+r],3/D) for f in fr],1);grava(f'../site/art/{nome}.webp',im);print(f'{nome}:[{2*r/D:g},{h/D:g},4,3]')
if __name__=='__main__':
    folha('slime',228,.75,pulo=9)
    folha('goblin',256,1,vira=(2,))
    folha('lagarto',256,.75,pulo=5)
    folha('caramujo',256,.75)
    folha('caranguejo',256,.75)
    folha('esqueleto',256,1,vira=(2,))
    folha('arqueiro',256,1,vira=(2,))
    monta('mordrake',240,('mordrake-parado',1),('mordrake-golpe',1))
    monta('dragao',270,('dragao-parado',0),('dragao-golpe',0),chao=1)
    monta('javalirei',249,('javali-golpe',0))            # so a pose de coroa: na outra ele esta sem coroa e sem armadura
    monta('caranguejorei',255,('caranguejo-parado',0),('caranguejo-golpe',0))
    monta('armadurarei',219,('armadura-parado',1),('armadura-golpe',0,245,33))
    monta('javali',174,('javali-parado',0))              # o javali sem coroa virou o comum
