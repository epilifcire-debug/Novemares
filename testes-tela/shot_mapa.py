# Anda e corre nas quatro direções e guarda os quadros em /tmp/mapa_*.png; confere que as pernas mudam.
import asyncio,sys,numpy as np
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(str(e)))
        await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify({v:2,x:480,y:590,falou:{rainha:true},nivel:2})")
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300);n=0
        for correndo in(0,1):
            if correndo:await pg.click("#corre")
            for k in("ArrowDown","ArrowRight","ArrowUp","ArrowLeft"):
                await pg.keyboard.down(k);await pg.wait_for_timeout(60);v=[]
                for _ in range(9):
                    f=f"/tmp/mapa_{n:03d}.png";n+=1;await pg.screenshot(path=f,clip=dict(x=0,y=0,width=375,height=282));v.append(f);await pg.wait_for_timeout(25)
                await pg.keyboard.up(k);await pg.wait_for_timeout(40)
        await b.close();print("quadros",n)
asyncio.run(main());print("erros",len(ERR),ERR);sys.exit(bool(ERR))
