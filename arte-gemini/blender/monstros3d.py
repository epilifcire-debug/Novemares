# Monstros comuns modelados no Blender: 4 poses cada (parado, ataque, dor, caido), fotografadas de lado para a luta.
# Uso: python3 monstros3d.py nome [pose] [pontos]   ->  /tmp/m3d/nome-pose.png. Depois: python3 folhas3d.py
# Medidas: 1 unidade = 40 pontos do jogo. O bicho olha para -X; a camera fica em -Y e ele e girado para mostrar a cara.
import bpy,sys,random
import numpy as np
from math import *
from mathutils import Matrix,Vector
NOME=sys.argv[1];POSES=[int(sys.argv[2])] if len(sys.argv)>2 and sys.argv[2]!='-' else range(4);PT=int(sys.argv[3]) if len(sys.argv)>3 else 3
TAM=dict(slime=(112,80,32),goblin=(124,126,38),lagarto=(168,80,30),caramujo=(164,96,28),caranguejo=(128,88,50),esqueleto=(150,116,42),arqueiro=(148,108,42),javali=(140,100,34),javalirei=(184,136,34),couraca=(244,188,40))   # largura, altura, giro
R=random.Random(3);G={};M=Matrix.Identity(4)
lin=lambda c:tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)
hexa=lambda h:lin(tuple(int(h[i:i+2],16)/255 for i in(1,3,5)))
def poe(g,V,F):
    v,f=G.setdefault(g,([],[]));b=len(v);v+=[M@Vector(p) for p in V];f+=[[b+i for i in q] for q in F]
def ico(n=2,_c={}):
    if n not in _c:
        import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=n,radius=1);b.verts.ensure_lookup_table();_c[n]=([tuple(v.co) for v in b.verts],[[v.index for v in f.verts] for f in b.faces]);b.free()
    return _c[n]
def bola(g,p,r,rot=(0,0,0),n=3):
    r=(r,)*3 if isinstance(r,(int,float)) else r;V,F=ico(n);q=Matrix.Rotation(radians(rot[2]),3,'Z')@Matrix.Rotation(radians(rot[1]),3,'Y')@Matrix.Rotation(radians(rot[0]),3,'X')
    poe(g,[Vector(p)+q@Vector((v[0]*r[0],v[1]*r[1],v[2]*r[2])) for v in V],F)
def tubo(g,P,raios,n=12,chato=1,lado=None):   # tubo que passa pelos pontos, com raio em cada um; pontas arredondadas
    P=[Vector(p) for p in P];r=list(raios) if hasattr(raios,'__len__') else [raios]*len(P)
    if len(r)<len(P):r=[np.interp(i/(len(P)-1),np.linspace(0,1,len(r)),r) for i in range(len(P))]
    m=6 if len(P)<8 else 2;Q=[];S=[]                                                    # suaviza por Catmull-Rom
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for k in range(m):t=k/m;Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3));S.append(r[i]+(r[i+1]-r[i])*t)
    Q.append(P[-1]);S.append(r[-1]);d0=(Q[1]-Q[0]).normalized();d1=(Q[-1]-Q[-2]).normalized()
    pre=[(Q[0]-d0*S[0]*sin(a),S[0]*cos(a)) for a in(1.45,.95,.45)];pos=[(Q[-1]+d1*S[-1]*sin(a),S[-1]*cos(a)) for a in(.45,.95,1.45)]
    Q,S=[p for p,_ in pre]+Q+[p for p,_ in pos],[s for _,s in pre]+S+[s for _,s in pos];V=[];u=None
    for i,p in enumerate(Q):
        d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();u=(Vector(lado) if lado else Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0))) if u is None else u;u=(u-d*u.dot(d)).normalized();w=d.cross(u)
        V+=[p+(u*cos(2*pi*j/n)*chato+w*sin(2*pi*j/n))*S[i] for j in range(n)]
    k=len(Q);poe(g,V,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(k-1) for j in range(n)]+[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))])
def junta(a,b,dobra):a,b=Vector(a),Vector(b);return (a+b)/2+Vector(dobra)
def cone(g,a,b,r,n=10,chato=1,lado=None):tubo(g,[a,(Vector(a)+Vector(b))/2,b],[r,r*.58,.012],n,chato,lado)
def olho(p,r,pupila=.55,cor='branco',para=(-1,-.35,0),brilho=True):
    bola(cor,p,r);d=Vector(para).normalized();q=Vector(p)+d*r*.62;bola('preto',q,r*pupila)
    if brilho:bola('brilho',q+d*r*pupila*.75+Vector((0,-.25,.35))*r*.7,r*.17,n=2)
def fecha(g,p,r,vira=1,forca=1,para=(-1,-.5,0)):                                        # olho fechado: arco sobre a pele
    d=Vector(para).normalized();u=Vector((-d.y,d.x,0));tubo(g,[Vector(p)+d*r*(.9+.1*(1-abs(k)))+u*r*k*1.05+Vector((0,0,vira*forca*r*.55*(1-k*k))) for k in(-1,-.5,0,.5,1)],r*.17,8)
def deita(giro,sobe,vai=0,eixo='Y'):global M;M=Matrix.Translation((vai,0,sobe))@Matrix.Rotation(radians(giro),4,eixo)

def slime(p):
    c='gosma'
    if p==0:tubo(c,[(0,0,.74),(0,0,.92),(.03,0,1.22),(.10,0,1.44),(.24,0,1.50)],[.60,.46,.22,.10,.05]);bola(c,(0,0,.47),(.80,.74,.50));bola(c,(0,0,.24),(.86,.80,.26));z,x,o=.68,-.60,1
    if p==1:bola(c,(-.32,0,1.02),(.70,.62,.52),(0,-14,0));tubo(c,[(-.2,0,1.05),(.35,0,.98),(.85,0,.72),(1.2,0,.62)],[.5,.36,.16,.05]);[tubo(c,[(0,y,.85),(.5,y*1.3,.62),(1.0+a,y*1.6,.34+b)],[.42,.2,.055]) for y,a,b in((.2,.15,.1),(-.12,.05,-.12),(-.38,-.25,-.18))];z,x,o=1.08,-.93,1
    if p==2:bola(c,(.05,0,.40),(.88,.80,.42));tubo(c,[(.05,0,.62),(.12,0,.80),(.26,0,.98),(.42,0,1.0)],[.50,.35,.15,.05]);bola(c,(.05,0,.2),(.94,.86,.22));z,x,o=.50,-.66,0
    if p==3:bola(c,(0,0,.20),(1.0,.86,.30));bola(c,(0,0,.08),(1.22,1.02,.10));bola(c,(-1.28,-.2,.05),(.14,.12,.06));bola(c,(.95,-.75,.05),(.16,.13,.06));z,x,o=.33,-.70,0
    if o:
        for y in(-.30,.24):
            X=x+(.10 if y<0 else .06);olho((X,y,z+.10),.155,.6)
            if p==1:tubo('escuro',[(X-.15,y-.14,z+(.16 if y<0 else .34)),(X-.17,y+.12,z+(.34 if y<0 else .16))],.032,8)
    else:[fecha('escuro',(x+(.10 if y<0 else .05),y,z+.06),.15,-1 if p==3 else 1) for y in(-.30,.26)]
    a=[.12,.24,.17,.07][p];bz=z-.22-(.05 if p==1 else 0)+(.08 if p==3 else 0);bola('boca',(x-.10,-.03,bz),(.09,.19 if p<3 else .13,a*.8))
    if p<3:[cone('dente',(x-.18,y,bz+a*.72),(x-.20,y,bz+a*.1),.04) for y in(-.14,.08)]
    for i in range(7):q=R.uniform(-.4,.5);bola('bolha',(q,R.uniform(-.66,-.5),R.uniform(.2,.75)*(1 if p<3 else .4)+(.5 if p==1 else 0)),R.uniform(.03,.07),n=2)

