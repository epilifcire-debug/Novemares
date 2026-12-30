import subprocess,numpy as np,cv2
S=[("coruja",240,120)]
a=np.frombuffer(subprocess.run(["./r","c","3"],capture_output=True).stdout,np.uint8).reshape(8,120,240,4);cv2.imwrite("coruja.png",cv2.cvtColor(np.concatenate(list(a),1),cv2.COLOR_RGBA2BGRA))
# cenarios de luta em 960x720, sem pixel. Compilar antes: gcc -O3 -march=native -ffast-math -o r r.c -lm (leva uns 2 minutos)
for k,n in enumerate(["tarde","noite","floresta","serra","praia"]):
    o=np.frombuffer(subprocess.run(["./r","b",str(k),"6"],capture_output=True).stdout,np.float32).reshape(1440,1920,3)
    o=np.clip(o,0,2);o=o*(1+o*.12)/(1+o*.28)*1.12;o=cv2.resize(o,(960,720),interpolation=cv2.INTER_AREA)
    o=np.clip(o+cv2.GaussianBlur(np.clip(o-.72,0,1),(0,0),21)*.6,0,1)**(.88 if k==1 else .95)
    grava=lambda n,o:cv2.imwrite(f"../site/art/{n}.webp",(np.clip(o,0,1)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    o=o[:,:,::-1];grava(n,o)
    if n=="serra":                                        # gruta: a serra a noite, com brasa no ar
        g=o.mean(2,keepdims=True);y=np.linspace(1,0,720)[:,None,None];grava("gruta",(o*.35+g*.65)*np.array([.52,.36,.5])*(1-.35*y)+np.array([.03,.10,.32])*np.clip(1-np.abs(np.linspace(0,1,720)-.56)*3.2,0,1)[:,None,None])
