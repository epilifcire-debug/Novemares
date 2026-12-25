# Entra em cada tipo de casa pela porta, compra, aprende, aceita e entrega missão, dorme, perde uma luta e acorda na pousada. Servidor em site/ na porta 8123.
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[];C="sete-sinos-2"
P={c["id"]:c for c in json.loads(subprocess.run(['node','-e',"global.ILHA=require('./site/ilha.js');Object.assign(global,require('./site/engine.js'));console.log(JSON.stringify(require('./site/mapa.js').CASAS))"],capture_output=True,text=True).stdout)}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();F=[]
        async def nova(casa,extra={},w=375,h=667):
            q=P[casa];sv=dict(dict(v=2,comecou=True,x=q["x"],y=q["y"],nivel=4,falou={"rainha":True},ouro=500),**extra)
            pg=await (await b.new_context(viewport=dict(width=w,height=h))).new_page();pg.on("pageerror",lambda e:(print("ERRO",casa,e),ERR.append(str(e))))
            await pg.add_init_script("if(!localStorage['%s'])localStorage['%s']=JSON.stringify(%s)"%(C,C,json.dumps(sv)));await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=60000);await pg.wait_for_selector("#dir");await pg.wait_for_timeout(300);return pg
        async def foto(pg,n,cheia=False):
            await pg.wait_for_timeout(200);await pg.screenshot(path=f"/tmp/u_{n}.png",full_page=cheia);F.append(n);l=await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]");assert l[0]<=l[1],(n,l)
        L=lambda pg:pg.evaluate("JSON.parse(localStorage['%s'])"%C)
        pg=await nova("casa-pedralva-ferreiro");await foto(pg,"m_ferreiro");assert "ferreiro" in await pg.inner_text("#falar");await pg.click("#falar");await foto(pg,"ferreiro",True)
        await pg.dblclick("[data-compra=espadaf]");s=await L(pg);assert s["ouro"]==440 and s["bolsa"].count("espadaf")==1;await pg.click("[data-equipa=espadaf]");s=await L(pg);assert s["eq"]["murilo"]["arma"]=="espadaf";await foto(pg,"ferreiro2",True);await pg.click("#sair");await pg.wait_for_selector("#dir")
        pg=await nova("casa-concha-joias");await foto(pg,"m_joias");await pg.click("#falar");await pg.click("[data-compra=brinperola]");await foto(pg,"joias",True)
        pg=await nova("casa-pedralva-magia");await foto(pg,"m_magia");await pg.click("#falar");await pg.click("[data-curso=chuva]");await foto(pg,"magia",True);assert (await L(pg))["magias"]["livia"]==["chuva"]
        pg=await nova("casa-samambaia-bar",dict(missoes=dict(javali=3,slime=2)));await foto(pg,"m_bar");await pg.click("#falar");await foto(pg,"bar",True);await pg.click("[data-aceita=bando]");await pg.click("[data-entrega=javali]");s=await L(pg);assert s["ouro"]==590 and s["missoes"]=={"slime":2,"bando":0},s;await foto(pg,"bar2",True)
        pg=await nova("casa-cascalho-bar");await foto(pg,"m_bar4")
        pg=await nova("casa-cascalho-pousada",dict(hp={"murilo":5},missoes={"slime":0}));await foto(pg,"m_pousada");await pg.click("#falar")
        if await pg.query_selector("#pula"):await pg.click("#pula")
        await foto(pg,"pousada");await pg.click("#dormir");await foto(pg,"noite");await pg.wait_for_function("document.querySelector('#noite').hidden");s=await L(pg);assert s["pousada"]=="cascalho" and not s["hp"];await pg.click("#sair")
        # perde de propósito e acorda na porta; depois vence e conta a missão
        for vence in(0,1):
            await pg.evaluate("v=>{for(const z in ZONAS){ZONAS[z].chance=1;ZONAS[z].grupos=[['slime']]}INIMIGOS.slime.hp=v?1:9999;INIMIGOS.slime.atk=v?1:9999;INIMIGOS.slime.vel=v?1:99}",vence);n=0
            while await pg.query_selector("#dir") and n<120:
                k=("ArrowDown","ArrowRight","ArrowDown","ArrowLeft")[n//8%4];await pg.keyboard.down(k);await pg.wait_for_timeout(300);await pg.keyboard.up(k);n+=1
            if vence:await pg.wait_for_selector("#cmd button",timeout=30000);await pg.click("#cmd [data-k=atacar]")
            for _ in range(12):
                await pg.wait_for_selector("#cmd button, #ok",timeout=60000)
                if await pg.query_selector("#ok"):break
                await pg.click("#cmd [data-k=defender]");await pg.wait_for_timeout(900)
            await foto(pg,"venceu" if vence else "perdeu");await pg.click("#ok");s=await L(pg)
            if not vence:assert abs(s["x"]-P["casa-cascalho-pousada"]["x"])<2 and abs(s["y"]-P["casa-cascalho-pousada"]["y"])<2,(s["x"],s["y"]);x0=s["y"];await pg.keyboard.down("ArrowDown");await pg.wait_for_timeout(500);await pg.keyboard.up("ArrowDown");assert (await pg.evaluate("__pos()"))[1]>x0
            else:assert s["missoes"]["slime"]==1 and s["ouro"]==508,s
        # luta com muitos golpes na tela pequena
        pg=await nova("casa-pedralva-ferreiro",dict(evo=dict(livia=True),magias=dict(livia=["chuva","prece"],ravi=[],murilo=[]),st=dict(livia=dict(vel=12))),360,640);await pg.evaluate("()=>{INIMIGOS.slime.vel=1;HEROIS.livia.faixa.vel=[60,60];for(const z in ZONAS){ZONAS[z].chance=1;ZONAS[z].grupos=[['slime','slime']]}}");n=0
        while await pg.query_selector("#dir") and n<120:
            k=("ArrowRight","ArrowDown","ArrowRight","ArrowUp")[n//8%4];await pg.keyboard.down(k);await pg.wait_for_timeout(300);await pg.keyboard.up(k);n+=1
        
        for _ in range(6):
            await pg.wait_for_selector("#cmd button",timeout=30000)
            if "Lívia" in await pg.inner_text(".her.vez"):break
            await pg.click("#cmd [data-k=defender]");await pg.wait_for_timeout(900)
        print("altura do menu",await pg.evaluate("document.documentElement.scrollHeight"));await foto(pg,"menu",True);await pg.click("[data-g=tecnicas]");await foto(pg,"tecnicas",True);await pg.click("#volta");await pg.click("[data-g=itens]");await foto(pg,"itens",True);await pg.click("#volta");await pg.click("[data-g=magias]");await foto(pg,"magias",True);await pg.click("[data-k=jato]");await pg.click("#volta");assert await pg.query_selector("[data-k=chuva]");await pg.click("[data-k=chuva]")
        pg=await nova("casa-pedralva-magia",dict(evo=dict(livia=True)));await pg.click("#grupob");await pg.click("[data-aba=livia]");await foto(pg,"grupo",True)
        for w,h in((320,568),(844,390),(1280,720)):q=await nova("casa-concha-ferreiro",{},w,h);await q.click("#falar");await foto(q,f"f{w}")
        await b.close()
    def folha(ns,sai,k):
        I=[Image.open(f"/tmp/u_{n}.png") for n in ns];I=[i.resize((round(i.width*k),round(i.height*k))) for i in I];W=Image.new("RGB",(sum(i.width+8 for i in I),max(i.height for i in I)),"white");x=0
        for i in I:W.paste(i,(x,0));x+=i.width+8
        W.save(sai)
    m=[n for n in F if n.startswith("m_")];o=[n for n in F if n not in m];folha(m,"/tmp/m0.png",.8);folha(o[:7],"/tmp/m1.png",.75);folha(o[7:],"/tmp/m2.png",.62);print(o,"erros",len(ERR))
asyncio.run(main());sys.exit(bool(ERR))
