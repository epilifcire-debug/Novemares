# grava.py folha 0.5,1,2   -> folha.jpg para conferir | grava.py video -> mudo.mp4 (2 navegadores, um por nucleo)
import sys,subprocess,base64,functools,threading,http.server,multiprocessing as mp
from playwright.sync_api import sync_playwright
def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
def quadros(ts,ff):
    porta=serve()
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.goto(f'http://127.0.0.1:{porta}/abertura.html?grava');g.evaluate('window.pronto')
        for t in ts:
            ff.stdin.write(base64.b64decode(g.evaluate("t=>{seek(t);return q.toDataURL('image/jpeg',.92).slice(23)}",t)));assert not e,e
        b.close()
    ff.stdin.close();assert ff.wait()==0
IN='ffmpeg -y -v error -f image2pipe -c:v mjpeg -framerate 30 -i - '
def parte(k,a,b):quadros([i/30 for i in range(a,b)],subprocess.Popen((IN+f'-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 19 -g 60 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 parte{k}.mp4').split(),stdin=subprocess.PIPE))
if __name__=='__main__':
    if sys.argv[1]=='folha':
        ts=[float(x) for x in sys.argv[2].split(',')];L=sys.argv[3] if len(sys.argv)>3 else '640';quadros(ts,subprocess.Popen((IN+f'-vf scale={L}:-2,tile={min(3,1920//int(L))}x{-(-len(ts)//min(3,1920//int(L)))}:padding=6 -frames:v 1 -update 1 folha.jpg').split(),stdin=subprocess.PIPE))
    else:
        P=[mp.Process(target=parte,args=x) for x in((0,0,528),(1,528,1080))];[p.start() for p in P];[p.join() for p in P];assert all(p.exitcode==0 for p in P)
        open('lista.txt','w').write("file 'parte0.mp4'\nfile 'parte1.mp4'\n");subprocess.run('ffmpeg -y -v error -f concat -i lista.txt -c copy mudo.mp4'.split(),check=True)
