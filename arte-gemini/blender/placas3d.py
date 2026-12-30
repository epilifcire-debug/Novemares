# Placas das casas em 3D: cama, espada, armadura, anel, caneca, varinha -> site/art/placas.webp (6 quadros de 180x200, fundo transparente).
import bpy,sys,random
from math import *
from mathutils import Vector,Matrix
from PIL import Image,ImageFilter
lin=lambda h:tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in(int(h[i:i+2],16)/255 for i in(1,3,5)))
MAT=dict(tabua=('#b67a42','#7c4a24',.6,0,0),moldura=('#7a4722','#4a2812',.55,0,0),ferro=('#5b5f6a','#33363f',.4,.85,0),ouro=('#f0b53c','#b3761c',.25,.9,0),aco=('#dfe7f2','#c2cddc',.2,.8,0),aco2=('#9aaac2','#8595ae',.32,.75,0),couro=('#6b3a22','#442213',.7,0,0),
 pau=('#e2c48c','#b8935a',.6,0,0),azul=('#3f7fe0','#2a5ab8',.75,0,0),lencol=('#fff8ea','#e6d9c0',.8,0,0),lua=('#ffe27a','#f0a92c',.35,0,.08),rubi=('#ff3b62','#8f0c2c',.06,0,.10),cerveja=('#f5a024','#d97a10',.12,0,.25),espuma=('#f6ecd8','#e4d4b4',.8,0,0),vidro=('#f3e3bd','#d8bd86',.15,0,0),roxo=('#8a4fc0','#5a2f86',.45,0,0),estrela=('#7fe6ff','#2a8fd0',.12,0,.16))
def mat(k):
    if k in bpy.data.materials:return bpy.data.materials[k]
    a,b_,asp,met,luz=MAT[k];m=bpy.data.materials.new(k);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED');veio=k in('tabua','moldura','pau')
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.9,6,9) if veio else (2,2,2);L.new(tc.outputs['Object'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=6;L.new(mp.outputs[0],n.inputs[0]);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].position=.64;r.color_ramp.elements[0].color=(*lin(b_),1);r.color_ramp.elements[1].color=(*lin(a),1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=asp;b.inputs['Metallic'].default_value=met
    if veio or k in('couro','azul'):bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.04;L.new(n.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if luz:b.inputs['Emission Color'].default_value=(*lin(a),1);b.inputs['Emission Strength'].default_value=luz
    return m
def fim(o,k,chanfro=0,seg=4,liso=True):
    o.data.materials.clear();o.data.materials.append(mat(k))
    if chanfro:q=o.modifiers.new('b','BEVEL');q.width=chanfro;q.segments=seg;q.limit_method='ANGLE'
    if liso:o.data.shade_smooth();q=o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def caixa(k,p,t,rot=0,c=.05):bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=(0,rot,0));o=bpy.context.object;o.scale=t;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return fim(o,k,c)
def bola(k,p,r):bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=p);o=bpy.context.object;o.scale=r if hasattr(r,'__len__') else (r,)*3;return fim(o,k)
def rosca(k,p,R,r,rot=(pi/2,0,0)):bpy.ops.mesh.primitive_torus_add(location=p,rotation=rot,major_radius=R,minor_radius=r,major_segments=72,minor_segments=20);return fim(bpy.context.object,k)
def vara(k,a,b,r,r2=None):a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=r2 or r,depth=(b-a).length,location=(a+b)/2,rotation=(b-a).to_track_quat('Z','Y').to_euler());return fim(bpy.context.object,k,.03)
def chapa(k,P,y,esp,c=.05,rot=0,liso=False):   # recorte no plano XZ com espessura
    n=len(P);me=bpy.data.meshes.new('c');me.from_pydata([(x,y-esp/2,z) for x,z in P]+[(x,y+esp/2,z) for x,z in P],[],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);me.validate();me.update()
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new('c',me);bpy.context.collection.objects.link(o);o.rotation_euler=(0,rot,0);return fim(o,k,c,4,liso)
Y=-.36   # o simbolo sai da madeira, para a frente (-Y)
def cama():
    for x,h in((-1.12,1.15),(1.12,.72)):caixa('pau',(x,Y,-1.42+h/2+.1),(.2,.55,h),c=.07);bola('pau',(x,Y,-1.32+h+.08),.15)
    caixa('pau',(0,Y,-.98),(2.2,.5,.24),c=.06);caixa('lencol',(0,Y,-.72),(2.06,.5,.32),c=.13);caixa('azul',(.36,Y-.05,-.64),(1.4,.62,.5),c=.2);caixa('lencol',(-.3,Y-.07,-.52),(.26,.66,.36),c=.11);bola('lencol',(-.72,Y-.05,-.42),(.34,.30,.19))
    A,B=[(.5*cos(radians(a)),.5*sin(radians(a))) for a in range(57,304,6)],[(.20+.42*cos(radians(a)),.42*sin(radians(a))) for a in range(280,79,-8)]   # lua: arco de fora e arco de dentro
    g=radians(28);chapa('lua',[(.45+x*cos(g)-z*sin(g),.60+x*sin(g)+z*cos(g)) for x,z in A+B],Y,.26,.05)
