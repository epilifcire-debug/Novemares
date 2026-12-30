# Sino de bronze do menu, da abertura e do icone. Gera site/art/sino.webp (264x300), video/sino.webp (1056x1200) e site/icones/, fundo transparente.
import bpy
from math import *
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c,c2,asp,met):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.6;t.inputs['Detail'].default_value=6;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.40;r.color_ramp.elements[1].position=.62;r.color_ramp.elements[0].color=(*c2,1);r.color_ramp.elements[1].color=(*c,1);L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.18;bp.inputs['Distance'].default_value=.02;t2=N.new('ShaderNodeTexNoise');t2.inputs['Scale'].default_value=22;L.new(t2.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=asp;b.inputs['Metallic'].default_value=met;return m
bronze=mat('bronze',(.82,.42,.09),(.42,.17,.04),.27,1);escuro=mat('escuro',(.16,.07,.03),(.07,.03,.02),.5,.8);madeira=mat('madeira',(.20,.09,.04),(.10,.045,.02),.7,0)
def torno(P,m,n=96):
    V=[];F=[]
    for r,z in P:V+=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)]
    for j in range(len(P)-1):F+=[(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for i in range(n)]
    me=bpy.data.meshes.new('t');me.from_pydata(V,[],F);me.materials.append(m);me.shade_smooth();o=bpy.data.objects.new('t',me);S.collection.objects.link(o);return o
P=[(0,1.30),(.20,1.30),(.40,1.25),(.50,1.13),(.545,.98)]
for z,r in((.94,.555),(.60,.62),(.52,.635)):P+=[(r,z+.02),(r+.028,z+.008),(r+.028,z-.012),(r+.004,z-.024)]
P+=[(.66,.38),(.72,.22),(.82,.08),(.93,-.02),(.965,-.07),(.95,-.12),(.90,-.13),(.80,-.06),(.68,.10),(.58,.40),(.50,.95)]
torno(P,bronze)
def toro(p,R,r,rot,m):bpy.ops.mesh.primitive_torus_add(location=p,rotation=rot,major_radius=R,minor_radius=r,major_segments=48,minor_segments=16);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth()
toro((0,0,1.44),.155,.05,(pi/2,0,0),bronze)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.155,location=(.02,0,-.18));o=bpy.context.object;o.data.materials.append(escuro);bpy.ops.object.shade_smooth()
# sete pontas da coroa gravadas em relevo na cintura
for i in range(14):
    a=2*pi*i/14;r=.60;bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.075,radius2=0,depth=.05,location=(r*cos(a),r*sin(a),.77),rotation=(0,pi/2-.17,a));o=bpy.context.object;o.scale=(1.7,.8,1);o.data.materials.append(bronze)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;bg=next(x for x in N if x.type=='BACKGROUND');g=N.new('ShaderNodeTexGradient');tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,pi/2,0);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.10,.05,.12,1);r.color_ramp.elements[1].color=(1,.80,.55,1);L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],g.inputs[0]);L.new(g.outputs[0],r.inputs[0]);L.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.7
def luz(p,e,c,t):l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=c;l.size=t;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(Vector((0,0,.6))-Vector(p)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
luz((-3,-4,4),330,(1,.92,.78),1.6);luz((3.6,1.5,2.5),260,(.6,.7,1),1.2);luz((-3.5,-1,-.5),60,(1,.6,.3),2);luz((1.2,-4,.6),50,(1,.9,.8),.5)
k=bpy.data.cameras.new('c');k.type='ORTHO';k.ortho_scale=2.3;co=bpy.data.objects.new('c',k);S.collection.objects.link(co);S.camera=co;e=radians(7);co.location=Vector((0,-10*cos(e),10*sin(e)+.635));co.rotation_euler=(pi/2-e,0,0)
S.render.engine='CYCLES';S.cycles.samples=110;S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.resolution_x=1056;S.render.resolution_y=1200;S.render.filepath='/tmp/m3d/sino.png';bpy.ops.render.render(write_still=True)
from PIL import Image
i=Image.open('/tmp/m3d/sino.png');i.save('/home/claude/novemares/video/sino.webp',quality=92);i.resize((264,300),Image.LANCZOS).save('/home/claude/novemares/site/art/sino.webp',quality=90,method=6)
# icones: transparente (any) e com fundo (mascara e iPhone)
def icone(lado,ocupa,fundo=None):
    c=Image.new('RGBA',(lado*2,lado*2),(0,0,0,0))
    if fundo:
        import numpy as np;y,x=np.mgrid[:lado*2,:lado*2]/(lado*2);k=np.clip(1-np.hypot(x-.5,y-.46)*1.5,0,1)[...,None];c=Image.fromarray((np.array([30,12,24])*(1-k)+np.array([150,66,52])*k).astype('uint8')).convert('RGBA')
    h=int(lado*2*ocupa);b=i.crop(i.getbbox());b=b.resize((b.width*h//b.height,h),Image.LANCZOS);c.alpha_composite(b,(lado-b.width//2,lado-h//2));return c.resize((lado,lado),Image.LANCZOS)
P='/home/claude/novemares/site/icones/'
icone(512,.94).save(P+'512.png',optimize=True);icone(192,.94).save(P+'192.png',optimize=True);icone(512,.58,1).convert('RGB').save(P+'mascara.png',optimize=True);icone(180,.72,1).convert('RGB').save(P+'apple.png',optimize=True)
