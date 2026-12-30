# Corta a foto da ilha (ilha3d.py) em 16 blocos para o jogo desenhar so o que a camera ve, e grava a miniatura e a linha de base.
# Uso: python3 fatias.py ilha48.png base32.png     (foto a 48 px por quadro; base a 32)
import sys,numpy as np
from PIL import Image,ImageEnhance
S='../site/art/';f=Image.open(sys.argv[1]).convert('RGB');assert f.size==(3648,3072),f.size
f=ImageEnhance.Color(f).enhance(1.08);f=ImageEnhance.Contrast(f).enhance(1.04)
for n in range(16):x,y=n%4*912,n//4*768;f.crop((x,y,x+912,y+768)).save(f'{S}ilha-{n}.webp',quality=75,method=6)
f.resize((366,308),Image.LANCZOS).save(S+'ilha-mini.webp',quality=82,method=6)
b=np.array(Image.open(sys.argv[2])).astype(np.float64);assert b.shape==(2048,2432),b.shape
b=np.round(b*4096/65535).astype(np.uint16);Image.fromarray(np.dstack([(b>>8),b&255,b*0]).astype(np.uint8)).save(S+'ilha-dados.png',optimize=True)
