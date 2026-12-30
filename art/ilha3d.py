# Fotografa a ilha em 3D no Blender (Cycles), com a mesma projecao do jogo: tela_x = x, tela_y = z - altura. 1 quadro = 16 px do jogo.
# Uso: python3 ilha.py && ~/bl/bin/python ilha3d.py saida.png [px por quadro=48] [amostras=64] [x0 z0 x1 z1] [base]
# "base" grava a linha de base de cada ponto (16 bits), para o heroi passar atras das coisas.
import bpy,sys,math,random,numpy as np
from mathutils import Matrix,Vector
A=[a for a in sys.argv[1:] if a!='base'];BASE='base' in sys.argv;OUT=A[0];PX=int(A[1]) if len(A)>1 else 48;AM=int(A[2]) if len(A)>2 else 64;REC=[float(v) for v in A[3:7]] if len(A)>6 else None
random.seed(5);RS=np.random.RandomState(5);PI=math.pi
b=open('ilha.bin','rb').read();W,D,R,N=np.frombuffer(b,np.int32,4);W,D,R,N=map(int,(W,D,R,N));n=W*R*D*R
G=np.frombuffer(b,np.float32,7*n,16).reshape(7,D*R,W*R);OB=np.frombuffer(b,np.float32,N*5,16+28*n).reshape(N,5)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(v/12.92 if v<.04045 else((v+.055)/1.055)**2.4 for v in c)+(1,)
def ruido(X,Y,f,s):                                        # ruido de valor suave
    r=np.random.RandomState(s).rand(257,257);x,y=np.asarray(X)*f,np.asarray(Y)*f;i,j=np.floor(x).astype(int),np.floor(y).astype(int);a,c=x-i,y-j;a=a*a*(3-2*a);c=c*c*(3-2*c);i%=256;j%=256
    return(r[j,i]*(1-a)+r[j,i+1]*a)*(1-c)+(r[j+1,i]*(1-a)+r[j+1,i+1]*a)*c
