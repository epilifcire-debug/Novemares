# Ilustracao da capa do jogo (site/art/capa.webp) e logo (logo.webp), com as mesmas artes e luzes da abertura. Rodar depois de prepara.py.
import base64,io
from PIL import Image
from playwright.sync_api import sync_playwright
from grava import serve
D='''()=>{const w=1500,h=1400;q.width=w;q.height=h;
 g.filter='blur(3px)';g.drawImage(I['f-tarde'],-250,-60,1990,1492);g.filter='none';
 com(()=>{const s=g.createLinearGradient(0,0,0,h);s.addColorStop(0,'#7a4a8c');s.addColorStop(.5,'#ffc0a0');s.addColorStop(1,'#7a4a60');g.fillStyle=s;g.fillRect(0,0,w,h)},.75,'multiply');
 luz(750,640,760,'#ffb060',.75);for(let i=0;i<18;i++)com(()=>{const A=i/18*T;g.fillStyle='#ffe6b0';g.beginPath();g.moveTo(750,620);g.lineTo(750+Math.cos(A)*1500,620+Math.sin(A)*1500);g.lineTo(750+Math.cos(A+.1)*1500,620+Math.sin(A+.1)*1500);g.fill()},.09);
 luz(517,315,170,'#ffe9a8',.9);luz(517,315,420,'#ffb86a',.5);
 const m=2050,my=640+m*(1-.1835),mx=750+(.5565-.5)*m*.75;fig('mordrake-parado-v0',mx,my,m,{flip:1,cor:'#3a1230',forca:.45});olhos(mx,my,m,.95,[[.533,.1835],[.580,.1835]]);
 for(let i=0;i<9;i++)luz(rn(i)*1700-100,900+rn(i*3)*250,300,'#c8705a',.22,'source-over');
 const o={cor:'#ff8a50',forca:.06};g.shadowColor='#1a0814';g.shadowBlur=60;fig('livia-serio-v0',400,1690,1130,o);fig('ravi-serio-v0',1070,1700,1150,o);fig('murilo-serio-v0',735,1930,1330,o);g.shadowBlur=0;
 const s=g.createLinearGradient(0,1150,0,h);s.addColorStop(0,'#2a132200');s.addColorStop(1,'#2a1322ee');g.fillStyle=s;g.fillRect(0,1100,w,300);
 for(let i=0;i<70;i++){const r=2+rn(i*7)*5;luz(rn(i)*w,rn(i*3)*h,r*5,'#ffb46a',.5);com(()=>{g.fillStyle='#ffe0a8';g.beginPath();g.ellipse(rn(i)*w,rn(i*3)*h,r,r*.6,i,0,T);g.fill()},.4+rn(i*5)*.6)}
 return q.toDataURL('image/png').slice(22)}'''
L='''()=>{q.width=1500;q.height=250;g.translate(750,178);g.font='900 200px C';g.textAlign='center';g.letterSpacing='8px';g.lineJoin='round';g.strokeStyle='#2a1238';g.lineWidth=36;g.strokeText('SETE SINOS',4,0);g.strokeStyle='#fff3cf';g.lineWidth=15;g.strokeText('SETE SINOS',4,0);
 const s=g.createLinearGradient(0,-142,0,8);s.addColorStop(0,'#ffe58a');s.addColorStop(.48,'#f2a02c');s.addColorStop(.52,'#b4501c');s.addColorStop(1,'#ffce62');g.fillStyle=s;g.fillText('SETE SINOS',4,0);return q.toDataURL('image/png').slice(22)}'''
abre=lambda d:Image.open(io.BytesIO(base64.b64decode(d)))
porta=serve()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.goto(f'http://127.0.0.1:{porta}/abertura.html?grava');g.evaluate('window.pronto');i=abre(g.evaluate(D)).convert('RGB');i.save('../site/art/capa.webp',quality=84,method=6);i=abre(g.evaluate(L));i=i.crop(i.getbbox());i.resize((960,round(i.height*960/i.width)),Image.LANCZOS).save('../site/art/logo.webp',quality=92,method=6);b.close()
