# Abertura (assistir, pular, vídeo com defeito), sem internet, aviso de versão nova, 404 e tela de erro.
import asyncio,sys,shutil,tempfile,subprocess,os,time
from playwright.async_api import async_playwright
ERR=[];d=tempfile.mkdtemp()+'/s';shutil.copytree('site',d)
srv=subprocess.Popen([sys.executable,'-m','http.server','8124','--directory',d],stderr=subprocess.DEVNULL);time.sleep(1);U='http://127.0.0.1:8124/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        c=await b.new_context(viewport=dict(width=375,height=667));pg=await c.new_page();pg.on('pageerror',lambda e:ERR.append(str(e)))
        await pg.goto(U);await pg.wait_for_selector('#ver',timeout=40000);await pg.screenshot(path='/tmp/p0.png')
        await pg.click('#ver');await pg.wait_for_function("document.querySelector('#filme video')?.currentTime>1.5",timeout=20000);await pg.screenshot(path='/tmp/p1.png')
        await pg.click('#filme button');await pg.wait_for_selector('#ini');assert await pg.is_hidden('#filme') and not await pg.query_selector('video');await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/p2.png')
        await pg.click('#rever');await pg.wait_for_function("document.querySelector('#filme video')?.duration>30");await pg.evaluate("document.querySelector('#filme video').playbackRate=12");await pg.wait_for_selector('#filme',state='hidden',timeout=30000);print('termina sozinha ok')
        await pg.evaluate("navigator.serviceWorker.ready");await pg.reload();await pg.wait_for_selector('#ini',timeout=40000);print('não repete a abertura ok')
        await c.set_offline(True);await pg.reload();await pg.click('#ini',timeout=40000);await pg.click('#comeca');await pg.wait_for_selector('#dir');print('joga sem internet ok');await c.set_offline(False)
        # versão nova
        for f in('index.html','sw.js'):
            t=open(f'{d}/{f}').read().replace('0.16.0','9.9.9');open(f'{d}/{f}','w').write(t)
        await pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())");await pg.wait_for_selector('#nova:not([hidden])',timeout=30000);await pg.screenshot(path='/tmp/p3.png')
        await pg.click('#nova-sim');await pg.wait_for_function("document.body.innerText.includes('v9.9.9')",timeout=40000);assert 'Continuar' in await pg.inner_text('#ini');assert await pg.evaluate("caches.keys().then(k=>k.join())")=='sete-sinos-9.9.9';print('atualiza e mantém o progresso ok')
        await pg.wait_for_timeout(2500);assert await pg.is_hidden('#nova')
        # vídeo com defeito não prende ninguém
        await c.route('**/abertura.mp4*',lambda r:r.abort());await pg.click('#rever');await pg.wait_for_selector('#filme',state='hidden',timeout=5000);await pg.wait_for_selector('#ini')
        g=await c.new_page();await g.goto(U+'404.html');await g.screenshot(path='/tmp/p4.png');await g.close()
        n=len(ERR);await pg.evaluate("setTimeout(()=>Promise.reject(new Error('teste')),0)");await pg.wait_for_selector('#re');await pg.screenshot(path='/tmp/p5.png');del ERR[n:]
        await b.close()
try:asyncio.run(main())
finally:srv.kill()
from PIL import Image
W=Image.new('RGB',(375*6,667))
for i in range(6):W.paste(Image.open(f'/tmp/p{i}.png'),(i*375,0))
W.save('/tmp/m.png');print('erros',ERR);sys.exit(bool(ERR))
