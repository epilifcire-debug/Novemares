# Chefes e monstros comuns vindos do Gemini. Chefes: quadro 0 parado, quadro 1 golpe (quando ha dois). Densidade 1,5 na tela.
import cv2,numpy as np
from corta import tira,menor
def limpa(arq,larg,vira=False):
    o=tira(arq+'.jpg');t=menor(o,larg,round(o.shape[0]*larg/o.shape[1]))
    v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.02);t[...,0]-=v;t[...,2]-=v
    t[...,3]=t[...,3]>.5;k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8));t[lab!=1+st[1:,4].argmax()]=0
    return t[:,::-1] if vira else t
def monta(nome,larg,*poses,chao=None):
    fr=[limpa(a,larg,v) for a,v,*_ in poses]
    for i,p in enumerate(poses):                        # (arquivo, espelha, largura, puxa): pose que veio menor que a outra
        if len(p)>2:
            g=limpa(p[0],p[2],p[1]);H=max(g.shape[0],fr[0].shape[0]);fr=[np.pad(f,((H-f.shape[0],0),(p[3],0),(0,0))) for f in fr];g=np.pad(g,((H-g.shape[0],0),(0,max(0,fr[0].shape[1]-g.shape[1])),(0,0)));fr[i]=g[:,:fr[0].shape[1]]
    if chao is None:                                    # encosta os pes das duas poses na mesma linha
        base=[np.nonzero(f[...,3].any(1))[0].max() for f in fr];fr=[np.roll(f,max(base)-b,0) for f,b in zip(fr,base)]
    a=np.any([f[...,3] for f in fr],0);ys,xs=np.nonzero(a);w=-(-(xs.max()+1-xs.min())//3)*3;h=-(-(ys.max()+1-ys.min())//3)*3;y1=ys.max()+1;x0=max(0,min(xs.min(),a.shape[1]-w))
    im=np.clip(np.concatenate([np.pad(f,((h,0),(0,0),(0,0)))[y1:y1+h,x0:x0+w] for f in fr],1),0,1)
    cv2.imwrite(f'../site/art/{nome}.png',(im*255).round().astype(np.uint8));print(f'{nome}:[{w/1.5:g},{h/1.5:g},{len(fr)},1.5]')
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
    im=np.concatenate([f[m-h:,m-r:m+r] for f in fr],1);cv2.imwrite(f'../site/art/{nome}.png',(np.clip(im,0,1)*255).round().astype(np.uint8));print(f'{nome}:[{2*r/D:g},{h/D:g},4,{D:g}]'.replace('0.75','.75'))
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
