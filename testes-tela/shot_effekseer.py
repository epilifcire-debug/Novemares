# Effekseer dentro do jogo: fotografa agua, cura e escudo quebrado (/tmp/efk.png), luta de verdade ate a agua sair e confere a volta para a magia por codigo.
import asyncio,sys
from playwright.async_api import async_playwright
from PIL import Image
import sem_abertura
ERR=[];U="http://127.0.0.1:8123/";GL=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]
async def treino(b,**k):
    c=await b.new_context(viewport=dict(width=375,height=667),**k);pg=await c.new_page();pg.on("pageerror",lambda e:ERR.append(str(e)));return c,pg
async def entra(pg):
    await pg.goto(U);await pg.click("#treino",timeout=40000);await pg.wait_for_selector("#cmd button",timeout=40000);await pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=GL);c,pg=await treino(b);await entra(pg);await pg.wait_for_function("__efk('agua')",timeout=40000);await pg.evaluate("EFEITO.minimo=0")
        T=[.3,.5,.62,.75,.95,1.2,1.5,1.75];W=Image.new("RGB",(280*len(T),210*3))
        for j,k in enumerate(("agua","cura")):
            for i,t in enumerate(T):
                await pg.evaluate("([k,t])=>__efeito(k,t)",[k,t]);await pg.screenshot(path="/tmp/q.png",clip=dict(x=0,y=0,width=375,height=281));W.paste(Image.open("/tmp/q.png").resize((280,210)),(i*280,j*210))
        for i,t in enumerate([.2,.42,.54,.62,.8,1.05,1.32,1.55]):
            await pg.evaluate("t=>__magia('agua',t,true)",t);await pg.screenshot(path="/tmp/q.png",clip=dict(x=0,y=0,width=375,height=281));W.paste(Image.open("/tmp/q.png").resize((280,210)),(i*280,420))
        W.save("/tmp/efk.png");await c.close()
        # luta de verdade: o Effekseer toca pelo menos uma vez e o turno volta
        c,pg=await treino(b);await entra(pg);await pg.wait_for_function("__efk('agua')",timeout=40000)
        await pg.evaluate("EFEITO.minimo=0;window.N={};{const t=EFEITO.toca;EFEITO.toca=(k,...a)=>{N[k]=(N[k]||0)+1;t(k,...a)};void 0}")
        for _ in range(14):
            await pg.wait_for_selector("#cmd [data-g=magias], #ok",timeout=40000)
            if await pg.query_selector("#ok"):break
            g=await pg.query_selector("#cmd [data-g=magias]:not([disabled])");e=None
            if g:
                await g.click()
                for k in("mareviva","aguavida","jato"):
                    e=await pg.query_selector(f"#cmd [data-k={k}]:not([disabled])")
                    if e:break
                if e:await e.click()
                else:await pg.click("#volta")
            if not e:await pg.click("#cmd [data-k=atacar]")
            a=await pg.query_selector("#cmd [data-a]")
            if a:await a.click()
            await pg.wait_for_timeout(400)
        print("tocou",await pg.evaluate("N"));assert await pg.evaluate("N.agua>0"),"agua nao saiu no Effekseer";await c.close()
        # aparelho lento: desliga depois do primeiro efeito
        c,pg=await treino(b);await entra(pg);await pg.wait_for_function("__efk('agua')",timeout=40000);await pg.evaluate("EFEITO.minimo=9999;for(let i=0;i<3;i++)__efeito('agua',2.4);void 0");assert not await pg.evaluate("__efk('agua')"),"nao desligou";await c.close()
        # arquivo faltando: o jogo segue com a magia por codigo
        c,pg=await treino(b);await c.route("**/effekseer.wasm*",lambda r:r.abort());await entra(pg);assert not await pg.evaluate("__efk('agua')");await c.close();await b.close()
asyncio.run(main());print("erros",ERR);sys.exit(bool(ERR))
