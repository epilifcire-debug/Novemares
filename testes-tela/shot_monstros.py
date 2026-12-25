# Uma luta com cada grupo de monstros: foto parado e no golpe, e o rosto na fila. Servidor em site/ na porta 8123, a partir da raiz.
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
import sem_abertura
from PIL import Image
ERR=[];T=[('tarde',['slime','slime']),('tarde',['slime','goblin']),('floresta',['lagarto','lagarto']),('floresta',['javali','goblin']),('praia',['caranguejo','caramujo']),('serra',['esqueleto','arqueiro']),('floresta',['javalirei']),('praia',['caranguejorei']),('serra',['armadurarei']),('gruta',['dragao'])]
x,y=json.loads(subprocess.run(['node','-e',"global.ILHA=require('./site/ilha.js');Object.assign(global,require('./site/engine.js'));const M=require('./site/mapa.js');for(let y=560;y<900;y+=8)for(let x=300;x<760;x+=8){let ok=true;for(let i=-72;i<=72;i+=4)if(!M.livre(x+i,y)||M.celula(x+i,y)!==2)ok=false;if(ok){console.log(JSON.stringify([x,y]));process.exit()}}"],capture_output=True,text=True).stdout)
async def um(b,i,cena,g):
    pg=await b.new_page(viewport=dict(width=375,height=667));pg.on("pageerror",lambda e:ERR.append((g,str(e))))
    await pg.add_init_script("localStorage['sete-sinos-2']=JSON.stringify({v:2,x:%d,y:%d,falou:{rainha:true},nivel:9,corre:true})"%(x,y))
    await pg.goto("http://127.0.0.1:8123/");await pg.evaluate("a=>{for(const z in ZONAS){ZONAS[z].chance=1;ZONAS[z].cena=a[0];ZONAS[z].grupos=[a[1]]}}",[cena,g]);await pg.click("#ini",timeout=60000)
    n=0
    while await pg.query_selector("#dir") and n<60:
        k="ArrowLeft" if n%2 else "ArrowRight";await pg.keyboard.down(k);await pg.wait_for_timeout(450);await pg.keyboard.up(k);n+=1
    clip=dict(x=0,y=0,width=375,height=282);await pg.wait_for_selector("#cmd button",timeout=30000);await pg.wait_for_timeout(500);await pg.screenshot(path=f"/tmp/k{i}_0.png",clip=clip)
    achou=0
    for _ in range(9):
        await pg.wait_for_selector("#cmd button, #ok",timeout=30000)
        if achou or await pg.query_selector("#ok"):break
        await pg.click("#cmd [data-k=defender]");await pg.wait_for_timeout(300)
        for q in range(70):
            if await pg.query_selector("#cmd button, #ok"):break
            await pg.screenshot(path="/tmp/t%d.png"%i,clip=clip);nome=await pg.inner_text("#aviso") if await pg.is_visible("#aviso") else ""
            if nome and nome!="Defender":
                achou+=1
                if achou==9:Image.open("/tmp/t%d.png"%i).save(f"/tmp/k{i}_1.png")
            await pg.wait_for_timeout(30)
    print(g,"golpe filmado",achou);await pg.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for i,(c,g) in enumerate(T):await um(b,i,c,g)
        await b.close()
asyncio.run(main());W=Image.new("RGB",(375*4,282*5))
for i in range(len(T)):
    for j in(0,1):
        try:W.paste(Image.open(f"/tmp/k{i}_{j}.png"),((i%2*2+j)*375,i//2*282))
        except FileNotFoundError:pass
W.save("/tmp/m.png");print("erros",len(ERR),ERR[:3]);sys.exit(bool(ERR))