def goblin(p):
    g='verde';giro=0
    H=dict(quadril=(0,0,.78),peito=(-.03,0,1.22),cab=(-.16,0,1.72),mE=(-.46,-.52,.74),mD=(.12,.56,.80),pE=(-.22,-.24,.08),pD=(.18,.24,.08),cE=(.10,-.14,0),cD=(.12,.12,0))   # E = lado da camera
    if p==1:H.update(peito=(-.20,0,1.18),cab=(-.46,0,1.58),mE=(-.10,-.52,2.02),mD=(.36,.60,1.02),pE=(-.55,-.22,.10),pD=(.62,.22,.36))
    if p==2:H.update(quadril=(.08,0,.80),peito=(.20,0,1.22),cab=(.30,0,1.74),mE=(-.52,-.50,1.40),mD=(.60,.50,.98),pE=(-.44,-.20,.42),pD=(.26,.20,.08))
    if p==3:deita(-86,.26,-.75);H.update(cab=(-.10,-.02,1.74),mE=(-.25,-.66,.86),mD=(.1,.62,1.6),pE=(-.14,-.26,.02),pD=(.14,.34,.1))
    q,t,c=map(Vector,(H['quadril'],H['peito'],H['cab']))
    tubo(g,[q,(q+t)/2+Vector((-.05,0,0)),t],[.25,.29,.27]);tubo(g,[t+Vector((0,0,.15)),c+Vector((.05,0,-.25))],[.15,.14])
    bola(g,c,(.36,.37,.35));bola(g,c+Vector((-.13,0,-.17)),(.26,.27,.19));cone(g,c+Vector((-.28,0,.02)),c+Vector((-.86,-.03,-.20)),.125);bola(g,c+Vector((-.30,0,.15)),(.10,.28,.07))
    for s in(-1,1):tubo(g,[c+Vector((.05,s*.28,.02)),c+Vector((.10,s*.56,.16)),c+Vector((.18,s*.98,.36))],[.17,.15,.02],12,.42,(1,0,0));tubo('rosa',[c+Vector((-.03,s*.36,.06)),c+Vector((.02,s*.58,.18)),c+Vector((.10,s*.84,.31))],[.09,.075,.015],10,.35,(1,0,0))
    for m,s in(('mE',-1),('mD',1)):
        a=t+Vector((0,s*.28,.10));b=Vector(H[m]);tubo(g,[a,junta(a,b,(.14,s*.12,-.02)),b],[.125,.10,.085]);bola(g,b,(.13,.12,.13))
        for k in(-.07,0,.07):tubo(g,[b+Vector((-.05,k,-.02)),b+Vector((-.14,k,-.10))],.045,8)
    for m,s in(('pE',-1),('pD',1)):a=q+Vector((0,s*.14,-.06));b=Vector(H[m]);tubo(g,[a,junta(a,b,(-.14,s*.05,.05)),b+Vector((.02,0,.08))],[.16,.125,.09]);bola(g,b+Vector((-.09,0,0)),(.20,.12,.08));[bola('unha',b+Vector((-.28,k,.0)),(.045,.035,.035),n=2) for k in(-.07,0,.07)]
    for s in(-1,1):tubo('couro',[t+Vector((-.02,s*.24,.26)),t+Vector((-.13,s*.27,.0)),q+Vector((-.06,s*.25,.12))],[.10,.135,.11],12,.9)
    tubo('couro',[t+Vector((.20,0,.2)),q+Vector((.17,0,.1))],[.20,.2]);tubo('corda',[q+Vector((.29*cos(a),.29*sin(a),.06)) for a in np.linspace(0,2*pi,15)],.05,8)
    for i in range(12):a=2*pi*i/12+.1;d=Vector((cos(a),sin(a),0));cone('couro',q+d*.23+Vector((0,0,.05)),q+d*.40+Vector((0,0,-.34-.10*(i%2))),.115,8,.9)
    for s in(-1,1):
        o=c+Vector((-.27,s*.17,.08))
        if p<2:olho(o,.105,.52,'amarelo');tubo(g,[o+Vector((-.05,s*.12,.15)),o+Vector((-.10,-s*.08,.06))],.05)
        else:fecha('escuro',o+Vector((.0,0,0)),.11,-1,1.1)
    a=[.035,.10,.09,.03][p];bz=c+Vector((-.35,0,-.21));bola('boca',bz,(.07,.17,a));[cone('dente',bz+Vector((-.05,y,-.05)),bz+Vector((-.09,y,.09)),.032) for y in(-.12,.12)]
    if p in(1,2):[bola('dente',bz+Vector((-.055,y,.05)),(.025,.03,.035),n=2) for y in(-.06,0,.06)]
    b=Vector(H['mE']);d=Vector([(-.80,-.10,-.30),(-.30,0,.95),(-.35,-.05,.95),(-.15,-.15,-1)][p]).normalized();o=b-d*.22
    tubo('madeira',[o,b+d*.25,b+d*.62,b+d*.92],[.06,.075,.15,.18]);[tubo('madeira2',[b+d*k+Vector((.14*cos(a)*d.z+.0,.14*sin(a),.10*cos(a))) for a in np.linspace(0,2*pi,13)],.035,8) for k in(.50,)]
    for i in range(5):a=i*2.4;u=d.cross(Vector((cos(a),sin(a),.3))).normalized();cone('metal',b+d*(.62+.07*i)+u*.13,b+d*(.62+.07*i)+u*.30,.045)

def lagarto(p):
    g='escama';v='barriga'
    if p==3:deita(180,1.02,0,'X')
    z={0:.50,1:.72,2:.66,3:.50}[p];E=[(-.62,0,z),(-.1,0,z-.02),(.5,0,z-.04)] if p in(0,3) else [(-.62,0,z+.34),(-.12,0,z+.08),(.48,0,z-.16)] if p==1 else [(-.42,0,z+.42),(-.02,0,z+.06),(.42,0,z-.2)]
    cauda={0:[(.95,.05,.36),(1.5,.0,.20),(1.95,-.25,.16),(2.1,-.5,.26)],1:[(.95,0,.62),(1.45,.05,.84),(1.9,.1,1.16),(2.2,.1,1.24)],2:[(.85,0,.26),(1.3,-.15,.14),(1.62,-.4,.42),(1.45,-.45,.72)],3:[(.95,.05,.42),(1.5,0,.52),(1.95,-.2,.7),(2.05,-.45,.62)]}[p]
    c=Vector(E[0])+Vector([(-.52,0,.17),(-.52,0,.26),(-.34,0,.34),(-.52,0,.06)][p])
    esp=[Vector(q) for q in [c+Vector((.2,0,0))]+[Vector(e) for e in E]+[Vector(q) for q in cauda]];tubo(g,esp,[.24,.31,.35,.30,.20,.13,.08,.025],14)
    tubo(v,[e+Vector((0,0,-.10)) for e in map(Vector,E)]+[Vector(cauda[0])+Vector((0,0,-.05))],[.25,.29,.24,.13],14)
    bola(g,c,(.33,.28,.25));f=Vector((-1,0,[-.10,.10,.12,-.05][p])).normalized();ab=[.05,.24,.10,.10][p]
    tubo(g,[c+f*.12+Vector((0,0,.04)),c+f*.48+Vector((0,0,.05)),c+f*.74+Vector((0,0,.0))],[.23,.18,.115],14,1.1);tubo(v,[c+f*.08+Vector((0,0,-.10)),c+f*.42+Vector((0,0,-.12-ab*.6)),c+f*.66+Vector((0,0,-.09-ab))],[.17,.13,.08],14,1.2)
    if ab>.08:
        tubo('boca',[c+f*.2+Vector((0,0,-.05-ab*.2)),c+f*.58+Vector((0,0,-.03-ab*.45))],[.13,.09],10,1.1);tubo('lingua',[c+f*.25+Vector((0,0,-.10-ab*.3)),c+f*.62+Vector((0,-.02,-.05-ab*.6))],[.07,.04],8,1.2)
        for s in(-1,1):
            for k in(.34,.46,.58,.68):cone('dente',c+f*k+Vector((0,s*(.155-.08*(k-.34)),-.035)),c+f*(k+.02)+Vector((0,s*(.15-.08*(k-.34)),-.13)),.028)
    for s in(-1,1):
        o=c+Vector((-.13,s*.20,.15))
        if p<2:olho(o,.105,.5,'amarelo',(-.75,s*.8,.05));tubo(g,[o+Vector((.12,0,.10)),o+Vector((-.13,0,.07))],.045)
        else:bola(g,o,.10);fecha('escuro',o,.115,-1,1,(-.6,s,0))
    for i in range(15):
        u=.4+i*.42 if i<14 else 6;k=int(u);w=u-k
        if k+1<len(esp):q=esp[k]*(1-w)+esp[k+1]*w;r=np.interp(u,range(8),[.24,.31,.35,.30,.20,.13,.08,.03]);t=(esp[k+1]-esp[k]).normalized();n=Vector((-t.z,0,t.x));n=n if n.z>0 else -n;h=.12+.17*sin(min(1,i/9)*pi)*(i<11);cone('crista',q+n*(r-.05),q+n*(r+h)+t*.12,.075,8,.5)
    for i in range(22):u=R.uniform(.9,4.6);k=int(u);w=u-k;q=esp[k]*(1-w)+esp[k+1]*w;r=np.interp(u,range(8),[.24,.31,.35,.30,.20,.13,.08,.03]);a=R.uniform(.25,1.2)*R.choice((-1,1));bola('escama2',q+Vector((0,sin(a)*r*.97,cos(a)*r*.97)),(.065,.05,.05),n=2)
    P={0:[(-.78,-.42,.06),(-.42,.42,.06),(.62,-.46,.06),(.36,.44,.06)],1:[(-1.02,-.36,.66),(-.82,.40,.50),(.78,-.42,.10),(.42,.42,.08)],2:[(-.80,-.40,.74),(-.66,.42,.88),(.36,-.44,.06),(.22,.44,.06)],3:[(-.85,-.62,.98),(-.35,.6,.95),(.70,-.62,.92),(.40,.62,1.0)]}[p]
    for i,b in enumerate(P):
        s=(-1,1)[i%2];a=Vector(E[0] if i<2 else E[2])+Vector((.05,s*.22,-.06));b=Vector(b);tubo(g,[a,junta(a,b,((.10 if i<2 else -.12),s*.15,.10)),b],[.15,.115,.075]);bola(g,b,(.10,.09,.055))
        for k in(-.5,0,.5):d=Vector((-cos(k),sin(k),-.05 if p<3 else .2));tubo(g,[b,b+d*.17],[.045,.03],8);cone('unha',b+d*.17,b+d*.27,.028)

