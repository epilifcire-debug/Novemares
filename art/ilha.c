// Desenha a ilha inteira vista de cima, inclinada: tela_y = z - altura. Cada quadro tem 16 px.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static V v(float x,float y,float z){V a={x,y,z};return a;}static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static float len(V a){return sqrtf(dot(a,a));}static V norm(V a){return mul(a,1/(len(a)+1e-9f));}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static float mx(float a,float b){return a>b?a:b;}static float mn(float a,float b){return a<b?a:b;}
static float mix(float a,float b,float t){return a+(b-a)*t;}static V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}static float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return((h^(h>>16))&0xffff)/65535.f;}
static float ns(float X,float Y,float Z){int x=floorf(X),y=floorf(Y),z=floorf(Z);float a=X-x,b=Y-y,c=Z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define H(i,j,k) hsh(x+i,y+j,z+k)
return mix(mix(mix(H(0,0,0),H(1,0,0),a),mix(H(0,1,0),H(1,1,0),a),b),mix(mix(H(0,0,1),H(1,0,1),a),mix(H(0,1,1),H(1,1,1),a),b),c);}
static float ell(V p,V r){V q=v(p.x/r.x,p.y/r.y,p.z/r.z);float k=len(q);V w=v(q.x/r.x,q.y/r.y,q.z/r.z);float j=len(w);return j<1e-6?-.3f:k*(k-1)/j;}
static float cap(V p,V a,V b,float r,float s){V c=sub(p,a),d=sub(b,a);float h=cl(dot(c,d)/dot(d,d),0,1);return len(sub(c,mul(d,h)))-mix(r,s,h);}
static float box(V p,float x,float y,float z){return mx(mx(fabsf(p.x)-x,fabsf(p.y)-y),fabsf(p.z)-z);}
static float cyl(V p,float r,float h){return mx(sqrtf(p.x*p.x+p.z*p.z)-r,fabsf(p.y-h/2)-h/2);}
static int W,DD,R,N;static float*A[7],*O;static int*cel[80][90],nc[80][90];
static float at(int k,float x,float z){x=cl(x*R-.5f,0,W*R-1.01f);z=cl(z*R-.5f,0,DD*R-1.01f);int i=x,j=z;float a=x-i,b=z-j,*g=A[k];int w=W*R;return mix(mix(g[j*w+i],g[j*w+i+1],a),mix(g[j*w+w+i],g[j*w+w+i+1],a),b);}
static _Thread_local int M;static _Thread_local float D,B;
#define U(e,m) do{float _d=(e);if(_d<D){D=_d;M=m;B=bz;}}while(0)
static void tower(V p,float x,float z,float r,float h,float c,float bz){V q=v(p.x-x,p.y,p.z-z);float rr=sqrtf(q.x*q.x+q.z*q.z);U(cyl(q,r,h),10);float a=atan2f(q.x,q.z);float t=mx(rr-r*1.2f,fabsf(q.y-h)-.2f);if(c<=0)t=mx(t,q.y>h&&sinf(a*7)<0?.1f:-1);U(t,10);
 if(c>0){U(mx((rr-r*1.35f*(1-(q.y-h-.15f)/c))*.6f,fabsf(q.y-h-.15f-c/2)-c/2),11);U(cap(q,v(0,h+c,0),v(0,h+c+.8f,0),.04f,.03f),6);U(box(sub(q,v(.38f,h+c+.6f,0)),.36f,.17f,.04f),12);}
 for(int k=1;k<3;k++){U(box(sub(q,v(0,h*(.25f+.28f*k),r)),.12f,.22f,.05f),9);}}
