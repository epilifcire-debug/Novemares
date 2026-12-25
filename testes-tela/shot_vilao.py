# Treino contra o Mordrake: parado, golpe e rosto na fila. Com o servidor em site/ na porta 8123.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(e))
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#treino",timeout=40000);await pg.wait_for_selector("#cmd button",timeout=60000);await pg.wait_for_timeout(500);await pg.screenshot(path="/tmp/v0.png")
        n=0                                                   # defende ate cair um turno do Mordrake (os turnos dele passam de 12 quadros)
        while n<12:
            await pg.click("#cmd [data-k=defender]");n=0;await pg.wait_for_timeout(400)
            while not await pg.query_selector("#cmd button") and n<60:
                n+=1;await pg.wait_for_timeout(40);await pg.screenshot(path=f"/tmp/q{n:02d}.png",clip=dict(x=0,y=0,width=375,height=282))
        await b.close();return n
n=asyncio.run(main());W=Image.new("RGB",(375*4,282*3+667))
for i in range(12):W.paste(Image.open(f"/tmp/q{1+i*(n-1)//11:02d}.png"),(i%4*375,667+i//4*282))
W.paste(Image.open("/tmp/v0.png"),(0,0));W.save("/tmp/m.png");print("quadros",n,"erros",len(ERR),ERR[:2]);sys.exit(bool(ERR))