def fb(X,Y,f,s,o=4):return sum(ruido(X,Y,f*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def am(k,x,z):                                             # mapa k no ponto (x,z)
    u=np.clip(np.asarray(x)*R-.5,0,W*R-1.01);v=np.clip(np.asarray(z)*R-.5,0,D*R-1.01);i,j=u.astype(int),v.astype(int);a,c=u-i,v-j;g=G[k];return(g[j,i]*(1-a)+g[j,i+1]*a)*(1-c)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*c
# ---------- materiais
class Mat:
    def __init__(s,nome):s.m=bpy.data.materials.new(nome);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear()
    def N(s,tipo,ent={},**k):
        x=s.t.nodes.new('ShaderNode'+tipo)
        for a,v in k.items():setattr(x,a,v)
        for a,v in ent.items():
            if hasattr(v,'node'):s.t.links.new(v,x.inputs[a])
            else:x.inputs[a].default_value=v
        return x
    def mix(s,f,a,b,modo='MIX'):return s.N('MixRGB',{0:f,1:a,2:b},blend_type=modo).outputs[0]
    def mat(s,op,a,b=0.,c=0.,lim=False):return s.N('Math',{0:a,1:b,2:c},operation=op,use_clamp=lim).outputs[0]
    def ss(s,v,a,b,p=0.,q=1.):return s.N('MapRange',{0:v,1:a,2:b,3:p,4:q},interpolation_type='SMOOTHSTEP').outputs[0]
    def rui(s,vec,esc,det=4.,dist=0.):return s.N('TexNoise',{'Vector':vec,'Scale':esc,'Detail':det,'Distortion':dist}).outputs[0]
    def fim(s,cor,rug=.85,rel=None,forca=.5,dist=.05,brilho=0,trans=0,esp=.3):
        o=s.N('OutputMaterial');p=s.N('BsdfPrincipled',{'Base Color':cor,'Roughness':rug,'Specular IOR Level':esp})
        if rel is not None:s.t.links.new(s.N('Bump',{'Height':rel,'Strength':forca,'Distance':dist}).outputs[0],p.inputs['Normal'])
        x=p.outputs[0]
        if trans:x=s.N('MixShader',{0:trans,1:x,2:s.N('BsdfTranslucent',{'Color':cor}).outputs[0]}).outputs[0]   # sol atravessa a folha
        s.t.links.new(x,o.inputs[0]);return s.m
def pos(m):return m.N('NewGeometry').outputs['Position']
def objc(m):return m.N('TexCoord').outputs['Object']
def simples(nome,h,rug=.8,var=.25,esc=5,rel=.3):
    m=Mat(nome);v=m.rui(pos(m),esc,5);c=lin(h);return m.fim(m.mix(m.ss(v,.3,.7),tuple(x*(1-var)for x in c[:3])+(1,),tuple(min(1,x*(1+var))for x in c[:3])+(1,)),rug,v,rel,.03)
def emissor(nome,h,f):m=Mat(nome);o=m.N('OutputMaterial');m.t.links.new(m.N('Emission',{0:lin(h),1:f}).outputs[0],o.inputs[0]);return m.m
def pedra(nome,h1,h2,junta,esc=2.6):
    m=Mat(nome);x=m.N('SeparateXYZ',{0:pos(m)});h=m.N('CombineXYZ',{0:m.mat('ADD',x.outputs[0],m.mat('MULTIPLY',x.outputs[1],.83)),1:x.outputs[2],2:0.}).outputs[0];cima=m.mat('GREATER_THAN',m.N('SeparateXYZ',{0:m.N('NewGeometry').outputs['Normal']}).outputs[2],.8);h=m.mix(cima,h,pos(m))
    t=m.N('TexBrick',{'Vector':h,'Scale':esc,'Color1':(0,0,0,1),'Color2':(1,1,1,1),'Mortar':(.5,.5,.5,1),'Mortar Size':.028,'Mortar Smooth':.6,'Bias':0.,'Brick Width':.62,'Row Height':.3});v=m.rui(pos(m),7,6);s=m.rui(pos(m),.9,3)
    c=m.mix(m.mat('ADD',m.mat('MULTIPLY',t.outputs[0],.75),m.mat('MULTIPLY',v,.25)),lin(h1),lin(h2));c=m.mix(t.outputs['Fac'],c,lin(junta));c=m.mix(m.ss(s,.5,.75,0,.55),c,lin('#8d8a5c'))
    return m.fim(c,.88,m.mat('SUBTRACT',m.mat('MULTIPLY',v,.5),t.outputs['Fac']),.7,.05)
def telha(nome,cor=None):
    m=Mat(nome);a=m.N('VertexColor',layer_name='v').outputs[0];base=m.N('ObjectInfo').outputs['Color'] if cor is None else lin(cor);v=m.rui(pos(m),6,5)
    c=m.mix(1.,base,a,'MULTIPLY');c=m.mix(m.ss(v,.5,.8,0,.35),c,m.mix(.5,c,lin('#5d5a3a')));return m.fim(c,.7,v,.35,.03)
def folha(nome,trans=.35):
    m=Mat(nome);return m.fim(m.N('VertexColor',layer_name='v').outputs[0],.62,trans=trans,esp=.2)
M=dict(pedra=pedra('pedra','#8f8791','#c9bfb8','#5c5560'),muro=pedra('muro','#82766f','#b9aa9a','#4d443f',3.4),reboco=simples('reboco','#f0dfbf',.9,.1,3,.25),viga=simples('viga','#5e3a22',.75,.35,14,.5),porta=simples('porta','#7a4524',.65,.3,16,.5),
 tabua=simples('tabua','#9a6b3f',.8,.3,12,.5),ferro=simples('ferro','#2b2a30',.45,.2),vela=simples('vela','#efe2c6',.9,.08),pano=simples('pano','#b3202c',.8,.15),ouro=simples('ouro','#e2ab3e',.35,.1),escuro=simples('escuro','#140d14',1,.1),
 janela=emissor('janela','#ff9a2e',2.3),chama=emissor('chama','#ff9330',5),telha=telha('telha'),ardosia=telha('ardosia','#33528f'),folha=folha('folha'),agua=None,rocha=None)
def _rocha():
    m=Mat('rocha');p=pos(m);v=m.rui(p,3,7,.4);c=m.mix(m.ss(v,.3,.7),lin('#6e666a'),lin('#a89d97'));u=m.N('SeparateXYZ',{0:m.N('NewGeometry').outputs['Normal']}).outputs[2];c=m.mix(m.mat('MULTIPLY',m.ss(u,.55,.9),m.ss(m.rui(p,2.2),.42,.6)),c,lin('#6d8a3c'));return m.fim(c,.9,v,.8,.08)
def _aguinha():m=Mat('agua');return m.fim(lin('#2b7f9c'),.06,m.rui(pos(m),9,2),.25,.03,esp=.6)
M['rocha']=_rocha();M['agua']=_aguinha();MI={k:i for i,k in enumerate(M)}
# ---------- malhas
class Malha:
    def __init__(s):s.v=[];s.f=[];s.mi=[];s.c=[]
    def add(s,v,f,m,c=(1,1,1)):
        k=len(s.v);s.v+=[tuple(p)for p in v];s.f+=[tuple(i+k for i in q)for q in f];s.mi+=[MI[m]]*len(f);s.c+=[c]*len(v)
    def caixa(s,x,y,z,w,h,d,m,rot=None,c=(1,1,1)):         # centro em x,z (z para o sul), y = base, tamanhos inteiros; medidas do jogo
        P=[Vector((i*w/2,j*d/2,k*h/2))for i in(-1,1)for j in(-1,1)for k in(-1,1)]
        if rot:P=[rot@p for p in P]
        s.add([(p.x+x,p.y-z,p.z+y+h/2)for p in P],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],m,c)
    def tubo(s,x,z,perfil,m,seg=32,c=(1,1,1),a0=0,a1=2*PI): # perfil = [(raio,altura)...]
        v=[(x+r*math.sin(a0+(a1-a0)*i/seg),-z-r*math.cos(a0+(a1-a0)*i/seg),y)for r,y in perfil for i in range(seg)];f=[(k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i)for k in range(len(perfil)-1)for i in range(seg)];s.add(v,f+[tuple(range((len(perfil)-1)*seg,len(perfil)*seg))],m,c)
    def pau(s,a,b,r0,r1,m,seg=8,c=(1,1,1)):
        a,b=Vector((a[0],-a[2],a[1])),Vector((b[0],-b[2],b[1]));q=(b-a).to_track_quat('Z','Y').to_matrix();s.add([a+q@Vector((r0*math.cos(2*PI*i/seg),r0*math.sin(2*PI*i/seg),0))for i in range(seg)]+[b+q@Vector((r1*math.cos(2*PI*i/seg),r1*math.sin(2*PI*i/seg),0))for i in range(seg)],[(i,(i+1)%seg,seg+(i+1)%seg,seg+i)for i in range(seg)]+[tuple(range(seg,2*seg))],m,c)
    def bola(s,x,y,z,r,m,c=(1,1,1),seg=12,ach=1.):s.tubo(x,z,[(max(.001,r*math.sin(PI*k/8)),y-r*ach*math.cos(PI*k/8))for k in range(9)],m,seg,c)
    def arco(s,x,y,z,w,h,d,m,c=(1,1,1),seg=10):            # porta ou janela de topo redondo, saindo d da parede
        r=w/2;P=[(-r,0),(r,0)]+[(r*math.cos(PI*i/seg),h-r+r*math.sin(PI*i/seg))for i in range(seg+1)];n=len(P);s.add([(x+a,-z,y+b)for a,b in P]+[(x+a,-z-d,y+b)for a,b in P],[tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)],m,c)
    def faz(s,nome,bis=0,liso=False):
        me=bpy.data.meshes.new(nome);me.from_pydata(s.v,[],s.f);me.polygons.foreach_set('material_index',s.mi)
        for m in M.values():me.materials.append(m)
        a=me.color_attributes.new('v','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.array(s.c,np.float32),np.ones(len(s.c),np.float32)].ravel())
        me.validate();me.update()
        if bis:
            import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.6 and e.calc_length()>bis*3],offset=bis,segments=2,affect='EDGES',profile=.6,clamp_overlap=True);bm.to_mesh(me);bm.free()
        if liso:me.shade_smooth()
        return me
def poe(me,x,z,s=1,rot=0,cor=(1,1,1,1),base=0,y=0):
    o=bpy.data.objects.new(me.name,me);col.objects.link(o);o.location=(x,-z,y);o.scale=(s,s,s);o.rotation_euler[2]=rot;o.color=cor;o.pass_index=max(0,min(32000,round(base*16)));return o