def caramujo(p):
    g='lesma';B=[(-.50,0,.20),(0,0,.17),(.6,0,.15),(1.15,0,.09),(1.55,0,.05)]
    cab={0:(-1.02,0,1.05),1:(-1.42,0,.82),2:(-.82,0,.62),3:(-1.28,-.1,.17)}[p];c=Vector(cab)
    tubo(g,[c,{0:(-.98,0,.62),1:(-1.02,0,.50),2:(-.86,0,.36),3:(-.95,0,.17)}[p]]+B,[.225,.25,.31,.31,.27,.18,.05],16,1.25);bola(g,c+Vector((-.05,0,0)),(.26,.25,.22));tubo('barriga',[c+Vector((-.13,0,-.18)),Vector({0:(-1.10,0,.55),1:(-1.12,0,.40),2:(-.98,0,.30),3:(-1.0,0,.10)}[p]),(-.6,0,.09),(.6,0,.05),(1.4,0,.03)],[.12,.17,.24,.24,.10],14,1.5)
    for s in(-1,1):
        t=c+Vector({0:(-.10+.04*s,s*.17,.62),1:(-.34,s*.20,.42),2:(-.30,s*.24,.34),3:(-.32,s*.36,-.06)}[p]);tubo('talo',[c+Vector((0,s*.11,.12)),(c+t)/2+Vector((.05,s*.06,.08)),t],[.07,.05,.045])
        if p<2:olho(t+Vector((0,0,.08)),.135,.52,'amarelo')
        else:bola('talo',t+Vector((0,0,.05)),.13);fecha('escuro',t+Vector((0,0,.05)),.14,-1)
    b=c+Vector((-.27,0,-.06))
    if p==1:
        bola('boca',b,(.07,.12,.11));tubo('acido',[b+Vector((-.1,0,0)),b+Vector((-.42,0,-.02)),b+Vector((-.62,0,.02))],[.05,.12,.03]);[bola('acido',b+Vector(q),r) for q,r in(((-.78,0,.10),.055),((-.70,0,-.14),.045),((-.92,.05,-.02),.035))]
    else:tubo('escuro',[b+Vector((.035,-.13,.05 if p<2 else -.03)),b+Vector((-.03,-.04,0)),b+Vector((-.02,.10,.01))],.024,8)
    # concha: tubo que cresce em espiral, com o centro saltado para a camera
    q0=Vector((.42,0,.90));N=58;voltas=2.75;P=[];r=[]
    for i in range(N):
        t=i/(N-1);a=radians(200)+t*voltas*2*pi;k=.09*e**(1.95*t);P.append(q0+Vector((cos(a)*k*.92,-.40*(1-t)**1.3,sin(a)*k*.92)));r.append(.045+k*.50)
    for lado in(1,-1):tubo('concha',[(x,y*lado,z) for x,y,z in P],r,14)
    for i in range(12,N,3):
        a=Vector(P[i]);t=(Vector(P[min(i+1,N-1)])-Vector(P[i-1])).normalized();u=Vector((-t.z,0,t.x));tubo('concha2',[a+(u*cos(w)*1.0+Vector((0,-1,0))*sin(w))*(r[i]*1.0) for w in np.linspace(-.5,pi+.5,9)],.022+.018*i/N,8)

def caranguejo(p):
    g='casco';z=.78;inc={0:0,1:-6,2:18,3:0}[p];global M
    if p==3:deita(180,1.06,0,'X')
    M=M@Matrix.Translation((0,0,z))@Matrix.Rotation(radians(inc),4,'Y')@Matrix.Translation((0,0,-z))
    bola(g,(.02,0,z+.04),(.66,.92,.40));bola(g,(.12,0,z+.18),(.50,.72,.34));bola('barriga2',(-.05,0,z-.12),(.60,.80,.30));tubo(g,[(-.52*cos(a)-.08,.86*sin(a),z+.02) for a in np.linspace(-1.25,1.25,13)],.075,10)
    for i in range(9):a=radians(-64+16*i);bola('casco2',(.10-.42*cos(a)*.6+R.uniform(0,.3),.62*sin(a),z+.40-.22*abs(sin(a))),(.05,.05,.035),n=2)
    for s in(-1,1):
        t=Vector((-.56+(.0 if p<2 else .1),s*.30,z+.62 if p<2 else z+.48));tubo(g,[(-.44,s*.24,z+.15),t],[.075,.06])
        if p<2:
            olho(t+Vector((0,0,.12)),.17,.55)
            if p==1:tubo(g,[t+Vector((-.13,s*.17,.32)),t+Vector((-.17,-s*.10,.17))],.05)
        else:bola(g,t+Vector((0,0,.10)),.165);fecha('escuro',t+Vector((0,0,.10)),.175,-1)
        for i in range(3):
            x=.02+.27*i;a=(x,s*.70,z-.10);b=Vector((x+.12*i-.02,s*(1.12-.05*i),.05 if p<3 else .30));k=Vector((x+.07*i,s*(1.10-.03*i),z+.10 if p<3 else z-.35));tubo(g,[a,k],[.10,.085]);tubo(g,[k,(k+b)/2+Vector((0,s*.06,0)),b],[.085,.06,.02])
        m={0:(-1.02,s*.66,.46),1:(-1.34,-.50,1.36) if s<0 else (-1.0,.72,.50),2:(-.86,s*.44,.92),3:(-.98,s*.70,.52)}[p];m=Vector(m);a=Vector((-.42,s*.68,z-.04));tubo(g,[a,junta(a,m,(.02,s*.20,.02)),m],[.12,.10,.10])
        d=(Vector((-.8,-s*.35,.25)) if p in(0,3) else Vector((-.72,.1,.6)) if p==1 and s<0 else Vector((-.8,-s*.4,.2)) if p==1 else Vector((-.45,-s*.75,.30))).normalized();u=d.cross(Vector((0,1,0))).normalized();u=u if u.z>0 else -u;ab=.24 if p==1 and s<0 else .11
        bola(g,m+d*.17,(.25,.20,.22));tubo(g,[m+d*.20+u*.10,m+d*.50+u*(.20+ab),m+d*.80+u*(.05+ab*.6)],[.17,.13,.025],12,.85);tubo(g,[m+d*.20-u*.08,m+d*.46-u*(.12+ab*.3),m+d*.72-u*(-.03+ab*.1)],[.14,.10,.025],12,.85)
        for k in(.42,.54,.66):bola('dente',m+d*k+u*(.09+ab*.72-(k-.42)*.35),.028,n=2)
    b=Vector((-.62,0,z-.08));bola('boca',b,(.05,.13,[.035,.09,.08,.03][p]))

def osso(a,b,r=.045):a,b=Vector(a),Vector(b);tubo('osso',[a,(a+b)/2,b],[r*1.15,r*.85,r*1.15],10);d=(b-a).normalized();u=d.cross(Vector((0,1,.01))).normalized();[bola('osso',q+u*s*r*.7,r*1.22,n=2) for q in(a,b) for s in(-1,1)]
def lamina(m,d,comp=1.0,larg=.085):
    d=Vector(d).normalized();u=d.cross(Vector((0,1,0))).normalized();n=d.cross(u);m=Vector(m);tubo('couro',[m-d*.17,m+d*.12],.045,8);bola('ouro',m-d*.21,.062);tubo('ouro',[m+d*.14-u*.23,m+d*.14+u*.23],.042,8)
    P=[m+d*.15,m+d*(comp-.16),m+d*comp];V=[P[0]+u*larg,P[0]-u*larg,P[1]+u*larg*.86,P[1]-u*larg*.86,P[2]];c=[P[0],P[1]];poe('fio',V+[c[0]+n*.035,c[1]+n*.035,c[0]-n*.035,c[1]-n*.035],[(0,2,6,5),(5,6,3,1),(2,4,6),(6,4,3),(2,0,7,8),(8,7,1,3),(4,2,8),(4,8,3),(0,5,1,7)])
