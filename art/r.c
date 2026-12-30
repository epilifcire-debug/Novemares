// Renderiza criaturas e cenarios em 3D (raymarching) direto em baixa resolucao, para virar pixel art.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static float len(V a){return sqrtf(dot(a,a));} static V norm(V a){return mul(a,1/(len(a)+1e-9f));}
static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static float mix(float a,float b,float t){return a+(b-a)*t;}
static V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return mix(b,a,h)-k*h*(1-h);}
static float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static float ns(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 #define H(a,b,c) hsh(x+a,y+b,z+c)
 return mix(mix(mix(H(0,0,0),H(1,0,0),fx),mix(H(0,1,0),H(1,1,0),fx),fy),mix(mix(H(0,0,1),H(1,0,1),fx),mix(H(0,1,1),H(1,1,1),fx),fy),fz);}
static float fbm(V p){float a=.5,s=0;for(int i=0;i<5;i++){s+=a*ns(p);p=mul(p,2.03f);a*=.5;}return s;}
static float ell(V p,V r){V q=v(p.x/r.x,p.y/r.y,p.z/r.z);float k0=len(q);V w=v(q.x/r.x,q.y/r.y,q.z/r.z);float k1=len(w);return k1<1e-6?-fminf(r.x,fminf(r.y,r.z)):k0*(k0-1)/k1;}
static float cap(V p,V a,V b,float r1,float r2){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mix(r1,r2,h);}
static V ry(V p,float a){float c=cosf(a),s=sinf(a);return v(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}
static V rz(V p,float a){float c=cosf(a),s=sinf(a);return v(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
static V rx(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x,c*p.y-s*p.z,s*p.y+c*p.z);}
static int M;static float D;static int scene;static float T;
static void U(float d,int m){if(d<D){D=d;M=m;}}
// a frente da criatura e +z
static float tri(V p,V a,V b,V c){V ba=sub(b,a),pa=sub(p,a),cb=sub(c,b),pb=sub(p,b),ac=sub(a,c),pc=sub(p,c),n=cross(ba,ac);
 #define SG(x) ((x)>0?1.f:-1.f)
 #define D2(v_) dot(v_,v_)
 if(SG(dot(cross(ba,n),pa))+SG(dot(cross(cb,n),pb))+SG(dot(cross(ac,n),pc))<2){float x=D2(sub(mul(ba,cl(dot(ba,pa)/D2(ba),0,1)),pa)),y=D2(sub(mul(cb,cl(dot(cb,pb)/D2(cb),0,1)),pb)),z=D2(sub(mul(ac,cl(dot(ac,pc)/D2(ac),0,1)),pc));return sqrtf(fminf(x,fminf(y,z)));}
 return sqrtf(dot(n,pa)*dot(n,pa)/D2(n));}
static void boar(V p){float b=.03f*sinf(T);V q=sub(p,v(0,b,-.2f));
 float d=ell(sub(q,v(0,.82f,-.1f)),v(.56f,.55f,.92f));d=smin(d,ell(sub(q,v(0,.95f,.35f)),v(.5f,.5f,.5f)),.2f);V h=sub(q,v(0,.78f+.03f*sinf(T-.7f),.98f));
 d=smin(d,ell(h,v(.38f,.38f,.46f)),.18f);U((d-.02f*ns(mul(q,9)))*.8f,18);
 U(cap(h,v(0,-.08f,.3f),v(0,-.1f,.62f),.2f,.17f),2);for(int s=-1;s<=1;s+=2){U(len(sub(h,v(s*.07f,-.08f,.79f)))-.04f,4);
  V a=v(s*.2f,-.2f,.42f),m=v(s*.36f,-.14f,.62f),t=v(s*.34f,.16f,.74f);U(cap(h,a,m,.075f,.065f),3);U(cap(h,m,t,.065f,.012f),3);
  U(len(sub(h,v(s*.22f,.14f,.33f)))-.07f,13);U(cap(h,v(s*.24f,.3f,-.02f),v(s*.4f,.56f,-.12f),.1f,.03f),19);
  for(int i=0;i<2;i++){float z=i?.42f:-.62f,l=.08f*sinf(T+i*3+s);V k=v(s*.36f,.42f,z),f=v(s*.36f,.02f+fmaxf(0,l),z+.06f+l);U(cap(q,k,f,.15f,.09f),18);U(cap(q,f,add(f,v(0,-.07f,.05f)),.1f,.1f),4);}}
 for(int i=0;i<6;i++)for(int s=-1;s<=1;s++){float z=.62f-i*.27f,o=s*.24f;V r=v(o,1.28f-.1f*abs(s)-.02f*i*i*.4f,z);U(cap(q,r,add(r,v(o*.9f,.42f-.05f*i-.1f*abs(s),-.26f)),.09f,.012f)*.9f,i&1?5:19);}
 U(cap(q,v(0,1,-.98f),v(.1f*sinf(T),1.18f,-1.2f),.05f,.03f),19);}
static void armor(V p){V q=sub(p,v(0,.08f*sinf(T),0));float w=.08f*sinf(T+1);
 float y=q.y,r=len(v(q.x,0,q.z)),an=atan2f(q.x,q.z);float R=mix(.62f,.3f,cl(y/1.3f,0,1))+.05f*sinf(an*7+T)*cl(1-y,0,1);float hem=.05f+.16f*sinf(an*5+1)*sinf(an*3);float ck=fmaxf(fabsf(r-R)-.035f,fmaxf(y-1.4f,hem-.25f-y));U(ck*.55f,20);
 U(ell(sub(q,v(0,.55f,0)),v(.3f,.6f,.3f)),13);
 float br=ell(sub(q,v(0,1.55f,0)),v(.52f,.46f,.38f));br=smin(br,ell(sub(q,v(0,1.7f,.12f)),v(.42f,.3f,.34f)),.1f);U(br,21);U(fmaxf(ell(sub(q,v(0,1.2f,0)),v(.42f,.12f,.34f)),-1),10);
 U(cap(q,v(0,1.95f,0),v(0,2.08f,0),.2f,.18f),13);
 V h=sub(q,v(0,2.36f,.04f));float hl=ell(h,v(.33f,.37f,.36f));hl=fmaxf(hl,-(fmaxf(fabsf(h.y-.02f)-.055f,-(h.z-.12f))));U(hl*.8f,21);U(ell(h,v(.28f,.3f,.3f)),13);U(fmaxf(fmaxf(fabsf(h.x)-.03f,fabsf(h.y+.02f)-.34f),fabsf(len(h)-.36f)-.04f),10);
 for(int i=0;i<5;i++){V a=v(0,.34f+.02f*i,.1f-.13f*i);U(cap(h,a,add(a,v(.03f*sinf(T+i),.24f-.03f*i,-.14f)),.09f,.04f),6);}
 for(int s=-1;s<=1;s+=2){U(ell(sub(q,v(s*.6f,1.78f,0)),v(.3f,.24f,.3f)),21);U(cap(q,v(s*.68f,2.f,0),v(s*.82f,2.2f,0),.06f,.01f),10);
  V g=s<0?v(-.78f,1.2f+w,.55f):v(.8f,1.15f-w,.42f);U(cap(q,v(s*.72f,1.55f,.08f),add(g,v(0,.06f,-.1f)),.1f,.13f),21);U(len(sub(q,g))-.16f,21);
  if(s<0){V z=sub(q,g);z=rz(z,-.25f);z=rx(z,-.35f);U(cap(z,v(0,-.3f,0),v(0,.14f,0),.05f,.05f),19);U(cap(z,v(-.24f,.2f,0),v(.24f,.2f,0),.055f,.055f),10);U(fmaxf(fmaxf(fabsf(z.x)-.1f*(1-fmaxf(0,z.y-1.1f)/.45f),fabsf(z.z)-.035f),fabsf(z.y-.88f)-.67f)*.9f,21);U(fmaxf(fmaxf(fabsf(z.x)-.025f,fabsf(z.z)-.045f),fabsf(z.y-.75f)-.45f),13);}
  else{V z=sub(q,add(g,v(.05f,.02f,.16f)));z=ry(z,.25f);float sh=fmaxf(fabsf(z.x)-.36f*(z.y<0?1-.9f*z.y*z.y*2:1),fabsf(z.z+.4f*z.x*z.x)-.05f);sh=fmaxf(sh,fabsf(z.y+.05f)-.5f);U(sh*.7f,20);U(fmaxf(fmaxf(fminf(fabsf(z.x)-.05f,fabsf(z.y-.08f)-.05f),fabsf(z.z+.4f*z.x*z.x)-.075f),fmaxf(fabsf(z.x)-.27f,fabsf(z.y+.02f)-.38f))*.7f,10);}}}
static void drag(V p){float b=.05f*sinf(T),wf=.22f*sinf(T);V q=p;
 float d=ell(sub(q,v(0,1.25f+b*.5f,-.55f)),v(.92f,.95f,1.3f));d=smin(d,ell(sub(q,v(0,1.55f+b,.35f)),v(.74f,.86f,.62f)),.3f);
 V n0=v(0,1.95f+b,.5f),n1=v(0,2.85f+b,.95f),n2=v(.02f,3.55f+b,.75f),hd=v(0,3.92f+1.3f*b,1.2f);
 d=smin(d,cap(q,n0,n1,.5f,.36f),.2f);d=smin(d,cap(q,n1,n2,.36f,.29f),.14f);d=smin(d,cap(q,n2,hd,.29f,.27f),.12f);
 V h=sub(q,hd);d=smin(d,ell(h,v(.36f,.31f,.42f)),.1f);d=smin(d,cap(h,v(0,-.02f,.25f),v(0,-.08f,.85f),.24f,.17f),.12f);
 for(int s=-1;s<=1;s+=2){d=smin(d,ell(sub(q,v(s*.72f,.78f,-.85f)),v(.42f,.62f,.6f)),.12f);d=smin(d,cap(q,v(s*.62f,1.25f,.35f),v(s*.82f,.62f,.62f),.3f,.2f),.1f);d=smin(d,cap(q,v(s*.82f,.62f,.62f),v(s*.8f,.12f,.85f),.2f,.16f),.08f);d=smin(d,cap(q,v(s*.85f,.3f,-.7f),v(s*.9f,.1f,-.25f),.22f,.17f),.08f);}
 V t0=v(0,.95f,-1.6f);for(int i=1;i<8;i++){float a=i*.36f;V t1=v(1.75f*sinf(a)*.9f,.3f+.65f*expf(-i*.7f)+.05f*sinf(T-i*.5f),-1.6f-.75f*sinf(a*.9f)+i*.13f);d=smin(d,cap(q,t0,t1,.44f-.05f*i,.39f-.05f*i),.06f);t0=t1;}
 int bl=(q.z>.55f&&q.y<1.9f&&fabsf(q.x)<.42f&&q.y>.5f)||(q.y>1.9f&&q.y<3.5f&&fabsf(q.x)<.21f&&q.z>.82f+.2f*sinf(q.y));
 float sc=.022f*sinf(q.y*15)*sinf(q.x*13+q.z*13);if(bl)sc=.03f*sinf(q.y*19);U((d+sc)*.72f,bl?22:23);
 U(cap(h,v(0,-.26f-.04f*sinf(T),.12f),v(0,-.34f-.05f*sinf(T),.72f),.13f,.09f),23);U(cap(h,v(0,-.2f,.2f),v(0,-.22f,.66f),.12f,.09f),9);
 for(int s=-1;s<=1;s+=2){for(int i=0;i<3;i++)U(cap(h,v(s*.13f,-.17f,.82f-i*.17f),v(s*.13f,-.3f,.84f-i*.17f),.04f,.008f),3);
  U(ell(sub(h,v(s*.27f,.1f,.26f)),v(.07f,.06f,.1f)),9);U(cap(h,v(s*.18f,.22f,.12f),v(s*.3f,.2f,.42f),.07f,.05f),23);V k=v(s*.36f,.5f,-.42f);U(cap(h,v(s*.2f,.2f,-.12f),k,.12f,.08f),3);U(cap(h,k,v(s*.3f,.92f,-.55f),.08f,.015f),3);U(cap(h,v(s*.3f,-.04f,-.1f),v(s*.56f,.02f,-.46f),.08f,.01f),22);
  for(int i=-1;i<2;i++){U(cap(q,v(s*.8f+i*.12f,.09f,.95f),v(s*.8f+i*.15f,.02f,1.18f),.065f,.015f),3);U(cap(q,v(s*.9f+i*.12f,.09f,-.15f),v(s*.9f+i*.15f,.02f,.06f),.065f,.015f),3);}
  V a=v(s*.55f,2.05f,-.55f),e=v(s*1.45f,3.5f+wf,-1.05f),w=v(s*2.05f,4.75f+wf*2,-1.3f),f1=v(s*2.95f,3.1f+wf*1.6f,-1.55f),f2=v(s*2.35f,1.9f+wf,-1.75f),f3=v(s*1.35f,1.35f+wf*.4f,-1.8f);
  U(cap(q,a,e,.17f,.12f),23);U(cap(q,e,w,.12f,.07f),23);U(cap(q,w,f1,.06f,.02f),23);U(cap(q,e,f2,.07f,.025f),23);U(cap(q,e,f3,.07f,.025f),23);U(cap(q,w,add(w,v(0,.25f,.1f)),.06f,.01f),3);
  V m1=mixv(mixv(f1,f2,.5f),e,.22f),m2=mixv(mixv(f2,f3,.5f),e,.2f);float mb=fminf(fminf(tri(q,e,w,f1),tri(q,e,f1,m1)),fminf(tri(q,e,m1,f2),fminf(tri(q,e,f2,m2),fminf(tri(q,e,m2,f3),tri(q,e,f3,a)))));U((mb-.025f)*.9f,24);}
 for(int i=0;i<9;i++){float t=i/8.f;V r=t<.5f?mixv(v(0,3.75f+b,.46f),v(0,2.55f+b,.42f),t*2):mixv(v(0,2.4f+b,-.05f),v(0,2.05f,-1.5f),t*2-1);U(cap(q,r,add(r,v(0,.2f,-.24f)),.1f,.01f),22);}
 V c=sub(q,v(0,2.42f+b,.76f));c=rx(c,.42f);U(len(v(len(v(c.x,0,c.z))-.47f,c.y,0))-.065f,8);
 V g=sub(q,v(.0f,1.72f+b,1.32f));g=rz(g,.12f*sinf(T));float gr=len(v(g.x,0,g.z)),R=.2f+.13f*ss(.05f,-.32f,g.y)+.06f*ss(-.24f,-.34f,g.y);float bd=fmaxf(gr-R,fabsf(g.y+.03f)-.33f);bd=fminf(bd,ell(sub(g,v(0,.3f,0)),v(.2f,.12f,.2f)));U(bd*.75f,10);U(fmaxf(gr-R-.015f,fabsf(g.y+.16f)-.025f)*.75f,8);U(len(sub(g,v(0,-.4f,0)))-.1f,8);U(cap(g,v(0,.38f,0),v(0,.68f,-.1f),.05f,.05f),8);}
static void owl(V p){float f=.5f*sinf(T);V q=sub(p,v(0,-.1f-.1f*sinf(T+.6f),0));
 float d=ell(q,v(.6f,.82f,.5f));U((d-.02f*sinf(q.y*20)*sinf(q.x*14))*.85f,q.z>.1f&&fabsf(q.x)<.42f?26:25);V h=sub(q,v(0,.82f,.12f));U(ell(h,v(.58f,.5f,.48f)),25);
 for(int s=-1;s<=1;s+=2){U(ell(sub(h,v(s*.23f,0,.3f)),v(.27f,.31f,.2f)),26);U(len(sub(h,v(s*.23f,.03f,.46f)))-.145f,9);U(len(sub(h,v(s*.22f,.03f,.58f)))-.07f,4);U(cap(h,v(s*.28f,.34f,.1f),v(s*.52f,.72f,.02f),.13f,.02f),25);U(cap(h,v(s*.08f,.2f,.44f),v(s*.42f,.34f,.36f),.06f,.02f),16);
  for(int i=-1;i<2;i++)U(cap(q,v(s*.24f+i*.08f,-.75f,.25f),v(s*.24f+i*.1f,-.98f,.36f),.05f,.02f),10);
  V a=v(s*.45f,.35f,-.05f),e=v(s*1.35f,.62f+f*.75f,-.15f),w=v(s*2.2f,.6f+f*1.7f,-.2f);U(cap(q,a,e,.24f,.17f),25);U(cap(q,e,w,.17f,.09f),25);
  for(int i=0;i<13;i++){float t=i/12.f;V r=t<.5f?mixv(a,e,t*2):mixv(e,w,t*2-1);float L=.85f+.35f*sinf(t*2.6f),an=mix(.15f,1.5f,t*t);V k=v(s*sinf(an)*L,-cosf(an)*L*(1-.25f*f)+f*.3f*t,-.1f);V m=add(r,mul(k,.72f));U(cap(q,r,m,.12f,.1f),i&1?25:16);U(cap(q,m,add(r,k),.1f,.03f),13);}}
 U(cap(h,v(0,-.03f,.5f),v(0,-.2f,.6f),.08f,.015f),10);for(int i=-2;i<3;i++)U(cap(q,v(i*.1f,-.6f,-.2f),v(i*.24f,-1.32f,-.3f),.12f,.07f),i&1?16:25);}
static float map(V p){D=1e9;M=0;if(scene==0)boar(p);else if(scene==1)armor(p);else if(scene==2)drag(p);else owl(p);return D;}
static V base(int m){static float c[][3]={{0,0,0},{.86,.29,.2},{.97,.66,.42},{.98,.94,.84},{.1,.08,.16},{.36,.38,.4},{.82,.2,.2},{.95,.9,.8},{.24,.2,.27},{1,.86,.36},{.95,.7,.3},{.3,.62,.55},{.42,.4,.85},{.55,1,.92},{.95,.45,.7},{.7,.4,.82},{.13,.36,.5},{.68,.86,.84},{.46,.3,.27},{.27,.17,.22},{.5,.13,.24},{.56,.62,.74},{.93,.76,.5},{.55,.16,.2},{.86,.36,.24},{.62,.68,.86},{.97,.94,.86}};return v(c[m][0],c[m][1],c[m][2]);}
static int emis(int m){return m==9||m==13;}
static void creature(int W,int Ht,V ro,V ta,float ext,unsigned char*o){
 V f=norm(sub(ta,ro)),r=norm(cross(f,v(0,1,0))),u=cross(r,f);V L=norm(v(-.55f,.8f,.5f));float*Z=malloc(4*W*Ht);int*I=malloc(4*W*Ht);
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){float a=((x+.5f)/W*2-1)*ext*W/Ht,b=(1-(y+.5f)/Ht*2)*ext;V p0=add(ro,add(mul(r,a),mul(u,b)));float t=0;int hit=0;
  for(int i=0;i<160&&t<20;i++){float d=map(add(p0,mul(f,t)));if(d<.004f){hit=1;break;}t+=d*.8f;}
  unsigned char*c=o+4*(y*W+x);Z[y*W+x]=1e9;I[y*W+x]=0;if(!hit){c[0]=c[1]=c[2]=c[3]=0;continue;}
  V p=add(p0,mul(f,t));map(p);int m=M;float e=.012f;V n=norm(v(map(add(p,v(e,0,0)))-map(sub(p,v(e,0,0))),map(add(p,v(0,e,0)))-map(sub(p,v(0,e,0))),map(add(p,v(0,0,e)))-map(sub(p,v(0,0,e)))));
  float sh=1,s=.06f;for(int i=0;i<30&&s<4;i++){float d=map(add(p,add(mul(n,.03f),mul(L,s))));if(d<.005f){sh=.0f;break;}s+=fmaxf(d,.03f);}
  float ao=cl(map(add(p,mul(n,.22f)))/.22f,0,1);
  float l=.24f*ao+.2f*(n.y*.5f+.5f)*ao+.62f*fmaxf(0,dot(n,L))*sh;l+=.05f*(((x+y)&1)?1:-1)*.5f;
  float q=floorf(cl(l,0,.999f)*6)/5;V B=base(m),C;
  if(emis(m))C=mixv(B,v(1,1,1),.15f+.35f*fmaxf(0,-dot(n,f)));
  else{V dk=v(B.x*.28f+.05f,B.y*.24f+.03f,B.z*.36f+.13f),hi=mixv(B,v(1,.95f,.78f),.45f);C=q<.6f?mixv(dk,B,q/.6f):mixv(B,hi,(q-.6f)/.4f);
   float rim=powf(1-fmaxf(0,-dot(n,f)),3)*fmaxf(0,dot(n,norm(v(.7f,.3f,-.5f))));if(rim>.12f)C=mixv(C,v(.45f,.95f,.95f),.55f);
   float sp=powf(fmaxf(0,dot(n,norm(sub(L,f)))),40)*sh;if(sp>.45f&&m!=5)C=mixv(C,v(1,1,.95f),.7f);}
  c[0]=cl(C.x,0,1)*255;c[1]=cl(C.y,0,1)*255;c[2]=cl(C.z,0,1)*255;c[3]=255;Z[y*W+x]=t;I[y*W+x]=m;}
 // contorno: borda externa escura + degraus de profundidade
 unsigned char*k=malloc(4*W*Ht);memcpy(k,o,4*W*Ht);
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){int g=y*W+x,ed=0;float dz=0;int dx[]={1,-1,0,0},dy[]={0,0,1,-1};for(int i=0;i<4;i++){int X=x+dx[i],Y=y+dy[i];if(X<0||Y<0||X>=W||Y>=Ht)continue;int j=Y*W+X;if(k[4*j+3]&&!k[4*g+3])ed=1;if(k[4*g+3]&&k[4*j+3])dz=fmaxf(dz,Z[g]-Z[j]);}
  unsigned char*c=o+4*g;if(ed){c[0]=26;c[1]=16;c[2]=40;c[3]=255;}else if(dz>.28f&&!emis(I[g])){c[0]*=.42f;c[1]*=.38f;c[2]*=.5f;}}
 free(k);free(Z);free(I);}