def tom(v=.18):k=1+random.uniform(-v,v)*1.5;return(k*random.uniform(.94,1.06),k*random.uniform(.88,1.14),k*random.uniform(.8,1.15))
# ---------- casa: alicerce de pedra, enxaimel, porta, janela acesa e telhado telha por telha
def casa(var):
    q=Malha();w,d,h=1.62,1.08,1.62
    q.caixa(0,0,0,2*w+.12,.34,2*d+.12,'muro');q.caixa(0,.3,0,2*w,h-.3,2*d,'reboco')
    for x in(-w+.06,-.12,.24,w-.06):q.caixa(x,.32,d+.01,.13,h-.36,.08,'viga')
    q.caixa(0,h-.2,d+.02,2*w+.06,.16,.1,'viga');q.caixa(0,.32,d+.02,2*w+.04,.09,.1,'viga')
    for x0,x1 in((-w+.12,-w+.42),(w-.12,w-.42)):q.pau((x0,.42,d+.02),(x1,h-.22,d+.02),.045,.045,'viga',4)
    q.arco(-.58,0,d,.76,1.24,.09,'muro');q.arco(-.58,.02,d+.05,.56,1.1,.07,'porta')
    for x in(-.72,-.58,-.44):q.caixa(x,.06,d+.12,.018,.84,.02,'viga')
    for y in(.3,.74):q.caixa(-.58,y,d+.125,.46,.05,.03,'ferro')
    q.bola(-.4,.55,d+.15,.035,'ouro');q.caixa(-.58,0,d+.22,.86,.1,.3,'muro')
    X=.74;q.caixa(X,.52,d+.02,.72,.66,.09,'viga');q.caixa(X,.58,d+.05,.58,.54,.07,'janela');q.caixa(X,.58,d+.1,.045,.54,.03,'viga');q.caixa(X,.83,d+.1,.58,.04,.03,'viga')
    for k in(-1,1):q.caixa(X+k*.46,.55,d+.05,.2,.6,.06,'porta');[q.caixa(X+k*.46,.62+i*.15,d+.09,.15,.04,.03,'viga')for i in range(4)]
    q.caixa(X,.4,d+.12,.74,.13,.2,'tabua')
    for i in range(16):q.bola(X-.32+i*.043,.56+random.uniform(-.02,.05),d+.15+random.uniform(-.05,.06),random.uniform(.03,.05),'folha',random.choice([(.75,.06,.09),(.9,.45,.08),(.12,.32,.06),(.16,.4,.08),(.85,.3,.45)]),6)
    # telhado
    ev,lx=.2,w+.24;zb=d+ev;yb=h-.06;yt=h+1.12;inc=math.atan2(yt-yb,zb);comp=math.hypot(yt-yb,zb);NF,NC=9,15
    for s in(1,-1):
        rt=Matrix.Rotation(inc if s>0 else -inc,3,'X');me=(yb+yt)/2-.05
        q.caixa(0,me-.05,s*zb/2,2*lx-.04,.08,comp,'viga',rt)
        for f in range(NF):
            for c in range(NC+(f&1)):
                u=(f+.42)/NF;x=-lx+(c+.5-(f&1)*.5)*2*lx/NC;x=max(-lx+.05,min(lx-.05,x));rr=rt@Matrix.Rotation(random.uniform(-.04,.04),3,'Z')@Matrix.Rotation((.1 if s>0 else -.1),3,'X')
                q.caixa(x+random.uniform(-.008,.008),yb+u*(yt-yb)+.0+random.uniform(0,.015),s*zb*(1-u),2*lx/NC*.95,.05,comp/NF*1.32,'telha',rr,tom(.22))
    for i in range(13):q.pau((-lx+i*2*lx/13-.02,yt+.03,0),(-lx+(i+1)*2*lx/13+.03,yt+.045,0),.105,.095,'telha',10,tom(.15))
    for k in(-1,1):q.caixa(k*(lx+.02),(yb+yt)/2-.12,zb/2,.07,.15,comp+.06,'viga',Matrix.Rotation(inc,3,'X'))
    q.caixa(1.05,h+.35,-.25,.4,1.25,.4,'muro');q.caixa(1.05,h+1.58,-.25,.5,.1,.5,'pedra');q.caixa(1.05,h+1.62,-.25,.24,.09,.24,'escuro')
    # coisas encostadas na parede, dentro da area que ja bloqueia
    if var%2:
        for x,r in((1.42,.15),(-1.38,.17)):q.tubo(x,d+.2,[(r*.8,0),(r,.14),(r,.26),(r*.8,.4)],'tabua',14);q.tubo(x,d+.2,[(r*1.03,.1),(r*1.03,.14)],'ferro',14)
    else:q.caixa(-1.32,0,d+.2,.32,.3,.26,'tabua');q.caixa(-1.32,.3,d+.18,.24,.2,.22,'tabua',Matrix.Rotation(.3,3,'Z'));q.pau((1.36,0,d+.24),(1.42,.9,d+.08),.02,.02,'tabua',6)
    return q.faz('casa',.012)
# ---------- castelo
def cone(q,x,z,r,y,alt,m='ardosia',nf=None):
    nf=nf or max(7,int(alt*4.2))
    for f in range(nf):
        a=f/nf;c=(f+1.25)/nf;k=max(8,int(r*(1-a)*16))
        for i in range(k):
            t=2*PI*(i+(f&1)*.5)/k;g=PI/k*.96;r0=r*(1-a)**1.05+.03;r1=max(.01,r*(1-min(1,c)))+.0;y0=y+alt*a-.02;y1=y+alt*min(1,c)
            q.add([(x+r0*math.sin(t-g),-z-r0*math.cos(t-g),y0),(x+r0*math.sin(t+g),-z-r0*math.cos(t+g),y0),(x+r1*math.sin(t+g),-z-r1*math.cos(t+g),y1),(x+r1*math.sin(t-g),-z-r1*math.cos(t-g),y1)],[(0,1,2,3)],m,tom(.2))
    q.tubo(x,z,[(r*.99,y-.02),(r*.5,y+alt*.48),(.01,y+alt*.98)],'escuro',24);q.tubo(x,z,[(r*1.02,y-.1),(r*1.05,y-.02)],'viga',32)
    q.pau((x,y+alt-.05,z),(x,y+alt+.85,z),.035,.025,'ouro');q.bola(x,y+alt+.02,z,.08,'ouro');q.add([(x+.03,-z,y+alt+.8),(x+.4,-z-.06,y+alt+.74),(x+.76,-z+.04,y+alt+.6),(x+.4,-z-.05,y+alt+.46),(x+.03,-z,y+alt+.4)],[(0,1,2,3,4)],'pano')
def ameias(q,x0,x1,y,z,d,k,h=.3):
    n=int((x1-x0)/k)
    for i in range(n):q.caixa(x0+(i+.5)*(x1-x0)/n,y,z,(x1-x0)/n*.58,h,d,'pedra')
def torrec(q,x,z,r,h,c):
    q.tubo(x,z,[(r*1.1,0),(r*1.08,.25),(r,.34),(r*.97,h-.5),(r*1.02,h-.42),(r*1.17,h-.2),(r*1.17,h+.12)],'pedra',40)
    for i in range(14):t=2*PI*i/14;q.caixa(x+r*1.08*math.sin(t),h-.42,z+r*1.08*math.cos(t),.1,.2,.1,'pedra',Matrix.Rotation(t,3,'Z'))
    if c>0:
        cone(q,x,z,r*1.36,h+.14,c)
    else:
        q.tubo(x,z,[(r*1.0,h+.1),(r*.99,h+.13)],'muro',24)
        for i in range(8):t=2*PI*(i+.5)/8;q.caixa(x+r*1.08*math.sin(t),h+.1,z+r*1.08*math.cos(t),r*.5,.26,.16,'pedra',Matrix.Rotation(t,3,'Z'))
    for y in(h*.3,h*.62):
        if r>.8 or y>1.5:q.arco(x,y-.05,z+r*.93,.34,.58,.12,'muro');q.arco(x,y,z+r*.96,.2,.46,.12,'janela');q.caixa(x,y,z+r*.96+.13,.025,.44,.02,'ferro')
