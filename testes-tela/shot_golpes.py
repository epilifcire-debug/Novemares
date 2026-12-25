import asyncio
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=700));err=[]
        pg.on("pageerror",lambda e:err.append(str(e)));await pg.goto("http://127.0.0.1:8123/");await pg.click("#treino");n=0;vis=[]
        while n<8:
            await pg.wait_for_selector("#cmd button, #ok",timeout=60000)
            if await pg.query_selector("#ok"):break
            await pg.click("#cmd [data-k=defender]")
            nomes=["bronze","Punho","Labareda","Presas","Enchente","Vendaval","partida","Trov"]
            for _ in range(200):
                t=await pg.inner_text("#aviso") if await pg.is_visible("#aviso") else ""
                if n<8 and nomes[n] in t:
                    if n==0:
                        await pg.wait_for_timeout(250);await pg.screenshot(path="/tmp/h0.png")
                        await pg.wait_for_function("Object.values(atores).some(a=>a.brilho>.95)") if False else await pg.wait_for_timeout(330)
                        await pg.screenshot(path="/tmp/h1.png")
                    for q in range(14):
                        await pg.wait_for_timeout(45);await pg.screenshot(path=f"/tmp/g{n}_{q}.png",clip=dict(x=0,y=0,width=375,height=282))
                    n+=1
                if await pg.query_selector("#cmd button, #ok"):break
                await pg.wait_for_timeout(25)
        print("golpes",n,"erros",err);await b.close()
asyncio.run(main())
