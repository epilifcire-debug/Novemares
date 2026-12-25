import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
        await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify({v:2,x:480,y:560,nivel:3,marcas:1,evo:{}})")
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300);await pg.keyboard.down("ArrowUp");await pg.wait_for_selector("#falar:not([disabled])",timeout=20000);await pg.keyboard.up("ArrowUp");await pg.click("#falar");n=0;F=[]
        while await pg.query_selector("#vai"):
            await pg.wait_for_timeout(350);await pg.screenshot(path=f"/tmp/q{n}.png");F.append(f"/tmp/q{n}.png");n+=1;await pg.click("#vai")
        print("retrato some no fim",await pg.is_hidden("#retrato"));await pg.evaluate("(()=>{const d=JSON.parse(localStorage['sete-sinos-2']);d.marcas=1;window.__m=JSON.stringify(d)})()");m=await pg.evaluate("window.__m");await pg.close();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(e));await pg.add_init_script("localStorage['sete-sinos-2']="+__import__("json").dumps(m));await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.click("#grupob");await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/qg.png")
        await pg.click("[data-s=ravi]");await pg.wait_for_selector("#ok");await pg.wait_for_timeout(700);await pg.screenshot(path="/tmp/qe.png")
        pg2=await b.new_page(viewport=dict(width=375,height=667));pg2.on("pageerror",lambda e:ERR.append(e))
        await pg2.goto("http://127.0.0.1:8123/");await pg2.click("#treino",timeout=40000);at=False;dor=False
        for _ in range(14):
            await pg2.wait_for_selector("#cmd button, #ok",timeout=60000)
            if await pg2.query_selector("#ok"):break
            nome=await pg2.inner_text(".her.vez b")
            if nome=="Ravi" and not at:
                at=True;await pg2.click("#cmd [data-k=atacar]")
                for q in range(16):await pg2.wait_for_timeout(35);await pg2.screenshot(path=f"/tmp/r{q:02d}.png",clip=dict(x=0,y=0,width=375,height=282))
            else:await pg2.click("#cmd [data-k=defender]")
            if at:break
        await b.close()
asyncio.run(main())
f=["/tmp/q1.png","/tmp/q3.png","/tmp/q4.png","/tmp/qg.png","/tmp/qe.png"];W=Image.new("RGB",(1875,667+564))
for i,x in enumerate(f):W.paste(Image.open(x),(i*375,0))
for i,q in enumerate([1,3,4,5,6,7,8,9,11,13]):W.paste(Image.open(f"/tmp/r{q:02d}.png"),(i%5*375,667+i//5*282))
W.save("/tmp/m.png");print("erros",ERR);sys.exit(bool(ERR))
