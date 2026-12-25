# Filma dano e morte dos 7 monstros comuns e do javali. Servidor em site/ na porta 8123, a partir da raiz.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[];N=['slime','goblin','lagarto','caramujo','caranguejo','esqueleto','arqueiro','javali']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();W=Image.new("RGB",(8*250,len(N)*190))
        for l,n in enumerate(N):
            pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append((n,str(e))));await pg.goto("http://127.0.0.1:8123/")
            await pg.evaluate("n=>{TREINO.inimigos=[n];TREINO.cena='tarde';INIMIGOS[n].vel=1;INIMIGOS[n].hp=150}",n);await pg.click("#treino",timeout=60000);k=0
            async def foto(espera):
                nonlocal k
                await pg.wait_for_timeout(espera)
                if k<8:await pg.screenshot(path="/tmp/c.png",clip=dict(x=125,y=65,width=250,height=190));W.paste(Image.open("/tmp/c.png"),(k*250,l*190));k+=1
            await pg.wait_for_selector("#cmd [data-k=atacar]",timeout=30000);await foto(300)
            for tent in range(9):
                await pg.wait_for_selector("#cmd [data-k=atacar], #ok",timeout=30000)
                if await pg.query_selector("#ok"):break
                await pg.click("#cmd [data-k=atacar]")
                if k<3:await foto(900);await foto(130)
                # espera o golpe final: a placa de vida do inimigo some
                if tent>=0 and await pg.evaluate("window.__morto?.()"):
                    for q in(850,120,120,200,350):await foto(q)
                    break
            print(n,k);await pg.close()
        W.save("/tmp/m.png");await b.close()
asyncio.run(main());print("erros",len(ERR),ERR[:3]);sys.exit(bool(ERR))