def castelo():
    q=Malha();q.caixa(0,0,1.7,14,2.7,.7,'pedra');q.caixa(0,0,1.72,14.05,.3,.82,'muro');q.caixa(0,2.55,1.78,14,.14,.8,'pedra');ameias(q,-7,7,2.68,2.06,.18,.52);q.caixa(0,0,-.4,7.8,4.6,3,'pedra');q.caixa(0,4.5,-.3,8,.16,3.1,'pedra');ameias(q,-3.95,3.95,4.62,1.2,.18,.5)
    q.caixa(0,2.4,.7,13.6,.1,1.5,'muro')
    torrec(q,0,-.9,1.55,7.2,2.9)
    for k in(-1,1):torrec(q,k*3.6,-.2,1.05,5.4,2.1);torrec(q,k*7,1.4,1,3.6,1.8);torrec(q,k*1.5,1.75,.62,3.3,0)
    q.arco(0,0,2.04,1.7,1.95,.14,'muro',seg=16);q.arco(0,0,2.1,1.34,1.72,.1,'escuro',seg=16)
    for i in range(-3,4):q.caixa(i*.18,.95,2.22,.035,.75-abs(i)*.06,.03,'ferro')
    q.caixa(0,1.05,2.22,1.2,.04,.03,'ferro');q.caixa(0,0,2.3,1.6,.07,.5,'muro')
    def estandarte(x,y,z,w,h):
        q.caixa(x,y+h,z+.03,w+.16,.05,.06,'ouro');q.add([(x-w/2,-z-.05,y+h),(x+w/2,-z-.05,y+h),(x+w/2,-z-.07,y+.18),(x,-z-.08,y),(x-w/2,-z-.07,y+.18)],[(0,1,2,3,4)],'pano');q.caixa(x,y+h*.45,z+.08,w*.34,w*.34,.02,'ouro',Matrix.Rotation(PI/4,3,'Y'))
    estandarte(0,2.0,2.06,.62,.62)
    for k in(-1,1):
        estandarte(k*3.0,.75,2.05,.6,1.35);estandarte(k*5.0,.75,2.05,.6,1.35);q.arco(k*4,1.05,2.05,.34,.7,.06,'muro');q.arco(k*4,1.1,2.08,.22,.58,.06,'janela')
        for x in(1.7,2.45):q.arco(k*x,3.1,1.1,.42,.95,.08,'muro');q.arco(k*x,3.15,1.13,.28,.82,.08,'janela');q.caixa(k*x,3.15,1.22,.03,.8,.02,'ferro')
        q.pau((k*.98,1.2,2.1),(k*.98,1.34,2.38),.03,.03,'ferro',6);q.bola(k*.98,1.46,2.38,.1,'chama')
    return q.faz('castelo',.014)
# ---------- outros
def campanario():
    q=Malha();q.caixa(0,0,0,2,.2,1.7,'muro');q.caixa(0,.2,0,1.75,.18,1.45,'pedra')
    for x in(-.68,.68):
        for z in(-.5,.5):q.caixa(x,.3,z,.24,2.15,.24,'pedra');q.caixa(x,.36,z,.32,.12,.32,'muro');q.caixa(x,2.25,z,.34,.14,.34,'muro')
    q.caixa(0,2.36,0,1.95,.14,1.55,'viga');nf=7
    for f in range(nf):
        a=f/nf;c=min(1,(f+1.3)/nf)
        for s in(1,-1):
            for ax in(0,1):
                L0,L1=(1.14,1.0)if ax==0 else(1.0,1.14);k=max(2,int(9*(1-a)))
                for i in range(k):
                    u0,u1=-1+2*(i+.02)/k,-1+2*(i+.98)/k;g=1-a;j=max(.02,1-c);y0,y1=2.5+1.25*a-.03,2.5+1.25*c
                    P=[(u0*L0*g,s*L1*g,y0),(u1*L0*g,s*L1*g,y0),(u1*L0*j,s*L1*j,y1),(u0*L0*j,s*L1*j,y1)];q.add([(x,-z,y)if ax==0 else(z,-x,y)for x,z,y in P],[(0,1,2,3)],'ardosia',tom(.2))
    q.bola(0,3.8,0,.09,'ouro');q.pau((0,3.7,0),(0,4.1,0),.03,.02,'ouro');q.pau((-.68,2.15,0),(.68,2.15,0),.07,.07,'viga');q.tubo(0,0,[(.42,1.32),(.38,1.4),(.27,1.62),(.23,1.9),(.12,2.04),(.03,2.08)],'ouro',24);q.bola(0,1.32,0,.08,'ferro');return q.faz('campanario',.012)
def poco():
    q=Malha();q.tubo(0,0,[(.76,0),(.74,.58),(.78,.6),(.78,.72),(.54,.72),(.52,.4),(.5,.35)],'muro',28);q.tubo(0,0,[(.53,.44),(.52,.45)],'agua',24)
    for k in(-1,1):q.caixa(k*.64,.6,0,.11,.95,.11,'viga')
    q.pau((-.64,1.32,0),(.64,1.32,0),.05,.05,'tabua');q.pau((0,1.3,0),(0,.85,0),.015,.015,'tabua');q.tubo(0,0,[(.09,.68),(.12,.88)],'tabua',12)
    for s in(1,-1):
        r=Matrix.Rotation(s*.72,3,'X')
        for i in range(7):q.caixa(-.78+i*.26,1.62,s*.34,.24,.05,.92,'telha',r,tom(.2))
    q.pau((-.95,1.95,0),(.95,1.95,0),.05,.05,'viga');return q.faz('poco',.01)
def pedrao(k):
    r=np.random.RandomState(k);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1);o=bpy.context.object;me=o.data;v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    for _ in range(16):d=r.randn(3);d/=np.linalg.norm(d);e=v@d-r.uniform(.62,.9);v-=np.maximum(e,0)[:,None]*d*.92                 # cortes planos: pedra lascada
    v*=(1+.1*(fb(v[:,0]+9,v[:,1]+v[:,2]*2+9,2.2,k)-.5))[:,None];v=v*np.array([.86,.68,.74])+np.array([0,0,.2]);me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.materials.clear();me.materials.append(M['rocha']);me.update();bpy.data.objects.remove(o);me.name='pedra';return me
def coluna():
    q=Malha();q.caixa(0,0,0,1.1,.16,1.1,'pedra');q.caixa(0,.16,0,.9,.12,.9,'pedra');P=[(.36,.28)]+[(.36+(.02 if i%2 else 0),.28+i*.24)for i in range(1,8)];q.tubo(0,0,P+[(.2,2.1)],'pedra',18);return q.faz('coluna',.02)