def esqueleto(p,arco=False):
    K=dict(q=(0,0,.86),t=(-.05,0,1.34),c=(-.20,0,1.86),mE=(-.40,-.52,.92),mD=(-.62,.46,1.10),pE=(-.30,-.24,.06),pD=(.32,.26,.06));fala=[.03,.09,.11,.04][p]
    if arco:K.update(mE=(-.62,-.50,1.02),mD=(.34,.50,.98))
    if p==1:K.update(q=(-.05,0,.78),t=(-.22,0,1.22),c=(-.44,0,1.70),pE=(-.58,-.24,.06),pD=(.52,.26,.06),**(dict(mE=(-1.02,-.30,1.44),mD=(-.10,-.42,1.50)) if arco else dict(mE=(.05,-.60,2.02),mD=(-.92,.40,1.18))))
    if p==2:K.update(q=(.10,0,.80),t=(.24,0,1.27),c=(.36,0,1.80),pE=(-.34,-.24,.06),pD=(.48,.26,.06),mE=(-.10,-.80,1.52) if not arco else (-.62,-.55,1.62),mD=(.78,.55,1.12))
    if p==3:deita(-88,.20,-.85);K.update(c=(-.02,-.10,1.88),mE=(-.10,-.75,1.75),mD=(.0,.60,1.0),pE=(-.02,-.36,-.02),pD=(.02,.34,.06))
    q,t,c=map(Vector,(K['q'],K['t'],K['c']))
    for i in range(9):bola('osso',q.lerp(c+Vector((.08,0,-.24)),i/8)+Vector((.10*sin(i/8*pi),0,0)),(.058,.062,.05),n=2)
    for i in range(5):
        h=t+Vector((0,0,.20-.125*i));w=[.21,.27,.29,.27,.20][i];tubo('osso',[h+Vector((.11-w*.98*sin(a)-(.05 if abs(a-pi/2)<.6 else 0)+.0,w*cos(a),-.07*sin(a))) for a in np.linspace(-.15,pi+.15,11)],.034,8)
    tubo('osso',[t+Vector((-.20,0,.18)),t+Vector((-.24,0,-.16))],[.05,.04],8);tubo('osso',[t+Vector((-.02,-.36,.25)),t+Vector((-.08,0,.21)),t+Vector((-.02,.36,.25))],.042,8)
    for s in(-1,1):bola('osso',q+Vector((0,s*.13,.02)),(.10,.14,.12),(s*25,0,0));bola('osso',t+Vector((0,s*.36,.24)),.075)
    bola('osso',q+Vector((-.02,0,-.06)),(.10,.12,.07))
    for m,s,ps in(('mE',-1,'pE'),('mD',1,'pD')):
        a=t+Vector((0,s*.37,.22));b=Vector(K[m]);k=junta(a,b,(.16,s*.14,-.08));osso(a,k);osso(k,b,.04);bola('osso',b,(.085,.07,.085));[tubo('osso',[b,b+Vector((-.11,j,-.07))],[.032,.024],8) for j in(-.05,0,.05)]
        a=q+Vector((0,s*.15,-.06));b=Vector(K[ps]);k=junta(a,b,(-.15,s*.05,.04));osso(a,k,.052);osso(k,b+Vector((.03,0,.06)),.045);bola('osso',b+Vector((-.08,0,-.01)),(.16,.08,.05));[tubo('osso',[b+Vector((-.16,j,0)),b+Vector((-.28,j*1.4,-.02))],[.034,.024],8) for j in(-.06,0,.06)]
    # caveira
    bola('osso',c+Vector((.02,0,.05)),(.30,.265,.285));bola('osso',c+Vector((-.17,0,-.10)),(.155,.18,.14));tubo('osso',[c+Vector((-.02,-.185,-.17)),c+Vector((-.24,-.11,-.25-fala)),c+Vector((-.28,0,-.26-fala)),c+Vector((-.24,.11,-.25-fala)),c+Vector((-.02,.185,-.17))],.05,10)
    bola('preto',c+Vector((-.24,0,-.205-fala*.3)),(.055,.12,.035+fala*.55))
    for y in(-.105,-.063,-.021,.021,.063,.105):bola('dente',c+Vector((-.305+abs(y)*.4,y,-.185)),(.02,.019,.034),n=2);bola('dente',c+Vector((-.305+abs(y)*.4,y,-.235-fala)),(.02,.019,.03),n=2)
    for s in(-1,1):
        o=c+Vector((-.235,s*.115,.02));bola('preto',o,(.075,.082,.088));tubo('osso',[o+Vector((-.015,s*.085,.115)),o+Vector((-.06,-s*.05,.075))],.034,8)
        if p<3:bola('rubro',o+Vector((-.055,-.01,0)),.034)
    cone('preto',c+Vector((-.315,0,-.045)),c+Vector((-.30,0,-.125)),.034,8)
    if not arco:
        e_=ico(3);V=[];F=[];d=c+Vector((.03,0,.10));poe('aco',[d+Vector((v[0]*.36,v[1]*.32,max(v[2],-.05)*.33)) for v in e_[0]],e_[1]);tubo('aco2',[d+Vector((.365*cos(a),.325*sin(a),0)) for a in np.linspace(0,2*pi,25)],.042,8);tubo('aco2',[d+Vector((-.37*cos(a),0,.35*sin(a))) for a in np.linspace(.05,pi-.05,11)],.038,8);cone('aco2',d+Vector((-.36,0,.03)),d+Vector((-.38,0,-.17)),.05,8)
        [bola('ouro',d+Vector((.375*cos(a),.335*sin(a),0)),.028,n=2) for a in np.linspace(0,2*pi,13)]
        # capa
        N=16;V=[];F=[];L=1.02 if p<3 else .9
        for i in range(N+1):
            for j in range(N+1):u=i/N*2-1;w=j/N;V.append(t+Vector((.16+.05*(1-w)+w*(.42 if p!=1 else .85)*(1+.12*sin(u*7+w*4))+.06*sin(u*9+w*3)*w,u*(.33+.24*w),.27-w*L*(1 if p!=1 else .72)-(.07*((i%3)-1) if j==N else 0))))
        for i in range(N):
            for j in range(N):a=i*(N+1)+j;F.append((a,a+1,a+N+2,a+N+1))
        poe('capa',V,F);tubo('capa',[t+Vector((-.10,-.30,.24)),t+Vector((-.16,0,.18)),t+Vector((-.10,.30,.24)),t+Vector((.18,.2,.30)),t+Vector((.18,-.2,.30)),t+Vector((-.10,-.30,.24))],.075,10)
        # escudo na mao de tras, espada na da frente
        m=Vector(K['mD'])+Vector((-.13,-.02,.0));n=Vector([(-.86,-.50,.05),(-.86,-.50,.05),(-.7,-.7,.1),(0,-.15,1)][p]).normalized();n=(M.to_3x3().inverted()@Vector((.05,-.45,1)).normalized()) if p==3 else n;u=n.cross(Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0))).normalized();w=n.cross(u);m=m if p<3 else M.inverted()@Vector((-.62,-.92,.10))
        def disco(g,r,e0,e1,ang=(0,2*pi),k=28):V=[m+n*z+(u*cos(a)+w*sin(a))*r for z in(e0,e1) for a in np.linspace(*ang,k)];poe(g,V+[m+n*e0,m+n*e1],[(i,i+1,i+1+k,i+k) for i in range(k-1)]+[(2*k,i+1,i) for i in range(k-1)]+[(2*k+1,k+i,k+i+1) for i in range(k-1)])
        disco('madeira',.40,-.035,.035);[tubo('madeira2',[m+n*.04+u*k+w*sqrt(max(0,.15-k*k)),m+n*.04+u*k-w*sqrt(max(0,.15-k*k))],.011,6) for k in(-.24,-.12,0,.12,.24)];tubo('aco2',[m+(u*cos(a)+w*sin(a))*.41 for a in np.linspace(0,2*pi,31)],.052,10);bola('aco',m+n*.05,.115);[bola('ouro',m+n*.045+(u*cos(a)+w*sin(a))*.415,.026,n=2) for a in np.linspace(0,2*pi,9)]
        if p==3:lamina(M.inverted()@Vector((.22,-1.0,.07)),M.to_3x3().inverted()@Vector((-1,-.12,0)),1.05)
        else:lamina(Vector(K['mE'])+Vector((-.06,0,-.02)),[(-.80,-.1,-.42),(-.62,.05,.70),(.25,-.55,.75)][p],1.12)
    else:
        # capuz: casca com abertura na frente
        V,F=ico(3);d=c+Vector((.07,0,.05));ok=[i for i,v in enumerate(V) if not(v[0]<-.42 and v[2]<.62 and abs(v[1])<.80)];im={i:k for k,i in enumerate(ok)};poe('capuz',[d+Vector((V[i][0]*.40+max(0,V[i][0])*max(0,V[i][2])*.22,V[i][1]*.35,V[i][2]*.40)) for i in ok],[[im[i] for i in f] for f in F if all(i in im for i in f)])
        tubo('capuz',[d+Vector((-.21-.03*cos(a),.305*sin(a),.02+.275*cos(a))) for a in np.linspace(-2.5,2.5,19)],.06,10);tubo('capuz',[t+Vector((-.13,-.33,.22)),t+Vector((-.22,0,.16)),t+Vector((-.13,.33,.22)),t+Vector((.20,.22,.30)),t+Vector((.20,-.22,.30)),t+Vector((-.13,-.33,.22))],.105,12);bola('capuz',t+Vector((.08,0,.27)),(.26,.36,.13))
        a=t+Vector((.26,.12,-.25));b=t+Vector((.36,.26,.46));tubo('couro',[a,b],[.10,.13],14)
        for i in range(5):o=b+Vector((.03*(i-2),.03*((i*2)%5-2),0));f=o+Vector((.02*(i-2)+.05,.05,.26));tubo('madeira',[o,f],.014,6);[bola('pena',f-Vector((0,0,.05*k)),(.012,.05,.045),(0,0,s),n=2) for k in(0,1) for s in(0,90)]
        def flecha(o,d):o,d=Vector(o),Vector(d).normalized();tubo('madeira',[o,o+d*1.0],.02,8);cone('aco',o+d*.98,o+d*1.17,.055,8,.6);[bola('pena',o+d*(.05+.06*k),(.05,.012,.045),n=2) for k in(0,1)]
        m=Vector(K['mE']) if p!=2 else Vector(K['mD']);ax,fr=(Vector((.12,0,1)),Vector((-1,0,.1))) if p==1 else (Vector((.55,0,.85)),Vector((-.85,0,.55))) if p==0 else (Vector((-.3,0,1)),Vector((1,0,.3)))
        if p==3:m=M.inverted()@Vector((-.55,-.95,.08));ax,fr=(M.to_3x3().inverted()@Vector(q) for q in((1,.1,0),(0,-1,0)))
        ax.normalize();fr.normalize();A=[m+ax*k*.78+fr*(.02-.34*k*k+.12*(abs(k)>.95)) for k in(-1,-.8,-.4,0,.4,.8,1)];tubo('madeira',A,[.022,.04,.052,.06,.052,.04,.022],10);tubo('couro',[m-ax*.12+fr*.02,m+ax*.12+fr*.02],.07,10);mao=Vector(K['mD']) if p==1 else (A[0]+A[-1])/2;tubo('corda',[A[0],mao,A[-1]] if p==1 else [A[0],A[-1]],.010,6)
        if p==1:flecha(mao,A[3]-mao)
