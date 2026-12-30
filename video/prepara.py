# Recorta os retratos, o Mordrake e as poses 3D dos herois, tudo em alta, para a abertura. Nada de pixel.
import sys,cv2,numpy as np
sys.path.insert(0,'../arte-gemini');from corta import tira,menor
def salva(n,o):cv2.imwrite(n,(np.clip(o,0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
for n in('murilo','livia','ravi'):
    o=tira(f'../arte-gemini/{n}-retrato.jpg');salva(n+'.webp',menor(o,1296,1728))
# Mordrake novo (arte-gemini/chefes): olhos no mesmo lugar da tela 1296x1728 de sempre, espelhado porque as cenas viram a figura.
def nitido(o):c=o[...,:3];o[...,:3]=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),2.2))*.7,0,1);return o
def recorta(arq,x0,x1):
    o=tira(f'../arte-gemini/chefes/{arq}')[:,x0:x1].copy();o[...,3]=np.clip((o[...,3]-.3)/.5,0,1);k,lab,st,_=cv2.connectedComponentsWithStats((o[...,3]>.3).astype(np.uint8));m=cv2.dilate((lab==1+st[1:,4].argmax()).astype(np.uint8),np.ones((5,5)));o[...,3]*=m
    v=np.maximum(0,np.minimum(o[...,0],o[...,2])-o[...,1]-.02);o[...,0]-=v;o[...,2]-=v;o[...,:3]*=o[...,3:];return o
def poe(o,olho,e,mira,W=1296,H=1728,z=1):
    M=np.float32([[e*z,0,(mira[0]-olho[0]*e)*z],[0,e*z,(mira[1]-olho[1]*e)*z]]);r=cv2.warpAffine(o.astype(np.float32),M,(int(W*z),int(H*z)),flags=cv2.INTER_CUBIC);r[...,:3]/=np.maximum(r[...,3:],.02);return nitido(np.clip(r,0,1))[:,::-1]
frente=recorta('mordrake-vistas.jpg',0,935);salva('mordrake-parado.webp',poe(frente,(508,265),1.165,(575,317)))
salva('mordrake-golpe.webp',poe(recorta('mordrake-poses.jpg',0,662),(344,514),1.72,(573,386)))
salva('mordrake-dano.webp',poe(recorta('mordrake-poses.jpg',1300,1900),(392,507),1.62,(640,520)))
salva('mordrake-rosto.webp',poe(frente,(508,265),1.165,(575,317),z=2.6)[int(60*2.6):int(800*2.6),int(200*2.6):int(1100*2.6)])
# Herois das lutas: as mesmas poses 3D do jogo, em alta.
import glob
for n in('murilo','livia','ravi'):
    for f in sorted(glob.glob(f'../arte-gemini/3d/poses/{n}/*.webp')):
        a=cv2.imread(f,-1);k=f.split('/')[-1][0];ys,xs=np.where(a[...,3]>20);cv2.imwrite(f'p-{n}-{k}.webp',a[ys.min():ys.max()+1,xs.min():xs.max()+1],[cv2.IMWRITE_WEBP_QUALITY,94])
# Rosto serio para a luta: desce os cantos da boca e franze a testa (x,y,raio,desce).
S={'murilo':[(692,686,26,12),(778,688,24,9),(742,532,30,8),(792,534,20,6)],'livia':[(696,686,24,11),(770,690,22,8),(733,520,40,17),(690,512,40,6),(798,530,24,13),(690,550,34,4)],'ravi':[(684,683,28,17),(772,691,24,10)]}
for n,z in S.items():
    a=cv2.imread(n+'.webp',-1);y,x=np.mgrid[:a.shape[0],:a.shape[1]].astype(np.float32);d=sum(q*np.exp(-((x-cx)**2+(y-cy)**2)/r**2) for cx,cy,r,q in z)
    cv2.imwrite(n+'-serio.webp',cv2.remap(a,x,(y-d).astype(np.float32),cv2.INTER_CUBIC),[cv2.IMWRITE_WEBP_QUALITY,93])
# Vento: 8 quadros em ciclo, so nas pontas (cabelo, capa, manga); rosto parado.
V={'murilo':[(120,1500,380,520,16),(560,320,170,110,5)],'livia':[(250,1050,230,480,20),(470,420,120,200,5)],'ravi':[(230,880,230,420,24),(1010,560,120,160,12)],'mordrake-parado':[(300,1250,160,420,16),(1130,1250,140,420,12)]}
for n in('murilo','livia','ravi'):V[n+'-serio']=V[n]
for n,z in V.items():
    a=cv2.imread(n+'.webp',-1);H,W=a.shape[:2];y,x=np.mgrid[:H,:W].astype(np.float32)
    for k in range(8):
        f=k/8*2*np.pi;dx=np.zeros_like(x);dy=dx.copy()
        for cx,cy,rx,ry,am in z:
            w=np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2);dx+=w*am*np.sin(f-y/150+x/260);dy+=w*am*.4*np.cos(f-x/170)
        pm=a.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;r=cv2.remap(pm,x+dx,y+dy,cv2.INTER_LINEAR);r[...,:3]/=np.maximum(r[...,3:]/255,.01);cv2.imwrite(f'{n}-v{k}.webp',np.clip(r,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