def espada():
    r=radians(45);u=Vector((sin(r),0,cos(r)));v=Vector((cos(r),0,-sin(r)));o=Vector((-1.0,Y,-1.28));q=lambda a,b:o+u*a+v*b
    w=.27;P=[q(1.0,-w),q(2.75,-w*.92),q(3.22,0),q(2.75,w*.92),q(1.0,w)];n=len(P);cr=[q(1.0,0),q(2.72,0)];V=[tuple(p) for p in P]+[tuple(c+Vector((0,-.20,0))) for c in cr]+[tuple(c+Vector((0,.1,0))) for c in cr]
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],[(0,1,6,5),(1,2,6),(2,3,6),(3,4,5,6),(1,0,7,8),(2,1,8),(3,2,8),(4,3,8,7),(0,5,4,7)]);ob=bpy.data.objects.new('l',me);bpy.context.collection.objects.link(ob);fim(ob,'aco',.015,2,False)
    vara('ouro',q(.93,-.72),q(.93,.72),.15);bola('ouro',q(.93,-.76),.2);bola('ouro',q(.93,.76),.2);vara('couro',q(.2,0),q(.9,0),.14);[rosca('ouro',q(a,0),.145,.03,(0,r,0)) for a in(.38,.6)];bola('ouro',q(.08,0),.24)
def armadura():
    P=[(-.62,.98),(-.34,.86),(-.18,.66),(.18,.66),(.34,.86),(.62,.98),(.84,.5),(.76,-.1),(.66,-.55),(.72,-1.12),(.38,-1.34),(0,-1.42),(-.38,-1.34),(-.72,-1.12),(-.66,-.55),(-.76,-.1),(-.84,.5)]
    chapa('aco2',P,Y+.05,.3,.12,liso=True);bola('aco2',(0,Y+.02,.10),(.80,.34,.72));bola('aco2',(0,Y+.04,-.55),(.64,.28,.55));vara('aco',(0,Y-.33,.42),(0,Y-.30,-.72),.05);[vara('aco',(s*.08,Y-.30,-.30),(s*.62,Y-.17,-.12),.04) for s in(-1,1)]
    for s in(-1,1):
        for j in range(3):bola('aco',(s*(.92+.10*j),Y-.06+.03*j,.66-.24*j),(.40-.04*j,.34,.27-.02*j))
        vara('ouro',(s*.60,Y-.24,.98),(s*.22,Y-.24,.62),.055)
    vara('ouro',(-.24,Y-.24,.62),(.24,Y-.24,.62),.055);caixa('couro',(0,Y-.06,-.92),(1.44,.52,.24),c=.07);caixa('ouro',(0,Y-.34,-.92),(.34,.12,.34),c=.05);chapa('ouro',[(0,.38),(.17,.12),(0,-.2),(-.17,.12)],Y-.38,.12,.03)
def anel():
    rosca('ouro',(0,Y,-.52),.72,.17);rosca('ouro',(0,Y-.02,-.52),.72,.10,(pi/2,0,0));vara('ouro',(0,Y,.12),(0,Y,.42),.2,.36)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.62,radius2=.05,depth=.62,location=(0,Y-.02,.52),rotation=(pi,0,pi/8));fim(bpy.context.object,'rubi',liso=False);bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.62,radius2=.36,depth=.24,location=(0,Y-.02,.95),rotation=(0,0,pi/8));fim(bpy.context.object,'rubi',liso=False)
    for a in(45,135,225,315):p=Vector((.5*cos(radians(a)),.5*sin(radians(a)),0));vara('ouro',Vector((0,Y,.3))+p*.5,Vector((0,Y,.86))+p*1.18,.055)