arqueiro=lambda p:esqueleto(p,True)

def javali(p,rei=False):
    g='pelo'
    if p==3 and not rei:deita(-78,.50,0,'X')
    q,t,c={0:((.62,0,.80),(-.28,0,.96),(-.92,0,.92)),1:((.70,0,.98),(-.22,0,.82),(-.92,0,.62)),2:((.55,0,.72),(-.18,0,1.10),(-.66,0,1.30)),3:((.62,0,.80),(-.28,0,.96),(-.92,0,.86))}[p];q,t,c=map(Vector,(q,t,c))
    bola(g,t+Vector((.05,0,.02)),(.56,.47,.56));bola(g,q,(.48,.40,.44));tubo(g,[t,(q+t)/2+Vector((0,0,-.02)),q],[.52,.48,.42],16);tubo(g,[t+Vector((-.1,0,.05)),c],[.46,.33],14);bola(g,c,(.36,.32,.34))
    f=(Vector((-1,0,-.32)) if p in(0,3) else Vector((-1,0,-.18)) if p==1 else Vector((-1,0,.30))).normalized();n=Vector((f.z,0,-f.x));ab=[.04,.16,.18,.07][p]
    tubo(g,[c+f*.1,c+f*.42,c+f*.60],[.27,.20,.165],14);bola('focinho',c+f*.66,(.075,.17,.15),(0,degrees(atan2(f.z,1)),0));[bola('preto',c+f*.735+Vector((0,y,.01)),(.03,.035,.05),n=2) for y in(-.065,.065)]
    tubo(g,[c+f*.08-n*.17,c+f*.36-n*(.17+ab),c+f*.52-n*(.13+ab)],[.18,.12,.08],12,1.2);tubo('boca',[c+f*.2-n*.12,c+f*.52-n*(.12+ab*.4)],[.12,.07],10,1.2)
    for s in(-1,1):
        o=c+f*.44-n*(.12+ab*.5)+Vector((0,s*.14,0));tubo('dente',[o,o+f*.12+Vector((0,s*.13,.02)),o+f*.20+n*.17+Vector((0,s*.17,0)),o+f*.10+n*(.36 if not rei else .46)+Vector((0,s*.13,0))],[.055,.055,.042,.008],10)
        e_=c+f*.17+n*.12+Vector((0,s*.235,0))
        if p<2:olho(e_,.075,.5,'amarelo',(-.8,s*.75,0));tubo('crina',[e_+Vector((.10,s*.02,.13)),e_+Vector((-.10,s*.03,.045))],.042)
        else:fecha('escuro',e_,.085,-1 if p==3 else 1,1,(-.7,s,0))
        tubo(g,[c+Vector((.10,s*.20,.24)),c+Vector((.16,s*.32,.44)),c+Vector((.10,s*.37,.62))],[.12,.11,.02],12,.45,(1,0,0));tubo('focinho',[c+Vector((.07,s*.235,.30)),c+Vector((.11,s*.345,.44)),c+Vector((.07,s*.375,.55))],[.06,.06,.015],10,.4,(1,0,0))
    # crina: tufos do alto da cabeca ate a anca, e pelo solto nos lados
    for i in range(15):
        k=i/14;a=c.lerp(t,min(1,k*2.6)) if k<.385 else t.lerp(q,(k-.385)/.615);r=np.interp(k,[0,.385,1],[.27,.50,.36]);h=np.interp(k,[0,.3,1],[.20,.32,.10])
        for y in(-.10,.02,.12):b=a+Vector((R.uniform(-.03,.03),y,r-.05-abs(y)*.3));cone('crina',b,b+Vector((.10+R.uniform(0,.08),y*.8,h*R.uniform(.8,1.1))),.085,8)
    for i in range(46):
        k=R.uniform(0,1);a=t.lerp(q,k);r=np.interp(k,[0,1],[.50,.41]);w=R.uniform(-.5,.95);s=R.choice((-1,-1,1));d=Vector((0,s*cos(w)*.86,sin(w)));b=a+d*(r-.05);cone(g,b,b+d*.055+Vector((.17,0,-.09)),.06,8)
    P={0:[(-.42,-.27,.07),(-.26,.27,.07),(.72,-.25,.07),(.52,.25,.07)],1:[(-.78,-.28,.10),(-.60,.28,.22),(1.02,-.25,.08),(.82,.25,.10)],2:[(-.48,-.28,.56),(-.28,.28,.72),(.62,-.25,.07),(.42,.25,.07)],3:[(-.60,-.22,.10),(-.20,.24,.12),(.90,-.22,.10),(.52,.24,.14)]}[p]
    for i,b in enumerate(P):
        s=(-1,1)[i%2];a=(t if i<2 else q)+Vector((-.03,s*.24,-.22));b=Vector(b);tubo(g,[a,junta(a,b,((.06 if i<2 else -.10),s*.02,.0)),b+Vector((0,0,.08))],[.22,.13,.085]);[tubo('crina',[b+Vector((.0,j,.06)),b+Vector((-.07,j*1.2,-.02))],[.075,.055],8) for j in(-.045,.045)]
    z=q+Vector((.42,0,.12));tubo(g,[z,z+Vector((.16,-.02,.10)),z+Vector((.20,-.10,.26)),z+Vector((.10,-.10,.30))],[.045,.035,.03,.02],8);cone('crina',z+Vector((.12,-.10,.30)),z+Vector((-.02,-.12,.42)),.05,8)
    v=(c-t).normalized();u=Vector((-v.z,0,v.x));m=t.lerp(c,.52);tubo('couro',[m+(u*cos(a)*.44+Vector((0,.41,0))*sin(a)) for a in np.linspace(0,2*pi,25)],.062,10)
    for a in np.linspace(.3,2*pi-.3,11):d=u*cos(a)+Vector((0,sin(a)*.95,0));cone('aco',m+d*.44,m+d*(.64 if not rei else .70),.05,8)
    if rei:
        k=c+Vector((.05,0,.27));A=np.linspace(0,2*pi,25);tubo('ouro',[k+Vector((.25*cos(a),.23*sin(a),0)) for a in A],.055,10);tubo('ouro',[k+Vector((.245*cos(a),.225*sin(a),.07)) for a in A],.035,8)
        for i,a in enumerate(np.linspace(0,2*pi,8)[:-1]):b=k+Vector((.25*cos(a),.23*sin(a),.05));w=Vector((.06*cos(a),.05*sin(a),.27 if i%2==0 else .2));cone('ouro',b,b+w,.07,8);bola('ouro',b+w,.034,n=2);bola('rubi',b+Vector((.045*cos(a),.045*sin(a),-.02)),.036,n=2)
        for s in(-1,1):   # ombreiras de placas
            for j in range(3):
                V,F=ico(3);o=t+Vector((.02+.05*j,s*(.30+.02*j),.20-.20*j));poe('aco2' if j%2 else 'aco',[o+Vector((x*(.36-.03*j),(.27 if y*s>-.15 else .05)*y,z*(.27-.02*j))) for x,y,z in V],F)
            for j in(-.16,0,.16):o=t+Vector((.02+j,s*.44,.36-abs(j)*.4));cone('aco',o,o+Vector((j*.5,s*.18,.20)),.055,8)
            for j in(-.2,0,.2):bola('ouro',t+Vector((.05+j,s*.575,.17)),.026,n=2)
        tubo('couro',[q+Vector((-.12,cos(a)*.42,sin(a)*.46)) for a in np.linspace(0,2*pi,25)],.055,8)
