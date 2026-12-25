# Trilha original da abertura, toda sintetizada aqui (150 bpm). Gera trilha.wav
import numpy as np,wave
SR=48000;DUR=36.0;N=int(SR*DUR);rng=np.random.default_rng(7);B=.4
L={k:np.zeros((N,2)) for k in('seco','reverb')}
hz=lambda m:440*2**((m-69)/12)
def poe(x,t,g=1,pan=0,rev=.25):
    i=int(t*SR)
    if i>=N:return
    x=x[:N-i];y=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.3;L['seco'][i:i+len(x)]+=y;L['reverb'][i:i+len(x)]+=y*rev
tt=lambda d:np.arange(int(d*SR))/SR
def env(d,a,r):
    t=tt(d);return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/r))
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR)
    if hi:X*=1/(1+(f/hi)**4)
    if lo:X*=1-1/(1+(f/lo)**4)
    return np.fft.irfft(X,len(x))
def serra(f,d,brilho=5000,vib=0,ph=0):
    t=tt(d);p=2*np.pi*f*t+ph+(vib*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.25))*f/200;y=np.zeros_like(t)
    for h in range(1,min(40,int(16000/f))+1):y+=np.sin(h*p)/h/(1+(h*f/brilho)**2)
    return y*.6
def cordas(ms,t,d,g=.1,a=.05,br=4200):                    # naipe: tres serras desafinadas por nota
    for j,m in enumerate(np.atleast_1d(ms)):
        for k,c in enumerate((-.09,0,.1)):poe(serra(hz(m+c),d+.15,br,.5,rng.random()*6)*env(d+.15,a,.15),t,g*.5,(k-1)*.7,.4)
def metal(ms,t,d,g=.16):                                  # trompas
    for m in np.atleast_1d(ms):
        x=serra(hz(m),d+.1,2600,.5);x2=serra(hz(m+.05),d+.1,1300,.4);e=env(d+.1,.03,.1);poe(np.tanh(1.6*(x*.6+x2*.5))*e,t,g,-.15,.4)
def solo(m,t,d,g=.17):                                    # melodia: guitarra + violino uma oitava acima
    x=np.tanh(4*serra(hz(m),d+.06,3600,1.1))*env(d+.06,.008,.06);poe(filt(x,200,5200),t,g,.1,.35)
    poe(serra(hz(m+12),d+.1,6000,1.3)*env(d+.1,.03,.1),t,g*.45,-.35,.5)
def guitarra(m,t,d,g=.13):
    x=sum(serra(hz(m+k),d,5000,0,k) for k in(0,7,12));x=filt(np.tanh(6*x),90,4200)*env(d,.004,.03)
    poe(x,t,g,-.75,.08);poe(np.roll(x,430),t,g,.75,.08)
def baixo(m,t,d,g=.3):poe(np.tanh(2*serra(hz(m),d,900))*env(d,.005,.03),t,g,0,.03)
def bumbo(t,g=.75):x=tt(.3);poe(np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*28))))*np.exp(-x*11)+.25*rng.normal(size=len(x))*np.exp(-x*260),t,g,0,.04)
def caixa(t,g=.38):x=tt(.28);poe(filt(rng.normal(size=len(x)),900,9500)*np.exp(-x*17)*.7+np.sin(2*np.pi*195*x)*np.exp(-x*26),t,g,0,.35)
def chimbal(t,g=.07):x=tt(.07);poe(filt(rng.normal(size=len(x)),7000)*np.exp(-x*60),t,g,.35,.05)
def prato(t,g=.26,d=2.2):x=tt(d);poe(filt(rng.normal(size=len(x)),3200)*np.exp(-x*2.1),t,g,-.2,.4)
def tambor(t,g=.8,f=62):x=tt(1.1);poe((np.sin(2*np.pi*(f*x+2.2*(1-np.exp(-x*18))))+.35*filt(rng.normal(size=len(x)),60,700)*np.exp(-x*16))*np.exp(-x*4.6),t,g,0,.5)
def sino(t,m=60,g=.4,d=4.5,rach=0):
    x=tt(d);f=hz(m);y=sum(a*np.sin(2*np.pi*f*r*x+a)*np.exp(-x*k) for r,a,k in((.5,.5,.6),(1,.9,.9),(1.19,.5,1.3),(1.5,.35,1.7),(2,.6,1.8),(2.66,.3,2.6),(3.01,.2,3.4),(4.1,.16,5),(5.4,.1,7)))
    if rach:y=np.tanh(3*y*(1+.6*np.sin(2*np.pi*37*x)))*np.exp(-x*2.4)
    poe(y*np.minimum(1,x/.002),t,g*.5,0,.7)