def barco():
    q=Malha();S=14;V=[]
    for i in range(S+1):
        x=-1.5+3*i/S;k=abs(x)/1.5;w=.56*math.sqrt(max(0,1-k**2.3));y=.5+.4*k**2.5
        V+=[(x,w,y),(x,w*.82,y*.45),(x,0,.02+.3*k**3),(x,-w*.82,y*.45),(x,-w,y),(x,-w*.84,y),(x,0,.16+.32*k**3),(x,w*.84,y)]
    q.add(V,[(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8)for i in range(S)for j in range(8)],'tabua')
    for x in(-.6,.15,.75):q.caixa(x,.42,0,.18,.05,.9,'viga')
    q.pau((-.15,.1,0),(-.15,2.3,0),.05,.035,'viga');q.pau((-.7,.8,0),(.75,.75,0),.03,.03,'viga');n=8
    q.add([(-.1+a*(1-c)*.85,.0-.16*math.sin(PI*a)*math.sin(PI*min(1,c+.15)),.82+1.4*c)for c in[i/n for i in range(n+1)]for a in[j/n for j in range(n+1)]],[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j)for i in range(n)for j in range(n)],'vela');return q.faz('barco',.0,False)
def lampiao():
    q=Malha();q.tubo(0,0,[(.14,0),(.12,.1),(.05,.16),(.04,1.28)],'ferro',10);q.caixa(0,1.28,0,.22,.04,.22,'ferro');q.caixa(0,1.32,0,.15,.24,.15,'chama')
    for x in(-.09,.09):
        for z in(-.09,.09):q.caixa(x,1.31,z,.025,.27,.025,'ferro')
    q.tubo(0,0,[(.19,1.57),(.1,1.67),(.02,1.76)],'ferro',8);return q.faz('lampiao')