def javalirei(p):global M;M=Matrix.Scale(1.36,4);javali_rei(p)
def javali_rei(p):
    global M
    if p==3:M=M@Matrix.Translation((0,0,.50))@Matrix.Rotation(radians(-78),4,'X')
    javali(p,True)

def couraca(p):   # Couraca-mae, pelas vistas de arte-gemini/chefes/couraca-vistas.jpg
    global M;az,qt='azul','quitina'
    zc=[1.62,1.50,1.80,1.02][p];inc=[0,-7,24,-4][p];Mb=Matrix.Translation((0,0,zc))@Matrix.Rotation(radians(inc),4,'Y');M=Mb
    # casco: placas em camadas, cada uma passa por cima da de baixo, com a beira recortada
    def beira(a,T):   # recorte da beira de cada placa; a grade segue o recorte, para a quina sair limpa
        c=int(T);w=T-c;h=lambda k:.34*(1-abs(((a/(2*pi)*(5+k)+.5*(k%2))%1)*2-1))*(k<4);return h(c)*(1-w)+h(c+1)*w
    def sobre(a,T):
        T=min(T,3.999);c=int(T);f=T-c;v=min(1,max(0,(T-beira(a,T)*min(1,T))/4+.0));q=v*1.52;R1=sin(q)**.92;x,y,z=-1.42*cos(a)*R1,1.40*sin(a)*R1,1.34*cos(q)
        n=Vector((x/2,y/2,z*.95+.02)).normalized();o=Vector((x,y,z-.20*x))+n*(.15*f**1.6*min(1,T))+Vector((-cos(a),sin(a),-.35))*.16*v**9
        return o+Vector((0,0,max(0,1-abs(sin(a))*3)*.10*sin(v*pi))),n
    def casco(a,v):T=v*4;T+=beira(a,T);return sobre(a,T)
    A_,V_=360,128;Ts=[j/32+(1e-4 if j%32==0 else 0)-0 for j in range(V_)];Ts=sorted(Ts+[k-1e-4 for k in(1,2,3,4)]);V=[sobre(2*pi*i/A_,T)[0] for T in Ts for i in range(A_)];poe('casca',V,[(j*A_+i,j*A_+(i+1)%A_,j*A_+A_+(i+1)%A_,j*A_+A_+i) for j in range(len(Ts)-1) for i in range(A_)])
    def espinho(a,v,c,r,sai=None):
        o,n=casco(a,v);d=Vector(sai) if sai else n;tubo('casca2',[o-n*.05,o+n*.05],[r*1.35,r*1.05],12);tubo(qt,[o,o+d*c*.5+Vector((0,0,.02)),o+d*c+Vector((0,0,c*.12))],[r,r*.6,.012],10)
    def craca(o,n,r):
        n=n.normalized();tubo('craca',[o-n*r*.4,o+n*r*.35,o+n*r*.75],[r*1.05,r*.85,r*.55],14);w=n.cross(Vector((.3,.2,1))).normalized();z_=n.cross(w)
        for i in range(8):b=(w*cos(i*pi/4)+z_*sin(i*pi/4));tubo('craca',[o+b*r*1.05-n*r*.3,o+b*r*.62+n*r*.78],[r*.24,r*.13],6)
        bola('preto',o+n*r*.98,r*.40,n=2)
    for i in range(22):   # espinhos da beira
        a=2*pi*(i+.5)/22;o,n=casco(a,.985)
        if abs(cos(a)+1)>.02 or 1:d=Vector((-cos(a),sin(a),-.18)).normalized();c=.30+.10*(i%2)+(.22 if cos(a)<-.95 else 0);tubo('casca2',[o-d*.14,o+d*.05],[.14,.11],10,.6,(0,0,1));tubo(qt,[o-d*.02,o+d*c*.55+Vector((0,0,-.01)),o+d*c+Vector((0,0,.05))],[.105,.06,.012],10,.7,(0,0,1))
    for a,v,c,r in((-1.05,.52,.38,.12),(-1.75,.80,.42,.13),(-2.35,.62,.44,.14),(1.0,.52,.42,.12),(1.55,.62,.42,.13),(2.3,.6,.4,.13),(-2.75,.82,.36,.12),(-.62,.30,.20,.07),(.5,.36,.2,.07),(-1.9,.42,.2,.08),(3.0,.45,.3,.1)):espinho(a,v,c,r)
    for i in range(34):a=R.uniform(-3.1,.9);v=R.uniform(.25,.95);o,n=casco(a,v);r=R.uniform(.022,.045);cone(qt,o,o+n*r*2.2,r,6)
    for a,v,r in((-1.28,.60,.135),(-1.44,.70,.12),(-1.12,.70,.115),(-1.30,.77,.10),(-1.56,.58,.10),(-1.10,.57,.085),(-2.05,.80,.12),(-1.95,.92,.07),(.75,.55,.12),(.90,.66,.10),(.60,.67,.10)):o,n=casco(a,v);craca(o,n,r)
    o,n=casco(-2.0,.40)   # coral
    for d,c in(((.10,-.10,1),.62),((.42,-.1,.8),.50),((-.30,-.15,.8),.42),((.25,-.4,.75),.38)):
        d=Vector(d).normalized();q=o+d*c;tubo('craca',[o-n*.08,o+d*c*.5+Vector((.03,0,0)),q],[.11,.075,.055],10)
        for u in((.5,0,.7),(-.45,.1,.75)):u=Vector(u).normalized();tubo('craca',[q-d*c*.35,q-d*c*.2+u*.17],[.055,.04],8)
    # barriga em placas
    bola('ventre',(.08,0,-.12),(1.18,1.16,.40));bola('ventre',(.05,0,-.36),(1.0,.92,.42));bola('junta',(-.70,0,-.10),(.52,.92,.26))
    # testa, chifre e rosto
    F=Vector((-1.38,0,.02));bola(az,F+Vector((.16,0,.20)),(.42,.62,.24));bola(az,F+Vector((-.10,0,.17)),(.26,.24,.16))
    for s in(-1,1):tubo(az,[F+Vector((-.24,s*.03,.06)),F+Vector((-.20,s*.28,.17)),F+Vector((-.04,s*.60,.36)),F+Vector((.12,s*.84,.52))],[.10,.115,.10,.03],12);[tubo(qt,[F+Vector((-.16+.10*k,s*(.34+.17*k),.24+.12*k)),F+Vector((-.22+.10*k,s*(.38+.19*k),.44+.13*k))],[.05,.01],8) for k in(0,1)]
    tubo(az,[F+Vector((.10,0,.22)),F+Vector((-.22,0,.44)),F+Vector((-.40,0,.72))],[.26,.215,.165],14);tubo(qt,[F+Vector((-.30,0,.58)),F+Vector((-.47,0,.92)),F+Vector((-.50,0,1.24)),F+Vector((-.42,0,1.56))],[.172,.125,.075,.012],14)
    bola('junta',F+Vector((.06,0,-.12)),(.24,.50,.26));boca=[.10,.17,.17,.06][p];bola('preto',F+Vector((-.12,0,-.28)),(.13,.15,boca+.04))
    for s in(-1,1):
        for y,z,r in((.36,.03,.105),(.215,-.075,.078),(.40,-.10,.052)):
            o=F+Vector((-.17+.10*(y>.3),s*y,z));bola('junta',o+Vector((.05,0,0)),r*1.38)
            if p<3:bola('brasa',o+Vector((-.045,0,0)),(r*.8,r*1.12,r*.8),(s*-24,0,0));bola('brilho',o+Vector((-.045-r*.72,-.02,r*.32)),r*.15,n=2)
            else:fecha('preto',o+Vector((-.03,0,0)),r*1.1,-1)
        for y,c in((.06,.24),(.16,.32)):o=F+Vector((-.20,s*y,-.13));tubo(qt,[o,o+Vector((-.09,s*.04,-c*.5)),o+Vector((-.02,-s*.04,-c-boca*.3))],[.062,.048,.008],10)
        tubo(az,[F+Vector((-.05,s*.34,-.16)),F+Vector((-.24,s*.42,-.24)),F+Vector((-.30,s*.40,-.46))],[.10,.09,.07],10);tubo(qt,[F+Vector((-.30,s*.40,-.44)),F+Vector((-.33,s*.36,-.62)),F+Vector((-.25,s*.29,-.80))],[.072,.045,.008],10)
    M=Matrix.Identity(4);ponto=lambda q:Mb@Vector(q)
    # patas
    for s in(-1,1):
        for i in range(4):
            g_=radians((38,72,104,138)[i]);d=Vector((-cos(g_),s*sin(g_),0));a=ponto(d*.80+Vector((.12,0,-.34)));L=[1.72,1.72,1.66,1.95][p];b=Vector((d.x*L+.18,d.y*L,.03))
            if p==1 and i==0:b+=Vector((-.12,0,.0))
            if p==2 and i==0:b=ponto(d*1.62+Vector((.1,0,-.80)))
            alto=[1.18,1.02,1.12,.50][p];k=a.lerp(b,.50);k.z=max(a.z*.5+alto*.55,b.z+.34) if p<3 else .52
            if p==2 and i==0:k=a.lerp(b,.5)+Vector((-.05,s*.12,.30))
            m2=k.lerp(b,.52)+Vector((d.x*.10,d.y*.10,.06));tubo('junta',[a,a.lerp(k,.35)],[.15,.12],10);tubo(az,[a.lerp(k,.15),a.lerp(k,.6),k],[.10,.15,.205],12);bola('junta',k,.13);tubo(az,[k.lerp(m2,.10),k.lerp(m2,.55),m2],[.105,.13,.165],12);bola('junta',m2,.105);c3=m2.lerp(b,.42);tubo(az,[m2.lerp(b,.05),c3],[.10,.125],10);tubo(qt,[c3,m2.lerp(b,.72)+d*.03,b],[.098,.065,.01],10)
            for P0,P1 in((a,k),(k,m2),(m2,b)):
                for w in(.35,.62,.85):
                    if P1 is b and w>.5:continue
                    o=P0.lerp(P1,w);cone(qt,o+Vector((0,0,.07))+d*.09,o+Vector((0,0,.13))+d*.24,.04,6)
    # bracos e pincas
    B={0:[((-1.78,-1.12,1.12),(-.62,.06,-.72),(-.70,.10,.62),.26,.92),((-1.72,1.22,1.18),(-.45,.05,-.80),(-.8,0,.45),.22,.88)],
       1:[((-1.92,-1.00,2.02),(-.80,.10,.62),(-.50,.0,.86),.40,1.05),((-2.05,.98,1.12),(-.95,-.10,-.10),(-.1,0,1),.22,.95)],
       2:[((-1.02,-1.72,2.08),(-.22,-.18,.95),(-.95,.10,-.2),.30,1.0),((-1.02,1.72,2.14),(-.30,.16,.94),(-.95,.1,-.25),.30,.95)],
       3:[((-1.62,-1.06,.50),(-.90,.16,-.10),(-.10,.0,1),.03,1.0),((-1.50,1.30,.50),(-.85,.22,-.12),(-.1,0,1),.03,.95)]}[p]
    for (m,d,u,ab,T),s in zip(B,(-1,1)):
        m=Vector(m);d=Vector(d).normalized();u=Vector(u);u=(u-d*u.dot(d)).normalized();n=d.cross(u).normalized();n=n if n.y*s>0 else -n;o=ponto((-.92,s*.80,-.02));c=o.lerp(m,.52)+Vector((.04,s*.22,.10))
        tubo('junta',[o,o.lerp(c,.4)],[.25,.22],12);tubo(az,[o.lerp(c,.25),o.lerp(c,.65),c],[.17,.25,.31],14);bola('junta',c.lerp(m,.12),.21);tubo(az,[c.lerp(m,.15),c.lerp(m,.75)],[.17,.29],14);bola('junta',m,.24*T);cone(qt,c+Vector((0,s*.12,.14)),c+Vector((.02,s*.26,.52)),.10)
        q=lambda x,y,z=0:m+(d*x+u*y+n*z)*T
        tubo(az,[q(.08,0),q(.34,.03),q(.72,.02),q(.92,0)],[.24*T,.42*T,.46*T,.40*T],18,.66,n);[bola('junta',q(.90,y),.21*T) for y in(.25,-.25)]
        for i in range(9):x=.30+.60*(i%5)/4;y=(-.26,.24)[i%2]*(1-.2*(i%3));cone(qt,q(x,y,.27),q(x+.03,y*1.25,.42),.05*T,7)
        for i,x in enumerate((.16,.42,.70)):tubo('casca2',[q(x,.36),q(x,.46)],[.11*T,.09*T],10);tubo(qt,[q(x,.40),q(x-.03,.62),q(x-.02,.80-.08*i)],[.085*T,.05*T,.01],8);tubo(qt,[q(x+.05,-.38),q(x+.02,-.62)],[.07*T,.01],8)
        for x,y,r in((.48,.06,.105),(.63,.13,.085),(.60,-.07,.095),(.45,-.12,.07)):craca(q(x,y,.31),n,r*T)
        tubo(az,[q(.84,.24),q(1.06,.37+ab),q(1.36,.40+ab)],[.15*T,.225*T,.195*T],14,.8,n);tubo(qt,[q(1.28,.41+ab),q(1.62,.31+ab*.95),q(1.92,.04+ab*.75)],[.20*T,.135*T,.012],14,.8,n)
        tubo(az,[q(.82,-.24),q(1.0,-.35-ab*.4),q(1.26,-.38-ab*.5)],[.13*T,.19*T,.165*T],14,.8,n);tubo(qt,[q(1.20,-.39-ab*.5),q(1.48,-.31-ab*.48),q(1.74,-.08-ab*.35)],[.172*T,.115*T,.012],14,.8,n)
        for i in range(5):x=1.08+.15*i;cone(qt,q(x,.24+ab-.035*i),q(x+.02,.08+ab*.93-.03*i),.062*T,7);cone(qt,q(x-.06,-.20-ab*.47+.03*i),q(x-.02,-.07-ab*.42+.025*i),.05*T,7)

