# Folhas de caminhada e de corrida do Murilo: 4 direcoes (frente, direita, costas, esquerda) x 3 quadros (pernas juntas, passo A, passo B).
import cv2,numpy as np
from corta import tira,menor
FW,FH,D,ALT=36,34,2,29
def figuras(arq):
    global o,lab,st,fig
    o=tira(arq);v=np.maximum(0,np.minimum(o[...,0],o[...,2])-o[...,1]-.03);o[...,0]-=v;o[...,2]-=v
    H,W=o.shape[:2];ch,cw=H//4,W//4
    k,lab,st,ce=cv2.connectedComponentsWithStats((o[...,3]>.5).astype(np.uint8));fig={}
    for j in range(1,k):
        if st[j][4]>W*H*.005:fig[(int(ce[j][1]//ch),int(ce[j][0]//cw))]=j
    assert len(fig)==16,len(fig)
def pega(l,c):
    j=fig[(l,c)];x,y,w,h,_=st[j];q=o[y:y+h,x:x+w].copy();q[...,3]*=cv2.dilate((lab[y:y+h,x:x+w]==j).astype(np.uint8),np.ones((3,3),np.uint8));return q
def poe(c,e):
    t=menor(c,round(c.shape[1]*e),round(c.shape[0]*e));t[...,3]=t[...,3]>.5;a=np.nonzero(t[:int(t.shape[0]*.35),:,3])[1];cx=(a.min()+a.max())/2   # alinha pela cabeca
    f=np.zeros((FH*D,FW*D,4),np.float32);X=round(FW*D/2-cx);Y=FH*D-2*D-t.shape[0];assert X>=0 and Y>=0 and X+t.shape[1]<=FW*D,(X,Y,t.shape);f[Y:Y+t.shape[0],X:X+t.shape[1]]=t;f[f[...,3]==0]=0;return f
def juntas(f,lado):
    g=f.copy();base=FH*D-2*D;y0=base-round(ALT*D*.17)
    if lado:                                                        # de lado: aproxima as pernas do eixo do corpo
        p=f[y0:base];n=np.zeros_like(p);c=round(FW*D/2)
        for i in range(p.shape[0]):
            s=1-.55*min(1,(i+1)/(p.shape[0]*.5))
            for x in range(FW*D):
                xs=round(c+(x-c)/s)
                if 0<=xs<FW*D and p[i,xs,3]:n[i,x]=p[i,xs]
        capa=(p[...,2]>.45)&(p[...,1]<.3)&(p[...,3]>0);n[capa]=p[capa];g[y0:base]=n
    else:                                                           # de frente e de costas: repete a perna apoiada do outro lado
        m=FW*D//2;p=f[y0:base];alto=[np.nonzero(p[:,s,3].any(1))[0].max(initial=0) for s in(slice(0,m),slice(m,None))]
        g[y0:base]=np.concatenate([p[:,:m],p[:,:m][:,::-1]],1) if alto[0]>alto[1] else np.concatenate([p[:,m:][:,::-1],p[:,m:]],1)
    return g
def folha(arq,sai,linhas,mesma=False):
    figuras(arq);L=[];e0=ALT*D/pega(0,0).shape[0]
    for l,(A,B) in enumerate(linhas()):
        e=e0 if mesma else ALT*D/A.shape[0];A,B=poe(A,e),poe(B,e);L.append(np.concatenate([juntas(A,l%2),A,B],1))
    im=np.clip(np.concatenate(L,0),0,1);cv2.imwrite(f'../site/art/{sai}.png',(im*255).round().astype(np.uint8))
    h,s,v=cv2.split(cv2.cvtColor(im[...,:3].astype(np.float32),cv2.COLOR_BGR2HSV));op=(im[...,3]>0)&((np.arange(im.shape[0])%(FH*D)>FH*D-2*D-ALT*D*.60)[:,None])       # paladino: mesmas cores da batalha
    m=(s<.24)&(v>.27)&op;h[m]=44;s[m]=.46;v[m]=np.minimum(1,v[m]*1.18);m=((h<14)|(h>346))&(s>.6)&(v>.25)&op;h[m]=222;s[m]*=.85
    cv2.imwrite(f'../site/art/{sai}2.png',(np.dstack([np.clip(cv2.cvtColor(cv2.merge([h,s,v]),cv2.COLOR_HSV2BGR),0,1),im[...,3]])*255).round().astype(np.uint8))
folha('murilo-anda.jpg','anda',lambda:[(pega(l,a),pega(l,b)) for l,(a,b) in enumerate([(0,1),(0,0),(0,2),(0,0)])])
# correndo: a fileira da esquerda veio com os 4 quadros iguais, entao ela espelha a da direita, que tem os dois bracos
folha('murilo-corre.jpg','corre',lambda:[(pega(0,0),pega(0,1)),(pega(1,0),pega(1,1)),(pega(2,0),pega(2,2)),(pega(1,0)[:,::-1],pega(1,1)[:,::-1])],True)