// ---------- cenario ----------
static int night,modo,areia; // areia: a praia, sem castelo nem ruina
static float troncos(V p){static float A[][3]={{-6.6f,9.5f,.75f},{-3.6f,14,.6f},{6.9f,9.2f,.8f},{4.2f,13.2f,.6f},{9.5f,13.5f,.9f},{-9.8f,13,.9f},{.9f,17.5f,.55f},{-1.6f,20,.6f},{3,22,.7f},{-6,19,.8f},{7.4f,19.5f,.8f},{-4,25,.7f},{12,20,1},{-12.5f,20,1},{5.4f,27,.9f},{0,29,.9f},{-8,28,1},{10,28,1}};float d=1e9;for(int i=0;i<18;i++){float a=p.x-A[i][0]-.12f*sinf(p.y*.9f+i),b=p.z-A[i][1],r=A[i][2]*(1+1.3f*expf(-p.y*2.2f));d=fminf(d,sqrtf(a*a+b*b)-r+.07f*sinf(atan2f(a,b)*9+p.y*.6f));}return d*.7f;}
static float folhas(V p){float y=p.y-7.2f-.9f*sinf(p.x*.6f)*cosf(p.z*.5f);return p.z>8?(fabsf(y)-1.8f+2.4f*(fbm(mul(p,.7f))-.4f))*.5f:1e9;}
static float serrad(V p){static float A[][6]={{-9,14,4.2f,5.4f,3.4f},{10,13.5f,4.4f,6.2f,3.4f},{-6.2f,8.6f,1.5f,1.1f,1.1f},{7,8.4f,1.6f,1.5f,1.2f},{-14,30,9,13,6},{3,40,11,17,7},{16,34,10,14,6},{-3.6f,19,2,2.4f,1.6f},{4.8f,20,2.4f,3.2f,2}};float d=1e9;for(int i=0;i<9;i++){V q=sub(p,v(A[i][0],0,A[i][1]));float c=(sqrtf(q.x*q.x/(A[i][2]*A[i][2])+q.z*q.z/(A[i][4]*A[i][4]))+q.y/A[i][3]-1)*fminf(A[i][2],A[i][4])*.6f;d=smin(d,c,.3f);}return d;}
static float rockd(V p){if(modo==3)return serrad(p);if(modo==2)return 1e3f;float d=1e9;static float R[][7]={{-9.5,0,16,3.4,5.6,3},{-6.4,0,19,2,2.6,1.6},{2.2,0,27.5,8,2.3,4},{12.5,0,17,3.4,3.6,3},{-7.2,0,8.4,1.8,1.2,1.2},{7.6,0,7.6,1.7,.9,1.1},{19,0,34,8,9,4},{-17,0,36,9,9,5},{-6,0,60,14,5,3}};
 for(int i=0;i<9;i++){V q=sub(p,v(R[i][0],R[i][1],R[i][2]));d=smin(d,ell(q,v(R[i][3],R[i][4],R[i][5])),.6f);}
 return d;}
