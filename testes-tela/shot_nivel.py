# Cores de nível: grupo nível 3 (vermelho), 5 (amarelo), 8 (branco), 12 (verde) contra esqueleto; vitória com bônus e mural do bar. Servidor em site/ na porta 8123.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();W=Image.new("RGB",(375*5,667*2))
        for c,n in enumerate((3,5,8,12)):
            pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(str(e)))
            await pg.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,comecou:true,x:480,y:640,falou:{rainha:true},nivel:%d,corre:true})"%n)
            await pg.goto("http://127.0.0.1:8123/");await pg.evaluate("()=>{for(const z in ZONAS){ZONAS[z].chance=1;ZONAS[z].cena='serra';ZONAS[z].grupos=[['esqueleto']]}INIMIGOS.esqueleto.hp=20;INIMIGOS.esqueleto.vel=1}");await pg.click("#ini",timeout=60000);k=0
            while await pg.query_selector("#dir") and k<120:
                t=("ArrowDown","ArrowLeft","ArrowDown","ArrowRight")[k//8%4];await pg.keyboard.down(t);await pg.wait_for_timeout(300);await pg.keyboard.up(t);k+=1
            await pg.wait_for_selector("#cmd [data-k=atacar]",timeout=30000);await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/c.png");W.paste(Image.open("/tmp/c.png"),(c*375,0));await pg.click("#cmd [data-k=atacar]")
            for _ in range(5):
                await pg.wait_for_selector("#ok, #cmd [data-k=atacar]",timeout=20000)
                if await pg.query_selector("#ok"):break
                await pg.click("#cmd [data-k=atacar]")
            await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/c.png");W.paste(Image.open("/tmp/c.png"),(c*375,667));await pg.close()
        await b.close();W.save("/tmp/m.png")
asyncio.run(main());print("erros",len(ERR),ERR[:2]);sys.exit(bool(ERR))
