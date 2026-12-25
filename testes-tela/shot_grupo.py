# Jogo novo: ficha sorteada, começo, grupo, troca de item, vitória com nível e prêmio; e salvo antigo. Servidor em site/ na porta 8123.
import asyncio,sys,json
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[];C="sete-sinos-2"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();F=[]
        async def nova(w=375,h=667,salvo=None):
            pg=await (await b.new_context(viewport=dict(width=w,height=h))).new_page();pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(str(e))))
            if salvo:await pg.add_init_script("if(!localStorage['%s'])localStorage['%s']=JSON.stringify(%s)"%(C,C,json.dumps(salvo)))
            await pg.goto("http://127.0.0.1:8123/");await pg.wait_for_selector("#ini",timeout=60000);return pg
        async def foto(pg,n,cheia=True):
            await pg.wait_for_timeout(250);await pg.screenshot(path=f"/tmp/u_{n}.png",full_page=cheia);F.append(n);l=await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]");assert l[0]<=l[1],(n,l)
        L=lambda pg:pg.evaluate("JSON.parse(localStorage['%s'])"%C)
        pg=await nova();await pg.click("#ini");await foto(pg,"ficha");x=await pg.inner_text(".st");await pg.click("#sorteia");assert x!=await pg.inner_text(".st");y=await pg.inner_text(".st")
        await pg.click("#comeca");await pg.wait_for_selector("#dir");st=(await L(pg))["st"];await pg.reload();await pg.click("#ini",timeout=60000);assert await pg.query_selector("#dir");assert st==(await L(pg))["st"];assert str(st["murilo"]["hp"]) in y;print("ficha mantida ao recarregar")
        velho=dict(v=2,x=480,y=590,nivel=4,xp=60,evo={"murilo":True},marcas=1,achados=["celeste","urbano"],ecos={"murilo":"celeste"},feitos={"javali":True},falou={"rainha":True},pocao=3)
        pg=await nova(salvo=velho);await pg.click("#ini");await foto(pg,"mapa");await pg.click("#grupob");await foto(pg,"grupo");await pg.click("[data-slot=ac1]");await foto(pg,"itens");await pg.click("[data-i=pingsino]");s=await L(pg);assert s["eq"]["murilo"]["ac1"]=="pingsino" and s["nv"]["ravi"]==4
        await pg.click("[data-aba=ravi]");await pg.click("[data-slot=armadura]");await foto(pg,"couro");await pg.click("[data-i=couro2]");await pg.click("[data-slot=ac2]");await foto(pg,"troca");await pg.click("[data-i=pingsino]");s=await L(pg);assert s["eq"]["ravi"]["ac2"]=="pingsino" and "ac1" not in s["eq"]["murilo"];await foto(pg,"ravi")
        await pg.click("[data-aba=livia]");await pg.click("[data-s=livia]");await pg.wait_for_selector("#ok",timeout=9000);await pg.click("#ok");await pg.wait_for_selector("#dir")
        # vitoria: inimigo com 1 de vida e muita experiencia
        await pg.evaluate("()=>{for(const z in ZONAS){ZONAS[z].chance=1;ZONAS[z].grupos=[['slime']]}INIMIGOS.slime.hp=1;INIMIGOS.slime.xp=100;Math.random=()=>.1}")
        n=0
        while await pg.query_selector("#dir") and n<90:
            k=("ArrowDown","ArrowLeft","ArrowDown","ArrowRight")[n//6%4];await pg.keyboard.down(k);await pg.wait_for_timeout(400);await pg.keyboard.up(k);n+=1
        await pg.wait_for_selector("#cmd button",timeout=20000);await pg.click("#cmd [data-k=atacar]");await pg.wait_for_selector("#ok",timeout=9000);await foto(pg,"vitoria",False);await foto(pg,"vitoria2")
        for w,h in((320,568),(844,390),(1280,720)):
            q=await nova(w,h,velho);await q.click("#ini");await q.click("#grupob");await foto(q,f"g{w}",False)
        await b.close()
    I=[Image.open(f"/tmp/u_{n}.png") for n in F];I=[i.resize((round(i.width*.75),round(i.height*.75))) for i in I];W=Image.new("RGB",(sum(i.width+8 for i in I),max(i.height for i in I)),"white");x=0
    for i in I:W.paste(i,(x,0));x+=i.width+8
    W.save("/tmp/m.png");print(F,W.size,"erros",len(ERR))
asyncio.run(main());sys.exit(bool(ERR))