static float tower(V p,float x,float z,float r,float h,float cone,int*m){V q=v(p.x-x,p.y,p.z-z);float rr=len(v(q.x,0,q.z));float d=fmaxf(rr-r,fabsf(q.y-h*.5f)-h*.5f);*m=6;
 float a=atan2f(q.x,q.z);float top=fmaxf(rr-r*1.18f,fabsf(q.y-h)-.28f);if(cone<=0)top=fmaxf(top,q.y>h+.02f&&sinf(a*8)<0?.12f:-1);d=fminf(d,top);
 if(cone>0){float c=fmaxf((rr-r*1.3f*(1-(q.y-h-.2f)/cone))*.6f,fabsf(q.y-h-.2f-cone*.5f)-cone*.5f);if(c<d){d=c;*m=7;}float pl=cap(q,v(0,h+cone,0),v(0,h+cone+1.1f,0),.05f,.04f);if(pl<d){d=pl;*m=3;}float fl=fmaxf(fmaxf(fabsf(q.x-.5f)-.5f,fabsf(q.z-.08f*sinf(q.x*5))-.05f),fabsf(q.y-h-cone-.82f)-.24f);if(fl<d){d=fl;*m=8;}}
 if(q.z<0&&d<.2f){float wx=fabsf(q.x)-.13f;for(int k=1;k<3;k++){float w=fmaxf(fmaxf(wx,fabsf(q.y-h*(.32f+.28f*k))-.26f),rr-r-.04f);if(w<d){d=w;*m=5;}}}return d;}
