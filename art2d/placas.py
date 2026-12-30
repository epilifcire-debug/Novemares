# Placas das casas: cama, espada, armadura, anel, caneca, estrela. Cada uma 18x20 na tela, desenhada em malha de 36x40 e gravada em 72x80, com borda lisa.
from PIL import Image,ImageDraw
W,H,K,S=36,40,16,2;C='#2a1712'
class Pincel:                                             # mesmas medidas da malha, desenhadas 16 vezes maiores
    def __init__(s,i):s.d=ImageDraw.Draw(i)
    def e(s,p):p=[v for q in p for v in q]if isinstance(p[0],(tuple,list))else p;return[(v+.5)*K for v in p]
    def polygon(s,p,fill,outline=None):
        q=s.e(p);q=list(zip(q[::2],q[1::2]));s.d.polygon(q,fill=fill)
        if outline:s.d.line(q+q[:2],fill=outline,width=round(K*.9),joint='curve')
    def line(s,p,fill,width=1):s.d.line(s.e(p),fill=fill,width=round(K*width*.8))
    def caixa(s,p):a=s.e(p);return[a[0]-K/2,a[1]-K/2,a[2]+K/2,a[3]+K/2]
    def rectangle(s,p,fill=None,outline=None,width=1):s.d.rounded_rectangle(s.caixa(p),K*1.2,fill=fill,outline=outline,width=round(K*width*.8))
    def ellipse(s,p,fill=None,outline=None):s.d.ellipse(s.caixa(p),fill=fill,outline=outline,width=round(K*.8))
    def pieslice(s,p,a,b,fill,outline):s.d.ellipse(s.caixa(p),fill=fill,outline=outline,width=round(K*.8))
    def arc(s,p,a,b,fill):s.d.arc(s.caixa(p),a,b,fill=fill,width=round(K*.8))
    def point(s,p,fill):x,y=p;s.d.ellipse([(x-.6)*K,(y-.6)*K,(x+1.6)*K,(y+1.6)*K],fill=fill)
def placa(f):
    i=Image.new('RGBA',(W*K,H*K));d=Pincel(i)
    for x in(8,26):d.rectangle([x,0,x+1,7],fill='#e8d6a8',outline=None);d.rectangle([x-1,0,x-1,6],fill=C);d.rectangle([x+2,0,x+2,6],fill=C)
    d.rectangle([1,6,34,38],fill=C);d.rectangle([2,7,33,37],fill='#7a4a2c');d.rectangle([4,9,31,35],fill='#b27a48')
    for y in(17,26):d.line([4,y,31,y],fill='#94603a')
    d.line([4,9,31,9],fill='#d09a62');d.line([4,9,4,35],fill='#d09a62')
    for x,y in((3,8),(32,8),(3,36),(32,36)):d.point([x,y],fill='#ffd86b')
    f(d);return i.resize((W*S,H*S),Image.LANCZOS)
def P(d,c,*p):d.polygon(p,fill=c,outline=C)
def cama(d):
    P(d,'#f3e2ba',(7,17),(10,17),(10,31),(7,31));P(d,'#5b8fe0',(10,23),(29,23),(29,29),(10,29));P(d,'#fff6e3',(10,19),(16,19),(16,24),(10,24));P(d,'#f3e2ba',(27,21),(30,21),(30,31),(27,31))
    d.pieslice([20,10,28,18],0,360,fill='#ffe45c',outline=C);d.ellipse([23,10,29,16],fill='#b27a48')
def espada(d):
    P(d,'#e4ecf6',(25,11),(28,11),(28,14),(16,27),(12,23));d.line([26,13,15,24],fill='#fff');P(d,'#f0b03e',(9,20),(12,18),(20,27),(17,30));P(d,'#5a2c1c',(11,25),(14,28),(10,33),(7,30))
def armadura(d):
    P(d,'#b9c6da',(7,13),(13,11),(15,14),(20,14),(22,11),(28,13),(29,20),(25,21),(25,32),(18,34),(10,32),(10,21),(6,20));d.line([18,16,18,32],fill='#7d8aa4');d.line([11,25,24,25],fill='#7d8aa4');P(d,'#f0b03e',(15,18),(20,18),(18,23),(17,23));d.line([9,14,12,13],fill='#fff')
def anel(d):
    d.ellipse([9,17,26,34],fill='#f0b03e',outline=C);d.ellipse([12,20,23,31],fill='#b27a48',outline=C);d.arc([10,18,25,33],150,250,fill='#fff0a8');P(d,'#ff5a7c',(13,14),(15,10),(20,10),(22,14),(17,20));d.line([15,12,17,12],fill='#fff')
def caneca(d):
    d.rectangle([22,18,29,28],outline=C,width=1);d.rectangle([23,19,28,27],outline='#d9c7a0',width=2);P(d,'#f0a53e',(9,16),(23,16),(22,33),(10,33));d.line([13,20,13,31],fill='#ffcf6e');d.line([18,20,18,31],fill='#c97a22')
    for x,y,r in((11,14,4),(16,12,5),(21,14,4)):d.ellipse([x-r,y-r+1,x+r,y+r-1],fill='#fff6e3',outline=C)
    d.rectangle([10,13,22,16],fill='#fff6e3')
def estrela(d):
    import math
    d.line([9,33,19,22],fill=C,width=5);d.line([9,33,19,22],fill='#6b3f8e',width=3)
    P(d,'#7fe0ff',*[(20+(10.5 if k%2==0 else 4.3)*math.sin(k*math.pi/5),18-(10.5 if k%2==0 else 4.3)*math.cos(k*math.pi/5)) for k in range(10)]);d.ellipse([18,15,21,18],fill='#fff')
f=Image.new('RGBA',(W*S*6,H*S))
for n,q in enumerate((cama,espada,armadura,anel,caneca,estrela)):f.paste(placa(q),(n*W*S,0))
f.save('../site/art/placas.webp',quality=92,method=6)
