# Moradores: fotografa o castelo e as vilas com gente andando (/tmp/gente_*.png), confere que andam e fala com a rainha.
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
ERR=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for n,(x,y) in enumerate([(480,592),(400,652),(896,784),(208,457),(838,428)]):
            pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append(str(e)))
            await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify({v:2,x:%s,y:%s,falou:{rainha:true}})"%(x,y))
            await pg.goto("http://127.0.0.1:8123/");await pg.click("#ini",timeout=40000);await pg.wait_for_timeout(300);L="GENTES.map(g=>[g.id,g.x,g.y])";a=await pg.evaluate(L);m=set()
            for k in range(60 if n==0 else 30):await pg.screenshot(path=f"/tmp/gente_{n}_{k:02d}.png",clip=dict(x=0,y=0,width=375,height=282));await pg.wait_for_timeout(200);m|={i[0] for i,j in zip(a,await pg.evaluate(L)) if abs(i[1]-j[1])+abs(i[2]-j[2])>3}
            print((x,y),"andaram",len(m),"de",len(a));assert len(m)>11
            if n==0:
                await pg.evaluate("(()=>{const[x,y]=__pos();for(const g of GENTES)if(g.id!=='rainha'&&Math.hypot(g.x-x,g.y-y)<60)g.x-=60;const r=GENTES[0];r.t=0;r.x=x+20;r.y=y-4})()");await pg.wait_for_timeout(250);assert await pg.evaluate("GENTES[0].lado")==3;await pg.click("#falar");await pg.wait_for_timeout(400);await pg.screenshot(path="/tmp/gente_fala.png")
            await pg.close()
        await b.close()
asyncio.run(main());print("erros",len(ERR),ERR);sys.exit(bool(ERR))
