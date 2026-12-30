# Fotografa a ilha em pontos marcantes e mede o mapa: tempo de cada quadro, download e memória das imagens abertas. Uso: shot_ilha.py [porta] [prefixo]
import asyncio,sys
from playwright.async_api import async_playwright
import sem_abertura
P=sys.argv[1] if len(sys.argv)>1 else '8123';N=sys.argv[2] if len(sys.argv)>2 else 'ilha';ERR=[]
ONDE=dict(praca=(480,600),castelo=(480,566),bar=(480,765),concha=(905,775),samambaia=(208,440),cascalho=(830,430),gruta=(690,372),floresta=(150,360),praia=(1000,720),mar=(700,980))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for n,(x,y) in ONDE.items():
            c=await b.new_context(viewport=dict(width=375,height=667),device_scale_factor=3);pg=await c.new_page();pg.on("pageerror",lambda e:ERR.append(str(e)));kb=[0]
            if n=='praca':pg.on("response",lambda r:kb.__setitem__(0,kb[0]+(int(r.headers.get('content-length',0)) if '/art/' in r.url else 0)))
            await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify({v:2,comecou:true,x:%d,y:%d,falou:{rainha:true},nivel:3})"%(x,y))
            await pg.goto(f"http://127.0.0.1:{P}/");await pg.click("#ini",timeout=40000);await pg.wait_for_selector("#dir");await pg.wait_for_timeout(2500)
            await pg.locator("#tela").screenshot(path=f"/tmp/{N}_{n}.png")
            if n=='praca':
                await pg.keyboard.down("ArrowDown")
                m=await pg.evaluate("()=>{const l=[],cx=document.querySelector('#tela').getContext('2d');for(let i=0;i<120;i++){const a=performance.now();desMapa(i/60,1/60);cx.getImageData(0,0,1,1);l.push(performance.now()-a)}l.sort((a,b)=>a-b);return{meio_ms:+l[60].toFixed(1),pior_ms:+l[113].toFixed(1)}}");await pg.keyboard.up("ArrowDown");print("quadro do mapa",m,"| artes baixadas",kb[0]//1024,"KB")
            await c.close()
        await b.close()
asyncio.run(main());print("erros",len(ERR),ERR[:3]);sys.exit(bool(ERR))
