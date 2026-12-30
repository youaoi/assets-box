// SPDX-FileCopyrightText: youaoi
// SPDX-License-Identifier: CC-BY-SA-4.0
// 陰（AO）の計算。gacha.py が呼ぶ。入力: 三角形の数・点の数・線の本数・届く長さ、三角形（9 つの数）、点と向き（6 つの数）。出力: 点ごとの明るさ 0〜1
//   cc -O3 -fopenmp kage.c -o kage -lm ;  ./kage in.bin out.bin
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef struct{float lo[3],hi[3];int l,n;}Node;
static float*T;static int*I;static float*C;static Node*N;static int nn;
static int cmpa;static int cmp(const void*a,const void*b){float x=C[*(int*)a*3+cmpa],y=C[*(int*)b*3+cmpa];return (x>y)-(x<y);}
static int build(int s,int n){int id=nn++;Node*o=&N[id];for(int k=0;k<3;k++){o->lo[k]=1e30;o->hi[k]=-1e30;}
  for(int i=s;i<s+n;i++)for(int j=0;j<9;j++){float x=T[I[i]*9+j];int k=j%3;o->lo[k]=fminf(o->lo[k],x);o->hi[k]=fmaxf(o->hi[k],x);}
  o->l=s;o->n=n;if(n<=4)return id;int a=0;for(int k=1;k<3;k++)if(o->hi[k]-o->lo[k]>o->hi[a]-o->lo[a])a=k;cmpa=a;qsort(I+s,n,4,cmp);int m=n/2;build(s,m);int r=build(s+m,n-m);N[id].n=0;N[id].l=r;return id;}
static int hit(const float*o,const float*d,float tm){int st[64],sp=0;st[sp++]=0;float iv[3];for(int k=0;k<3;k++)iv[k]=1/(fabsf(d[k])<1e-9f?1e-9f:d[k]);
  while(sp){int id=st[--sp];Node*q=&N[id];float a=0,b=tm;for(int k=0;k<3;k++){float x=(q->lo[k]-o[k])*iv[k],y=(q->hi[k]-o[k])*iv[k];a=fmaxf(a,fminf(x,y));b=fminf(b,fmaxf(x,y));}if(a>b)continue;
    if(!q->n){st[sp++]=id+1;st[sp++]=q->l;continue;}
    for(int i=q->l;i<q->l+q->n;i++){float*t=T+I[i]*9,e1[3],e2[3],p[3],s[3],r[3];for(int k=0;k<3;k++){e1[k]=t[3+k]-t[k];e2[k]=t[6+k]-t[k];s[k]=o[k]-t[k];}
      p[0]=d[1]*e2[2]-d[2]*e2[1];p[1]=d[2]*e2[0]-d[0]*e2[2];p[2]=d[0]*e2[1]-d[1]*e2[0];float det=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2];if(fabsf(det)<1e-14f)continue;det=1/det;
      float u=(s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*det;if(u<0||u>1)continue;r[0]=s[1]*e1[2]-s[2]*e1[1];r[1]=s[2]*e1[0]-s[0]*e1[2];r[2]=s[0]*e1[1]-s[1]*e1[0];
      float v=(d[0]*r[0]+d[1]*r[1]+d[2]*r[2])*det;if(v<0||u+v>1)continue;float x=(e2[0]*r[0]+e2[1]*r[1]+e2[2]*r[2])*det;if(x>1e-5f&&x<tm)return 1;}}
  return 0;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int h[3];float R;if(c<3||!f||fread(h,4,3,f)!=3||fread(&R,4,1,f)!=1)return 1;int nt=h[0],np=h[1],ns=h[2];
  T=malloc(36*(size_t)nt);float*P=malloc(24*(size_t)np),*O=malloc(4*(size_t)np);if(fread(T,36,nt,f)!=(size_t)nt||fread(P,24,np,f)!=(size_t)np)return 1;fclose(f);
  I=malloc(4*(size_t)nt);C=malloc(12*(size_t)nt);N=malloc(sizeof(Node)*(2*(size_t)nt+8));for(int i=0;i<nt;i++){I[i]=i;for(int k=0;k<3;k++)C[i*3+k]=T[i*9+k]+T[i*9+3+k]+T[i*9+6+k];}build(0,nt);
  #pragma omp parallel for schedule(dynamic,256)
  for(int i=0;i<np;i++){float*p=P+i*6,*n=p+3,s=n[2]>=0?1:-1,q=-1/(s+n[2]),e=n[0]*n[1]*q,a[3]={1+s*n[0]*n[0]*q,s*e,-s*n[0]},b[3]={e,s+n[1]*n[1]*q,-n[1]},o[3];int ok=0;
    for(int k=0;k<3;k++)o[k]=p[k]+n[k]*8e-4f;uint32_t z=(uint32_t)i*2654435761u;float j0=(z>>8)*(1.f/16777216.f);
    for(int m=0;m<ns;m++){float u=(m+.5f)/ns,w=m*.61803399f+j0;w-=floorf(w);float r=sqrtf(u),t=6.2831853f*w,x=r*cosf(t),y=r*sinf(t),g=sqrtf(1-u),d[3];for(int k=0;k<3;k++)d[k]=a[k]*x+b[k]*y+n[k]*g;ok+=!hit(o,d,R);}
    O[i]=(float)ok/ns;}
  f=fopen(v[2],"wb");fwrite(O,4,np,f);fclose(f);return 0;}