static float wreck(V p,int*m){float d=1e9,t;int k;*m=6;if(areia)return 1e3f;V q=sub(p,v(2.2f,1.6f,27));*m=6;if(len(v(q.x,q.y*.5f,q.z))>11)return len(v(q.x,q.y*.5f,q.z))-10;
 static float W[][5]={{0,1.5,1.45,6.6,3.2},{-2.7,.2,.95,4.6,2.3},{2.8,.4,1.05,5.3,2.6},{-5.4,-1.2,.9,2.9,0},{5.6,-1,.9,3.1,0},{-.95,-1.6,.6,2.9,1.5},{.95,-1.6,.6,2.9,1.5}};
 for(int i=0;i<7;i++){t=tower(q,W[i][0],W[i][1],W[i][2],W[i][3],W[i][4],&k);if(t<d){d=t;*m=k;}}
 float wl=fmaxf(fmaxf(fabsf(q.x)-5.5f,fabsf(q.z+.9f)-.35f),fabsf(q.y-.9f)-(sinf(q.x*9)>0?1.05f:.85f));if(wl<d){d=wl;*m=6;}float kp=fmaxf(fmaxf(fabsf(q.x)-2.6f,fabsf(q.z-1)-1.2f),fabsf(q.y-1.8f)-1.9f);if(kp<d){d=kp;*m=6;}
 float dr=fmaxf(fmaxf(fabsf(q.x)-.42f,fabsf(q.z+1.3f)-.15f),fabsf(q.y-.5f)-.62f);if(dr<d){d=dr;*m=5;}
 return d;}
