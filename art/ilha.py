import numpy as np,subprocess,json,sys
from collections import deque
W,D,R=76,64,8
rs=np.random.RandomState(7)
def ruido(w,h,f,s):
    r=np.random.RandomState(s);g=r.rand(int(h/f)+3,int(w/f)+3);y,x=np.mgrid[0:h,0:w]/f;i,j=y.astype(int),x.astype(int);a,b=y-i,x-j;a=a*a*(3-2*a);b=b*b*(3-2*b)
    return (g[i,j]*(1-b)+g[i,j+1]*b)*(1-a)+(g[i+1,j]*(1-b)+g[i+1,j+1]*b)*a
def fb(f,s):return sum(ruido(W*R,D*R,f*R/2**k,s+k)*.5**(k+1) for k in range(4))/.9375
Z,X=np.mgrid[0:D*R,0:W*R]/R
# ---- terra e mar
rad=np.hypot((X-38)/34.5,(Z-33.5)/27.5);costa=1-rad+(fb(9,1)-.5)*.42          # >0 = terra
for x,z,r in((56,47,9),(13,27,8),(30,38,10),(52,24,9),(65,45,5),(61,18,5),(9,17,5)):costa=np.maximum(costa,.34*(1-np.hypot(X-x,Z-z)/r)+.02)
mont=np.clip(1-np.hypot((X-49)/17,(Z-11.5)/8.6)**1.6,0,1)*(Z<19.4)
mont*=np.clip((19.6-Z)/2.2,0,1);cr=1-np.abs(fb(7,30)*2-1);alt=mont**.75*(4.2+7*cr)*np.clip(costa*8,0,1)
H=np.where(costa>0,np.minimum(costa*5,.12)+alt,np.maximum(costa*9,-1.4))
# ---- estradas
EST=[[(30,37),(34,40),(41,42),(48,46),(56,47)],[(30,37),(24,39),(19,35),(16,30),(13,27)],[(30,37),(38,37),(44,32),(48,27),(52,25)],[(52,25),(48,23.5),(44,22.5),(43,20.3)],
 [(56,47),(61,47),(65,45.5)],[(13,27),(11,22),(9,18.5)],[(52,25),(57,22.5),(61,19.5)],[(30,33),(30,41)]]
