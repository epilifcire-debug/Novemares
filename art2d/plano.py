# Desenho 2D por camadas: cada chapa e um contorno plano com sombra chapada em poucos tons e borda escura.
import numpy as np, cv2
S=4
RAMP=dict(
 aco=[(13,11,22),(27,24,42),(45,41,66),(74,70,104),(128,128,166),(212,218,240)],
 fundo=[(9,8,16),(16,14,27),(25,22,40),(38,35,58),(58,55,84),(90,88,122)],
 bronze=[(43,22,24),(84,45,32),(134,78,40),(186,124,58),(228,180,98),(255,236,176)],
 capa=[(24,8,20),(46,12,30),(76,18,38),(112,28,46),(150,44,54),(186,74,70)],
 pano=[(30,14,36),(50,22,54),(76,34,74),(106,52,96),(140,80,122),(176,120,156)],
 brasa=[(190,40,24),(232,74,26),(255,128,40),(255,186,70),(255,232,140),(255,252,220)])
def spline(p,n=10):
    p=np.array(p,float);N=len(p);o=[]
    for i in range(N):
        a,b,c,d=p[i-1],p[i],p[(i+1)%N],p[(i+2)%N]
        for t in np.arange(n)/n:o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
class Tela:
    def __init__(s,w,h):
        s.w,s.h=w,h;s.rgb=np.zeros((h*S,w*S,3),np.uint8);s.id=np.zeros((h*S,w*S),np.int32);s.n=0;s.luz=np.array([-.52,-.62,.59])
    def p(s,pts,mat='aco',reto=False,R=9,borda=0,mborda='bronze',luz=0,incl=(0,0),rim=True,risco=None):
        q=np.array(pts,float) if reto else spline(pts)
        m=np.zeros(s.id.shape,np.uint8);cv2.fillPoly(m,[np.round(q*S).astype(np.int32)],1)
        if not m.any():return
        s.n+=1;d=cv2.distanceTransform(cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT),cv2.DIST_L2,5)[1:-1,1:-1]/S
        def tom(dist,r,extra=0):
            k=np.clip(dist/r,0,1);z=np.sqrt(np.clip(1-(1-k)**2,0,1))*r;z=cv2.GaussianBlur(z,(0,0),1.6*S)*S
            gx=-cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8+incl[0];gy=-cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8+incl[1]
            l=np.sqrt(gx*gx+gy*gy+1);L=(gx*s.luz[0]+gy*s.luz[1]+s.luz[2])/l
            return np.clip(np.floor((L*.86+.02+luz+extra)*6),0,5).astype(int),gx/l
        t,nx=tom(d.astype(np.float32),R)
        if risco:t=np.clip(t+risco(*np.mgrid[0:s.h*S,0:s.w*S][::-1]/S),0,5).astype(int)
        c=np.array(RAMP[mat],np.uint8)[t]
        if rim and mat in('aco','fundo'):
            r=(nx>.5)&(d<2.6)&(d>.5);c[r]=(150,48,52)
        if borda:
            b=(d<borda);tb,_=tom(np.minimum(d,np.maximum(borda-d,0)).astype(np.float32),borda/2,.06);c[b]=np.array(RAMP[mborda],np.uint8)[tb][b]
            e=(d>=borda)&(d<borda+.9);c[e]=(10,8,16)
        M=m>0;s.rgb[M]=c[M];s.id[M]=s.n
    def l(s,pts,larg,mat='aco',tom=1,novo=False):
        q=np.round(np.array(pts,float)*S).astype(np.int32);m=np.zeros(s.id.shape,np.uint8);cv2.polylines(m,[q],False,1,max(1,int(larg*S)));M=m>0
        if novo:s.n+=1;s.id[M]=s.n
        else:M&=s.id>0
        s.rgb[M]=RAMP[mat][tom]
    def fim(s,k=1):
        yy=((np.arange(int(s.h*k))+.5)*S/k).astype(int);xx=((np.arange(int(s.w*k))+.5)*S/k).astype(int);r=s.rgb[yy][:,xx].copy();i=s.id[yy][:,xx];a=i>0
        P=np.pad(i,1);viz=[P[1:-1,2:],P[2:,1:-1],P[1:-1,:-2],P[:-2,1:-1]]
        dentro=np.zeros_like(a)
        for v in viz:dentro|=a&(v>i)            # sombra da chapa de cima na de baixo
        r[dentro]=(r[dentro]*.28).astype(np.uint8)
        fora=~a&(viz[0]>0)|~a&(viz[1]>0)|~a&(viz[2]>0)|~a&(viz[3]>0)
        r[fora]=(11,7,18);al=((a|fora)*255).astype(np.uint8)
        return np.dstack([r,al])
