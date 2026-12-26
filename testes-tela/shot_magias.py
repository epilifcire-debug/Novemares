# Fotografa as magias quadro a quadro (/tmp/mg_<tipo>_*.png), contra o chefe do treino e em dois alvos, e confere que os sons ficam prontos.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(str(e)))
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#treino",timeout=40000);await pg.wait_for_selector("#cmd button",timeout=40000);await pg.wait_for_timeout(1600)
        assert await pg.evaluate("SONS.nomes.every(k=>__sons().includes(k))"),"sons"
        for k in("fogo","raio","vento","agua","luz","terra","cura"):
            for i in range(26):
                await pg.evaluate("([k,t])=>__magia(k,t)",[k,i*.07])
                await pg.screenshot(path=f"/tmp/mg_{k}_{i:02d}.png",clip=dict(x=0,y=0,width=375,height=282))
        await b.close()
asyncio.run(main());print("erros",len(ERR),ERR);sys.exit(bool(ERR))
