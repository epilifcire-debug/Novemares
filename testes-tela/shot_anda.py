# Anda nas 4 direções pelo mapa, com e sem a evolução, e confere que sai do lugar.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();F=[]
        for evo in("{}","{murilo:true}"):
            pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
            await pg.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,x:480,y:610,falou:{rainha:true},nivel:2,evo:"+evo+"})")
            await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300)
            for k in("ArrowDown","ArrowRight","ArrowUp","ArrowLeft"):
                a=await pg.evaluate("window.__pos()");await pg.keyboard.down(k)
                for q in range(4):
                    await pg.wait_for_timeout(95);n=f"/tmp/w{len(F)}.png";await pg.screenshot(path=n,clip=dict(x=0,y=0,width=375,height=282));F.append(n)
                await pg.keyboard.up(k);z=await pg.evaluate("window.__pos()");assert a!=z,k
        await b.close()
    W=Image.new("RGB",(8*230,4*230))
    for i,n in enumerate(F):W.paste(Image.open(n).crop((130,90,245,205)).resize((230,230),0),(i%8*230,i//8*230))
    W.save("/tmp/m.png")
asyncio.run(main());print("erros",len(ERR));sys.exit(bool(ERR))
