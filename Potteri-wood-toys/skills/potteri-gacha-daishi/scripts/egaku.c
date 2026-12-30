// SPDX-FileCopyrightText: youaoi
// SPDX-License-Identifier: CC-BY-SA-4.0
// 小さな光線追跡の描画器。moderu.py が書いた場面ファイルを読み、色・透明度・影・体の番号を書く。
//   gcc -O3 -march=native -ffast-math -fopenmp egaku.c -o egaku -lm ;  ./egaku scene.bin out.bin
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <omp.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V r={x,y,z};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V nrm(V a){float l=sqrtf(dot(a,a));return l>0?mul(a,1/l):a;}
static inline float mx(V a){return fmaxf(a.x,fmaxf(a.y,a.z));}
typedef struct{V p[3],n[3];float uv[6];int mat,obj;}Tri;
typedef struct{V col;float rough;V emi;int tex;int flag;float spec;}Mat;   // flag 1=影だけ受ける 2=光を遮らない
typedef struct{int w,h;float*d;}Tex;
typedef struct{V dir,col;float ang;}Sun;
typedef struct{V pos,col;float r;}Lamp;
typedef struct{float lo[3],hi[3];int l,n;}Node;
static Tri*T;static Mat*M;static Tex*X;static Sun*S;static Lamp*L;static Node*N;static int*I;static float*C;
static int nt,nm,nx,ns,nl,nn;static V envT,envH,envG;
static uint32_t rot(uint32_t x,int k){return x<<k|x>>(32-k);}
typedef struct{uint32_t s[4];}R;
static inline float rnd(R*r){uint32_t t=r->s[1]<<9,x=r->s[0]+r->s[3];r->s[2]^=r->s[0];r->s[3]^=r->s[1];r->s[1]^=r->s[2];r->s[0]^=r->s[3];r->s[2]^=t;r->s[3]=rot(r->s[3],11);return (x>>8)*(1.f/16777216.f);}
static void seed(R*r,uint64_t z){for(int i=0;i<4;i++){z+=0x9e3779b97f4a7c15ull;uint64_t a=z;a=(a^a>>30)*0xbf58476d1ce4e5b9ull;a=(a^a>>27)*0x94d049bb133111ebull;r->s[i]=(uint32_t)(a^a>>31);}}
static int build(int s,int n){int id=nn++;Node*o=&N[id];for(int k=0;k<3;k++){o->lo[k]=1e30;o->hi[k]=-1e30;}
  float cl[3]={1e30,1e30,1e30},ch[3]={-1e30,-1e30,-1e30};
  for(int i=s;i<s+n;i++){Tri*t=&T[I[i]];for(int j=0;j<3;j++){float*q=&t->p[j].x;for(int k=0;k<3;k++){o->lo[k]=fminf(o->lo[k],q[k]);o->hi[k]=fmaxf(o->hi[k],q[k]);}}for(int k=0;k<3;k++){float c=C[I[i]*3+k];cl[k]=fminf(cl[k],c);ch[k]=fmaxf(ch[k],c);}}
  o->l=s;o->n=n;if(n<=3)return id;
  float best=1e30;int ba=-1,bb=0;enum{B=12};
  for(int a=0;a<3;a++){float w=ch[a]-cl[a];if(w<1e-9)continue;int cnt[B]={0};float lo[B][3],hi[B][3];for(int b=0;b<B;b++)for(int k=0;k<3;k++){lo[b][k]=1e30;hi[b][k]=-1e30;}
    for(int i=s;i<s+n;i++){int b=(int)((C[I[i]*3+a]-cl[a])/w*B);if(b>=B)b=B-1;cnt[b]++;Tri*t=&T[I[i]];for(int j=0;j<3;j++){float*q=&t->p[j].x;for(int k=0;k<3;k++){lo[b][k]=fminf(lo[b][k],q[k]);hi[b][k]=fmaxf(hi[b][k],q[k]);}}}
    float ra[B];int rc[B];float l[3]={1e30,1e30,1e30},h[3]={-1e30,-1e30,-1e30};int c=0;
    for(int b=B-1;b>0;b--){for(int k=0;k<3;k++){l[k]=fminf(l[k],lo[b][k]);h[k]=fmaxf(h[k],hi[b][k]);}c+=cnt[b];float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];ra[b]=c?x*y+y*z+z*x:0;rc[b]=c;}
    for(int k=0;k<3;k++){l[k]=1e30;h[k]=-1e30;}c=0;
    for(int b=0;b<B-1;b++){for(int k=0;k<3;k++){l[k]=fminf(l[k],lo[b][k]);h[k]=fmaxf(h[k],hi[b][k]);}c+=cnt[b];if(!c||!rc[b+1])continue;float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];float q=(x*y+y*z+z*x)*c+ra[b+1]*rc[b+1];if(q<best){best=q;ba=a;bb=b;}}}
  int m;if(ba<0)m=s+n/2;else{float w=ch[ba]-cl[ba];int i=s,j=s+n-1;while(i<=j){int b=(int)((C[I[i]*3+ba]-cl[ba])/w*B);if(b>=B)b=B-1;if(b<=bb)i++;else{int t=I[i];I[i]=I[j];I[j]=t;j--;}}m=i;}
  if(m==s||m==s+n)m=s+n/2;
  build(s,m-s);int r=build(m,s+n-m);N[id].n=0;N[id].l=r;return id;}