def caneca():
    x=-.22;vara('cerveja',(x,Y,-1.38),(x,Y,.42),.70,.78)
    for z,r in((-1.32,.74),(.36,.82)):rosca('vidro',(x,Y,z),r-.03,.085,(0,0,0))
    for a in range(200,341,28):p=(x+.755*cos(radians(a)),Y+.755*sin(radians(a)));vara('vidro',(p[0],p[1],-1.2),(p[0],p[1],.25),.045)
    for a,b in(((.52,.10),(1.05,.10)),((1.12,.02),(1.12,-.78)),((1.05,-.86),(.46,-.86))):vara('vidro',(a[0],Y-.02,a[1]),(b[0],Y-.02,b[1]),.12)
    bola('vidro',(1.10,Y-.02,.07),.135);bola('vidro',(1.10,Y-.02,-.83),.135)
    for dx,z,r in((-.62,.62,.34),(-.2,.82,.44),(.3,.68,.38),(.02,.56,.40),(-.45,.5,.32),(.52,.5,.26)):bola('espuma',(x+dx,Y-.12,z),r)
    bola('espuma',(x-.5,Y-.58,.12),(.15,.12,.34))
def varinha():
    vara('roxo',(-1.05,Y,-1.35),(.28,Y,.18),.13,.10);[rosca('ouro',(-1.05+1.33*k,Y,-1.35+1.53*k),.135,.04,(0,.715,0)) for k in(.12,.34,.9)];bola('ouro',(-1.05,Y,-1.35),.19)
    c=(.36,.28);P=[(c[0]+(1.02 if k%2==0 else .47)*sin(k*pi/5),c[1]+(1.02 if k%2==0 else .47)*cos(k*pi/5)) for k in range(10)];V=[(x,Y,z) for x,z in P]+[(c[0],Y-.42,c[1]),(c[0],Y+.2,c[1])];me=bpy.data.meshes.new('e');me.from_pydata(V,[],[f for i in range(10) for f in((i,(i+1)%10,10),((i+1)%10,i,11))]);o=bpy.data.objects.new('e',me);bpy.context.collection.objects.link(o);fim(o,'estrela',.03,3,False)
    for x,z,r in((-.85,.75,.10),(-1.12,.1,.07),(1.05,-.95,.09)):bola('lua',(x,Y,z),r)
def placa(f,k,arq):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=random.Random(4)
    for i in range(3):o=caixa('tabua',(0,0,.80-i*1.03),(2.95,.24,1.0),c=.05);o.data.transform(Matrix.Translation((R.uniform(-3,3),R.uniform(-3,3),0)));o.location.x-=0;d=sum((v.co for v in o.data.vertices),Vector())/8;o.data.transform(Matrix.Translation(-d))
    for x in(-1.48,1.48):caixa('moldura',(x,-.05,-.24),(.32,.42,3.34),c=.08)
    for z in(1.30,-1.78):caixa('moldura',(0,-.06,z),(3.3,.42,.32),c=.08)
    for x in(-1.48,1.48):
        for z in(1.30,-1.78):bola('ouro',(x,-.28,z),(.13,.09,.13))
    for x in(-.95,.95):rosca('ferro',(x,-.05,1.55),.13,.045);rosca('ferro',(x,-.05,1.76),.12,.04,(pi/2,0,pi/2));rosca('ferro',(x,-.05,1.96),.12,.04)
    f()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.75,.82,1,1);bg.inputs[1].default_value=.75
    def luz(p,e,c,t):l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=c;l.size=t;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
    luz((-3.5,-5,5),440,(1,.94,.82),1.6);luz((4,-3,1),110,(.65,.78,1),3);luz((0,-5,-3),40,(1,.85,.7),3)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.sensor_fit='HORIZONTAL';c.ortho_scale=3.6;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;e=radians(8);co.location=Vector((0,-12*cos(e),12*sin(e)+.04));co.rotation_euler=(pi/2-e,0,0)
    S.render.engine='CYCLES';S.cycles.samples=72;S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.resolution_x=540;S.render.resolution_y=600;S.render.filepath=arq;bpy.ops.render.render(write_still=True)
folha=Image.new('RGBA',(1080,200))
for k,f in enumerate((cama,espada,armadura,anel,caneca,varinha)):
    arq=f'/tmp/m3d/placa{k}.png'
    if len(sys.argv)<2 or str(k) in sys.argv[1:]:placa(f,k,arq)
    i=Image.open(arq).convert('RGBA').resize((180,200),Image.LANCZOS);a=i.getchannel('A').filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.6));b=Image.new('RGBA',i.size,(36,18,12,0));b.putalpha(a.point(lambda v:int(v*.9)));folha.paste(Image.alpha_composite(b,i),(k*180,0))
folha.save(__file__.rsplit('/',1)[0]+'/../../site/art/placas.webp' if '/' in __file__ else '../../site/art/placas.webp',quality=92,method=6)