def ruido(t,d,lo,hi,g,forma,pan=0,rev=.3):x=tt(d);poe(filt(rng.normal(size=len(x)),lo,hi)*forma(x/d),t,g,pan,rev)
def sobe(t,d,g=.2):
    x=tt(d);p=x/d;n=rng.normal(size=len(x));poe((filt(n,500,3000)*(1-p)+filt(n,3000)*p)*p**2.5,t,g,0,.3);poe(np.sin(2*np.pi*np.cumsum(110*8**p)/SR)*p**3,t,g*.4,0,.4)
def lamina(t,g=.3,pan=0):ruido(t,.34,1800,11000,g,lambda p:np.sin(np.pi*p**.5)**3,pan);x=tt(.9);poe(sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in((2730,7),(4110,9),(5870,12),(7390,16)))*.25,t+.06,g*.55,pan,.5)
def trovao(t,g=.7):ruido(t,.12,1500,12000,g*.8,lambda p:(1-p)**2);ruido(t,1.5,30,420,g*2.2,lambda p:(1-p)**2.4*(.6+.4*np.sin(p*70)),0,.5)
def agua(t,d,g=.4):
    x=tt(d);n=rng.normal(size=len(x));poe((filt(n,300,2200)*(.7+.3*np.sin(2*np.pi*9*x))+.4*filt(n,2500,7000))*np.minimum(1,x/.12)*np.minimum(1,(d-x)/.3),t,g,.1,.4)
    for _ in range(int(d*16)):
        y=tt(.09);f=rng.uniform(500,1500);poe(np.sin(2*np.pi*(f*y+f*3*y*y))*np.sin(np.pi*y/.09),t+rng.random()*d*.9,g*.18,rng.uniform(-.8,.8),.5)
def explode(t,g=1):tambor(t,g,44);ruido(t,2.2,25,900,g*1.7,lambda p:(1-p)**3.2,0,.6);prato(t,g*.35,2.6)
# ---- 0 a 4.8: os sinos e o vilao
cordas([45,52,57,60],0,1.55,.07,.5,1800);sino(.4,64,.6);sino(1.2,67,.55);sino(1.6,51,.9,3,1);tambor(1.6,.6,50)
ruido(1.9,1.4,80,500,.25,lambda p:np.sin(np.pi*p))
cordas([33,40,41],3.2,1.5,.13,.25,900);tambor(3.2,.7);tambor(3.6,.5);explode(4.0,.75);metal([33,40],4.0,.75,.2);sobe(3.7,1.1,.28)
# ---- 4.8 a 8: ilha e titulo
cordas([53,57,60,64,72],4.8,1.55,.085,.15);cordas([55,59,62,67,74],6.4,1.6,.095,.02);metal([60,65],4.8,.75);metal([64,69],5.6,.75)
for i in range(4):tambor(4.8+i*.4,.4+.06*i)
for i in range(8):caixa(5.6+i*.1,.1+.03*i)
sobe(5.4,1.0,.2);explode(6.4,.6);sino(6.4,67,.6)
# ---- tema (Fa Sol Mi- La- : a cadencia classica de abertura de anime); melodia propria
AC={'F':(41,[57,60,65]),'G':(43,[59,62,67]),'Em':(40,[55,59,64]),'Am':(45,[57,60,64]),'Dm':(38,[57,62,65]),'E':(40,[56,59,64])}
def banda(t0,seq,forte=0):
    for b,c in enumerate(seq):
        t=t0+b*1.6;r,ac=AC[c];cordas([x+12 for x in ac],t,1.55,.045,.04)
        for i in range(8):
            u=t+i*.2;baixo(r-0,u,.18,.27);guitarra(r,u,.19 if i in(0,3,6) else .1,.12 if i in(0,3,6) else .075);chimbal(u,.08);chimbal(u+.1,.04);poe(serra(hz(ac[i%3]+24),.12,4500)*env(.12,.004,.06),u,.045,.5*(-1)**i,.4)
            if forte:bumbo(u,.5);bumbo(u+.1,.32)
        for k in((0,.6,.8,1.4) if not forte else (0,.8)):bumbo(t+k)
        caixa(t+.4);caixa(t+1.2)
        if b%2==0:prato(t,.2)
    for i in range(4):caixa(t0+len(seq)*1.6-.4+i*.1,.2+.05*i)
