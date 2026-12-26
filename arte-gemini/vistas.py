# Folha de 4 vistas paradas do Murilo -> 4 recortes para a Tripo. O Gemini esqueceu a capa nas costas: ela e pintada aqui.
import os,cv2,numpy as np,cairocffi as C
os.chdir(os.path.dirname(os.path.abspath(__file__)))
i=cv2.imread('murilo-vistas.jpg');H,W=i.shape[:2];e=W/2576;print(W,H)
s=C.ImageSurface(C.FORMAT_ARGB32,W,H);g=C.Context(s);g.scale(e,e);g.translate(1616,0)
def forma(p):
    g.move_to(*p[0])
    for q in p[1:]:g.curve_to(*q) if len(q)==6 else g.line_to(*q)
    g.close_path()
capa=[(-104,640),(-150,760,-205,930,-272,1120),(-262,1160,-245,1180,-224,1194),(-226,1165,-226,1145,-222,1124),(-180,1140,-150,1150,-112,1138),(-60,1150,60,1150,112,1138),(150,1150,180,1140,222,1124),(226,1145,226,1165,224,1194),(245,1180,262,1160,272,1120),(205,930,150,760,104,640)]
forma(capa);g.set_source_rgb(.80,.24,.21);g.fill()
g.save();forma(capa);g.clip();g.set_source_rgb(.63,.16,.19)
for a,b,c,d in((-62,-190,-150,1),(-22,-84,-48,1),(26,62,96,1),(66,160,196,1)):                 # dobras: cunhas que abrem para baixo
    g.move_to(a,660);g.curve_to(a+(b-a)*.4,850,b,1000,b,1200);g.line_to(c,1200);g.curve_to(c,1000,a+(c-a)*.5,850,a,660);g.fill()
g.set_source_rgb(.55,.13,.17);g.rectangle(-200,630,400,62);g.fill();g.restore()                     # sombra do cachecol
forma(capa);g.set_source_rgb(.22,.07,.10);g.set_line_width(4.5);g.set_line_join(C.LINE_JOIN_ROUND);g.stroke()
c=np.frombuffer(s.get_data(),np.uint8).reshape(H,-1,4)[:,:W].astype(np.float32);o=i*(1-c[...,3:]/255)+c[...,:3]
# o cachecol volta por cima da capa
v=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);m=(((v[...,0]<8)|(v[...,0]>170))&(v[...,1]>110)).astype(np.uint8);r=np.zeros_like(m);r[int(565*e):int(690*e),int(1495*e):int(1740*e)]=1
m=cv2.morphologyEx(m*r,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+st[1:,4].argmax()).astype(np.uint8);m=cv2.dilate(m,np.ones((5,5),np.uint8))
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None];o=(o*(1-m)+i*m).clip(0,255).astype(np.uint8)
for nome,x in(('frente',409),('lado-esquerda',1010),('costas',1616),('lado-direita',2222)):
    L=round(1240*e);x0=round(x*e)-L//2;y0=round(105*e);t=np.full((L,L,3),i[8:40,8:40].mean((0,1)),np.uint8);meio=245 if 'lado' in nome else 345   # so a figura: as vizinhas ficam de fora
    a,b=round((x-meio)*e),round((x+meio)*e);a,b=max(a,0),min(b,W);t[:,a-x0:b-x0]=o[y0:y0+L,a:b];cv2.imwrite(f'3d/murilo-{nome}.png',cv2.resize(t,(1536,1536),interpolation=cv2.INTER_AREA if L>1536 else cv2.INTER_CUBIC))
