# Vistas do Murilo (frente, lado, costas) para a Tripo: recorta a folha de andar, alisa o pixel e poe em fundo cinza-claro.
import os,re,sys,cv2,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../video')
src=open('prepara.py').read();sys.path.insert(0,'../arte-gemini')
exec(src[src.index('import sys'):src.index("for n in('murilo','livia','ravi'):")]);exec(src[src.index('def dobra'):src.index("for n in('parado','golpe'):")]);exec(src[src.index('def liso'):src.index("P={'murilo'")])
o=tira('../arte-gemini/murilo-anda.jpg');H,W=o.shape[:2]
for nome,l in(('frente',0),('lado-direita',1),('costas',2),('lado-esquerda',3)):
    q=o[H*l//4:H*(l+1)//4,0:W//4];r=liso(q,q.shape[0]//3);k=1300/r.shape[0];r=cv2.resize(r,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);r=np.clip(r,0,1)
    f=np.full((1536,1536,3),.86,np.float32);y=(1536-r.shape[0])//2;x=(1536-r.shape[1])//2;a=r[...,3:];p=f[y:y+r.shape[0],x:x+r.shape[1]];p[:]=p*(1-a)+r[...,:3]*a
    cv2.imwrite(f'../arte-gemini/3d/murilo-{nome}.png',(f*255).round().astype(np.uint8))