static void obj(V p,float*o){int t=o[0];V q=v(p.x-o[1],p.y,p.z-o[2]);float s=o[3],bz=o[2];int c=o[4];
 if(t==0){U(cap(q,v(0,0,0),v(0,.9f*s,0),.15f,.12f),6);float n=.22f*ns(p.x*4,p.y*4,p.z*4);float d=mn(len(sub(q,v(0,1.55f*s,0)))-.82f*s,mn(len(sub(q,v(-.42f*s,1.2f*s,.12f)))-.56f*s,len(sub(q,v(.42f*s,1.25f*s,.1f)))-.56f*s));U((d+n-.1f)*.75f,hsh(o[1]*9,o[2]*7,1)>.5f?3:4);}
 else if(t==1){U(cap(q,v(0,0,0),v(0,.6f,0),.13f,.12f),6);float rr=sqrtf(q.x*q.x+q.z*q.z);for(int i=0;i<4;i++){float y=.45f*s+i*.55f*s,r=(.86f-.17f*i)*s,h=.95f*s;U(mx((rr-r*(1-(q.y-y)/h)+.08f*sinf(atan2f(q.x,q.z)*8+i))*.6f,mx(y-q.y,q.y-y-h)),5);}}
 else if(t==2){V k=v(.28f*s,2.1f*s,0);U(cap(q,v(0,0,0),v(.05f,1.1f*s,0),.13f,.1f),7);U(cap(q,v(.05f,1.1f*s,0),k,.1f,.08f),7);for(int i=0;i<8;i++){float a=i*.785f+.3f;V m=add(k,v(cosf(a)*.6f*s,.16f,sinf(a)*.6f*s)),e=add(k,v(cosf(a)*1.15f*s,-.32f,sinf(a)*1.15f*s));U(cap(q,k,m,.1f,.17f),3);U(cap(q,m,e,.17f,.02f),3);}U(len(sub(q,add(k,v(.08f,-.1f,.12f))))-.12f,6);}
 else if(t==3){bz+=1.3f*s;float w=1.7f*s,d=1.1f*s,h=1.45f*s;U(box(sub(q,v(0,h/2,0)),w,h/2,d),20);
  float rf=mx((fabsf(q.z)*.72f+(q.y-h-1.05f*s)*.69f)-.02f,mx(fabsf(q.x)-w-.22f,-(fabsf(q.z)*.72f+(q.y-h-1.05f*s)*.69f)-.2f));rf=mx(rf,h-.32f*s-q.y);U(rf*.95f,13+c);
  U(mx(mx(fabsf(q.x)-w,fabsf(q.z)*.72f+(q.y-h-1.05f*s)*.69f+.05f),h-.1f-q.y),20);
  U(box(sub(q,v(-.55f*s,.5f*s,d)),.3f*s,.5f*s,.06f),8);U(box(sub(q,v(.6f*s,.82f*s,d)),.32f*s,.25f*s,.05f),9);U(box(sub(q,v(.6f*s,.5f*s,d+.06f)),.4f*s,.07f,.1f),21);U(box(sub(q,v(1.05f*s,h+.95f*s,-.2f)),.18f,.5f,.18f),10);}
 else if(t==4){bz+=2.4f;U(box(sub(q,v(0,1.6f,1.7f)),7,1.35f+(sinf(q.x*6)>0?.18f:0),.35f),10);U(box(sub(q,v(0,2.2f,-.4f)),3.9f,2.4f,1.5f),10);U(box(sub(q,v(0,4.75f,-.4f)),4,.22f+(sinf(q.x*7)>0?.16f:0),1.6f),10);
  tower(p,o[1],o[2]-.9f,1.55f,7.2f,2.9f,bz);tower(p,o[1]-3.6f,o[2]-.2f,1.05f,5.4f,2.1f,bz);tower(p,o[1]+3.6f,o[2]-.2f,1.05f,5.4f,2.1f,bz);tower(p,o[1]-7,o[2]+1.4f,1,3.6f,1.8f,bz);tower(p,o[1]+7,o[2]+1.4f,1,3.6f,1.8f,bz);tower(p,o[1]-1.5f,o[2]+1.75f,.62f,3.3f,0,bz);tower(p,o[1]+1.5f,o[2]+1.75f,.62f,3.3f,0,bz);
  U(box(sub(q,v(0,.8f,2.02f)),.72f,.85f,.1f),8);U(box(sub(q,v(0,2.35f,2.12f)),.5f,.5f,.05f),12);for(int i=-1;i<2;i+=2){U(box(sub(q,v(i*2.4f,3.3f,1.12f)),.2f,.4f,.05f),9);U(box(sub(q,v(i*4.6f,1.7f,2.06f)),.3f,.6f,.05f),12);}}
 else if(t==5){bz+=.8f;U(box(sub(q,v(0,.18f,0)),.95f,.18f,.8f),10);for(int i=0;i<4;i++)U(box(sub(q,v(i&1?.66f:-.66f,1.3f,i&2?.5f:-.5f)),.13f,1.2f,.13f),10);float rr=mx(fabsf(q.x)/1.1f,fabsf(q.z)/.95f);U(mx((rr-(1-(q.y-2.5f)/1.1f))*.6f,mx(2.45f-q.y,q.y-3.6f)),11);float r=sqrtf(q.x*q.x+q.z*q.z);U(mx(r-.2f-.2f*ss(1.95f,1.45f,q.y),fabsf(q.y-1.75f)-.35f)*.8f,14+8);U(len(sub(q,v(0,1.36f,0)))-.1f,8);}
 else if(t==6){bz+=.6f;float r=sqrtf(q.x*q.x+q.z*q.z);U(mx(fabsf(r-.6f)-.12f,fabsf(q.y-.3f)-.32f),10);U(mx(r-.5f,fabsf(q.y-.2f)-.05f),23);for(int i=-1;i<2;i+=2)U(cap(q,v(i*.6f,.4f,0),v(i*.6f,1.4f,0),.06f,.06f),6);U(mx(fabsf(q.z)*.7f+(q.y-1.9f)*.7f,mx(fabsf(q.x)-.85f,1.35f-q.y)),6);}
 else if(t==7){bz+=.3f;U((ell(sub(q,v(0,.2f*s,0)),v(.9f*s,.75f*s,.7f*s))-.2f*ns(p.x*2.4f,p.y*2.4f,p.z*2.4f)+.08f)*.7f,24);}
 else if(t==8){U((ell(sub(q,v(0,.3f,0)),v(.55f*s,.45f*s,.45f*s))+.16f*ns(p.x*5,p.y*5,p.z*5)-.07f)*.7f,4);}
 else if(t==9){bz+=.5f;float w=.55f*sqrtf(mx(0,1-q.x*q.x/2.4f));float h=mx(fabsf(q.z)-w,mx(-q.y,q.y-.45f-.08f*q.x*q.x));h=mx(h,-mx(fabsf(q.z)-w+.13f,.25f-q.y));U(h*.7f,6);U(box(sub(q,v(.3f,.42f,0)),.1f,.05f,.45f),21);U(cap(q,v(-.2f,.2f,0),v(-.2f,2.f,0),.05f,.04f),6);U(mx(mx(q.x+.15f-(1.9f-q.y)*.0f-1.f*(1-(q.y-.7f)/1.2f),-.13f-q.x),mx(fabsf(q.z)-.04f,fabsf(q.y-1.3f)-.6f))*.7f,25);}
 else if(t==10){U(cap(q,v(0,0,0),v(0,1.3f,0),.06f,.05f),6);U(len(sub(q,v(0,1.45f,0)))-.17f,9);}
 else if(t==12){bz+=.7f;U(box(sub(q,v(0,.4f,.2f)),1.2f,.4f,.4f),21);for(int i=-1;i<2;i+=2)U(cap(q,v(i*1.15f,0,.5f),v(i*1.15f,1.5f,.5f),.05f,.05f),6);U(mx(mx(fabsf(q.x)-1.35f,fabsf(q.y-1.65f+.35f*q.z)-.07f),fabsf(q.z)-.75f)*.8f,sinf(q.x*7)>0?12:25);for(int i=0;i<6;i++)U(len(sub(q,v(-.9f+i*.36f,.88f,.25f)))-.14f,i&1?12:9);}
 else if(t==13){bz+=1;float a=len(v(q.x,q.y-1.f,0));float ar=mx(q.y<1?fabsf(q.x)-1.75f:a-1.75f,fabsf(q.z)-1.f);U((ar+.25f*ns(p.x*2,p.y*2,p.z*2)-.1f)*.7f,24);U(mx(q.y<1?fabsf(q.x)-1.1f:a-1.1f,fabsf(q.z-.4f)-.72f),26);for(int i=-1;i<2;i+=2){U(cap(q,v(i*1.5f,0,1.2f),v(i*1.5f,1.1f,1.2f),.07f,.06f),6);U(len(sub(q,v(i*1.5f,1.25f,1.2f)))-.19f,9);}}
 else if(t==14){bz+=.4f;U(box(sub(q,v(0,.12f,0)),.55f,.14f,.55f),10);U((cyl(q,.36f,2.f*s)+.1f*ns(p.x*3,p.y*3,p.z*3)+(q.y>2*s-.3f?.15f*ns(p.x*4,1,p.z*4):0))*.8f,10);}}
