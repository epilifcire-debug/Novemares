# Mordrake: 2 quadros (parado, golpe). O pixel da arte parada tem 7,2 px, entao 1728x2304 vira 240x320 sem borrar.
import cv2,numpy as np
from corta import tira,menor
X,FW,FH=5,228,294                               # 152x196 na tela, densidade 1,5
fr=[]
for n in('parado','golpe'):
    o=tira(f'mordrake-{n}.jpg');v=np.maximum(0,np.minimum(o[...,0],o[...,2])-o[...,1]-.02);o[...,0]-=v;o[...,2]-=v
    t=menor(o,240,320);t[...,3]=t[...,3]>.5
    k,lab,st,_=cv2.connectedComponentsWithStats(t[...,3].astype(np.uint8));t[lab!=1+st[1:,4].argmax()]=0
    ys,xs=np.nonzero(t[...,3]);print(n,xs.min(),xs.max(),ys.min(),ys.max());y=ys.max()+1
    assert X<=xs.min() and xs.max()<X+FW and ys.min()>=y-FH
    fr.append(t[y-FH:y,X:X+FW][:,::-1])         # mesmo enquadramento nas duas; espelha para encarar os herois, que ficam a esquerda
cv2.imwrite('../site/art/mordrake.png',(np.clip(np.concatenate(fr,1),0,1)*255).round().astype(np.uint8))
