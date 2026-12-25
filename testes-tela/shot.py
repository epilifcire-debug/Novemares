# Joga o capítulo 1 inteiro no celular, andando pelo mapa com o teclado e um caminho calculado.
import asyncio,sys,json,subprocess
from playwright.async_api import async_playwright
ROTA=json.loads(subprocess.run(['node','-e','''
global.ILHA=require('./site/ilha.js');Object.assign(global,require('./site/engine.js'));const M=require('./site/mapa.js');
const lugar=id=>(M.GENTES.concat(M.MONSTROS)).find(g=>g.id===id);
function rota(a,b,r,evita){const q=[a],de={[a]:null},P=s=>s.split(',').map(Number);for(let i=0;i<q.length;i++){const[x,y]=P(q[i]);if(Math.hypot(x-b[0],y-b[1])<r){const c=[];let k=q[i];while(k){c.unshift(P(k));k=de[k]}return c}
 for(const[u,v]of[[4,0],[-4,0],[0,4],[0,-4]]){const k=(x+u)+','+(y+v);if(!(k in de)&&M.livre(x+u,y+v)&&!evita.some(m=>Math.hypot(m.x-x-u,m.y-y-v)<30)){de[k]=q[i];q.push(k)}}}throw Error('sem rota '+b)}
let p='480,592';const out=[];const feitos=[];for(const id of ['rainha','anc2','caranguejo','anc2','estal2','anc3','javali','anc3','estal3','anc4','armadura','anc4','estal4','guardagruta','dragao']){const g=lugar(id),mon=M.MONSTROS.some(m=>m.id===id);const c=rota(p,[g.x,g.y],mon?22:22,M.MONSTROS.filter(m=>m.id!==id&&!feitos.includes(m.id)));if(mon)feitos.push(id);p=c.at(-1).join(',');out.push({id,mon,g:[g.x,g.y],c:c.filter((_,i)=>i%3===0||i===c.length-1)})}console.log(JSON.stringify(out))'''],capture_output=True,text=True,check=True).stdout)
ERR=[]
async def main(w,h,ate=99,de=0,salvo=None):
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport=dict(width=w,height=h));pg.on("pageerror",lambda e:(print("ERRO",e),ERR.append(e)))
        await pg.add_init_script("""{const V=3,st=setTimeout,n=performance.now.bind(performance),r=requestAnimationFrame.bind(window);window.setTimeout=(f,t,...a)=>st(f,(t||0)/V,...a);performance.now=()=>n()*V;window.requestAnimationFrame=f=>r(t=>f(t*V))}""") # tempo 3x
        if salvo:await pg.add_init_script("if(!localStorage['sete-sinos-2'])localStorage['sete-sinos-2']=JSON.stringify("+salvo+")")
        await pg.goto("http://127.0.0.1:8123/");await pg.wait_for_selector("#ini",timeout=40000);await pg.wait_for_timeout(300)
        F=set()
        async def S(n):
            if n not in F:F.add(n);await pg.screenshot(path=f"/tmp/{w}_{n}.png")
        await S("a_titulo");print(w,"larg",await pg.evaluate("document.documentElement.scrollWidth"))
        await pg.click("#ini");await pg.wait_for_timeout(200)
        if await pg.query_selector("#comeca"):await pg.click("#comeca")
        await pg.wait_for_timeout(300);await S("b_mapa");print("alt mapa",await pg.evaluate("document.documentElement.scrollHeight"))
        lutas=[0]
        async def pos():return await pg.evaluate("(()=>{const d=JSON.parse(localStorage['sete-sinos-2']||'{}');return [d.x,d.y]})()")
        async def luta():
            lutas[0]+=1;await pg.wait_for_timeout(420);await S("c_mosaico");await pg.wait_for_timeout(700);await S("d_carga");n=0
            while True:
                
                try:await pg.wait_for_selector("#cmd button, #ok",timeout=25000)
                except Exception:
                    await pg.screenshot(path="/tmp/trava.png");print("TRAVOU",await pg.evaluate("[document.querySelector('#painel').innerText.slice(0,200),window.__pos()]"));raise SystemExit(1)
                if await pg.query_selector("#ok"):break
                n+=1
                if n==1:await S(f"e_luta{lutas[0]}")
                nome=await pg.inner_text(".her.vez b");baixo=await pg.locator(".vida i.ruim").count()
                pref={"Lívia":(["aguavida"] if baixo else [])+["coruja","mareviva","jato","chama"],"Ravi":["coruja","laminatrovao","faisca","cortevento"],"Murilo":["coruja","golpesagrado","celeste" if False else "atacar"]}[nome]+["atacar"]
                if n<4 and lutas[0]==1:pref={"Lívia":["chama"],"Ravi":["faisca"],"Murilo":["atacar"]}[nome]
                for k in pref:
                    e=await pg.query_selector(f'#cmd [data-k={k}]:not([disabled])')
                    if e:await e.click();break
                e=await pg.query_selector("#cmd [data-a]")
                if e:await e.click()
                if nome not in F:
                    for q in range(16):await pg.wait_for_timeout(55);await pg.screenshot(path=f"/tmp/an_{nome}_{q:02d}.png",clip=dict(x=0,y=0,width=375,height=282)) if w==375 else None
                    F.add(nome)
            t=(await pg.inner_text("#painel"))[:60].replace("\n"," ");await S("f_vitoria");return t
        async def solta(ks):
            for k in ks:await pg.keyboard.up(k)
        async def segue(alvo):
            await pg.evaluate("""c=>{window.__c=c;window.__i=0;clearInterval(window.__t);window.__t=setInterval(()=>{},1e9)}""",alvo)
        for et in ROTA[de:ate]:
            i=0;c=et["c"];press=set();par=0;ult=None
            while i<len(c):
                if await pg.query_selector("#cmd, #carga:not([hidden])") or not await pg.query_selector("#dir"):
                    await solta(press);press=set()
                    if et["mon"] and i>len(c)-14:break
                    t=await luta();f=await pg.evaluate('window.__fixo()')
                    if et['mon'] and f:raise SystemExit('monstro fixo cedo demais')
                    await pg.click('#ok');await pg.wait_for_selector('#dir');continue
                x,y=await pg.evaluate("window.__pos()");dx,dy=c[i][0]-x,c[i][1]-y
                if abs(dx)<7 and abs(dy)<7:i+=1;continue
                par=par+1 if ult==(round(x),round(y)) else max(0,par-3);ult=(round(x),round(y))
                if par>400:await pg.screenshot(path='/tmp/trava.png');print('PRESO em',x,y,'indo para',c[i],et['id'],await pg.evaluate('document.querySelector("#painel").innerText.slice(0,120)'));raise SystemExit(1)
                q=set()
                if dx>3:q.add("ArrowRight")
                if dx<-3:q.add("ArrowLeft")
                if dy>3:q.add("ArrowDown")
                if dy<-3:q.add("ArrowUp")
                if par%60>20:q={(('ArrowUp','ArrowDown') if abs(dx)>abs(dy) else ('ArrowLeft','ArrowRight'))[par//60%2]}   # preso na quina: tenta de lado
                for k in press-q:await pg.keyboard.up(k)
                for k in q-press:await pg.keyboard.down(k)
                press=q;await pg.wait_for_timeout(9)
            await solta(press);await S("m_"+et["id"]);print(et["id"],flush=True)
            if et["mon"]:
                while True:
                    await pg.wait_for_timeout(250)
                    if await pg.query_selector("#dir") and not await pg.query_selector("#cmd, #carga:not([hidden])"):
                        x,y=await pg.evaluate("window.__pos()");mx,my=et["g"]
                        ks=[k for k,v in(("ArrowRight",mx-x>4),("ArrowLeft",x-mx>4),("ArrowDown",my-y>4),("ArrowUp",y-my>4)) if v]
                        for k in ks:await pg.keyboard.down(k)
                        await pg.wait_for_timeout(120)
                        for k in ks:await pg.keyboard.up(k)
                        continue
                    t=await luta();rnd=await pg.evaluate("window.__fixo()");await pg.click("#ok")
                    if rnd:break
                print("  venceu",et["id"],t)
                if et["id"]=="dragao":
                    await pg.wait_for_selector("#vai")
                    for _ in range(9):
                        if await pg.query_selector("#vai"):await pg.click("#vai");await pg.wait_for_timeout(1100);await S("x_mordrake") if _==1 else None
                    print((await pg.inner_text("#painel"))[:60].replace("\n"," "));break
                await pg.wait_for_selector("#grupob");await pg.click("#grupob");await S("g_grupo")
                for h in("murilo","livia","ravi"):
                    await pg.click(f"[data-aba={h}]")
                    if await pg.query_selector("[data-s]"):break
                if await pg.query_selector("[data-s]"):await pg.click("[data-s]");await pg.wait_for_selector("#ok");await pg.wait_for_timeout(500);await S("h_evolui");await pg.click("#ok")
                else:await pg.click("#volta2")
                await pg.wait_for_selector("#dir")
            else:
                await pg.click("#falar");await pg.wait_for_selector("#vai");await S("k_fala");await pg.click("#pula");await pg.wait_for_selector("#dir")
        print(w,"lutas",lutas[0]);await b.close()
if len(sys.argv)>1: # python3 shot.py <etapa>: começa antes dela, com as vilas feitas
    n=int(sys.argv[1]);x,y=ROTA[n-1]["c"][-1]
    asyncio.run(main(375,667,99,n,"{v:2,x:%d,y:%d,nivel:4,xp:0,evo:{murilo:true,livia:true,ravi:true},marcas:0,achados:['celeste'],ecos:{murilo:'celeste'},feitos:{caranguejo:true,javali:true,armadura:true},falou:{rainha:true},pocao:3}"%(x,y)))
else:asyncio.run(main(375,667))
sys.exit(bool(ERR))
