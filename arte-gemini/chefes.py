# Poses dos chefes feitas no Gemini (fundo magenta, 4 numa fila) -> folha do jogo em site/art.
# Uso: python3 chefes.py chefes/couraca-poses.jpg caranguejorei 132 [x y do rosto na arte, em fracao da largura]   (132 = altura da pose parada, em pontos do jogo). Imprime ART e ROSTO.
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D=3;arq,nome,alt=sys.argv[1],sys.argv[2],int(sys.argv[3]);cara=58;rosto=[float(v) for v in sys.argv[4:6]]
g=np.asarray(Image.open(arq).convert('RGB')).astype(float)
sobra=np.minimum(g[...,0],g[...,2])-g[...,1];sol=np.clip(1-(sobra-40)/150,0,1)[...,None]      # quanto e desenho e quanto e fundo
rgb=np.where(sol>.02,(g-(1-sol)*[255,0,255])/np.maximum(sol,.02),0);rosa=np.maximum(0,np.minimum(rgb[...,0],rgb[...,2])-rgb[...,1]-6);rgb[...,0]-=rosa;rgb[...,2]-=rosa
m=max(1,g.shape[1]//1000);verde=np.maximum(0,rgb[...,1]-np.maximum(rgb[...,0]*.97,rgb[...,2]));rgb[...,1]-=verde*(rgb[...,2]<150)                # reflexo verde que o Gemini deixou na beira
pelo=(rgb[...,0]<125)&(rgb[...,2]<rgb[...,0]*.7);rgb[...,1]=np.where(pelo,np.minimum(rgb[...,1],rgb[...,0]*.78),rgb[...,1])
al=np.clip((sol[...,0]-.35)/.35,0,1)                                                        # pata esmaecida ao fundo fica cheia
L,n=nd.label(nd.binary_dilation(al>.4,iterations=m));T=nd.sum(al>.4,L,range(1,n+1));ids=sorted(np.argsort(T)[-4:]+1,key=lambda k:nd.center_of_mass(L==k)[1]);assert len(ids)==4,'preciso de 4 poses separadas'
Q=[]
for k in ids:
    ys,xs=np.where((L==k)&(al>.1));canto=(xs.min(),ys.min()) if not Q else canto;im=np.dstack([np.clip(rgb,0,255),al*(L==k)*255]).astype('uint8');Q.append(Image.fromarray(im[ys.min():ys.max()+1,xs.min():xs.max()+1]))
e=alt*D/Q[0].height;Q=[q.resize((round(q.width*e),round(q.height*e)),Image.LANCZOS) for q in Q];w=-(-max(q.width for q in Q)//D)*D+6;h=-(-max(q.height for q in Q)//D)*D+9
s=Image.new('RGBA',(w*4,h));[s.paste(q,(i*w+(w-q.width)//2,h-9-q.height)) for i,q in enumerate(Q)];s.save(f'../site/art/{nome}.webp',quality=90,method=6,alpha_quality=95)
l=cara*D
if rosto:x=(rosto[0]*g.shape[1]-canto[0])*e+(w-Q[0].width)//2;y=(rosto[1]*g.shape[1]-canto[1])*e+h-9-Q[0].height
else:x,y=w/3,h/3
print(f'{nome}:[{w//D},{h//D},4,{D}]',f'{nome}:[{max(0,int(x-l/2))},{max(0,int(y-l/2))},{l}]')