typedef struct{float t,u,v;int i;}Hit;
static inline float slab(const Node*o,const float*O,const float*D,float tm){float a=0,b=tm;for(int k=0;k<3;k++){float x=(o->lo[k]-O[k])*D[k],y=(o->hi[k]-O[k])*D[k];a=fmaxf(a,fminf(x,y));b=fminf(b,fmaxf(x,y));}return a<=b?a:1e30f;}
static int trace(V o,V d,float tm,int any,Hit*h){float O[3]={o.x,o.y,o.z},D[3]={1/(fabsf(d.x)<1e-12f?1e-12f:d.x),1/(fabsf(d.y)<1e-12f?1e-12f:d.y),1/(fabsf(d.z)<1e-12f?1e-12f:d.z)};
  int st[96],sp=0;st[sp++]=0;h->t=tm;h->i=-1;
  while(sp){int id=st[--sp];Node*q=&N[id];if(slab(q,O,D,h->t)>=1e30f)continue;
    if(q->n){for(int k=q->l;k<q->l+q->n;k++){Tri*t=&T[I[k]];if(any&&(M[t->mat].flag&3))continue;V e1=sub(t->p[1],t->p[0]),e2=sub(t->p[2],t->p[0]),pv=cross(d,e2);float det=dot(e1,pv);if(fabsf(det)<1e-14f)continue;float inv=1/det;V tv=sub(o,t->p[0]);float u=dot(tv,pv)*inv;if(u<0||u>1)continue;V qv=cross(tv,e1);float w=dot(d,qv)*inv;if(w<0||u+w>1)continue;float x=dot(e2,qv)*inv;if(x>1e-5f&&x<h->t){h->t=x;h->u=u;h->v=w;h->i=I[k];if(any)return 1;}}}
    else{int a=id+1,b=q->l;float x=slab(&N[a],O,D,h->t),y=slab(&N[b],O,D,h->t);if(x<y){if(y<1e30f)st[sp++]=b;if(x<1e30f)st[sp++]=a;}else{if(x<1e30f)st[sp++]=a;if(y<1e30f)st[sp++]=b;}}}
  return h->i>=0;}