static float ruin(V p){if(areia)return 1e3f;V q=ry(sub(p,v(7.4f,-.2f,14)),.35f);float r=.12f*fbm(mul(q,2.5f)),d=1e9;
 for(int s=-1;s<=1;s+=2){float h=s<0?4.2f:5.4f;d=fminf(d,fmaxf(fmaxf(fabsf(q.x-s*1.75f)-.5f,fabsf(q.z)-.55f),fabsf(q.y-h*.5f)-h*.5f));d=fminf(d,fmaxf(fmaxf(fabsf(q.x-s*1.75f)-.68f,fabsf(q.z)-.7f),fabsf(q.y-.3f)-.35f));}
 V a=v(q.x,q.y-3.6f,0);float ar=fmaxf(fabsf(len(v(a.x-.5f*(a.x>0?-1:1),a.y,0))-2.25f)-.42f,fmaxf(fabsf(q.z)-.5f,-a.y));if(q.x<-.2f&&q.x>-1.1f&&a.y>0)ar+=.6f*ns(mul(q,2));d=fminf(d,ar);
 d=fminf(d,fmaxf(fmaxf(fabsf(q.x+3.4f)-.6f,fabsf(q.z-.3f)-.5f),fabsf(q.y-.6f)-.8f+.4f*q.x*0));return (d+r)*.7f;}
