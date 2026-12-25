# Começa com as três vilas feitas, ao lado da gruta, e joga dragão, Mordrake e fim. Também confere celular deitado, computador e toque no direcional.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
ERR=[]
SV="""{v:2,x:700,y:366,nivel:12,xp:0,evo:{murilo:true,livia:true,ravi:true},marcas:0,achados:['celeste','isaura','urbano','baltazar'],ecos:{murilo:'baltazar',livia:'celeste',ravi:'isaura'},feitos:{caranguejo:true,javali:true,armadura:true},falou:{rainha:true},pocao:3}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport=dict(width=375,height=667),has_touch=True);pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
        await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify("+SV+")")
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);S=lambda n:pg.screenshot(path=f"/tmp/z_{n}.png")
        await pg.wait_for_timeout(300);await S("gruta");d=await pg.locator("#dir").bounding_box();cx,cy=d["x"]+75,d["y"]+75
        a=await pg.evaluate("window.__pos()");await pg.mouse.move(cx,cy);await pg.mouse.down();await pg.mouse.move(cx-8,cy-60);n=0
        while await pg.query_selector("#dir") and n<120:
            await pg.wait_for_timeout(80);n+=1
        await pg.mouse.up();print("andou pelo toque",a,await pg.evaluate("window.__pos()"));m=0
        await pg.wait_for_timeout(250);await S("mosaico");await pg.wait_for_timeout(700);await S("carga");t=0
        while True:
            await pg.wait_for_selector("#cmd button, #ok",timeout=60000)
            if await pg.query_selector("#ok"):break
            t+=1
            if t==2:await S("dragao")
            nome=await pg.inner_text(".her.vez b");baixo=await pg.locator(".vida i.ruim").count();brasa="brasa" in (await pg.inner_text("#aviso") if await pg.is_visible("#aviso") else "")
            for k in (["aguavida"] if baixo and nome=="Lívia" else [])+["coruja"]+{"Lívia":["mareviva","jato"],"Ravi":["cortevento","defender"],"Murilo":["golpesagrado","defender"]}[nome]+["atacar"]:
                for g in ("magias","tecnicas"):
                    if not await pg.query_selector(f'#cmd [data-k={k}]') and await pg.query_selector(f'#cmd [data-g={g}]:not([disabled])'):
                        await pg.click(f'#cmd [data-g={g}]')
                        if not await pg.query_selector(f'#cmd [data-k={k}]'):await pg.click("#volta")
                e=await pg.query_selector(f'#cmd [data-k={k}]:not([disabled])')
                if not e and await pg.query_selector("#volta"):await pg.click("#volta")
                if e:await e.click();break
            e=await pg.query_selector("#cmd [data-a]")
            if e:await e.click()
            if k=="golpesagrado" and m<1:
                m=1
                for q in range(12):await pg.wait_for_timeout(70);await S(f"golpe{q:02d}")
        r=(await pg.inner_text("#painel"))[:40].replace("\n"," ");print("dragão:",r,"turnos do grupo",t);await pg.click("#ok")
        assert "Vit" in r,"o grupo precisa vencer para conferir o final"
        if True:
            await pg.wait_for_selector("#vai")
            await pg.click("#vai");await pg.click("#vai");await pg.wait_for_selector("#vai");await pg.wait_for_timeout(900);await S("mordrake")
            for _ in range(4):await pg.click("#vai")
            await pg.wait_for_selector("#ok");await S("fim");await pg.click("#ok");await pg.wait_for_selector("#dir");print("voltou à ilha",await pg.evaluate("window.__pos()"))
            await pg.reload();await pg.click("#ini",timeout=40000);print("salvo",await pg.evaluate("window.__pos()"),(await pg.inner_text(".obj")))
        for w,h in((844,390),(1280,720)):
            q=await b.new_page(viewport=dict(width=w,height=h));q.on("pageerror",lambda e:ERR.append(e));await q.goto("http://127.0.0.1:8123/");await q.click("#ini",timeout=40000);await q.click("#comeca");await q.wait_for_timeout(300);await q.screenshot(path=f"/tmp/z_{w}.png")
            d=await q.locator("#dir").bounding_box();print(w,"direcional visível",d["y"]+d["height"]<=h,"largura",await q.evaluate("document.documentElement.scrollWidth"))
        await b.close()
asyncio.run(main());sys.exit(bool(ERR))