static float map(V p){float bz=0;float h=at(0,p.x,p.z);float r=h>.3f?h+.9f*(ns(p.x*1.1f,3,p.z*1.1f)-.5f)*ss(.3f,1.6f,h)+.3f*(ns(p.x*3.1f,p.y*2,p.z*3.1f)-.5f)*ss(.3f,1.6f,h):h;D=(p.y-r)*(h>.3f?.42f:.8f);M=h>.32f?2:1;B=0;
 int i=cl(p.x,0,W-1),j=cl(p.z,0,DD-1);for(int k=0;k<nc[j][i];k++)obj(p,O+5*cel[j][i][k]);return D;}
static float tileado(float x){return fabsf(x-floorf(x)-.5f);}
int main(){FILE*f=fopen("ilha.bin","rb");int hd[4];if(fread(hd,4,4,f)!=4)return 1;W=hd[0];DD=hd[1];R=hd[2];N=hd[3];for(int k=0;k<7;k++){A[k]=malloc(4*W*R*DD*R);if(!fread(A[k],4,W*R*DD*R,f))return 1;}O=malloc(20*N);if(!fread(O,20,N,f))return 1;
 for(int j=0;j<DD;j++)for(int i=0;i<W;i++){cel[j][i]=malloc(4*N);for(int k=0;k<N;k++){int t=O[5*k];float r=t==4?9.5f:t==3?2.6f:t==13?2.4f:1.7f;if(fabsf(O[5*k+1]-i-.5f)<r+1.3f&&fabsf(O[5*k+2]-j-.5f)<(t==4?3.6f:r)+1.3f)cel[j][i][nc[j][i]++]=k;}}
 int w=W*16,h=DD*16;unsigned char*C=malloc(w*h*3);unsigned short*Z=malloc(w*h*2);float*T=malloc(4*w*h);int*I=malloc(4*w*h);V L=norm(v(-.62f,.78f,.36f));
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float X=(x+.5f)/16,S=(y+.5f)/16,a=13;int hit=0;for(int i=0;i<400&&a>-.3f;i++){float d=map(v(X,a,S+a));if(d<.006f){hit=1;break;}a-=cl(d*.7f,.004f,.55f);}
  int g=y*w+x;V p=v(X,a,S+a),K;Z[g]=0;I[g]=0;T[g]=a;float co=at(1,X,S);
  if(!hit||(M==1&&at(0,p.x,p.z)<-.02f)){ // mar
   float e=-at(1,X,S+0.f);float dp=cl(e*3.2f,0,1);K=mixv(v(.42f,.84f,.78f),v(.08f,.38f,.56f),powf(dp,.6f));float wv=sinf(S*5+4*ns(X*.6f,0,S*.6f))*.5f+.5f;K=mul(K,.93f+.09f*wv);if(ns(X*1.6f,9,S*4.5f)>.8f)K=mixv(K,v(.85f,.98f,.95f),.4f);
   float fo=e*16+.7f*ns(X*2.2f,5,S*2.2f);if(fo<.75f)K=v(.97f,1,.96f);else if(fo>1.35f&&fo<1.6f)K=mixv(K,v(.95f,1,.97f),.55f);I[g]=-1;T[g]=0;}
  else{int m=M;float bz=B,e=.02f;V n=norm(v(map(add(p,v(e,0,0)))-map(sub(p,v(e,0,0))),map(add(p,v(0,e,0)))-map(sub(p,v(0,e,0))),map(add(p,v(0,0,e)))-map(sub(p,v(0,0,e)))));
   float al=at(6,p.x,p.z);I[g]=m;if(m>2)Z[g]=cl((bz+.02f)*16,1,65000);else if(m==2)Z[g]=cl((p.z+.4f)*16,1,65000);
   float sh=1,s=.08f;for(int i=0;i<40&&s<11;i++){float d=map(add(p,add(mul(n,.05f),mul(L,s))));if(d<.01f){sh=0;break;}s+=cl(d,.04f,.6f);}float ao=cl(map(add(p,mul(n,.35f)))/.26f,.0f,1);
   float na=ns(p.x*1.3f,0,p.z*1.3f),nb=ns(p.x*6,1,p.z*6);
   if(m==1){float pr=at(3,p.x,p.z),fl=at(4,p.x,p.z),es=at(2,p.x,p.z),vi=at(5,p.x,p.z);K=mixv(v(.44f,.64f,.27f),v(.56f,.71f,.32f),na);K=mixv(K,mixv(v(.25f,.46f,.22f),v(.32f,.53f,.25f),na),ss(.2f,.5f,fl));if(p.z<27&&p.x>38)K=mixv(K,v(.52f,.58f,.36f),.6f*ss(28,24,p.z));
    if(nb>.72f)K=mul(K,.86f);else if(nb<.2f)K=mul(K,1.09f);float fh=hsh(floorf(p.x*6),2,floorf(p.z*6));if(pr<.2f&&fh>.985f)K=fh>.995f?v(1,.95f,.7f):fh>.99f?v(.98f,.62f,.62f):v(.95f,.95f,1);
    float ar=pr+.25f*(nb-.5f);if(ar>.42f){K=mixv(v(.95f,.85f,.6f),v(.88f,.75f,.5f),nb);float cc=at(1,p.x,p.z);if(cc<.02f)K=v(.76f,.64f,.44f);}
    if(es<.95f){float pe=ns(p.x*2.6f,4,p.z*3.4f);K=mixv(v(.76f,.63f,.45f),v(.86f,.74f,.54f),pe);if(vi<-1.2f&&p.x<42&&p.x>18&&p.z>30){float tx=tileado(p.x*1.6f+.5f*(((int)floorf(p.z*2))&1)),tz=tileado(p.z*2);K=mul(v(.74f,.7f,.68f),.92f+.16f*hsh(floorf(p.x*1.6f+.5f*(((int)floorf(p.z*2))&1)),1,floorf(p.z*2)));if(tx>.44f||tz>.43f)K=mul(K,.8f);}}else if(es<1.12f&&ar<=.42f)K=mul(K,.82f);}
   else if(m==2){float st=ns(p.x*.8f,p.y*3.4f,p.z*.8f);K=mixv(v(.45f,.39f,.42f),v(.63f,.55f,.5f),st);if(n.y>.72f&&p.y<3.6f)K=v(.42f,.56f,.3f);if(p.y>6.2f+1.4f*na&&n.y>.35f)K=v(.94f,.96f,1);}
   else if(m==3)K=mixv(v(.27f,.52f,.22f),v(.42f,.67f,.27f),nb);else if(m==4)K=mixv(v(.2f,.45f,.25f),v(.33f,.6f,.27f),nb);else if(m==5)K=mixv(v(.13f,.36f,.27f),v(.22f,.5f,.31f),nb);
   else if(m==6)K=v(.47f,.3f,.2f);else if(m==7)K=mul(v(.66f,.5f,.33f),tileado(p.y*3.4f)>.4f?.75f:1);else if(m==8)K=v(.3f,.18f,.13f);else if(m==9)K=v(1,.87f,.45f);
   else if(m==10||m==24){float r=tileado(p.y*2.1f),q=tileado((p.x+p.z)*1.3f+.5f*(((int)floorf(p.y*2.1f))&1));K=mul(m==10?v(.74f,.71f,.76f):v(.55f,.52f,.54f),.86f+.2f*nb);if(m==10&&n.y<.6f&&(r>.44f||q>.45f))K=mul(K,.82f);if(m==24&&n.y>.7f&&nb>.6f)K=v(.42f,.56f,.32f);}
   else if(m==11)K=mul(v(.27f,.38f,.72f),tileado(p.y*2.6f)>.38f?.78f:1);else if(m==12)K=v(.84f,.22f,.27f);
   else if(m>=13&&m<=16){static float rf[4][3]={{.83f,.36f,.27f},{.2f,.62f,.66f},{.5f,.62f,.24f},{.5f,.42f,.62f}};float k=(p.z)*2.9f;int rw=floorf(k);K=mul(v(rf[m-13][0],rf[m-13][1],rf[m-13][2]),tileado(k)>.4f||tileado(p.x*2+.5f*(rw&1))>.45f?.76f:.95f+.1f*hsh(floorf(p.x*2+.5f*(rw&1)),3,rw));}
   else if(m==20){K=v(.95f,.88f,.74f);float lx=p.x-floorf(p.x/1.1f)*1.1f;if(n.z>.5f&&(lx<.1f||tileado(p.y*.75f+.12f)>.46f))K=v(.5f,.33f,.23f);}
   else if(m==21)K=v(.6f,.4f,.25f);else if(m==22)K=v(.95f,.73f,.3f);else if(m==23)K=v(.25f,.6f,.75f);else if(m==25)K=v(.95f,.92f,.85f);else K=v(.07f,.05f,.1f);
   if(m!=9&&m!=26){float l=.40f+.62f*mx(0,dot(n,L))*sh;l*=.62f+.38f*ao;if(m!=1)l=.12f+floorf(l*7+.5f)/7*.9f;else l=sh<.5f?.62f:1.02f*(.86f+.14f*ao);V c=v(K.x*l*1.06f,K.y*l,K.z*l*.93f);float da=cl(1-l,0,1);K=add(c,mul(v(.05f,.07f,.17f),da));}
   (void)al;(void)co;}
  C[3*g]=cl(K.x,0,1)*255;C[3*g+1]=cl(K.y,0,1)*255;C[3*g+2]=cl(K.z,0,1)*255;}
 unsigned char*k=malloc(w*h*3);memcpy(k,C,w*h*3);
 for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){int g=y*w+x;if(I[g]<=1)  {continue;}int dd[4]={1,-1,w,-w},e=0;for(int i=0;i<4;i++){int j=g+dd[i];if(I[j]<=1&&I[g]>2&&i!=2)e=1;else if(I[j]>1&&Z[j]!=Z[g]&&I[g]>2&&Z[j]<Z[g]&&T[g]-T[j]>.25f)e=1;else if(I[g]==I[j]&&T[g]-T[j]>.8f)e=1;}
  if(e){C[3*g]=k[3*g]*.42f;C[3*g+1]=k[3*g+1]*.38f;C[3*g+2]=k[3*g+2]*.5f+10;}}
 fwrite(C,3,w*h,stdout);fwrite(Z,2,w*h,stdout);}
