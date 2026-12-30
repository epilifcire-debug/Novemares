# Junta as poses de /tmp/m3d numa folha por monstro, com contorno, e imprime as medidas para ART e ROSTO (site/index.html).
import json
from PIL import Image,ImageFilter,ImageChops
D=3;CARA=dict(slime=46,goblin=46,lagarto=48,caramujo=44,caranguejo=52,esqueleto=40,arqueiro=40,javali=48,javalirei=58)
A=[];Rr=[]
for k,lado in CARA.items():
    P=[]
    for p in range(4):
        i=Image.open(f'/tmp/m3d/{k}-{p}.png').convert('RGBA');a=i.getchannel('A');b=a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7));f=Image.new('RGBA',i.size,(34,16,32,0));f.putalpha(b.point(lambda v:int(v*.88)));P.append(Image.alpha_composite(f,i))
    w,h=P[0].size;c=[q.getchannel('A').point(lambda v:255*(v>8)).getbbox() for q in P];corta=min(min(b[0],w-b[2]) for b in c)//D*D;alto=min(b[1] for b in c)//D*D
    s=Image.new('RGBA',((w-2*corta)*4,h-alto))
    for n,q in enumerate(P):s.paste(q.crop((corta,alto,w-corta,h)),(n*(w-2*corta),0))
    s.save(f'../../site/art/{k}.webp',quality=90,method=6,alpha_quality=95);x,y=json.load(open(f'/tmp/m3d/{k}.json'));l=lado*D
    A.append(f'{k}:[{(w-2*corta)//D},{(h-alto)//D},4,3]');Rr.append(f'{k}:[{max(0,round(x*D-corta-l/2))},{max(0,round(y*D-alto-l*.5))},{l}]')
print(','.join(A));print(','.join(Rr))
