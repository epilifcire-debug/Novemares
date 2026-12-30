# Mapa-múndi: anda em pontos e direções diferentes e confere, na imagem, que a seta branca está onde o herói está. Servidor em site/ na porta 8123.
import asyncio,io,numpy as np
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();E=[]
        for i,(x,y,k) in enumerate(((480,600,'ArrowDown'),(905,775,'ArrowRight'),(208,440,'ArrowUp'),(830,430,'ArrowLeft'))):
            c=await b.new_context(viewport=dict(width=375,height=667),device_scale_factor=3);pg=await c.new_page();pg.on("pageerror",lambda e:E.append(str(e)))
            await pg.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,comecou:true,x:%d,y:%d,falou:{rainha:true},nivel:3})"%(x,y));await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_selector("#dir")
            a=await pg.evaluate("__pos()");await pg.evaluate("for(const z in ZONAS)ZONAS[z].chance=0");await pg.keyboard.down(k);await pg.wait_for_timeout(700);await pg.keyboard.up(k);await pg.wait_for_timeout(200)
            d=await pg.evaluate("__pos()");X,Y,l=await pg.evaluate("__mundi()");assert abs(d[0]-a[0])+abs(d[1]-a[1])>8,(a,d);assert l=={'ArrowDown':0,'ArrowRight':1,'ArrowUp':2,'ArrowLeft':3}[k]
            m=np.array(Image.open(io.BytesIO(bytes(await pg.evaluate("()=>new Promise(r=>document.querySelector('#tela').toBlob(async b=>r([...new Uint8Array(await b.arrayBuffer())])))")))).convert('RGB')).astype(int)
            r=m[round(Y*3)-10:round(Y*3)+11,round(X*3)-10:round(X*3)+11];n=(r.min(2)>248).sum();yy,xx=np.nonzero(r.min(2)>248);print(k,'andou',[round(v)for v in a],[round(v)for v in d],'seta em',round(X),round(Y),'brancos',n);assert n>40 and abs(xx.mean()-10)<3.5 and abs(yy.mean()-10)<3.5
            await pg.screenshot(path=f"/tmp/mun{i}.png");await c.close()
        await b.close();assert not E,E;print('mapa-múndi ok')
asyncio.run(main())