static V env(V d){float y=d.y;if(y>0){float k=sqrtf(y);return add(mul(envH,1-k),mul(envT,k));}float k=fminf(1,-y*3);return add(mul(envH,1-k),mul(envG,k));}
static void basis(V n,V*a,V*b){float s=n.z>=0?1:-1,c=-1/(s+n.z),e=n.x*n.y*c;*a=v(1+s*n.x*n.x*c,s*e,-s*n.x);*b=v(e,s+n.y*n.y*c,-n.y);}
static V coss(V n,R*r){float a=6.2831853f*rnd(r),q=rnd(r),s=sqrtf(q);V x,y;basis(n,&x,&y);return nrm(add(add(mul(x,s*cosf(a)),mul(y,s*sinf(a))),mul(n,sqrtf(1-q))));}
static V cone(V n,float ang,R*r){float a=6.2831853f*rnd(r),c=1-rnd(r)*(1-cosf(ang)),s=sqrtf(fmaxf(0,1-c*c));V x,y;basis(n,&x,&y);return add(add(mul(x,s*cosf(a)),mul(y,s*sinf(a))),mul(n,c));}
static V tex(int i,float u,float w){Tex*t=&X[i];u-=floorf(u);w-=floorf(w);float x=u*t->w-.5f,y=w*t->h-.5f;int a=(int)floorf(x),b=(int)floorf(y);float fx=x-a,fy=y-b;V r=v(0,0,0);for(int j=0;j<2;j++)for(int k=0;k<2;k++){float*q=t->d+3*(((b+j+t->h)%t->h)*t->w+(a+k+t->w)%t->w);float z=(k?fx:1-fx)*(j?fy:1-fy);r=add(r,mul(v(q[0],q[1],q[2]),z));}return r;}
static inline float fres(float f0,float c){float m=1-c;float m2=m*m;return f0+(1-f0)*m2*m2*m;}
static V brdf(V n,V vo,V l,V alb,float ro,float f0){float nl=dot(n,l),nv=fmaxf(1e-3f,dot(n,vo));if(nl<=0)return v(0,0,0);V h=nrm(add(vo,l));float nh=dot(n,h),vh=fmaxf(0,dot(vo,h));float a=ro*ro,a2=a*a,d=nh*nh*(a2-1)+1;float D=a2/(3.14159f*d*d);float k=a/2,G=1/((nl*(1-k)+k)*(nv*(1-k)+k)*4);float F=fres(f0,vh);float s=D*G*F;return add(mul(alb,(1-F)/3.14159f),v(s,s,s));}
static V shade(V o,V d,R*r,float*alpha,float*sh,int*obj,float*sun,float*sut){V out=v(0,0,0),th=v(1,1,1);*alpha=1;*sh=0;*obj=-1;int got=0;float gs=0,gt=0;
  for(int dep=0;dep<6;dep++){Hit h;if(!trace(o,d,1e30f,0,&h)){if(!dep){*alpha=0;if(got){*sun=gs;*sut=gt;*sh=1;}return out;}V e=env(d);return add(out,had(th,e));}
    Tri*t=&T[h.i];Mat*m=&M[t->mat];float w=1-h.u-h.v;V p=add(add(mul(t->p[0],w),mul(t->p[1],h.u)),mul(t->p[2],h.v));V gn=nrm(cross(sub(t->p[1],t->p[0]),sub(t->p[2],t->p[0])));V n=nrm(add(add(mul(t->n[0],w),mul(t->n[1],h.u)),mul(t->n[2],h.v)));
    if(!dep)*obj=t->obj;
    if(dot(gn,n)<0)gn=mul(gn,-1);if(dot(gn,d)>0){gn=mul(gn,-1);n=mul(n,-1);}if(dot(n,d)>-1e-3f)n=nrm(add(n,mul(d,-(dot(n,d)+1e-3f))));
    if(mx(m->emi)>0){if(!dep)out=add(out,had(th,m->emi));if(m->flag&2&&dep){return out;}}
    // 粗い面でも影の境目がかくつかない置き場所
    V q=v(0,0,0);float bw[3]={w,h.u,h.v};for(int k=0;k<3;k++){V tn=t->n[k];if(dot(tn,n)<0)tn=mul(tn,-1);V e=sub(p,t->p[k]);float z=dot(e,tn);if(z<0)e=sub(e,mul(tn,z));q=add(q,mul(add(t->p[k],e),bw[k]));}
    V po=add(q,mul(gn,1e-4f)),pt=add(p,mul(gn,1e-4f));if(dot(sub(po,pt),gn)<0)po=pt;
    if(m->flag&1&&!dep){if(got){if(++got>40){*alpha=0;return out;}o=add(p,mul(d,1e-4f));dep--;continue;}float un=0,oc=0;for(int i=0;i<ns;i++){V l=cone(S[i].dir,S[i].ang,r);float c=dot(n,l);if(c<=0)continue;float e=c*mx(S[i].col);Hit g;un+=e;if(!trace(pt,l,1e30f,1,&g))oc+=e;}
      for(int i=0;i<4;i++){V l=coss(n,r);float e=mx(env(l))*3.14159f/4;Hit g;un+=e;if(!trace(pt,l,1e30f,1,&g))oc+=e;}gs=un;gt=oc;got=1;o=add(p,mul(d,1e-4f));dep--;continue;}      // 影の板は、向こうの物を隠さない
    V alb=m->col;if(m->tex>=0){V x=tex(m->tex,w*t->uv[0]+h.u*t->uv[2]+h.v*t->uv[4],w*t->uv[1]+h.u*t->uv[3]+h.v*t->uv[5]);alb=had(alb,x);}
    V vo=mul(d,-1);
    for(int i=0;i<ns;i++){V l=cone(S[i].dir,S[i].ang,r);float c=dot(n,l);if(c<=0||dot(gn,l)<=0)continue;Hit g;if(trace(po,l,1e30f,1,&g))continue;out=add(out,had(th,had(S[i].col,mul(brdf(n,vo,l,alb,m->rough,m->spec),c))));}
    for(int i=0;i<nl;i++){V z=v(rnd(r)-.5f,rnd(r)-.5f,rnd(r)-.5f);V e=sub(add(L[i].pos,mul(nrm(z),L[i].r)),pt);float d2=dot(e,e),dl=sqrtf(d2);V l=mul(e,1/dl);float c=dot(n,l);if(c<=0||dot(gn,l)<=0)continue;Hit g;if(trace(po,l,dl*.999f,1,&g))continue;V b=mul(brdf(n,vo,l,alb,m->rough,m->spec),c/fmaxf(d2,L[i].r*L[i].r));out=add(out,had(th,had(L[i].col,b)));}
    float F=fres(m->spec,fmaxf(0,dot(n,vo))),ps=fminf(.5f,F*1.5f+.02f);
    if(rnd(r)<ps){float a=m->rough*m->rough,x=rnd(r),c=sqrtf((1-x)/(1+(a*a-1)*x)),s=sqrtf(fmaxf(0,1-c*c)),f=6.2831853f*rnd(r);V A,Bb;basis(n,&A,&Bb);V hh=nrm(add(add(mul(A,s*cosf(f)),mul(Bb,s*sinf(f))),mul(n,c)));d=sub(mul(hh,2*dot(vo,hh)),vo);if(dot(gn,d)<=0)return out;th=mul(th,F/ps);}
    else{d=coss(n,r);if(dot(gn,d)<=0)return out;th=mul(had(th,alb),(1-F)/(1-ps));}
    o=po;if(dep>1){float p2=fminf(.95f,mx(th));if(rnd(r)>p2)return out;th=mul(th,1/p2);}}
  return out;}
