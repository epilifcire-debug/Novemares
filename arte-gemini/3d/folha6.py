# Folhas de 6 poses da Livia e do Ravi em fundo cinza, para o Tripo (sem o rastro desenhado). Rodar em arte-gemini/
import re,textwrap,cv2,numpy as np
t=open('corta.py').read();ns={'cv2':cv2,'np':np}
for n in('tira','figuras'):
    m=re.search(r'^( *)def '+n+r'\(.*?(?=^\1\S|\Z)',t,re.S|re.M);exec(textwrap.dedent(m.group(0)),ns)
f=ns['figuras'];a=f('ravi-batalha.jpg');b=f('ravi-batalha2.jpg')
R=[a[0],a[1],a[2],b[0],a[3],b[1]];L=f('livia-batalha.jpg')

q=R[2];X0=q.shape[1]//3;H,W=q.shape[:2];Y,X=np.mgrid[:H,:W];X=X-X0
P=np.zeros((H,W),np.uint8)
for p in([(250,292),(285,250),(330,205),(375,150),(402,84),(416,86),(413,130),(392,185),(342,250),(275,314)],[(285,170),(306,172),(362,235),(397,288),(428,335),(428,388),(410,382),(383,320),(338,262),(280,198)]):cv2.fillPoly(P,[np.array(p)+[X0,0]],1)
fora=(P==0)&(((X>235)&(Y<128))|(X>306)|((X>192)&(Y>345)));q[fora,3]=0
v=q[...,:3].max(2);p=(Y>455)&(Y<515)&(X>40)&(X<200)&(v>.42)&(q[...,3]>.3);dentro=p&(X>92)&(X<186);q[dentro,:3]=(.17,.14,.13);q[p&~dentro,3]=0
for n,L_ in(('livia',L),('ravi',R)):
    C=np.full((1664,2496,3),.88,np.float32);e=.88 if n=='ravi' else min(700/max(z.shape[0] for z in L_),760/max(z.shape[1] for z in L_));B=(640,1640) if n=='ravi' else (780,1612)
    for k,z in enumerate(L_):
        z=np.array(z,np.float32);z=np.ascontiguousarray(z);g,lab,st,_=cv2.connectedComponentsWithStats((z[...,3]>.6).astype(np.uint8));m=1+st[1:,4].argmax();z[...,3]*=cv2.dilate((lab==m).astype(np.uint8),np.ones((3,3),np.uint8))
        z=cv2.resize(z*np.dstack([z[...,3:]]*3+[np.ones_like(z[...,3:])]),None,fx=e,fy=e,interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC);h,w=z.shape[:2];x=416+832*(k%3)-w//2;y=B[k//3]-h
        s=C[y:y+h,x:x+w];s[:]=s*(1-z[...,3:])+z[...,:3]
    cv2.imwrite(f'3d/{n}-poses.png',(C.clip(0,1)*255).round().astype(np.uint8))
