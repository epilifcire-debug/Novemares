# Menu: capa nos tamanhos pedidos, ajustes, pausa no meio da luta (o tempo para), voltar do Android e motivo do bloqueio.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
U="http://127.0.0.1:8123/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();E=[]
        for w,h in((390,844),(320,568),(844,390),(1280,800)):
            pg=await b.new_page(viewport=dict(width=w,height=h),device_scale_factor=2 if w<900 else 1);pg.on("pageerror",lambda e:E.append(str(e)));pg.on("console",lambda m:E.append(m.text) if m.type=="error" else None)
            async def cabe(o):
                r=await pg.evaluate("[document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('#painel button,#menu[open] button')].filter(b=>b.offsetParent).map(b=>b.getBoundingClientRect()).filter(r=>r.height<43||r.left<0||r.right>innerWidth+1).map(r=>r.height)]");assert r[0]<=0 and len(r)==1,(o,w,h,r)
            S=lambda n:pg.screenshot(path=f"/tmp/menu_{n}_{w}.png")
            await pg.goto(U);await pg.wait_for_selector("#ini",timeout=60000);await pg.wait_for_timeout(500);await cabe('capa');await S('capa')
            y=await pg.evaluate("document.querySelector('#ini').getBoundingClientRect().bottom");assert y<=h,('Começar fora da tela',w,h,y)
            await pg.click("#ajustes");await cabe('ajustes');await S('ajustes')
            await pg.click("[data-aj=grande]");await pg.click("[data-aj=musica]");await pg.click("#mvolta");await pg.wait_for_selector("#menu",state="hidden");await cabe('texto maior')
            await pg.reload();await pg.wait_for_selector("#ini",timeout=60000);assert await pg.evaluate("AJ.grande&&!AJ.musica&&document.documentElement.classList.contains('grande')"),'ajuste não ficou salvo'
            await pg.click("#ajustes");await pg.click("[data-aj=grande]");await pg.keyboard.press("Escape")
            await pg.click("#como");await cabe('como');await S('como');await pg.click("#mvolta")
            await pg.click("#treino");await pg.wait_for_selector("#cmd button",timeout=60000);await pg.wait_for_timeout(900);await cabe('luta');y=await pg.evaluate("Math.max(...[...document.querySelectorAll('#cmd button')].map(b=>b.getBoundingClientRect().bottom))");assert y<=h,('comando cortado',w,h,y);await S('luta')
            await pg.click("#cmd [data-k=atacar]");await pg.wait_for_timeout(150);await pg.click("#pausa");await cabe('pausa');await S('pausa')
            await pg.wait_for_timeout(5000);assert not await pg.query_selector("#cmd button"),'a pausa não parou a luta'  # sem pausa, a vez seguinte chega em uns 3 s
            await pg.go_back();await pg.wait_for_selector("#menu",state="hidden");await pg.wait_for_selector("#cmd button",timeout=30000)
            await pg.click("#cmd [data-g=magias]");await pg.wait_for_selector("#volta");await S('magias');await pg.go_back();await pg.wait_for_selector("#cmd [data-k=atacar]")
            await pg.go_back();await pg.wait_for_selector("#msai");await pg.click("#msai");await S('sair');await pg.click("#mfora");await pg.wait_for_selector("#ini",timeout=60000)
            await pg.click("#ini");await pg.click("#comeca");await pg.wait_for_selector("#dir");await pg.wait_for_timeout(500);await cabe('mapa');await S('mapa');await pg.click("#pausa");await pg.click("#msai");await pg.wait_for_selector("#ini");assert "Continuar" in await pg.inner_text("#ini")
            await pg.click("#ajustes");await pg.click("#zero");await S('zerar');await pg.click("#nao");await pg.wait_for_selector("#ini");await pg.close()
        await b.close();assert not E,E;print("menu: ok nos 4 tamanhos")
asyncio.run(main())