banda(6.4,['G']);solo(74,6.4,.38);solo(76,6.8,.18);solo(79,7.0,.55);solo(81,7.6,.38)
banda(8,['F','G','Em','Am','F','G'])
for t,m,d in((0,84,.6),(.6,83,.2),(.8,81,.4),(1.2,79,.4),(1.6,83,.6),(2.2,81,.2),(2.4,79,.4),(2.8,76,.4),(3.2,79,.8),(4.0,83,.4),(4.4,81,.2),(4.6,79,.2),(4.8,81,1.0),(5.8,76,.2),(6.0,79,.4),(6.4,81,.6),(7.0,84,.2),(7.2,88,.8),(8.0,86,.6),(8.6,84,.2),(8.8,83,.4),(9.2,86,.4)):solo(m,8+t,d*.95)
lamina(8.1,.25,-.3);lamina(10.45,.25);agua(11.25,1.9,.16);agua(13.5,.9,.24);trovao(14.45,.4);lamina(14.5,.2,-.5);lamina(14.7,.2,.5);trovao(16.4,.45)
# ---- olhares
for i,(r,ac) in enumerate((AC['F'],AC['G'],AC['Am'])):
    t=17.6+i*.4;metal([x+(12 if i==2 else 0) for x in ac],t,.3,.13);guitarra(r,t,.3,.16);baixo(r,t,.3);bumbo(t,.9);tambor(t,.5);prato(t,.18,.9);ruido(t-.05,.25,1500,9000,.2,lambda p:np.sin(np.pi*p)**2,(-1)**i*.6)
sobe(18.8,.4,.2);explode(19.2,.8);metal([33,39,45],19.2,1.0,.24);cordas([33,34,45],19.2,1.1,.12,.02,1500)
# ---- luta
banda(20.4,['Am','F','Dm','E'],1)
for t,m,d in((0,81,.4),(.4,84,.2),(.6,83,.2),(.8,81,.2),(1.0,76,.2),(1.2,81,.4),(1.6,84,.4),(2.0,88,.2),(2.2,86,.2),(2.4,84,.4),(2.8,81,.4),(3.2,86,.4),(3.6,89,.2),(3.8,88,.2),(4.0,86,.4),(4.4,81,.4),(4.8,83,.4),(5.2,86,.4),(5.6,88,.85)):solo(m,20.4+t,d*.95,.18)
ruido(20.75,.4,150,1500,.6,lambda p:np.sin(np.pi*p)**2);explode(21.02,.7);lamina(21.02,.5,-.4)
ruido(22.1,.42,800,9000,.4,lambda p:p**2);[lamina(22.5+i*.12,.36,(i-1)*.6) for i in range(3)];trovao(22.5,.65);trovao(22.95,.35)
agua(24.0,1.2,.5);tambor(24.22,.8)
sobe(25.2,.8,.25);lamina(26.0,.6);explode(26.02,1.15)
# ---- poeira, coracao, encarada
L['seco'][int(26.75*SR):int(26.8*SR)]*=np.linspace(1,0,int(26.8*SR)-int(26.75*SR))[:,None];L['seco'][int(26.8*SR):]=0;L['reverb'][int(26.8*SR):]=0
vento=lambda p:np.sin(np.pi*p)**.6*(.7+.3*np.sin(p*23));ruido(26.9,8.55,180,900,.2,vento,-.4,.4);ruido(26.9,8.55,400,1500,.1,vento,.5,.4)
tambor(27.85,.75,40);cordas([33,40],27.85,1.4,.12,.05,700)
for t in(29.2,29.95,30.7):x=tt(.22);[poe(np.sin(2*np.pi*(46*x+3*(1-np.exp(-x*30))))*np.exp(-x*16),t+k,.8*a,0,.15) for k,a in((0,1),(.24,.65))]
cordas([57,64],29.2,2.2,.05,.8,1600)
sino(31.45,64,.55,4);cordas([33,45,52],31.45,3.98,.09,2.4,1300);cordas([57,60,64,69],32.6,2.83,.065,2.2,2600);sobe(33.4,2.05,.12)
for i in range(6):tambor(32.25+i*.6 if i<5 else 35.1,.25+.09*i,52)
corta=int(35.45*SR);L['seco'][corta:]=0;L['reverb'][corta:]=0;sino(35.45,52,.7,.55)
# ---- sala + mistura
x=tt(2.2);out=np.zeros((N,2));M=2**22
for c in(0,1):
    ir=filt(rng.normal(size=len(x)),150,6000)*np.exp(-x*3.1);ir/=np.sqrt((ir**2).sum());out[:,c]=L['seco'][:,c]+.55*np.fft.irfft(np.fft.rfft(L['reverb'][:,c],M)*np.fft.rfft(ir,M),M)[:N]
out=np.tanh(out/np.percentile(np.abs(out),99.3)*.8);out*=.93/np.abs(out).max();f=int(.25*SR);out[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open('trilha.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes());w.close()
for a in np.arange(0,36,2.):s=out[int(a*SR):int((a+2)*SR)];print(a,round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1),end=' | ')
