import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
        await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify({v:2,x:480,y:590,falou:{rainha:true},nivel:2})")
        await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300)
        async def anda(k,ms):
            a=await pg.evaluate("window.__pos()");await pg.keyboard.down(k);await pg.wait_for_timeout(ms);await pg.screenshot(path="/tmp/c.png");await pg.keyboard.up(k);z=await pg.evaluate("window.__pos()");return abs(z[0]-a[0])+abs(z[1]-a[1])
        x=await anda("ArrowDown",600);Image.open("/tmp/c.png").save("/tmp/c0.png");await pg.click("#corre");y=await anda("ArrowUp",600);Image.open("/tmp/c.png").save("/tmp/c1.png");print("andando",round(x),"correndo",round(y));assert y>x*1.3
        await pg.reload();await pg.click("#ini",timeout=40000);print("lembrou",await pg.inner_text("#corre"),"altura",await pg.evaluate("document.documentElement.scrollHeight"))
        # sorteio no campo: vai e volta fora da estrada ate aparecer luta
        await pg.evaluate("(()=>{let d=JSON.parse(localStorage['sete-sinos-2']);window.__z=1})()")
        q=await b.new_page(viewport=dict(width=375,height=667));q.on("pageerror",lambda e:ERR.append(e));await q.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,x:%d,y:%d,falou:{rainha:true},nivel:2,corre:true})"%CAMPO)
        await q.goto("http://127.0.0.1:8123/");await q.click("#ini",timeout=40000);n=0
        while await q.query_selector("#dir") and n<90:
            k="ArrowLeft" if n%2 else "ArrowRight";await q.keyboard.down(k);await q.wait_for_timeout(450);await q.keyboard.up(k);n+=1
        await q.wait_for_selector("#cmd button",timeout=20000);print("luta sorteada depois de",n,"idas; tem Fugir:",await q.locator("[data-k=fugir]").count());await b.close()
import subprocess,json
CAMPO=tuple(json.loads(subprocess.run(['node','-e',"global.ILHA=require('./site/ilha.js');Object.assign(global,require('./site/engine.js'));const M=require('./site/mapa.js');for(let y=560;y<900;y+=8)for(let x=300;x<760;x+=8){let ok=true;for(let i=-72;i<=72;i+=4)if(!M.livre(x+i,y)||M.celula(x+i,y)!==2)ok=false;if(ok){console.log(JSON.stringify([x,y]));process.exit()}}"],capture_output=True,text=True).stdout))
asyncio.run(main());W=Image.new("RGB",(750,667));[W.paste(Image.open(f"/tmp/c{i}.png"),(i*375,0)) for i in(0,1)];W.save("/tmp/m.png");print("erros",len(ERR));sys.exit(bool(ERR))
