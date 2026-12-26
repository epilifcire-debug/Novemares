# Tira o fundo magenta das artes do Gemini e gera os arquivos do jogo.
import cv2,numpy as np
from glob import glob
def tira(p):
    i=cv2.imread(p).astype(np.float32)/255;b,g,r=i[...,0],i[...,1],i[...,2]
    m=np.minimum(r,b)-g                                   # quanto de magenta tem no pixel
    a=np.clip(1-(m-.12)/.72,0,1);a[m<.2]=1
    solto=a[...,None]
    c=np.where(solto>.02,(i-(1-solto)*np.array([1,0,1]))/np.maximum(solto,.02),0);c=np.clip(c,0,1)
    v=np.maximum(0,np.minimum(c[...,0],c[...,2])-c[...,1]-.10)*(a<.999);c[...,0]-=v;c[...,2]-=v   # resto de rosa na borda
    return np.dstack([c,a])
def grava(n,o):cv2.imwrite(n,(np.clip(o,0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
def menor(o,w,h):
    p=o.copy();p[...,:3]*=p[...,3:];p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA);p[...,:3]/=np.maximum(p[...,3:],1e-3);return p
if __name__=='__main__':
    for n in('murilo','livia','ravi'):
        o=tira(f'{n}-retrato.jpg');H,W=o.shape[:2];y0=int(H*.14);o=o[y0:int(H*.80)]
        h=620;grava(f'../site/art/r-{n}.webp',menor(o,round(o.shape[1]*h/o.shape[0]),h));print(n,H,W)
        x,y,l=dict(murilo=(530,20,720),livia=(560,60,700),ravi=(560,50,720))[n];grava(f'../site/art/r-{n}-rosto.webp',menor(o[y:y+l,x:x+l],168,168))
    # ---- batalha: 6 poses por heroi, na ordem parado, prepara, ataca, defende, dano, magia
    FW,FH,D=112,92,2
    def figuras(arq):
        o=tira(arq);H,W=o.shape[:2]
        v=np.maximum(0,np.minimum(o[...,0],o[...,2])-o[...,1]-.03);o[...,0]-=v;o[...,2]-=v      # nenhuma roupa e rosa: tira o reflexo do fundo
        k,lab,st,ce=cv2.connectedComponentsWithStats((o[...,3]>.5).astype(np.uint8));g=[j for j in range(1,k) if st[j][4]>W*H*.01]
        meio=(min(st[j][1] for j in g)+max(st[j][1]+st[j][3] for j in g))/2;duas=len(g)==6
        g.sort(key=lambda j:((st[j][1]+st[j][3]>meio+H*.1) if duas else 0,ce[j][0]));out=[]
        for j in g:
            x,y,w,h,_=st[j];c=o[y:y+h,x:x+w].copy();m=cv2.dilate((lab[y:y+h,x:x+w]==j).astype(np.uint8),np.ones((5,5),np.uint8))
            for q in range(1,k):                                            # pontas soltas (raio, rastro) que caem na caixa da figura
                if q not in g and st[q][4]>40 and x-4<=ce[q][0]<=x+w+4 and y<=ce[q][1]<=y+h:m|=(lab[y:y+h,x:x+w]==q).astype(np.uint8)
            c[...,3]*=m;out.append(c)
        return out
    a=figuras('ravi-batalha.jpg');b=figuras('ravi-batalha2.jpg');P=dict(murilo=[cv2.imread(p,-1).astype(np.float32)/255 for p in sorted(glob('3d/poses/*.webp'))],  # fotos do modelo 3D
        livia=figuras('livia-batalha.jpg'),ravi=[a[0],a[1],a[2],b[0],a[3],b[1]])
    ALT=dict(murilo=59,livia=57,ravi=60)
    for n,L in P.items():
        assert len(L)==6,(n,len(L));e=ALT[n]/L[0].shape[0]*D;fr=[]
        for c in L:
            pes=np.nonzero(c[-max(4,int(L[0].shape[0]*.1)):,:,3]>.5)[1];cx=(pes.min()+pes.max())/2*e
            t=menor(c,round(c.shape[1]*e),round(c.shape[0]*e));t[...,3]=t[...,3]>.5
            if n=='murilo':t[...,:3]=np.clip(t[...,:3]+(t[...,:3]-cv2.GaussianBlur(t[...,:3],(0,0),1.1))*.7,0,1)   # a foto do 3D sai macia: firma o traco
            f=np.zeros((FH*D,FW*D,4),np.float32);X=round(FW*D/2-cx);Y=FH*D-3*D-t.shape[0]
            assert Y>=0 and X>=0 and X+t.shape[1]<=FW*D,(n,X,Y,t.shape);f[Y:Y+t.shape[0],X:X+t.shape[1]]=t;f[f[...,3]==0]=0
            if n=='murilo':b=(cv2.dilate(f[...,3],np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&(f[...,3]==0);f[b]=(.13,.07,.13,1)   # contorno, que o 3D nao tem
            fr.append(f)
        im=np.clip(np.concatenate(fr,1),0,1);cv2.imwrite(f'../site/art/{n}.png',(im*255).round().astype(np.uint8))
        h,s_,v=cv2.split(cv2.cvtColor(im[...,:3].astype(np.float32),cv2.COLOR_BGR2HSV));op=im[...,3]>0                # cores do 2o grau
        def pinta(m,H,S,V):
            m=m&op;h[m]=H;s_[m]=np.clip(S(s_[m]),0,1);v[m]=np.clip(V(v[m]),0,1)
        if n=='ravi':pinta((h>196)&(h<235)&(s_>.38)&(v<.62),348,lambda x:x*.95,lambda x:x*1.12);pinta((h>150)&(h<=196)&(s_>.25)&(v<.8),42,lambda x:x*1.15,lambda x:x*1.3)
        boca=np.zeros_like(op);boca[92:105,4*224+104:4*224+126]=True                          # no dano ele grita: a boca nao vira azul como a capa
        if n=='murilo':pinta((s_<.24)&(v>.27),44,lambda x:x*0+.46,lambda x:x*1.18);pinta(((h<14)|(h>346))&(s_>.6)&(v>.25)&~boca,222,lambda x:x*.85,lambda x:x*1.05)
        if n=='livia':pinta((h>205)&(h<235)&(s_>.45)&(v>.2),42,lambda x:x*.95,lambda x:x*1.45);pinta((s_<.2)&(v>.5),205,lambda x:x*.6+.34,lambda x:x)
        c=cv2.cvtColor(cv2.merge([h,s_,v]),cv2.COLOR_HSV2BGR);cv2.imwrite(f'../site/art/{n}2.png',(np.dstack([np.clip(c,0,1),im[...,3]])*255).round().astype(np.uint8))
