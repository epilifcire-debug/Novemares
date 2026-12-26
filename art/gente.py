# Moradores com passos: site/art/gente.png. Quadro de 64x72 (32x36 no jogo). Cada pessoa: 8 passos + parado x 4 direcoes (frente, direita, costas, esquerda), 8 pessoas por coluna.
# A rainha vem de arte-gemini/3d/sprites/rainha.png (povo.py), como o guarda, o lenhador e a sentinela.
# Uso: python3 art/gente.py <pasta do nb3-pixel-character-craft (CC0)>
import sys,os,colorsys,numpy as np,cv2
G=sys.argv[1].rstrip('/')+'/';AQUI=os.path.dirname(os.path.abspath(__file__));CW,CH=64,72
le=lambda p:cv2.cvtColor(cv2.imread(G+p,-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
def folha(p,n,ordem):                                     # ordem das linhas na folha -> frente, direita, costas, esquerda
    i=le(p);return [[i[l*n:l*n+n,k*n:k*n+n] for k in range(8)] for l in ordem]
def lado(p,n):                                            # so existe andando para a direita: serve para a frente; costas nao tem
    i=le(p);d=[i[:n,k*n:k*n+n] for k in range(8)];e=[q[:,::-1] for q in d];return [d,d,d,e]
B=dict(j=folha('samples/topdown4/jp_urban_cozy_48_walk_4dir.png',48,LIN:=(0,1,2,3)),g=folha('samples/topdown4/cn_wuxia_studio_64_walk_4dir.png',64,LIN),w=folha('samples/topdown4/west_fantasy_chibi_32_walk_4dir.png',32,LIN),b=lado('samples/modern_boy/chibi_32_walk_SE_8f.png',32))
def dobra(a):                                             # Scale2x: dobra sem serrilhar
    P=np.pad(a,((1,1),(1,1),(0,0)),'edge');A,Bb,C,D=P[:-2,1:-1],P[1:-1,2:],P[1:-1,:-2],P[2:,1:-1];e=lambda x,y:np.abs(x-y).sum(2)<.02;r=np.repeat(np.repeat(a,2,0),2,1)
    for (i,j),(x,y,p,q) in {(0,0):(C,A,D,Bb),(0,1):(A,Bb,C,D),(1,0):(D,C,Bb,A),(1,1):(Bb,D,A,C)}.items():m=e(x,y)&~e(x,p)&~e(y,q);r[i::2,j::2][m]=x[m]
    return r
def cores(q,regra,topo,alt):
    q=q.copy()
    for y,x in zip(*np.nonzero(q[...,3]>.5)):
        h,s,v=colorsys.rgb_to_hsv(*q[y,x,:3]);yn=(y-topo)/alt
        pele=.02<h<.11 and .15<s<.62 and v>.62
        if yn<.47 and v<.62 and s<.8 and regra.get('cabelo') and not pele:dh,ks,kv=regra['cabelo']
        elif yn>=.45 and not pele:dh,ks,kv=regra['roupa']
        else:continue
        q[y,x,:3]=colorsys.hsv_to_rgb((h+dh)%1,min(1,s*ks),min(1,v*kv))
    return q
R=lambda b,roupa,cabelo=None,alt=60:(b,dict(roupa=roupa,cabelo=cabelo),alt)
# mesma ordem de PESSOAS em mapa.js
GENTE=[R('j',(.78,1.5,1),(.12,2.4,2.3)),R('w',(0,.4,.75),None,62),R('j',(.3,1,1)),R('b',(.55,1,1),None,48),R('g',(.1,1.2,1.25),None,62),
 R('j',(.6,.5,.8),(0,.08,2.7),57),R('b',(0,.9,1),(0,.3,1.6),60),R('j',(.55,1.3,1),(0,1.4,1.5)),R('g',(.28,.8,1),(0,.1,3),59),R('w',(.72,.9,1)),
 R('j',(.12,1.4,1),(.02,1.6,1.9)),R('b',(.3,.8,.8),(0,.1,2.4),57),R('g',(.5,1,1.2),None,61),R('j',(.42,1.2,.9),(.95,1.5,1.2)),R('w',(.95,1,.8),None,62)]
S=np.zeros((8*4*CH,18*CW,4),np.float32)
for n,(b,regra,alt) in enumerate(GENTE):
    D=B[b];ys=[np.nonzero(q[...,3].any(1))[0] for l in D for q in l];topo=min(y[0] for y in ys);pe=max(y[-1] for y in ys)+1
    for l in range(4):
        for k in range(9):
            q=dobra(cores(D[l][k if k<8 else 2],regra,topo,pe-topo));e=alt/(2*(pe-topo));p=q.copy();p[...,:3]*=p[...,3:]
            t=cv2.resize(p,None,fx=e,fy=e,interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_NEAREST);t[...,:3]/=np.maximum(t[...,3:],.01);t[...,:3]=np.clip(t[...,:3]+(t[...,:3]-cv2.GaussianBlur(t[...,:3],(0,0),.9))*.5,0,1);t[...,3]=t[...,3]>.5;t[t[...,3]==0]=0
            pt=round(pe*2*e);x0=n//8*9*CW+k*CW;y0=(n%8*4+l)*CH;cx=t.shape[1]//2
            for y in range(t.shape[0]):
                Y=CH-6-pt+y
                if not t[y,:,3].any():continue
                assert 0<=Y<CH,(n,l,k,Y);a=max(0,cx-CW//2);S[y0+Y,x0+(CW//2-cx+a):x0+(CW//2-cx+a)+min(CW,t.shape[1]-a)]=t[y,a:a+CW]
for n,q in{0:'rainha',1:'guarda',9:'lenhador',14:'sentinela'}.items():S[n%8*4*CH:(n%8+1)*4*CH,n//8*9*CW:(n//8+1)*9*CW]=cv2.cvtColor(cv2.imread(AQUI+f'/../arte-gemini/3d/sprites/{q}.png',-1),cv2.COLOR_BGRA2RGBA)/np.float32(255)
# 255 cores: a folha cai de 1,7 MB para uns 400 KB
from PIL import Image
m=S[...,3]>0;px=S[m][:,:3]*255;cv2.setRNGSeed(1);am=px[np.random.default_rng(1).choice(len(px),60000)];_,_,ce=cv2.kmeans(am,255,None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS)
ix=np.zeros(m.shape,np.uint8);ix[m]=1+np.concatenate([((q[:,None]-ce[None])**2).sum(2).argmin(1) for q in np.array_split(px,40)])
im=Image.fromarray(ix,'P');im.putpalette([0,0,0]+[int(v) for v in ce.round().ravel()]);im.save(AQUI+'/../site/art/gente.png',transparency=0)