static float lampp(V p,int*m){float d=1e9;*m=3;float P[2][2]={{-4.5f,7.4f},{4.9f,8.4f}};for(int i=0;i<2;i++){V q=sub(p,v(P[i][0],0,P[i][1]));float a=cap(q,v(0,-.3f,0),v(0.05f,1.9f,0),.08f,.06f);a=fminf(a,cap(q,v(0,1.85f,0),v(i?-.45f:.45f,1.95f,0),.05f,.04f));if(a<d){d=a;*m=3;}float l=ell(sub(q,v(i?-.45f:.45f,1.62f,0)),v(.15f,.2f,.15f));if(l<d){d=l;*m=5;}}return d;}
static float gnd(V p){if(modo>1){float pt=fabsf(p.x-1.2f*sinf(p.z*.42f)-.2f);return .12f*ns(v(p.x*.5f,0,p.z*.6f))+(modo==2?.09f:.05f)*ns(v(p.x*7,0,p.z*7))*ss(1.f,1.6f,pt);}float pt=fabsf(p.x-1.2f*sinf(p.z*.42f)-.2f);return -.35f+.35f*ss(10.5f,8.2f,p.z)+.1f*ns(v(p.x*.5f,0,p.z*.6f))+.07f*ns(v(p.x*7,0,p.z*7))*ss(1.f,1.6f,pt);}
static int sm;static float smap(V p){float g=(p.y-gnd(p))*.7f;float d=g;sm=1;float r=rockd(p)-.75f*(fbm(mul(p,.9f))-.45f)-.05f*sinf(p.y*5+3*ns(p));r*=.6f;if(r<d){d=r;sm=2;}int m;float w;if(modo==2){w=troncos(p);if(w<d){d=w;sm=9;}w=folhas(p);if(w<d){d=w;sm=10;}return d;}if(modo==3)return d;w=wreck(p,&m);if(w<d){d=w;sm=m;}w=lampp(p,&m);if(w<d){d=w;sm=m;}w=ruin(p);if(w<d){d=w;sm=6;}return d;}
static V sky(V d){if(modo==2)return mixv(v(.98f,.95f,.62f),v(.5f,.78f,.5f),ss(0,.3f,fabsf(d.x+.05f)+d.y*.6f));if(modo==3){float h=cl(d.y,0,1);V c=mixv(v(.95f,.86f,.82f),v(.42f,.55f,.82f),ss(0,.4f,h));V q=v(d.x/(d.y+.12f)*.9f,8,1/(d.y+.12f)*.55f);return mixv(c,v(1,.97f,.95f),.8f*ss(.48f,.66f,fbm(q)));}float h=cl(d.y,0,1);V sun=norm(night?v(.24f,.33f,1):v(-.16f,.115f,1));float s=fmaxf(0,dot(d,sun));V C;
 if(night)C=mixv(v(.16f,.42f,.47f),v(.03f,.07f,.18f),ss(0,.55f,h));else C=mixv(mixv(v(1,.72f,.42f),v(.93f,.38f,.36f),ss(0,.17f,h)),v(.2f,.32f,.5f),ss(.13f,.55f,h));
 V cp=v(d.x/(d.y+.12f)*.9f,3,1/(d.y+.12f)*.55f);float c=ss(.47f,.7f,fbm(cp));V cc=night?v(.13f,.27f,.34f):mixv(v(1,.62f,.5f),v(.55f,.3f,.45f),ss(.05f,.4f,h));C=mixv(C,cc,c*.8f);
 float disc=night?.9988f:.9962f;C=mixv(C,night?v(.95f,1,.93f):v(1,.96f,.74f),ss(disc,disc+.0007f,s));C=add(C,mul(night?v(.3f,.5f,.5f):v(1,.5f,.2f),powf(s,night?60:26)*.42f));
 if(night){V q=mul(d,130);if(hsh(floorf(q.x),floorf(q.y),floorf(q.z))>.9955f&&c<.3f)C=add(C,v(.6f,.7f,.7f));}return C;}