def barraca():
    q=Malha();q.caixa(0,0,.2,2.4,.76,.8,'tabua');q.caixa(0,.76,.2,2.5,.07,.9,'viga')
    for i in range(9):q.caixa(-1.08+i*.27,.06,.62,.02,.66,.02,'viga')
    for x in(-1.15,1.15):
        for z,h in((.55,1.55),(-.45,1.95)):q.pau((x,0,z),(x,h,z),.045,.045,'viga')
    n=10
    for i in range(n):
        x0,x1=-1.35+2.7*i/n,-1.35+2.7*(i+1)/n;m='pano'if i%2 else'vela';q.add([(x0,.6,2.02),(x1,.6,2.02),(x1,0,1.86),(x0,0,1.86),(x1,-.85,1.52),(x0,-.85,1.52),(x1,-.88,1.36),((x0+x1)/2,-.89,1.27),(x0,-.88,1.36)],[(0,1,2,3),(3,2,4,5),(5,4,6,7,8)],m)
    cs=[(.85,.12,.05),(.95,.55,.08),(.25,.5,.08),(.55,.08,.2)]
    for k in range(4):
        q.caixa(-.9+k*.6,.83,.24,.52,.08,.5,'tabua')
        for i in range(12):q.bola(-1.08+k*.6+(i%4)*.12,.95,.08+(i//4)*.15,.07,'folha',cs[k],8)
    return q.faz('barraca')
def gruta():
    q=Malha()
    for i in range(-3,4):q.caixa(0,0,0,.01,.01,.01,'escuro')
    q.arco(0,-.1,.8,2.6,2.3,.2,'escuro',seg=16)
    for i in range(13):
        a=PI*i/12;x,y=1.45*math.cos(a),1.02+1.38*math.sin(a);q.caixa(x,y-.25,.92,.5,.5,.55,'pedra',Matrix.Rotation(-(a-PI/2)+random.uniform(-.1,.1),3,'Y'))
    for k in(-1,1):
        for y in(0,.45,.8):q.caixa(k*1.46,y,.95,.55,.46,.6,'pedra')
        q.pau((k*1.5,0,1.4),(k*1.5,1.15,1.4),.06,.05,'viga');q.tubo(k*1.5,1.4,[(.07,1.1),(.13,1.25)],'ferro',10);q.bola(k*1.5,1.38,1.4,.12,'chama',ach=1.6)
    return q.faz('gruta',.03)
# ---------- verde: folhas de verdade, em malhas repetidas (instancias)
def folhas(q,P,Nn,tam,cores,cair=0):
    n=len(P);u=RS.randn(n,3);t=np.cross(Nn+RS.randn(n,3)*.55,u);t/=np.linalg.norm(t,axis=1)[:,None];b2=np.cross(Nn,t);b2/=np.linalg.norm(b2,axis=1)[:,None]+1e-9;s=(tam*RS.uniform(.7,1.3,n))[:,None];P=P-np.array([0,0,cair])
    V=np.stack([P-t*s,P+b2*s*.55,P+t*s,P-b2*s*.55],1).reshape(-1,3);k=len(q.v);q.v+=[tuple(v)for v in V];q.f+=[(k+4*i,k+4*i+1,k+4*i+2,k+4*i+3)for i in range(n)];q.mi+=[MI['folha']]*n;q.c+=[tuple(c)for c in np.repeat(cores,4,0)]
def arvore(k):
    q=Malha();r=np.random.RandomState(k+40);q.tubo(0,0,[(.24,0),(.15,.12),(.12,.5),(.13,1.1)],'viga',10)
    for a in(.5,2.4,4.4):q.pau((0,.6,0),(.4*math.cos(a),1.15,.4*math.sin(a)),.07,.04,'viga',6)
    B=[(0,1.62,0,.66)]+[(.5*math.cos(a),r.uniform(1.1,1.5),.42*math.sin(a),r.uniform(.42,.54))for a in np.arange(5)*1.257+r.rand()]+[(r.uniform(-.25,.25),2.0,r.uniform(-.2,.2),.42)]
    c0,c1=[((.05,.15,.03),(.27,.46,.08)),((.04,.16,.045),(.2,.42,.1)),((.07,.16,.02),(.36,.47,.07)),((.045,.14,.04),(.22,.40,.12))][k%4]
    for x,y,z,s in B:
        q.bola(x,y,z,s*.8,'folha',tuple(v*.5 for v in c0),12);n=int(520*(s/.5)**2);d=r.randn(n,3);d/=np.linalg.norm(d,axis=1)[:,None];d=d[d[:,2]>-.65];n=len(d);P=np.array([x,-z,y])+d*s*(1+r.uniform(-.14,.1,n))[:,None]
        g=np.clip((P[:,2]-.75)/1.5,0,1)*.75+r.rand(n)*.3;folhas(q,P,d,.088,np.array(c0)[None]*(1-g[:,None])+np.array(c1)[None]*g[:,None])
    return q.faz('arvore')
def pinheiro(k):
    q=Malha();r=np.random.RandomState(k+70);q.tubo(0,0,[(.18,0),(.12,.15),(.08,1.4),(.03,2.4)],'viga',8);c0,c1=np.array((.015,.07,.045)),np.array((.09,.25,.11));A=12
    for i in range(A):
        u=i/(A-1);y=.42+2.35*u;R0=.92*(1-u)**.85+.07;m=int(26*(1-u)+9)
        for j in range(m):
            a=2*PI*(j+r.rand()*.7)/m;l=R0*r.uniform(.82,1.12);w=.15*(1-.45*u);dx,dz=math.sin(a),math.cos(a);cai=.30*l+.05
            p=lambda t,e,h:(dx*t+dz*e,-(dz*t-dx*e),y+h);g=min(1,.15+.75*u*r.uniform(.5,1)+r.rand()*.18);c=tuple(c0*(1-g)+c1*g);cp=tuple((c0*(1-g)+c1*g)*1.55)
            n0=len(q.v);q.v+=[p(.02,0,.2),p(l*.55,w,.2-cai*.42),p(l,0,.2-cai),p(l*.55,-w,.2-cai*.42),p(l*.55,0,.27-cai*.38)];q.c+=[c,c,cp,c,c];q.f+=[(n0,n0+1,n0+4),(n0+1,n0+2,n0+4),(n0+2,n0+3,n0+4),(n0+3,n0,n0+4)];q.mi+=[MI['folha']]*4
    return q.faz('pinheiro')
def palmeira(k):
    q=Malha();r=np.random.RandomState(k+90);P=[(.0,0),(.03,.5),(.09,1.0),(.18,1.55),(.28,2.1)]
    for(x0,y0),(x1,y1)in zip(P,P[1:]):
        for i in range(4):a,c=i/4,(i+1)/4;q.pau((x0+(x1-x0)*a,y0+(y1-y0)*a,0),(x0+(x1-x0)*c,y0+(y1-y0)*c,0),.125-.02*y0,.105-.02*y0,'tabua',9)
    X,Y=P[-1]
    for i in range(3):q.bola(X+.1*math.cos(i*2.1),Y-.08,.1*math.sin(i*2.1),.085,'viga')
    for i in range(11):
        a=i*2*PI/11+r.uniform(-.15,.15);L=r.uniform(1.0,1.25);c=np.array((.13,.33,.06))*r.uniform(.8,1.35)
        for j in range(15):
            t=(j+.5)/15;px=lambda t:L*t*(1-.1*t);py=lambda t:.32*math.sin(PI*.75*t)-.72*t*t;x,y=px(t),py(t);w=.36*math.sin(PI*min(1,t*.92+.1))**.8
            for s in(-1,1):
                e=lambda f,l,h=0:(X+math.cos(a)*f-math.sin(a)*l,-(math.sin(a)*f+math.cos(a)*l),Y+h);n0=len(q.v);q.v+=[e(x,0,y),e(x+.075,0,y-.005),e(x+.16,s*w,y-.12-.1*t)];q.c+=[tuple(c*.8)]*2+[tuple(c*1.25)];q.f+=[(n0,n0+1,n0+2)];q.mi+=[MI['folha']]
    return q.faz('palmeira')
def moita(k):
    q=Malha();r=np.random.RandomState(k+110);fl=[None,(.85,.25,.4),(.95,.75,.2)][k%3]
    for i in range(5):
        a=i*1.257;x,y,z,s=.24*math.cos(a)*(i>0),.26+.1*(i==0),.2*math.sin(a)*(i>0),.29;q.bola(x,y,z,s*.8,'folha',(.02,.07,.015),10);n=260;d=r.randn(n,3);d/=np.linalg.norm(d,axis=1)[:,None];d=d[d[:,2]>-.3];P=np.array([x,-z,y])+d*s;g=np.clip(P[:,2]/.7,0,1)*.8+r.rand(len(d))*.25;C=np.array((.04,.13,.03))[None]*(1-g[:,None])+np.array((.22,.42,.09))[None]*g[:,None]
        if fl:C[r.rand(len(d))<.1]=fl
        folhas(q,P,d,.07,C)
    return q.faz('moita')
V=dict(casa=[casa(i)for i in range(2)],castelo=[castelo()],torre=[campanario()],poco=[poco()],pedra=[pedrao(i)for i in range(5)],barco=[barco()],lampiao=[lampiao()],barraca=[barraca()],gruta=[gruta()],coluna=[coluna()],arvore=[arvore(i)for i in range(6)],pinheiro=[pinheiro(i)for i in range(4)],palmeira=[palmeira(i)for i in range(3)],moita=[moita(i)for i in range(3)])
NOME=['arvore','pinheiro','palmeira','casa','castelo','torre','poco','pedra','moita','barco','lampiao','cerca','barraca','gruta','coluna'];TELHA=['#a63a18','#157a86','#5f7d20','#5d4590'];FR={3:1.3,4:2.4,5:.8,6:.6,7:.3,9:.5,12:.7,13:1,14:.4}
for i,(t,x,z,s,c)in enumerate(OB):
    t=int(t);nm=NOME[t];l=V[nm];x,z,s=float(x),float(z),float(s);livre=t in(0,1,7,8);rot=random.uniform(0,2*PI)if livre else random.uniform(-.5,.5)if t==2 else 0;bz=z+FR.get(t,0)*(s if t==3 else 1)
    poe(l[i%len(l)],x,z,s,rot,lin(TELHA[int(c)])if t==3 else lin('#8a4a2c'),bz)
    if t==10:                                              # luz pratica no lampiao
        q=bpy.data.lights.new('l','POINT');q.energy=45;q.color=(1,.62,.28);q.shadow_soft_size=.12;o=bpy.data.objects.new('l',q);col.objects.link(o);o.location=(x,-z-.3,1.45)
    if t==3:q=bpy.data.lights.new('j','AREA');q.energy=16*s;q.color=(1,.6,.25);q.size=.5;o=bpy.data.objects.new('j',q);col.objects.link(o);o.location=(x+.74*s,-z-1.3*s,.8*s);o.rotation_euler=(PI*.36,0,0)
# ---------- terreno: ruido procedural, com a mesma costa, estrada e serra do jogo
F=3;xs=(np.arange(W*R*F//2+1))/(R*F/2);zs=(np.arange(D*R*F//2+1))/(R*F/2);X,Z=np.meshgrid(xs,zs);H,costa,es,pr,fl,vi,al=[am(k,X,Z)for k in range(7)]
mt=np.clip((al-.15)/1.6,0,1);H=np.minimum(H,am(0,X,Z));cr=1-np.abs(fb(X,Z,.55,300,5)*2-1);c2=1-np.abs(fb(X+.8*fb(X,Z,.5,330),Z*.45,1.05,340,4)*2-1);H=H+mt*(2.3*(cr-.66)+1.5*(c2-.72)+.45*(fb(X,Z,2.6,310,4)-.5))+np.where((al<.05)&(costa>0),.05*(fb(X,Z,.8,320)-.5)*np.clip(costa*20,0,1),0);H=np.where(costa<.0,np.maximum(costa*9,-1.4),H);H-=np.clip((1.02-es)*3,0,1)*.035*(al<.05)*(costa>0)
nx,nz=len(xs),len(zs);me=bpy.data.meshes.new('chao');vv=np.stack([X,-Z,H],2).reshape(-1,3).astype(np.float32);ii=np.arange(nx*nz).reshape(nz,nx);q4=np.stack([ii[1:,:-1],ii[1:,1:],ii[:-1,1:],ii[:-1,:-1]],2).reshape(-1,4)
me.from_pydata(vv,[],q4)
for nm,a in(('a',(es,pr,fl)),('b',(vi,costa,al))):
    at=me.color_attributes.new(nm,'FLOAT_COLOR','POINT');at.data.foreach_set('color',np.stack([*a,np.ones_like(X)],2).astype(np.float32).ravel())
me.shade_smooth();chao=bpy.data.objects.new('chao',me);col.objects.link(chao)
def mchao():
    m=Mat('chao');p=pos(m);A=m.N('SeparateColor',{0:m.N('VertexColor',layer_name='a').outputs[0]}).outputs;B=m.N('SeparateColor',{0:m.N('VertexColor',layer_name='b').outputs[0]}).outputs;es,pr,fl=A;vi,co,al=B
    n1,n2,n3=m.rui(p,.55,4),m.rui(p,3.2,5),m.rui(p,13,4)
    gr=m.mix(m.ss(n1,.35,.65),lin('#5b8a2e'),lin('#8aa83c'));gr=m.mix(m.ss(n2,.35,.75,0,.55),gr,lin('#47752a'));gr=m.mix(m.ss(fl,.15,.55,0,.85),gr,m.mix(m.ss(n2,.3,.7),lin('#33561f'),lin('#5a6d2c')))
    x=m.N('SeparateXYZ',{0:p}).outputs;serra=m.mat('MULTIPLY',m.ss(x[1],-28,-23.5),m.ss(x[0],37,40));gr=m.mix(m.mat('MULTIPLY',serra,.55),gr,lin('#7f8a4a'))
    te=m.mix(m.ss(n2,.3,.7),lin('#a8794a'),lin('#cda06a'));te=m.mix(m.ss(n3,.55,.75,0,.6),te,lin('#8a6240'))
    # calcamento da praca: pedra por pedra
    vo=m.N('TexVoronoi',{'Vector':p,'Scale':2.9,'Randomness':.72},feature='DISTANCE_TO_EDGE',voronoi_dimensions='2D').outputs[0];vc=m.N('TexVoronoi',{'Vector':p,'Scale':2.9,'Randomness':.72},voronoi_dimensions='2D');cc=m.N('SeparateColor',{0:vc.outputs['Color']}).outputs[0]
    pe=m.mix(cc,lin('#94867c'),lin('#cdbba6'));pe=m.mix(m.ss(n3,.4,.8,0,.35),pe,lin('#7d736c'));ju=m.ss(vo,.02,.07);pe=m.mix(ju,lin('#5f5a3c'),pe)
    pra=m.mat('MULTIPLY',m.mat('MULTIPLY',m.ss(vi,-1.0,-1.5),m.mat('MULTIPLY',m.ss(x[0],17.5,18.5),m.ss(x[0],42.5,41.5))),m.ss(x[1],-29.5,-30.5));cam=m.mix(pra,te,pe)
    e2=m.mat('ADD',es,m.mat('MULTIPLY',m.mat('SUBTRACT',n2,.5),.5));c=m.mix(m.ss(e2,1.12,.92),gr,cam)
    ar=m.mix(m.ss(n2,.3,.7),lin('#d9b67c'),lin('#efd6a2'));ar=m.mix(m.ss(co,.035,.0),ar,lin('#a07c4e'));a2=m.mat('ADD',pr,m.mat('MULTIPLY',m.mat('SUBTRACT',n2,.5),.45));soa=m.mat('MULTIPLY',m.ss(a2,.36,.5),m.ss(es,.8,1.05));c=m.mix(soa,c,ar)
    # serra
    g=m.N('NewGeometry');nz=m.N('SeparateXYZ',{0:g.outputs['Normal']}).outputs[2];s=m.N('VectorMath',{0:p,1:(1,1,.45)},operation='MULTIPLY').outputs[0];r1=m.rui(s,1.1,8,.5);ro=m.mix(m.ss(r1,.32,.68),lin('#584d52'),lin('#a08d80'));ro=m.mix(m.mat('MULTIPLY',m.ss(nz,.62,.85),m.ss(x[2],3.6,2.2)),ro,lin('#66803a'))
    ne=m.mat('ADD',x[2],m.mat('MULTIPLY',m.mat('SUBTRACT',r1,.5),4.5));ro=m.mix(m.mat('MULTIPLY',m.ss(ne,5.4,6.4),m.ss(nz,.25,.5)),ro,lin('#eef3fb'));c=m.mix(m.ss(al,.03,.2),c,ro)
    pedraB=m.mat('MULTIPLY',m.mat('MULTIPLY',pra,m.ss(e2,1.12,.92)),ju);rel=m.mat('ADD',m.mat('MULTIPLY',n3,.35),m.mat('ADD',pedraB,m.mat('MULTIPLY',r1,m.mat('MULTIPLY',m.ss(al,.03,.3),5.))))
    return m.fim(c,m.mix(pedraB,(.92,)*3+(1,),(.5,)*3+(1,)),rel,.6,.05)
me.materials.append(mchao())
# ---------- grama e flores: uma malha so, espalhada por codigo
def grama():
    n=int(W*D*150);x,z=RS.rand(n)*W,RS.rand(n)*D;e,pp,f,v,c,a=[am(k,x,z)for k in(2,3,4,5,1,6)];d=fb(x,z,.5,500);e=e+(fb(x,z,3.2,520,2)-.5)*.35
    ok=(c>.03)&(pp+(d-.5)*.3<.4)&(a<.04)&(e>1.06)&(RS.rand(n)<np.clip(.35+1.5*(d-.35),.22,1));x,z,f,d=x[ok],z[ok],f[ok],d[ok]
    for t,ox,oz,s,_ in OB:                                 # nada de grama dentro de casa
        t=int(t)
        if t in(3,4,5,6,12,13):w2,d2={3:(1.75*s,1.2*s),4:(8,2.2),5:(1,.85),6:(.8,.8),12:(1.25,.7),13:(2,1)}[t];k=(abs(x-ox)<w2)&(abs(z-oz)<d2);x,z,f,d=x[~k],z[~k],f[~k],d[~k]
    n=len(x);h=am(0,x,z);B=4;ang=RS.rand(n,B)*2*PI;alt=(.10+.13*np.clip(d*1.6-.35,0,1))[:,None]*RS.uniform(.6,1.35,(n,B));px=x[:,None]+RS.uniform(-.06,.06,(n,B));pz=z[:,None]+RS.uniform(-.06,.06,(n,B));lx,lz=RS.uniform(-.07,.09,(n,B)),RS.uniform(-.06,.05,(n,B));w=.02
    V0=np.stack([px+np.cos(ang)*w,-(pz+np.sin(ang)*w),np.repeat(h[:,None],B,1)-.01],2);V1=np.stack([px-np.cos(ang)*w,-(pz-np.sin(ang)*w),np.repeat(h[:,None],B,1)-.01],2);V2=np.stack([px+lx,-(pz+lz),h[:,None]+alt],2);P=np.stack([V0,V1,V2],2).reshape(-1,3)
    m=fb(x,z,.55,600);c=(np.array((.10,.23,.035))[None]*(1-m[:,None])+np.array((.29,.40,.07))[None]*m[:,None]);fk=np.clip((f-.15)/.4,0,1)[:,None];c=c*(1-fk)+np.array((.07,.17,.035))[None]*fk;c=np.repeat(c*RS.uniform(.8,1.2,(n,1)),3*B,0);c[2::3]*=1.45
    print('tufos',n);me=bpy.data.meshes.new('grama');me.from_pydata(P.astype(np.float32),[],np.arange(len(P)).reshape(-1,3));at=me.color_attributes.new('v','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel());me.materials.append(M['folha']);col.objects.link(bpy.data.objects.new('grama',me))
    q=Malha();mch=fb(x,z,.35,700);k=np.nonzero((RS.rand(n)<np.clip((mch-.5)*.2,.002,.05)))[0];cs=[(.9,.2,.28),(.95,.85,.75),(.95,.68,.12),(.5,.28,.8),(.95,.5,.6)]
    for i in k:
        cc=cs[int(ruido(x[i],z[i],.3,800)*4.99)];X0,Z0,Y0=x[i],z[i],h[i]+RS.uniform(.1,.2);r=RS.uniform(.06,.095);o=len(q.v);q.v+=[(X0,-Z0,Y0+.02)]+[(X0+r*math.cos(a),-(Z0+r*math.sin(a)),Y0)for a in np.arange(10)*.628];q.c+=[(.95,.6,.1)]+[cc]*10
        q.f+=[(o,o+1+j,o+1+(j+1)%10)for j in range(0,10)if j%2==0 or 1];q.mi+=[MI['folha']]*10
    if q.v:col.objects.link(bpy.data.objects.new('flores',q.faz('flores')))
if not BASE:grama()
# ---------- mar: cor pela profundidade, onda, espuma e reflexo do ceu
def mar():
    x=np.linspace(-6,W+6,W*8+1);z=np.linspace(-8,D+4,D*8+1);X,Z=np.meshgrid(x,z);c=am(1,X,Z)-np.hypot(np.maximum(0,np.maximum(-X,X-W)),np.maximum(0,np.maximum(-Z,Z-D)))*.03;nx,nz=len(x),len(z);ii=np.arange(nx*nz).reshape(nz,nx)
    me=bpy.data.meshes.new('mar');me.from_pydata(np.stack([X,-Z,np.full_like(X,.0)],2).reshape(-1,3),[],np.stack([ii[1:,:-1],ii[1:,1:],ii[:-1,1:],ii[:-1,:-1]],2).reshape(-1,4));at=me.color_attributes.new('b','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.stack([c,c,c,np.ones_like(c)],2).astype(np.float32).ravel())
    m=Mat('mar');p=pos(m);e=m.mat('MULTIPLY',m.N('SeparateColor',{0:m.N('VertexColor',layer_name='b').outputs[0]}).outputs[0],-1.);n1=m.rui(p,.9,4,.6);n2=m.rui(m.N('VectorMath',{0:p,1:(1,2.4,1)},operation='MULTIPLY').outputs[0],1.6,5,1.)
    c=m.mix(m.ss(e,0,.12),lin('#7fd6c4'),lin('#2b9fb0'));c=m.mix(m.ss(e,.08,.42),c,lin('#125a82'));c=m.mix(m.ss(n2,.45,.7,0,.3),c,lin('#2f9fb0'))
    f=m.mat('ADD',e,m.mat('MULTIPLY',m.mat('SUBTRACT',n1,.5),.05));f1=m.ss(f,.022,.008);f2=m.mat('MULTIPLY',m.mat('MULTIPLY',m.ss(f,.05,.056),m.ss(f,.07,.062)),.6);f3=m.mat('MULTIPLY',m.ss(n2,.66,.7),.35);es=m.mat('MAXIMUM',f1,m.mat('MAXIMUM',f2,f3))
    me.materials.append(m.fim(m.mix(es,c,(.95,.98,.95,1)),m.mix(es,(.12,)*3+(1,),(.8,)*3+(1,)),m.mat('ADD',n2,m.mat('MULTIPLY',es,.2)),.35,.12,esp=.5));me.shade_smooth();col.objects.link(bpy.data.objects.new('mar',me))
mar()
# ---------- luz de fim de tarde: sol baixo e quente, ceu frio
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=next(x for x in t.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.45,.52,.92,1);bg.inputs[1].default_value=.62
L=bpy.data.lights.new('sol','SUN');L.energy=5;L.color=(1,.72,.42);L.angle=math.radians(3);o=bpy.data.objects.new('sol',L);col.objects.link(o);o.rotation_euler=Vector((-.68,-.42,.66)).to_track_quat('Z','Y').to_euler()
# ---------- camera
c=bpy.data.cameras.new('c');c.type='ORTHO';c.sensor_fit='HORIZONTAL';c.ortho_scale=W;c.clip_end=400;o=bpy.data.objects.new('c',c);col.objects.link(o);sc.camera=o;d=Vector((0,-1,1)).normalized();o.location=Vector((W/2,-D/2,0))+d*150;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
r=sc.render;r.resolution_x=W*PX;r.resolution_y=D*PX;r.resolution_percentage=100;r.pixel_aspect_x=math.sqrt(2);r.pixel_aspect_y=1;r.engine='CYCLES';r.filepath=OUT;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_persistent_data=False
if REC:r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x=REC[0]/W,REC[2]/W;r.border_min_y,r.border_max_y=1-REC[3]/D,1-REC[1]/D
y=sc.cycles;y.device='CPU';y.samples=AM;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.max_bounces=5;y.diffuse_bounces=3;y.glossy_bounces=2;y.transmission_bounces=3;y.caustics_reflective=y.caustics_refractive=False;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.sample_clamp_indirect=6;y.pixel_filter_type='BLACKMAN_HARRIS'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.68
if BASE:
    m=Mat('base');i=m.N('ObjectInfo').outputs['Object Index'];x=m.N('SeparateXYZ',{0:pos(m)}).outputs;s=m.mat('MULTIPLY',m.mat('GREATER_THAN',x[2],.45),m.mat('MULTIPLY',m.mat('SUBTRACT',.4,x[1]),16.));v=m.mat('DIVIDE',m.mix(m.mat('GREATER_THAN',i,.5),s,i),4096.);ou=m.N('OutputMaterial');m.t.links.new(m.N('Emission',{0:v,1:1.}).outputs[0],ou.inputs[0]);bpy.context.view_layer.material_override=m.m
    y.samples=1;y.use_denoising=False;y.use_adaptive_sampling=False;y.pixel_filter_type='BOX';y.filter_width=.01;w.node_tree.nodes.clear();sc.view_settings.view_transform='Raw';sc.view_settings.look='None';sc.view_settings.exposure=0;r.image_settings.color_mode='BW';r.image_settings.color_depth='16';r.dither_intensity=0
bpy.ops.render.render(write_still=True)
