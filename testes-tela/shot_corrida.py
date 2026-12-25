# Murilo correndo nas 4 direcoes, cavaleiro e paladino. Com o servidor em site/ na porta 8123.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    W=Image.new("RGB",(4*240,2*240))
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for e in(0,1):
            pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda x:ERR.append(x))
            await pg.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,x:480,y:590,falou:{rainha:true},nivel:8,corre:true,evo:{murilo:%d}})"%e)
            await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300)
            for i,k in enumerate(["ArrowDown","ArrowRight","ArrowUp","ArrowLeft"]):
                await pg.keyboard.down(k);await pg.wait_for_timeout(330);await pg.screenshot(path="/tmp/c.png");await pg.keyboard.up(k)
                W.paste(Image.open("/tmp/c.png").crop((127,80,247,200)).resize((240,240),0),(i*240,e*240))
        await b.close()
    W.save("/tmp/m.png")
asyncio.run(main());print("erros",len(ERR),ERR[:2]);sys.exit(bool(ERR))
