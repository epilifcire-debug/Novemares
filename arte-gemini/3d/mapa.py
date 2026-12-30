# Murilo do mapa, do modelo animado: 4 direcoes (frente, direita, costas, esquerda).
# anda.webp = parado + 8 passos | corre.webp = 8 passos | terminadas em 2 = paladino. Antes: npm i three@0.170
import os,base64,threading,http.server,math,numpy as np,cv2
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=S.serve_forever,daemon=True).start()
from povo import reduz,grava
L,ALT,CIMA=144,96,8;MEIA=L/ALT/2;CY=(L/2-9)/ALT/math.cos(math.radians(CIMA))     # quadro de 144 px (48 no jogo), heroi de 96, pes a 9 px do fim
quadro=lambda b:reduz(b,L,L)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.goto(f'http://127.0.0.1:{S.server_port}/anima.html?m=murilo-animado.glb');g.wait_for_function('window.pronto');g.evaluate('window.pronto');g.evaluate(f'mapa({CIMA})')
    ANG=(90,0,270,180)
    F={'anda':[[quadro(g.evaluate('a=>anda(...a)',[k,a,MEIA,CY])) for k in [-1]+[i/8 for i in range(8)]] for a in ANG],
       'corre':[[quadro(g.evaluate('a=>corre(...a)',[i/8,a,MEIA,CY])) for i in range(8)] for a in ANG]};assert not e,e
for n,R in F.items():
    for l in R:
        for q in l:assert max(q[0,:,3].max(),q[-1,:,3].max(),q[:,0,3].max(),q[:,-1,3].max())<.1,n+' saiu do quadro'
        assert all(np.abs(x[-36:]-y[-36:]).mean()>.012 for x,y in zip(l[-8:],l[-7:])),n+': pernas quase iguais em dois quadros seguidos'
    im=np.concatenate([np.concatenate(l,1) for l in R]);grava(n,im)
    h,s,v=cv2.split(cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV));op=(im[...,3]>0)&((np.arange(im.shape[0])%L>L-9-ALT*.62)[:,None])      # paladino: mesmas cores da batalha
    m=(s<.24)&(v>.27)&op;h[m]=44;s[m]=.46;v[m]=np.minimum(1,v[m]*1.18);m=((h<14)|(h>346))&(s>.6)&(v>.25)&op;h[m]=222;s[m]*=.85
    grava(n+'2',np.dstack([np.clip(cv2.cvtColor(cv2.merge([h,s,v]),cv2.COLOR_HSV2BGR),0,1),im[...,3]]))