# cor, cor da mancha, aspereza, metal, quanto fundir as partes (0 = nao funde), brilho proprio
MAT=dict(gosma=('#2fd6cf','#16a3c4',.12,0,.035,0),bolha=('#b8fbff','#8feaff',.05,0,0,.25),verde=('#6cb53a','#4f9130',.52,0,.022,0),rosa=('#c98a5c','#a8683f',.6,0,0,0),escama=('#6f9a3c','#4e7a2f',.48,0,.022,0),escama2=('#3f6627','#35571f',.5,0,0,0),barriga=('#d6cf8e','#b9ad6a',.6,0,.022,0),barriga2=('#f6d79e','#e0b878',.5,0,.022,0),pelo=('#a06c42','#5c3822',.8,0,.024,0),crina=('#4a2c1c','#2f1a12',.8,0,0,0),focinho=('#d98a78','#b8685a',.4,0,.018,0),crista=('#c8622c','#9a4420',.5,0,0,0),
 lesma=('#a3ae45','#7d8a34',.28,0,.022,0),talo=('#c3bd58','#a39c40',.35,0,.012,0),concha=('#d98a45','#b0602c',.33,0,0,0),concha2=('#8a4222','#6d3019',.4,0,0,0),acido=('#b4f03c','#8fd22a',.1,0,.015,.7),casco=('#ee7f2c','#cc5a1e',.30,0,.022,0),casco2=('#fbb163','#f0a050',.4,0,0,0),osso=('#e9dcb8','#bfa877',.55,0,0,0),
 couro=('#7a4526','#552d18',.7,0,.016,0),corda=('#c9a56a','#9c7a45',.8,0,0,0),madeira=('#8a5a33','#5f3a20',.7,0,0,0),madeira2=('#4c2d19','#3c2212',.75,0,0,0),metal=('#8c929c','#5d626c',.35,.8,0,0),aco=('#c3cad6','#8d96a6',.28,.75,0,0),aco2=('#7d8696','#59606e',.35,.75,0,0),ouro=('#e2a93a','#b57d22',.3,.7,0,0),
 capa=('#b3202c','#7c121e',.75,0,0,0),capuz=('#3f8a45','#2a6433',.8,0,0,0),pena=('#e8e2d2','#c9bfa8',.8,0,0,0),branco=('#ffffff','#e8f2f8',.12,0,0,.12),amarelo=('#ffe27a','#ffc94a',.12,0,0,.15),preto=('#0d0a12','#0d0a12',.15,0,0,0),brilho=('#ffffff','#ffffff',.1,0,0,2),escuro=('#241626','#241626',.6,0,0,0),boca=('#5a1420','#3d0c18',.35,0,0,0),lingua=('#e0566a','#c23f55',.3,0,0,0),dente=('#fff8e6','#eee0be',.25,0,0,.05),unha=('#e8dcb4','#c4b283',.4,0,0,0),azul=('#4b8a90','#1b3e4b',.58,0,.020,0),casca=('#4b8a90','#1b3e4b',.6,0,0,0),casca2=('#4b8a90','#1b3e4b',.58,0,0,0),quitina=('#b8a67e','#75634a',.42,0,0,0),craca=('#a39473','#665a48',.75,0,0,0),ventre=('#8f835f','#574e39',.55,0,.03,0),junta=('#5a3a34','#38211f',.6,0,0,0),brasa=('#ff9a22','#ff6208',.2,0,0,1.1),rubi=('#e0203c','#b01028',.08,0,0,.6),rubro=('#ff3420','#ff3420',.2,0,0,6))