static void land(int W,int Ht,float*o){V ro=v(0,3.3f,-3.2f),ta=v(0,1.55f,9);V f=norm(sub(ta,ro)),r=norm(cross(f,v(0,1,0)));r=mul(r,-1);r=v(1,0,0);V u=norm(cross(f,r));
 V L=norm(night?v(.35f,.6f,.55f):v(-.45f,.38f,.55f));V P[2]={v(-4.05f,1.62f,7.4f),v(4.45f,1.62f,8.4f)};
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){float a=((x+.5f)/W*2-1)*.72f,b=(1-(y+.5f)/Ht*2)*.72f*Ht/W;V d=norm(add(f,add(mul(r,a),mul(u,b))));float t=0;int hit=0;
  for(int i=0;i<260&&t<60;i++){float q=smap(add(ro,mul(d,t)));if(q<.002f*t+.001f){hit=1;break;}t+=q*.85f;}
  float sea=-.12f,tw=d.y<0&&modo<2?(sea-ro.y)/d.y:1e9;V C;int w=0;if(tw<(hit?t:1e9)&&tw<400){w=1;t=tw;}
  V p=add(ro,mul(d,t));
  if(w){float k=1.f/(1+t*.05f);V n=norm(v((ns(v(p.x*1.1f,1,p.z*3.4f))-.5f)*.34f*k,1,(ns(v(p.x*1.3f,5,p.z*4.2f))-.5f)*.42f*k));V R=sub(d,mul(n,2*dot(d,n)));R.y=fabsf(R.y)+.01f;float fr=.16f+.84f*powf(1-fmaxf(0,-dot(d,n)),4);
   V deep=night?v(.02f,.2f,.25f):v(.05f,.42f,.45f);float dep=sea-gnd(p);deep=mixv(night?v(.1f,.45f,.45f):v(.35f,.78f,.68f),deep,cl((p.z-9)/7,0,1));V rf=sky(norm(R));{float tt=.2f;for(int i=0;i<60&&tt<25;i++){V pp=add(p,mul(norm(R),tt));float q=smap(pp);if(q<.03f){if(sm!=1)rf=night?v(.05f,.1f,.14f):v(.27f,.17f,.25f);if(sm==5)rf=v(1,.8f,.4f);break;}tt+=q;}}
   C=mixv(deep,rf,fr);float fo=dep-.05f*ns(v(p.x*2.5f,2,p.z*2.5f));if(dep>0&&fo<.035f)C=mixv(C,v(1,.97f,.9f),.85f);if(p.z<21&&rockd(p)<.35f+.25f*ns(v(p.x*4,0,p.z*4)))C=mixv(C,v(.9f,.97f,.93f),.45f);}
  else if(!hit)C=sky(d);
  else{smap(p);int m=sm;float e=.01f+.002f*t;V n=norm(v(smap(add(p,v(e,0,0)))-smap(sub(p,v(e,0,0))),smap(add(p,v(0,e,0)))-smap(sub(p,v(0,e,0))),smap(add(p,v(0,0,e)))-smap(sub(p,v(0,0,e)))));V B;if(areia&&m==1)n=norm(add(n,v(0,2.2f,0)));
   if(m==1){float pt=fabsf(p.x-1.2f*sinf(p.z*.42f)-.2f)+.5f*ns(v(p.x*2,0,p.z*2));float wet=ss(1.35f,1.7f,pt);V st=mul(v(.74f,.64f,.54f),.72f+.4f*ns(v(p.x*4,0,p.z*5)));B=mixv(st,mixv(v(.3f,.46f,.24f),v(.52f,.58f,.26f),fbm(v(p.x*.8f,4,p.z*.8f))),wet);if(areia)B=mul(v(.80f,.72f,.60f),.80f+.16f*ns(v(p.x*1.1f,3,p.z*1.4f))+.10f*ns(v(p.x*9,1,p.z*12)));else if(modo==2)B=mixv(mul(st,.85f),mixv(v(.2f,.4f,.2f),v(.4f,.55f,.22f),fbm(v(p.x*.8f,4,p.z*.8f))),wet);if(modo==3)B=mixv(mul(v(.82f,.76f,.74f),.8f+.3f*ns(v(p.x*4,0,p.z*5))),mixv(v(.5f,.47f,.48f),v(.56f,.6f,.42f),ss(.45f,.6f,fbm(v(p.x*.8f,4,p.z*.8f)))),wet);float g=fbm(v(p.x*1.1f,0,p.z*2.4f));B=mul(B,.78f+.42f*g);{float fh=hsh(floorf(p.x*9),3,floorf(p.z*7));if(wet>.9f&&fh>.982f&&!areia)B=fh>.991f?v(1,.86f,.5f):v(.95f,.6f,.7f);}}
   else if(m==2){float g=fbm(mul(p,2.4f));B=mixv(v(.42f,.33f,.38f),v(.66f,.5f,.44f),g);if(n.y>.25f&&g>.3f)B=mixv(v(.3f,.46f,.26f),v(.46f,.54f,.28f),g);if(modo==3){B=mixv(v(.46f,.42f,.48f),v(.68f,.62f,.62f),g);if(n.y>.2f&&p.y>3.4f+2*g)B=v(.95f,.97f,1);else if(n.y>.55f&&g<.4f)B=v(.45f,.56f,.36f);}else if(p.y<.25f)B=mul(B,.62f);}
   else if(m==9){B=mul(v(.44f,.32f,.24f),.7f+.6f*ns(v(p.x*5,p.y*1.2f,p.z*5)));if(ns(mul(p,1.4f))>.62f)B=v(.3f,.46f,.22f);}else if(m==10)B=mixv(v(.16f,.4f,.2f),v(.42f,.62f,.24f),ns(mul(p,2.4f)));
   else if(m==3)B=mul(v(.5f,.31f,.22f),.75f+.5f*ns(v(p.x*2,p.y*9,p.z*2)));else if(m==4)B=v(.86f,.76f,.62f);else if(m==6){float br=fabsf(fmodf(p.y*2.2f+50,1)-.5f);B=mul(v(.62f,.56f,.6f),.72f+.4f*fbm(mul(p,2.2f))+(br>.44f?-.16f:0));if(n.y>.6f)B=mixv(B,v(.36f,.5f,.3f),.6f);}else if(m==7)B=mul(v(.28f,.34f,.62f),.85f+.25f*(sinf(p.y*9)>0));else if(m==8)B=v(.85f,.2f,.24f);else B=v(1,.85f,.5f);
   if(m==5)C=v(1.3f,1.1f,.7f);else{float sh=1,s=.1f;for(int i=0;i<40&&s<14;i++){float q=smap(add(p,add(mul(n,.05f),mul(L,s))));if(q<.01f){sh=0;break;}sh=fminf(sh,q*7/s);s+=fmaxf(q,.06f);}smap(p);
    float ao=cl(smap(add(p,mul(n,.5f)))/.38f,0,1);float df=fmaxf(0,dot(n,L))*sh;V sc=modo==2?v(1.25f,1.12f,.72f):modo==3?v(1.12f,1.02f,.95f):night?v(.35f,.62f,.68f):v(1.15f,.76f,.54f),am=modo==2?v(.42f,.56f,.42f):modo==3?v(.5f,.54f,.68f):night?v(.12f,.22f,.32f):v(.45f,.4f,.52f);
    V l=add(mul(sc,df),mul(am,(.45f+.55f*n.y)*(.35f+.65f*ao)+.15f));for(int i=0;i<2&&modo<2;i++){V q=sub(P[i],p);float dd=dot(q,q);l=add(l,mul(v(1,.6f,.26f),(night?3.4f:1.5f)*fmaxf(.1f,dot(n,norm(q)))/(1+dd)));}
    C=v(B.x*l.x,B.y*l.y,B.z*l.z);}
   float fg=1-expf(-t*(night?.018f:.016f));C=mixv(C,modo==2?v(.72f,.88f,.55f):modo==3?v(.82f,.84f,.92f):night?v(.12f,.3f,.35f):v(.95f,.58f,.45f),(modo==2?fmaxf(fg,1-expf(-fmaxf(0,t-12)*.075f)):fg)*.8f);}
  for(int i=0;i<2&&modo<2;i++){V q=sub(P[i],ro);float h=dot(q,d);if(h<t+.3f){float dd=len(sub(q,mul(d,h)));C=add(C,mul(v(1,.55f,.2f),.05f/(.05f+dd*dd*1.4f)*(night?.7f:.5f)));}}
  float*c=o+3*(y*W+x);c[0]=C.x;c[1]=C.y;c[2]=C.z;}}
int main(int n,char**a){int fr=8;if(a[1][0]=='b'){modo=atoi(a[2]);areia=modo==4;if(areia)modo=0;night=modo==1;int k=n>3?atoi(a[3]):1,W=320*k,H=240*k;float*o=malloc(12*W*H);land(W,H,o);fwrite(o,12,W*H,stdout);return 0;}
 scene=atoi(a[2]);int S[4][2]={{96,72},{80,96},{200,176},{240,120}};int W=S[scene][0],H=S[scene][1];unsigned char*o=malloc(4*W*H);
 for(int i=0;i<fr;i++){T=i*6.2831853f/fr;V ro=scene==3?v(0,.5f,8):v(3.6f,3.f,5.6f),ta=scene==3?v(0,-.05f,0):scene==0?v(0,.72f,.05f):scene==1?v(.05f,1.4f,.1f):v(.25f,2.3f,-.5f);if(scene!=3){ro.x=-3.9f;}creature(W,H,add(ro,v(0,ta.y,0)),ta,scene==0?1.12f:scene==1?1.62f:scene==2?3.3f:1.72f,o);fwrite(o,4,W*H,stdout);}}
