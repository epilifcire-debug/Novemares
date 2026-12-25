# Chefes e monstros vindos do Gemini: quadro 0 parado, quadro 1 golpe (quando ha dois). Densidade 1,5 na tela.
import cv2,numpy as np
from corta import tira,menor
def limpa(arq,larg,vira=False):
    o=tira(arq+'.jpg');t=menor(o,larg,round(o.shape[0]*larg/o.shape[1]))
    v=np.maximum(0,np.minimum(t[...,0],t[...,2])-t[...,1]-.02);t[...,0]-=v;t[...,2]-=v
    t[...,3]=t[...,3]>.5;k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8));t[lab!=1+st[1:,4].argmax()]=0
    return t[:,::-1] if vira else t
def monta(nome,larg,*poses,chao=None,cor=None):
    fr=[limpa(a,larg,v) for a,v,*_ in poses]
    for i,p in enumerate(poses):                        # (arquivo, espelha, largura, puxa): pose que veio menor que a outra
        if len(p)>2:
            g=limpa(p[0],p[2],p[1]);H=max(g.shape[0],fr[0].shape[0]);fr=[np.pad(f,((H-f.shape[0],0),(p[3],0),(0,0))) for f in fr];g=np.pad(g,((H-g.shape[0],0),(0,max(0,fr[0].shape[1]-g.shape[1])),(0,0)));fr[i]=g[:,:fr[0].shape[1]]
    if chao is None:                                    # encosta os pes das duas poses na mesma linha
        base=[np.nonzero(f[...,3].any(1))[0].max() for f in fr];fr=[np.roll(f,max(base)-b,0) for f,b in zip(fr,base)]
    a=np.any([f[...,3] for f in fr],0);ys,xs=np.nonzero(a);w=-(-(xs.max()+1-xs.min())//3)*3;h=-(-(ys.max()+1-ys.min())//3)*3;y1=ys.max()+1;x0=max(0,min(xs.min(),a.shape[1]-w))
    im=np.clip(np.concatenate([np.pad(f,((h,0),(0,0),(0,0)))[y1:y1+h,x0:x0+w] for f in fr],1),0,1)
    if cor:
        q=cv2.cvtColor(im[...,:3].astype(np.float32),cv2.COLOR_BGR2HSV);m=(q[...,0]>120)&(q[...,0]<290)&(q[...,1]>.06);q[m]=np.c_[np.full(m.sum(),cor[0]),np.minimum(1,q[m,1]*cor[1]),np.minimum(1,q[m,2]*cor[2])];im[...,:3]=np.clip(cv2.cvtColor(q,cv2.COLOR_HSV2BGR),0,1)
    cv2.imwrite(f'../site/art/{nome}.png',(im*255).round().astype(np.uint8));print(f'{nome}:[{w/1.5:g},{h/1.5:g},{len(fr)},1.5]')
if __name__=='__main__':
    monta('mordrake',240,('mordrake-parado',1),('mordrake-golpe',1))
    monta('dragao',270,('dragao-parado',0),('dragao-golpe',0),chao=1)
    monta('javalirei',249,('javali-golpe',0))            # so a pose de coroa: na outra ele esta sem coroa e sem armadura
    monta('caranguejorei',255,('caranguejo-parado',0),('caranguejo-golpe',0))
    monta('armadurarei',219,('armadura-parado',1),('armadura-golpe',0,245,33))
    monta('javali',174,('javali-parado',0))              # o javali sem coroa virou o comum
    monta('caranguejo',165,('caranguejo-parado',0),cor=(22,1.15,1.12))   # provisorio: chefe menor e cor de areia