def material(k):
    c1,c2,asp,met,_,luz=MAT[k];m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree.nodes;L=m.node_tree.links;b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=3.2;ns.inputs['Detail'].default_value=4;rp=n.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.38;rp.color_ramp.elements[1].position=.66;rp.color_ramp.elements[0].color=(*hexa(c2),1);rp.color_ramp.elements[1].color=(*hexa(c1),1);L.new(ns.outputs[0],rp.inputs[0])
    ao=n.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.35;ao.samples=6;mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.75;r2=n.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].color=(.16,.12,.26,1);r2.color_ramp.elements[1].position=.8;L.new(ao.outputs['AO'],r2.inputs[0]);cores=[i for i in mx.inputs if i.type=='RGBA'];L.new(rp.outputs[0],cores[0]);L.new(r2.outputs[0],cores[1]);L.new(next(o for o in mx.outputs if o.type=='RGBA'),b.inputs['Base Color'])
    if k in('azul','casca','casca2','ventre','quitina','craca'):
        cor=b.inputs['Base Color'].links[0].from_socket;geo=n.new('ShaderNodeNewGeometry');pt=n.new('ShaderNodeValToRGB');e=pt.color_ramp.elements;e[0].position=.44;e[0].color=(.30,.30,.36,1);e[1].position=.50;e[1].color=(1,1,1,1);L.new(geo.outputs['Pointiness'],pt.inputs[0])
        def mistura(tipo,a_,b_,f=1):q=n.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=tipo;q.inputs[0].default_value=f;c_=[i for i in q.inputs if i.type=='RGBA'];L.new(a_,c_[0]);(L.new(b_,c_[1]) if hasattr(b_,'links') else setattr(c_[1],'default_value',b_));return q,next(o for o in q.outputs if o.type=='RGBA')
        _,cor=mistura('MULTIPLY',cor,pt.outputs[0]);bd=n.new('ShaderNodeValToRGB');e=bd.color_ramp.elements;e[0].position=.515;e[1].position=.58;e[0].color=(0,0,0,1);e[1].color=(.8,.8,.8,1);L.new(geo.outputs['Pointiness'],bd.inputs[0]);q,cor=mistura('MIX',cor,(*hexa('#a9a684' if k!='quitina' else '#d9caa0'),1));L.new(bd.outputs[0],q.inputs[0]);L.new(cor,b.inputs['Base Color'])
    if k in('azul','casca','casca2'):
        b.inputs['Specular IOR Level'].default_value=.28;rp.color_ramp.elements[0].position=.36;rp.color_ramp.elements[1].position=.70;x_=rp.color_ramp.elements.new(.52);x_.color=(*hexa('#2c5f6c'),1)
        tg=n.new('ShaderNodeTexVoronoi');tg.inputs['Scale'].default_value=9;pr=n.new('ShaderNodeValToRGB');e=pr.color_ramp.elements;e[0].position=.10;e[0].color=(.55,.55,.55,1);e[1].position=.17;e[1].color=(0,0,0,1);L.new(tg.outputs[0],pr.inputs[0]);q,cor=mistura('MIX',cor,(*hexa('#7fa79c'),1));L.new(pr.outputs[0],q.inputs[0]);L.new(cor,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=asp;b.inputs['Metallic'].default_value=met
    if luz:b.inputs['Emission Color'].default_value=(*hexa(c1),1);b.inputs['Emission Strength'].default_value=luz
    if k in('gosma','verde','lesma','barriga','acido','casco'):b.inputs['Subsurface Weight'].default_value=.6 if k=='gosma' else .25;b.inputs['Subsurface Radius'].default_value=(.10,.18,.22) if k=='gosma' else (.12,.08,.05);b.inputs['Coat Weight'].default_value=.6 if k in('gosma','lesma','casco') else 0;b.inputs['Coat Roughness'].default_value=.08
    if asp>.25 and k not in('dente','boca'):n2=n.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=16 if k in('madeira','escama') else 9;n2.inputs['Detail'].default_value=3
    if asp>.25 and k in('escama','barriga','casco','ventre'):n2=n.new('ShaderNodeTexVoronoi');n2.inputs['Scale'].default_value=17 if k!='ventre' else 3.4
    if k in('azul','casca','casca2','quitina'):b.inputs['Coat Weight'].default_value=0;ns.inputs['Scale'].default_value=5.5;ns.inputs['Detail'].default_value=9;n2.inputs['Scale'].default_value=7;n2.inputs['Detail'].default_value=8
    if k=='pelo':   # fios: ruido esticado no sentido do corpo
        tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,7,7);mp.inputs['Rotation'].default_value=(0,.5,0);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n2.inputs[0]);n2.inputs['Scale'].default_value=5;L.new(mp.outputs[0],ns.inputs[0]);ns.inputs['Scale'].default_value=2.6
    if asp>.25 and k not in('dente','boca'):bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.8 if k in('pelo','azul','casca') else .35;bp.inputs['Distance'].default_value=.06 if k in('escama','pelo','ventre','azul','casca') else .03;L.new(n2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def cena(p):
    global G,M;G={};M=Matrix.Identity(4);R.seed(3);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;globals()[NOME](p);W,H,giro=TAM[NOME];raiz=bpy.data.objects.new('raiz',None);S.collection.objects.link(raiz);X=[]
    for g,(v,f) in G.items():
        me=bpy.data.meshes.new(g);me.from_pydata(v,[],f);me.validate();me.materials.append(material(g));o=bpy.data.objects.new(g,me);S.collection.objects.link(o);o.parent=raiz
        if MAT[g][4]:q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=MAT[g][4];q.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.iterations=9;s.factor=.6
        elif g=='capa':me.shade_smooth();q=o.modifiers.new('e','SOLIDIFY');q.thickness=.025
        elif g=='casca':me.shade_smooth();q=o.modifiers.new('e','SOLIDIFY');q.thickness=.07
        elif g=='capuz':me.shade_smooth();q=o.modifiers.new('e','SOLIDIFY');q.thickness=.05
        elif g!='fio':me.shade_smooth()
        X+=[c.x for c in v]
    raiz.rotation_euler=(0,0,radians(giro));bpy.context.view_layer.update()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.60,.68,.95,1);bg.inputs[1].default_value=.55
    def luz(t,pos,e,cor,tam=3):l=bpy.data.lights.new('l',t);l.energy=e;l.color=cor;o=bpy.data.objects.new('l',l);o.location=pos;o.rotation_euler=(Vector((0,0,.8))-Vector(pos)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);setattr(l,'size' if t=='AREA' else 'angle',tam if t=='AREA' else .08)
    luz('AREA',(-3.2,-4.2,5),420,(1,.93,.80),2.2);luz('AREA',(4,3.2,3.4),420,(.55,.75,1),2);luz('AREA',(-4.5,-1,.8),60,(1,.8,.6),3)
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=48 if PT>=3 else 14;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.resolution_x=W*PT;S.render.resolution_y=H*PT
    k=bpy.data.cameras.new('c');k.type='ORTHO';k.sensor_fit='HORIZONTAL';k.ortho_scale=W/40;co=bpy.data.objects.new('c',k);S.collection.objects.link(co);S.camera=co;el=radians(10);u=H/80-.16   # o chao fica 6 pontos acima da borda de baixo
    co.location=Vector((0,-20*cos(el),20*sin(el)))+Vector((0,sin(el),cos(el)))*u;co.rotation_euler=(pi/2-el,0,0);V=[raiz.matrix_world@v for a,_ in G.values() for v in a];co.location.x=(min(v.x for v in V)+max(v.x for v in V))/2;baixo=min(v.z*cos(el)+v.y*sin(el) for v in V);co.location+=Vector((0,-sin(el)*0,1/cos(el)))*(min(0,baixo+.10) if p<3 else baixo+.10)
    
    if p==0:
        from bpy_extras.object_utils import world_to_camera_view as wc;import json;bpy.context.view_layer.update();O=[raiz.matrix_world@v for v in G['rubro' if 'esq' in NOME or NOME=='arqueiro' else 'brilho'][0]];e_=[wc(S,co,v) for v in O];json.dump([sum(v.x for v in e_)/len(e_)*W,(1-sum(v.y for v in e_)/len(e_))*H],open(f'/tmp/m3d/{NOME}.json','w'))
    S.render.filepath=f'/tmp/m3d/{NOME}-{p}.png';bpy.ops.render.render(write_still=True);y=[v.z*cos(el)+v.y*sin(el) for v in V];print(NOME,p,'largura',round((max(v.x for v in V)-min(v.x for v in V))*40),'altura',round((max(y)-min(y))*40),'de',W,H)
for p in POSES:cena(p)