de=np.full(X.shape,99.)
for l in EST:
    for (a,b),(c,d) in zip(l,l[1:]):
        t=np.clip(((X-a)*(c-a)+(Z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1);de=np.minimum(de,np.hypot(X-a-t*(c-a),Z-b-t*(d-b)))
VIL=dict(pedralva=(30,38,8.5),concha=(56,47.5,5.5),samambaia=(13,26.5,5.5),cascalho=(52,24.6,5.2))
dv=np.full(X.shape,99.)
for x,z,r in VIL.values():dv=np.minimum(dv,np.hypot(X-x,Z-z)-r)
de2=de+(fb(1.2,50)-.5)*.9
praia=np.clip(1-costa*(14-10.4*np.clip((X-44)/10,0,1)*np.clip((Z-39)/7,0,1)),0,1)
flor=np.clip((1-np.hypot((X-14)/15,(Z-25)/17))*2.6+(fb(5,70)-.5)*1.4,0,1)*(X<31)
# ---- objetos: tipo x z tamanho cor
T=dict(arvore=0,pinheiro=1,palmeira=2,casa=3,castelo=4,torre=5,poco=6,pedra=7,moita=8,barco=9,lampiao=10,cerca=11,barraca=12,gruta=13,coluna=14)
O=[];cel=lambda a,x,z:a[int(np.clip(z*R,0,D*R-1)),int(np.clip(x*R,0,W*R-1))]
def o(t,x,z,s=1,c=0):O.append((T[t],x,z,s,c))
o('castelo',30,29.5)
casas=[(22.6,36,1,0),(37.6,35.2,1,0),(23,42.6,1.05,0),(36.6,43,1.1,0),(29.6,45,1.15,0),
 (52,45.2,1,1),(59.5,44.6,1,1),(53.4,51,1.05,1),(59.6,51,1,1),(9.2,24.5,1,2),(16.6,24,1,2),(9.4,30.4,1.05,2),(17.6,30.6,.95,2),(48,20.9+6.4,1,3),(56,23,1,3),(55.6,28.2,1.05,3)]
for x,z,s,c in casas:o('casa',x,z,s,c)
o('torre',34.2,39.2);o('torre',56.2,43.6);o('torre',13,22.8);o('torre',52,21.8)
o('poco',26.4,39.4);o('poco',56.6,50.4);o('poco',13.2,30.8);o('barraca',33,43.4,1,0);o('barraca',50.6,48.6,1,1)
o('gruta',43,18.4);o('barco',62.4,52.4,1);o('barco',58.2,55.2,1)
for x,z in((27.4,35),(32.6,35),(27.2,42.4),(54,48.8),(15.4,27.6),(50.2,26.4),(45.4,21.8)):o('lampiao',x,z)
for x,z,s in((59,17.6,1),(63,17.4,1.5),(64,20.4,.7),(58.4,20.8,.5)):o('coluna',x,z,s)
fixos=[(q[1],q[2],{3:2.6,4:9,5:1.4,13:2.2}.get(q[0],1.2)) for q in O]
MON=dict(caranguejo=(65,45),javali=(9,17.6),armadura=(61,19),dragao=(43,20.4))
livre=lambda x,z,r:all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in fixos) and all((x-a)**2+(z-b)**2>2.6**2 for a,b in MON.values())
for gz in np.arange(1,D-1,1.3):
    for gx in np.arange(1,W-1,1.3):
        x,z=gx+rs.rand()*.9,gz+rs.rand()*.9;c=cel(costa,x,z)
        if c<.035 or cel(de,x,z)<1.7 or cel(dv,x,z)<-.6 or not livre(x,z,.6) or cel(alt,x,z)>.05 or cel(mont,x,z+1)>.05:continue
        f,p,u=cel(flor,x,z),cel(praia,x,z),rs.rand()
        if p>.45:
            if u<.16:o('palmeira',x,z,.9+rs.rand()*.3)
            elif u<.2:o('pedra',x,z,.4+rs.rand()*.4)
        elif f>.35 and u<.80:o('pinheiro' if rs.rand()<.35 else 'arvore',x,z,.85+rs.rand()*.35)
        elif z<27 and x>38:
            if u<.13:o('pinheiro',x,z,.8+rs.rand()*.4)
            elif u<.24:o('pedra',x,z,.4+rs.rand()*.6)
        elif u<.085:o('arvore',x,z,.8+rs.rand()*.35)
        elif u<.15:o('moita',x,z,.8+rs.rand()*.4)
# casas acrescentadas depois: entram por ultimo, e so somem as arvores em cima delas, para o resto da ilha nao mudar
for x,z,s,c in ((50.8,31.4,1,3),):
    O[:]=[q for q in O if q[0] in(3,4,5,6,9,10,11,12,13,14) or abs(q[1]-x)>2.9 or not -2.6<q[2]-z<3.4];o('casa',x,z,s,c)
O[:]=[q for q in O if q[0] in(3,4,5,6,9,10,11,12,13,14) or abs(q[1]-9.4)>2.6 or not 30.4<q[2]<34.6]   # frente do bar de Samambaia: estava tampada por pinheiros
# ---- colisao e zonas (na resolucao de 16 px por quadro)
P=16;zz,xx=np.mgrid[0:D*P,0:W*P]/P+1/32;up=lambda a:a[np.minimum((zz*R).astype(int),D*R-1),np.minimum((xx*R).astype(int),W*R-1)]
bl=(up(costa)<.012)|(up(H)>.45)
def cx(x,z,w,d):bl[(np.abs(xx-x)<w)&(np.abs(zz-z)<d)]=True
for t,x,z,s,c in O:
    if t in(0,1,2):bl[np.hypot(xx-x,zz-z)<.42]=True
    elif t==3:cx(x,z,1.85*s,1.3*s)
    elif t==4:cx(x,z,8,2.4)
    elif t==5:cx(x,z,.95,.8)
    elif t in(6,7,8):bl[np.hypot(xx-x,(zz-z)*1.2)<(.75 if t==6 else .8*s if t==7 else .5)]=True
    elif t==9:cx(x,z,1.5,.6)
    elif t in(10,14):bl[np.hypot(xx-x,zz-z)<(.22 if t==10 else .5)]=True
    elif t==12:cx(x,z,1.3,.7)
    elif t==13:cx(x,z,2.2,1)
zona=np.full(bl.shape,2,np.uint8);zona[up(flor)>.35]=4;zona[(zz<27.5)&(xx>38)]=5;zona[up(praia)>.45]=3
zona[(up(de2)<1.05)|(up(dv)<0)]=1;zona[bl]=0
# caminho livre com folga do corpo, a partir da praca
import cv2
fol=cv2.dilate(bl.astype(np.uint8),np.ones((5,7),np.uint8))[2::4,2::4];q=deque([(37*4+2,30*4)]);vis=np.zeros_like(fol);vis[q[0]]=1
while q:
    a,b=q.popleft()
    for e,f in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
        if not fol[e,f] and not vis[e,f]:vis[e,f]=1;q.append((e,f))
PES=json.load(open('pessoas.json'))
for n,(x,z) in {**MON,**{k:v for k,v in PES.items()}}.items():
    ok=vis[int(z*4)-5:int(z*4)+7,int(x*4)-5:int(x*4)+6].any();assert ok,('sem caminho',n,x,z)
    assert not bl[int(z*16),int(x*16)],('dentro de algo',n,x,z)
print('area alcancavel',vis.sum()/16,'quadros; objetos',len(O))
with open('ilha.bin','wb') as f:
    np.array([W,D,R,len(O)],np.int32).tofile(f)
    for a in(H,costa,de2,praia,flor,dv,alt):a.astype(np.float32).tofile(f)
    np.array(O,np.float32).tofile(f)
subprocess.run('gcc -O3 -march=native -ffast-math -fopenmp ilha.c -o ilha -lm',shell=True,check=True)
b=subprocess.run(['./ilha'],capture_output=True,check=True).stdout
n=W*D*256;rgb=np.frombuffer(b,np.uint8,n*3).reshape(D*P,W*P,3);bz=np.frombuffer(b,np.uint16,n,n*3).reshape(D*P,W*P)
from PIL import Image
Image.fromarray(rgb).quantize(240,Image.Quantize.MEDIANCUT,dither=0).save('../site/art/ilha.png',optimize=True)
Image.fromarray(np.dstack([(bz>>8).astype(np.uint8),(bz&255).astype(np.uint8),bz.astype(np.uint8)*0])).save('../site/art/ilha-dados.png',optimize=True)
Image.fromarray(rgb).save('/tmp/ilha.png')

# grade de 8 px: 0 bloqueado, 1 estrada/vila, 2 campo, 3 praia, 4 floresta, 5 serra
g=np.array([[0 if bl[j:j+8,i:i+8].mean()>.35 else int(np.bincount(zona[j:j+8,i:i+8].ravel(),minlength=6)[1:].argmax()+1) for i in range(0,W*P,8)] for j in range(0,D*P,8)])
open('../site/ilha.js','w').write('// Gerado por art/ilha.py. Nao editar.\nconst ILHA='+json.dumps(dict(w=W*2,h=D*2,grade=''.join(map(str,g.ravel())),pessoas=PES,monstros=MON))+";\nif(typeof module!=='undefined')module.exports=ILHA;\n")
