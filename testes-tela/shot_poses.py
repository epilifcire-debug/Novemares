# No treino, cada herói ataca, solta magia e defende; guarda um quadro de cada pose.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[];MAG={"Murilo":"muralha","Lívia":"jato","Ravi":"faisca"}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#treino",timeout=40000);feito={}
        for _ in range(30):
            await pg.wait_for_selector("#cmd button, #ok",timeout=60000)
            if await pg.query_selector("#ok"):break
            nome=await pg.inner_text(".her.vez b");n=feito.get(nome,0);k=["atacar",MAG[nome],"defender"][min(n,2)];feito[nome]=n+1
            for g in("magias","tecnicas"):                              # magia e técnica ficam dentro dos menus
                if not await pg.query_selector(f"#cmd [data-k={k}]"):
                    if await pg.query_selector("#volta"):await pg.click("#volta")
                    if await pg.query_selector(f"#cmd [data-g={g}]:not([disabled])"):await pg.click(f"#cmd [data-g={g}]")
            await pg.click(f"#cmd [data-k={k}]")
            if n<2:
                for q in range(18):await pg.wait_for_timeout(28);await pg.screenshot(path=f"/tmp/p_{nome}_{k}_{q:02d}.png",clip=dict(x=0,y=0,width=375,height=282))
            elif n==2:
                for q in range(30):
                    await pg.wait_for_timeout(60);await pg.screenshot(path=f"/tmp/d_{nome}_{q:02d}.png",clip=dict(x=0,y=0,width=375,height=282))
            if len(feito)==3 and min(feito.values())>=3:break
        print(feito);await b.close()
asyncio.run(main());print("erros",len(ERR));sys.exit(bool(ERR))