#define RD(p,n) do{if(fread(p,sizeof(*(p)),n,f)!=(size_t)(n)){fprintf(stderr,"場面ファイルが短い\n");return 1;}}while(0)
int main(int ac,char**av){FILE*f=fopen(av[1],"rb");if(!f)return 1;int hd[9];RD(hd,9);nt=hd[0];nm=hd[1];nx=hd[2];ns=hd[3];nl=hd[4];int W=hd[5],H=hd[6],spp=hd[7],th=hd[8];
  float cam[14];RD(cam,14);float ev[9];RD(ev,9);envT=v(ev[0],ev[1],ev[2]);envH=v(ev[3],ev[4],ev[5]);envG=v(ev[6],ev[7],ev[8]);
  T=malloc(sizeof(Tri)*nt);float*b=malloc(4*24*(size_t)nt);int*mi=malloc(8*(size_t)nt);RD(b,24*(size_t)nt);RD(mi,2*(size_t)nt);C=malloc(12*(size_t)nt);I=malloc(4*(size_t)nt);
  for(int i=0;i<nt;i++){float*q=b+24*i;for(int k=0;k<3;k++){T[i].p[k]=v(q[k*3],q[k*3+1],q[k*3+2]);T[i].n[k]=v(q[9+k*3],q[10+k*3],q[11+k*3]);}memcpy(T[i].uv,q+18,24);T[i].mat=mi[i*2];T[i].obj=mi[i*2+1];I[i]=i;for(int k=0;k<3;k++)C[i*3+k]=(q[k]+q[3+k]+q[6+k])/3;}
  M=malloc(sizeof(Mat)*nm);for(int i=0;i<nm;i++){float q[8];int g[2];RD(q,8);RD(g,2);M[i].col=v(q[0],q[1],q[2]);M[i].rough=q[3];M[i].emi=v(q[4],q[5],q[6]);M[i].spec=q[7];M[i].tex=g[0];M[i].flag=g[1];}
  X=malloc(sizeof(Tex)*(nx+1));for(int i=0;i<nx;i++){int g[2];RD(g,2);X[i].w=g[0];X[i].h=g[1];X[i].d=malloc(12*(size_t)g[0]*g[1]);RD(X[i].d,3*(size_t)g[0]*g[1]);}
  S=malloc(sizeof(Sun)*(ns+1));for(int i=0;i<ns;i++){float q[7];RD(q,7);S[i].dir=nrm(v(q[0],q[1],q[2]));S[i].col=v(q[3],q[4],q[5]);S[i].ang=q[6];}
  L=malloc(sizeof(Lamp)*(nl+1));for(int i=0;i<nl;i++){float q[7];RD(q,7);L[i].pos=v(q[0],q[1],q[2]);L[i].col=v(q[3],q[4],q[5]);L[i].r=q[6];}fclose(f);
  N=malloc(sizeof(Node)*2*(size_t)nt+64);build(0,nt);
  // cam: 位置3 向き3 上3 縦の画角 絞り ピント 画面のずれx y（-1〜1）
  V o=v(cam[0],cam[1],cam[2]),fw=nrm(sub(v(cam[3],cam[4],cam[5]),o)),rt=nrm(cross(fw,v(cam[6],cam[7],cam[8]))),up=cross(rt,fw);float hh=tanf(cam[9]/2),ap=cam[10],fo=cam[11];
  float*P=calloc((size_t)W*H*6,4);if(th>0)omp_set_num_threads(th);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){R r;seed(&r,((uint64_t)y<<32)+x+7);V c=v(0,0,0);float A=0,sa=0,su=0,so=0;int id=-1;
    for(int s=0;s<spp;s++){float jx=rnd(&r)+rnd(&r)-.5f,jy=rnd(&r)+rnd(&r)-.5f;if(!s)jx=jy=.5f;float px=((x+jx)/W*2-1)*hh*W/H+cam[12]*hh*W/H,py=(1-(y+jy)/H*2)*hh+cam[13]*hh;V d=add(add(fw,mul(rt,px)),mul(up,py));V oo=o;if(ap>0){V fp=add(o,mul(d,fo));float a=6.2831853f*rnd(&r),q=ap*sqrtf(rnd(&r));oo=add(o,add(mul(rt,q*cosf(a)),mul(up,q*sinf(a))));d=sub(fp,oo);}d=nrm(d);
      float a,sh,un=0,oc=0;int ob;V k=shade(oo,d,&r,&a,&sh,&ob,&un,&oc);float m=mx(k);if(m>12)k=mul(k,12/m);c=add(c,k);A+=a;sa+=sh;su+=un;so+=oc;if(!s)id=ob;}
    float*q=P+6*((size_t)y*W+x);float z=1.f/spp;q[0]=c.x*z;q[1]=c.y*z;q[2]=c.z*z;q[3]=A*z;q[4]=su>0?(1-so/su)*sa*z:0;q[5]=id;}
  f=fopen(av[2],"wb");fwrite(P,4,(size_t)W*H*6,f);fclose(f);return 0;}
