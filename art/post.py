import subprocess,numpy as np,cv2
S=[("coruja",240,120)]
a=np.frombuffer(subprocess.run(["./r","c","3"],capture_output=True).stdout,np.uint8).reshape(8,120,240,4);cv2.imwrite("coruja.png",cv2.cvtColor(np.concatenate(list(a),1),cv2.COLOR_RGBA2BGRA))
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
for k,n in enumerate(["tarde","noite","floresta","serra"]):
    o=np.frombuffer(subprocess.run(["./r","b",str(k)],capture_output=True).stdout,np.float32).reshape(240,320,3)
    o=np.clip(o,0,2);o=o*(1+o*.12)/(1+o*.28)*1.12
    g=cv2.GaussianBlur(np.clip(o-.72,0,1),(0,0),7);o=o+g*.6
    o=np.clip(o,0,1)**(.88 if k==1 else .95)
    d=np.tile(B,(60,80))[:,:,None]/44;o=np.round((o+d)*26)/26
    cv2.imwrite(n+".png",(np.clip(o,0,1)*255).astype(np.uint8)[:,:,::-1])

o=cv2.imread("serra.png").astype(np.float32)/255          # gruta: a serra a noite, com brasa no ar
g=o.mean(2,keepdims=True);y=np.linspace(1,0,240)[:,None,None];o=(o*.35+g*.65)*np.array([.52,.36,.5])*(1-.35*y)+np.array([.03,.10,.32])*np.clip(1-np.abs(np.linspace(0,1,240)-.56)*3.2,0,1)[:,None,None]
cv2.imwrite("gruta.png",(np.clip(np.round(o*30)/30,0,1)*255).astype(np.uint8))
from PIL import Image
import colorsys
G="/home/claude/gh/x/"
def troca(src,out,regras):
    i=Image.open(src).convert("RGBA");q=i.load()
    for y in range(i.height):
        for x in range(i.width):
            r,g,b,a=q[x,y]
            if not a:continue
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            for cond,f in regras:
                if cond(h,s,v,x,y):
                    q[x,y]=tuple(int(max(0,min(1,c))*255) for c in colorsys.hsv_to_rgb(*f(h,s,v)))+(a,);break
    i.save(out)
L,M,C=G+"samples/xianxia_showcase/senior_sister.png",G+"starters/studio_64/west_fantasy_starter.png",G+"samples/xianxia_showcase/swordsman_maple.png"
verm=lambda h,s,v,x,y:s>.6 and(h<.035 or h>.95)and v>.25
azul=lambda h,s,v,x,y:.53<h<.72 and s>.3 and y>22
prata=lambda h,s,v,x,y:s<.3 and .3<v and y>22
verde=lambda h,s,v,x,y:.36<h<.56 and s>.06 and y>20
troca(L,"livia.png",[]);troca(L,"livia2.png",[(verde,lambda h,s,v:(.75,min(1,s*2.1+.12),v*.93)),(verm,lambda h,s,v:(.13,s,min(1,v*1.1)))])
troca(M,"murilo.png",[]);troca(M,"murilo2.png",[(azul,lambda h,s,v:(.12,s*.16,min(1,v*1.25+.3))),(prata,lambda h,s,v:(.125,.5,min(1,v*1.12)))])
troca(C,"ravi.png",[(verm,lambda h,s,v:(.62,s*.72,min(1,v*1.05)))]);troca(C,"ravi2.png",[(verm,lambda h,s,v:(.47,s*.8,min(1,v*1.05))),(lambda h,s,v,x,y:s<.45 and v<.4 and y>38,lambda h,s,v:(.12,.35,min(1,v*2.3)))])

# ---- mapa: heroi andando, corrida na batalha e pessoas
ouro=[(azul,lambda h,s,v:(.12,s*.16,min(1,v*1.25+.3))),(lambda h,s,v,x,y:s<.3 and v>.3,lambda h,s,v:(.125,.5,min(1,v*1.12)))]
az2=lambda h,s,v,x,y:.53<h<.72 and s>.3 and y%32>14
W4=G+"samples/topdown4/west_fantasy_chibi_32_walk_4dir.png";troca(W4,"anda.png",[]);troca(W4,"anda2.png",[(az2,ouro[0][1]),(lambda h,s,v,x,y:s<.3 and v>.3 and y%32>14,ouro[1][1])])
C8=G+"samples/styles/west_fantasy_walk_SE_8f.png";troca(C8,"corre.png",[]);troca(C8,"corre2.png",ouro)
B32=dict(j=G+"starters/chibi_32/jp_urban_starter.png",x=G+"starters/chibi_32/cn_xianxia_starter.png",w=G+"starters/chibi_32/west_fantasy_starter.png",b=G+"samples/modern_boy/chibi_32_walk_SE_8f.png",g=G+"samples/matrix/cn_wuxia_chibi_32_walk_SE_8f.png")
def gira(dh,ks=1,kv=1):return [(lambda h,s,v,x,y:y>15 and not(.02<h<.11 and .15<s<.62 and v>.62),lambda h,s,v:((h+dh)%1,min(1,s*ks),min(1,v*kv)))]
cab=lambda dh,ks,kv:(lambda h,s,v,x,y:y<=15 and v<.55 and s<.75,lambda h,s,v:((h+dh)%1,min(1,s*ks),min(1,v*kv)))
GENTE=[("j",gira(.78,1.5)+[cab(.12,2.4,2.3)]),("w",gira(0,.4,.7)),("j",gira(.3)),("b",gira(.55)),("g",gira(.1,1.2)),("x",gira(.0,.4,.9)+[cab(0,.1,2.6)]),("b",gira(0,.9)+[cab(0,.3,1.6)]),("j",gira(.55,1.3)+[cab(0,1.4,1.5)]),("g",gira(.75)+[cab(0,.1,2.8)]),("w",gira(.72,.9)),("j",gira(.12,1.4)),("b",gira(.3,.8,.8)+[cab(0,.1,2.4)]),("g",gira(.5)),("x",gira(.2,1.8)),("w",gira(.95,1,.8))]
f=Image.new("RGBA",(32*len(GENTE),32))
for n,(b,r) in enumerate(GENTE):
    i=Image.open(B32[b]).convert("RGBA").crop((0,0,32,32));i.save("/tmp/_b.png");troca("/tmp/_b.png","/tmp/_c.png",r);f.paste(Image.open("/tmp/_c.png"),(32*n,0))
f.save("gente.png")
