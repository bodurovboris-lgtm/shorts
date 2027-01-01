/* r3d: a small offline film renderer. "r3d build" meshes the SDF parts; "r3d render" reads frames on stdin, writes rgb24 1080x1920. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "parts.h"
#define OW 1080
#define OH 1920
#define RW 2160
#define RH 3840
#define SM 4096
typedef struct{float p[3],n[3],ao,uv[2];int mat;}Vtx;
typedef struct{char name[32];Vtx*v;int*t;int nv,nt,part,twosided;}Mesh;
static Part parts[512];static int NPART;static Mesh meshes[640];static int NMESH;
#define die(...) do{fprintf(stderr,__VA_ARGS__);exit(1);}while(0)
/* ================= meshing (surface nets) ================= */
static H pm(const Part*q,float x,float y,float z){return part_map(q,V(x,y,z));}
static void build_part(const Part*q,Mesh*M){
 float vs=q->vs;int nx=(int)ceilf((q->hi[0]-q->lo[0])/vs)+1,ny=(int)ceilf((q->hi[1]-q->lo[1])/vs)+1,nz=(int)ceilf((q->hi[2]-q->lo[2])/vs)+1;
 size_t N=(size_t)nx*ny*nz;float*f=malloc(N*sizeof(float));for(size_t i=0;i<N;i++)f[i]=NAN;
 #define ID(i,j,k) ((size_t)(i)+(size_t)nx*((j)+(size_t)ny*(k)))
 const int B=8;int bx=(nx+B-1)/B,by=(ny+B-1)/B,bz=(nz+B-1)/B;float*bc=malloc(sizeof(float)*bx*by*bz);char*near=calloc(bx*by*bz,1);
 for(int c=0;c<bz;c++)for(int b=0;b<by;b++)for(int a=0;a<bx;a++){float d=pm(q,q->lo[0]+(a*B+B*.5f)*vs,q->lo[1]+(b*B+B*.5f)*vs,q->lo[2]+(c*B+B*.5f)*vs).d;
   bc[a+bx*(b+by*c)]=d;near[a+bx*(b+by*c)]=fabsf(d)<B*vs*1.25f;}
 #pragma omp parallel for schedule(dynamic,1)
 for(int c=0;c<bz;c++)for(int b=0;b<by;b++)for(int a=0;a<bx;a++){if(!near[a+bx*(b+by*c)])continue;
   for(int k=c*B;k<=(c+1)*B&&k<nz;k++)for(int j=b*B;j<=(b+1)*B&&j<ny;j++)for(int i=a*B;i<=(a+1)*B&&i<nx;i++){float d=pm(q,q->lo[0]+i*vs,q->lo[1]+j*vs,q->lo[2]+k*vs).d;f[ID(i,j,k)]=d==0?1e-7f:d;}}
 for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)if(isnan(f[ID(i,j,k)]))f[ID(i,j,k)]=bc[i/B+bx*(j/B+by*(k/B))];
 /* make the outer shell positive so meshes close */
 for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)if(!i||!j||!k||i==nx-1||j==ny-1||k==nz-1)f[ID(i,j,k)]=fabsf(f[ID(i,j,k)])+1e-4f;
 int*cv=malloc(N*sizeof(int));memset(cv,-1,N*sizeof(int));
 int cap_=1<<16,nv=0;Vtx*v=malloc(cap_*sizeof(Vtx));
 for(int k=0;k<nz-1;k++)for(int j=0;j<ny-1;j++)for(int i=0;i<nx-1;i++){
   float c[8];int in=0;for(int o=0;o<8;o++){c[o]=f[ID(i+(o&1),j+(o>>1&1),k+(o>>2))];if(c[o]<0)in++;}
   if(!in||in==8)continue;float s[3]={0,0,0};int cnt=0;
   for(int o=0;o<8;o++)for(int ax=0;ax<3;ax++){int o2=o|(1<<ax);if(o2==o)continue;if((c[o]<0)==(c[o2]<0))continue;float t=c[o]/(c[o]-c[o2]);
      float p[3]={(o&1),(o>>1&1),(o>>2)};p[ax]+=t;s[0]+=p[0];s[1]+=p[1];s[2]+=p[2];cnt++;}
   if(nv==cap_){cap_*=2;v=realloc(v,cap_*sizeof(Vtx));}
   Vtx*w=&v[nv];w->p[0]=q->lo[0]+(i+s[0]/cnt)*vs;w->p[1]=q->lo[1]+(j+s[1]/cnt)*vs;w->p[2]=q->lo[2]+(k+s[2]/cnt)*vs;cv[ID(i,j,k)]=nv++;}
 int tc=1<<17,nt=0;int*t=malloc(tc*3*sizeof(int));
 for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){
   float a=f[ID(i,j,k)];
   for(int ax=0;ax<3;ax++){int d[3]={0,0,0};d[ax]=1;float b=f[ID(i+d[0],j+d[1],k+d[2])];if((a<0)==(b<0))continue;
     int u=(ax+1)%3,w=(ax+2)%3;int q4[4];static const int off[4][2]={{-1,-1},{0,-1},{0,0},{-1,0}};
     for(int e=0;e<4;e++){int c[3]={i,j,k};c[u]+=off[e][0];c[w]+=off[e][1];q4[e]=cv[ID(c[0],c[1],c[2])];}
     if(q4[0]<0||q4[1]<0||q4[2]<0||q4[3]<0)continue;
     if(nt+2>tc){tc*=2;t=realloc(t,tc*3*sizeof(int));}
     if(a<0){int x[6]={q4[0],q4[1],q4[2],q4[0],q4[2],q4[3]};memcpy(t+nt*3,x,sizeof x);}else{int x[6]={q4[0],q4[2],q4[1],q4[0],q4[3],q4[2]};memcpy(t+nt*3,x,sizeof x);}nt+=2;}}
 /* snap to the surface, normals, materials, ambient occlusion */
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<nv;i++){v3 p=V(v[i].p[0],v[i].p[1],v[i].p[2]);const float e=vs*.35f;
   v3 k1={e,-e,-e},k2={-e,-e,e},k3={-e,e,-e},k4={e,e,e};v3 n;
   for(int it=0;it<2;it++){float d1=part_map(q,add(p,k1)).d,d2=part_map(q,add(p,k2)).d,d3=part_map(q,add(p,k3)).d,d4=part_map(q,add(p,k4)).d;
     n=nrm(add(add(mul(k1,d1),mul(k2,d2)),add(mul(k3,d3),mul(k4,d4))));
     if(it==0){float d=part_map(q,p).d;p=sub(p,mul(n,clampf(d,-vs*.5f,vs*.5f)));}}
   H h=part_map(q,add(p,mul(n,-.001f)));v[i].mat=h.m;
   float o=0,s=1;for(int j=1;j<=5;j++){float hh=.035f*j*j*.45f+.015f;o+=mx(0,hh-part_map(q,add(p,mul(n,hh))).d)*s;s*=.72f;}
   v[i].p[0]=p.x;v[i].p[1]=p.y;v[i].p[2]=p.z;v[i].n[0]=n.x;v[i].n[1]=n.y;v[i].n[2]=n.z;v[i].ao=clampf(1-1.6f*o,0,1);v[i].uv[0]=v[i].uv[1]=0;}
 free(f);free(cv);free(bc);free(near);
 strcpy(M->name,q->name);M->v=v;M->t=t;M->nv=nv;M->nt=nt;M->twosided=0;
}
/* ================= parametric sheets ================= */
static Mesh*grid(const char*name,int nx,int ny,int mat,void(*fn)(float u,float v,float*p)){
 Mesh*M=&meshes[NMESH++];snprintf(M->name,32,"%s",name);M->nv=(nx+1)*(ny+1);M->nt=nx*ny*2;M->v=calloc(M->nv,sizeof(Vtx));M->t=malloc(M->nt*3*sizeof(int));M->part=-1;M->twosided=1;
 for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){Vtx*w=&M->v[j*(nx+1)+i];float u=(float)i/nx,vv=(float)j/ny;fn(u,vv,w->p);w->uv[0]=u;w->uv[1]=vv;w->ao=1;w->mat=mat;
   float a[3],b[3],c[3],d[3];float e=.002f;fn(u+e,vv,a);fn(u-e,vv,b);fn(u,vv+e,c);fn(u,vv-e,d);
   v3 du=V(a[0]-b[0],a[1]-b[1],a[2]-b[2]),dv=V(c[0]-d[0],c[1]-d[1],c[2]-d[2]),n=nrm(cross(dv,du));w->n[0]=n.x;w->n[1]=n.y;w->n[2]=n.z;}
 int k=0;for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){int a=j*(nx+1)+i,b=a+1,c=a+nx+1,d=c+1;int x[6]={a,c,b,b,c,d};memcpy(M->t+k,x,sizeof x);k+=6;}
 return M;}
static void f_quad(float u,float v,float*p){p[0]=u-.5f;p[1]=.5f-v;p[2]=0;}
static void f_scroll(float u,float v,float*p){p[0]=u-.5f;p[1]=.5f-v;p[2]=.035f*cosf((u-.5f)*3.14159f*2)+.008f*sinf(v*9+u*5);}
static void f_bill(float u,float v,float*p){p[0]=u-.5f;p[1]=(.5f-v)*.5f;p[2]=.06f*sinf(u*6.283f);}
static void f_ground(float u,float v,float*p){p[0]=(u-.5f)*80;p[1]=0;p[2]=18-v*100;}
static void f_wall(float u,float v,float*p){p[0]=(u-.5f)*30;p[1]=(1-v)*18-1;p[2]=0;}
static void f_sea(float u,float v,float*p){p[0]=(u-.5f)*70;p[1]=0;p[2]=14-v*v*90-v*6;}
static void f_falls(float u,float v,float*p){float a=(u-.5f)*2.3f;float lip=v<.09f?(.09f-v):0;
 p[0]=sinf(a)+.006f*sinf(u*210);p[1]=1-v-lip*lip*3.2f;p[2]=-cosf(a)+.13f*sqrtf(v)-lip*1.3f+.022f*sinf(u*47)*sinf(v*7+u*5)+.012f*sinf(u*131+v*3);}
static void f_flag(float u,float v,float*p){p[0]=u*1.6f;p[1]=.5f-v;p[2]=0;}
static void f_sail(float u,float v,float*p){float w=1.25f-.25f*(1-v);p[0]=(u-.5f)*2*w*.01f+.26f*sinf(u*3.14159f)*sinf(v*2.9f+.12f);p[1]=-v*2.2f;p[2]=(u-.5f)*2*w;}
static void f_frond(float u,float v,float*p){ /* u along the leaf, v across */
 float L=u*3.2f,w=.62f*sinf(u*3.0f+.08f)*(1-u*.2f);float jag=1-.55f*(1-fabsf(fmodf(u*17,1)-.5f)*2)*fabsf(v-.5f)*2;
 p[0]=L;p[1]=.9f*sinf(u*2.1f)-u*u*1.35f-fabsf(v-.5f)*w*.5f;p[2]=(v-.5f)*2*w*jag;}
static void f_broad(float u,float v,float*p){float w=.55f*powf(sinf(u*3.0f+.09f),.8f);p[0]=u*1.8f;p[1]=.5f*sinf(u*2.4f)-u*u*.5f+fabsf(v-.5f)*w*.55f;p[2]=(v-.5f)*2*w;}
static float pn(float x,float z){return sinf(x*.53f+z*.31f)*sinf(z*.47f-x*.22f)+.5f*sinf(x*1.31f-z*.9f)*sinf(z*1.57f+x*.6f)+.22f*sinf(x*3.7f+z*2.9f)*sinf(z*4.1f-x*3.3f);}
static void f_peak(float u,float v,float*p){float a=u*6.2831853f,r=v*v*34+v*14;float x=cosf(a)*r,z=sinf(a)*r;
 float out=mx(0,r-8.8f);float y=-.04f-powf(out,1.12f)*.52f+pn(x,z)*(out>0?mn(out*.28f,1.7f):0)+(out>0?mn(out,1)*.16f*pn(x*3,z*3):.012f*pn(x*5,z*5));
 p[0]=x;p[1]=y;p[2]=z;}
static void f_cap(float u,float v,float*p){float a=u*6.2831853f,r=v*8.0f;float x=cosf(a)*r,z=sinf(a)*r;float k=1-v*v;
 p[0]=x;p[1]=.02f+k*(1.9f+.35f*pn(x*1.4f,z*1.4f))+(1-v)*v*1.1f*pn(x*2.3f,z*2.3f);p[2]=z;}
static void f_hill(float u,float v,float*p){float x=u*2-1,z=v*2-1,r=sqrtf(x*x+z*z);float h=mx(0,1-r);h=powf(h,1.25f)*(1+.22f*sinf(x*7+z*3)*sinf(z*9-x*2)+.09f*sinf(x*19)*sinf(z*17));p[0]=x;p[1]=h;p[2]=z;}
static void param_meshes(void){
 grid("quad",32,32,M_TEX,f_quad);grid("scroll",48,32,M_TEX,f_scroll);grid("bill",24,12,M_TEX,f_bill);
 grid("g_cobble",160,200,M_COBBLE,f_ground);grid("g_sand",160,200,M_SAND,f_ground);grid("g_grass",160,200,M_GRASS,f_ground);grid("g_wood",80,100,M_WOOD,f_ground);grid("g_marble",80,100,M_MARBLE,f_ground);
 grid("w_wood",30,20,M_WOOD2,f_wall);grid("w_stone",30,20,M_STONE,f_wall);grid("w_curtain",300,4,M_CURTAIN,f_wall);
 grid("sea",220,170,M_SEA,f_sea);grid("falls",420,80,M_FALL,f_falls);grid("flag",60,36,M_FLAG,f_flag);grid("sail",30,30,M_SAIL,f_sail);
 grid("frond",120,6,M_LEAF,f_frond);grid("broad",30,8,M_LEAF2,f_broad);grid("hill_green",80,80,M_LEAF2,f_hill);grid("hill_rock",80,80,M_MOUNT,f_hill);grid("bz_peak",220,150,M_ROCK,f_peak);grid("bz_capm",140,60,M_ROCK,f_cap);
}
/* ================= storage ================= */
static void save_all(void){
 FILE*f=fopen("mesh/all.bin","wb");fwrite(&NPART,4,1,f);for(int i=0;i<NPART;i++){Mesh*M=&meshes[i];fwrite(M->name,1,32,f);fwrite(&M->nv,4,1,f);fwrite(&M->nt,4,1,f);fwrite(M->v,sizeof(Vtx),M->nv,f);fwrite(M->t,12,M->nt,f);}fclose(f);}
static void load_all(void){
 FILE*f=fopen("mesh/all.bin","rb");if(!f)die("run r3d build first\n");int n;if(fread(&n,4,1,f)!=1||n!=NPART)die("mesh cache is stale\n");
 for(int i=0;i<n;i++){Mesh*M=&meshes[i];if(fread(M->name,1,32,f)!=32||fread(&M->nv,4,1,f)!=1||fread(&M->nt,4,1,f)!=1)die("bad cache\n");M->v=malloc(sizeof(Vtx)*M->nv);M->t=malloc(12*M->nt);
   if(fread(M->v,sizeof(Vtx),M->nv,f)!=(size_t)M->nv||fread(M->t,12,M->nt,f)!=(size_t)M->nt)die("bad cache\n");M->part=i;M->twosided=0;}fclose(f);NMESH=n;}
/* ================= frame data ================= */
typedef struct{int mesh,pal,tex,deform,flags;float p[4],M[12];}Inst;
static float E[256];static float*PAL;static int NPAL;static unsigned char*TEXD[160];static int TW[160],TH[160],NTEX;
static float lin8[256];
static inline float tolin(float c){return powf(mx(c,0),2.2f);}
static inline float hash3(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*1274126177u;h=(h^(h>>13))*1103515245u;return (float)((h>>12)&4095)/4095.f;}
static float vnoise(float x,float y,float z){int ix=(int)floorf(x),iy=(int)floorf(y),iz=(int)floorf(z);float fx=x-ix,fy=y-iy,fz=z-iz;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 float a=hash3(ix,iy,iz),b=hash3(ix+1,iy,iz),c=hash3(ix,iy+1,iz),d=hash3(ix+1,iy+1,iz),e=hash3(ix,iy,iz+1),f=hash3(ix+1,iy,iz+1),g=hash3(ix,iy+1,iz+1),h=hash3(ix+1,iy+1,iz+1);
 return (a+(b-a)*fx)*(1-fy)*(1-fz)+(c+(d-c)*fx)*fy*(1-fz)+(e+(f-e)*fx)*(1-fy)*fz+(g+(h-g)*fx)*fy*fz;}
/* ================= buffers ================= */
static float*zb,*bu,*bv;static uint32_t*ib,*tb;static float*gal,*gn;static unsigned char*gm;static float*gao,*hdr,*smap,*ssao;
typedef struct{float wx,wy,wz,sx,sy,iz;}PV;
static PV*pv;static size_t pvcap;static size_t*pvoff;static Inst*inst;static int ninst,icap;
static v3 eye,fw,rt,up;static float focal,cx_,cy_;
static inline v3 xf(const float*M,v3 p){return V(M[0]*p.x+M[1]*p.y+M[2]*p.z+M[3],M[4]*p.x+M[5]*p.y+M[6]*p.z+M[7],M[8]*p.x+M[9]*p.y+M[10]*p.z+M[11]);}
static float seawave(float x,float z,float t,float amp){return amp*(.28f*sinf(x*.55f+t*1.5f+z*.22f)+.2f*sinf(z*.9f+t*2.1f-x*.2f)+.09f*sinf(x*1.7f-t*2.6f+z*1.1f)+.04f*sinf(x*3.9f+z*3.1f+t*4));}
static void deform(const Inst*I,const Vtx*v,v3*p){
 float t=E[59];
 if(I->deform==1){float k=v->uv[0];p->z+=sinf(k*7-t*6+v->uv[1]*2)*.14f*k;p->y+=sinf(k*5-t*5)*.06f*k-k*k*.08f;}
 else if(I->deform==3){float k=v->uv[0];p->y+=sinf(t*1.7f+I->p[0]+k*2)*.14f*k*k;p->z+=sinf(t*1.3f+I->p[0]*2)*.1f*k*k;}
 else if(I->deform==4){float b=sinf(v->uv[0]*3.14159f)*sinf(v->uv[1]*3.14159f);p->x+=b*(.14f*sinf(t*2.3f+v->uv[1]*3+I->p[0])+.06f*sinf(t*5+v->uv[0]*6));}
 else if(I->deform==6){p->x+=(sinf(p->y*5.f+t*2.4f)+.45f*sinf(p->y*13.f-t*3.8f+p->x*.7f))*I->p[0];}
 else if(I->deform==5){p->z+=sinf(v->uv[0]*6+t*7+I->p[0])*I->p[1]+sinf(v->uv[1]*5-t*5)*I->p[1]*.5f;}
}
static void transform_inst(int i){
 Inst*I=&inst[i];Mesh*M=&meshes[I->mesh];PV*o=pv+pvoff[i];
 for(int k=0;k<M->nv;k++){Vtx*v=&M->v[k];v3 p=V(v->p[0],v->p[1],v->p[2]);if(I->deform&&I->deform!=2)deform(I,v,&p);v3 w=xf(I->M,p);
  if(I->deform==2)w.y+=seawave(w.x,w.z,E[59],I->p[0]);
  v3 d=sub(w,eye);float z=dot(d,fw);o[k].wx=w.x;o[k].wy=w.y;o[k].wz=w.z;
  if(z>.3f){float iz=1/z;o[k].sx=cx_+focal*dot(d,rt)*iz;o[k].sy=cy_-focal*dot(d,up)*iz;o[k].iz=iz;}else o[k].iz=-1;}
}
static float det3(const float*M){return M[0]*(M[5]*M[10]-M[6]*M[9])-M[1]*(M[4]*M[10]-M[6]*M[8])+M[2]*(M[4]*M[9]-M[5]*M[8]);}
static void raster_band(int y0,int y1){
 for(int i=0;i<ninst;i++){Inst*I=&inst[i];Mesh*M=&meshes[I->mesh];PV*o=pv+pvoff[i];
  float cull=M->twosided?0:(det3(I->M)>0?1.f:-1.f);
  for(int t=0;t<M->nt;t++){const PV*a=&o[M->t[3*t]],*b=&o[M->t[3*t+1]],*c=&o[M->t[3*t+2]];
   if(a->iz<0||b->iz<0||c->iz<0)continue;
   float miny=mn(a->sy,mn(b->sy,c->sy)),maxy=mx(a->sy,mx(b->sy,c->sy));int iy0=(int)ceilf(miny-.5f),iy1=(int)floorf(maxy-.5f);if(iy0<y0)iy0=y0;if(iy1>=y1)iy1=y1-1;if(iy0>iy1)continue;
   float area=(b->sx-a->sx)*(c->sy-a->sy)-(b->sy-a->sy)*(c->sx-a->sx);
   if(area==0||(cull!=0&&area*cull>0))continue;
   float minx=mn(a->sx,mn(b->sx,c->sx)),maxx=mx(a->sx,mx(b->sx,c->sx));int ix0=(int)ceilf(minx-.5f),ix1=(int)floorf(maxx-.5f);if(ix0<0)ix0=0;if(ix1>=RW)ix1=RW-1;if(ix0>ix1)continue;
   float ia=1/area;
   float e0x=-(c->sy-b->sy)*ia,e0y=(c->sx-b->sx)*ia,e1x=-(a->sy-c->sy)*ia,e1y=(a->sx-c->sx)*ia;
   float px=ix0+.5f,py=iy0+.5f;
   float w0r=((c->sx-b->sx)*(py-b->sy)-(c->sy-b->sy)*(px-b->sx))*ia,w1r=((a->sx-c->sx)*(py-c->sy)-(a->sy-c->sy)*(px-c->sx))*ia;
   for(int y=iy0;y<=iy1;y++,w0r+=e0y,w1r+=e1y){float w0=w0r,w1=w1r;size_t q=(size_t)y*RW+ix0;
    for(int x=ix0;x<=ix1;x++,w0+=e0x,w1+=e1x,q++){float w2=1-w0-w1;if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue;
      float iz=w0*a->iz+w1*b->iz+w2*c->iz;if(iz<=zb[q])continue;zb[q]=iz;ib[q]=i;tb[q]=t;bu[q]=w0*a->iz/iz;bv[q]=w1*b->iz/iz;}}
  }
 }
}
/* ================= shadow map ================= */
static v3 L,Lr,Lu,Sc;static float Ss;
static void shadow_pass(void){
 for(int i=0;i<SM*SM;i++)smap[i]=-1e30f;
 #pragma omp parallel for schedule(static,1)
 for(int band=0;band<8;band++){int y0=band*SM/8,y1=(band+1)*SM/8;
  for(int i=0;i<ninst;i++){Inst*I=&inst[i];if(!(I->flags&1))continue;Mesh*M=&meshes[I->mesh];PV*o=pv+pvoff[i];float k=SM/(2*Ss);
   for(int t=0;t<M->nt;t++){float s[3][3];for(int j=0;j<3;j++){PV*a=&o[M->t[3*t+j]];v3 d=sub(V(a->wx,a->wy,a->wz),Sc);s[j][0]=dot(d,Lr)*k+SM*.5f;s[j][1]=dot(d,Lu)*k+SM*.5f;s[j][2]=dot(d,L);}
    float miny=mn(s[0][1],mn(s[1][1],s[2][1])),maxy=mx(s[0][1],mx(s[1][1],s[2][1]));int iy0=(int)ceilf(miny-.5f),iy1=(int)floorf(maxy-.5f);if(iy0<y0)iy0=y0;if(iy1>=y1)iy1=y1-1;if(iy0>iy1)continue;
    float minx=mn(s[0][0],mn(s[1][0],s[2][0])),maxx=mx(s[0][0],mx(s[1][0],s[2][0]));int ix0=(int)ceilf(minx-.5f),ix1=(int)floorf(maxx-.5f);if(ix0<0)ix0=0;if(ix1>=SM)ix1=SM-1;if(ix0>ix1)continue;
    float area=(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(s[1][1]-s[0][1])*(s[2][0]-s[0][0]);if(area==0)continue;float ia=1/area;
    for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){float px=x+.5f,py=y+.5f;
      float w0=((s[2][0]-s[1][0])*(py-s[1][1])-(s[2][1]-s[1][1])*(px-s[1][0]))*ia,w1=((s[0][0]-s[2][0])*(py-s[2][1])-(s[0][1]-s[2][1])*(px-s[2][0]))*ia,w2=1-w0-w1;
      if(w0<0||w1<0||w2<0)continue;float z=w0*s[0][2]+w1*s[1][2]+w2*s[2][2];if(z>smap[y*SM+x])smap[y*SM+x]=z;}
   }
  }
 }
}
static float shadow_at(v3 p,v3 n,float rot){
 v3 d=sub(add(p,mul(n,.035f)),Sc);float k=SM/(2*Ss);float x=dot(d,Lr)*k+SM*.5f,y=dot(d,Lu)*k+SM*.5f,z=dot(d,L)+.03f;
 if(x<8||y<8||x>SM-9||y>SM-9)return 1;
 static const float P[12][2]={{-.33f,-.1f},{.2f,-.38f},{.4f,.17f},{-.1f,.42f},{-.75f,.3f},{.05f,-.85f},{.82f,-.25f},{.45f,.75f},{-.5f,-.65f},{-.85f,-.3f},{.75f,.4f},{-.35f,.8f}};
 float c=cosf(rot),s=sinf(rot),R=.05f*k,v=0;
 for(int i=0;i<12;i++){float ox=(P[i][0]*c-P[i][1]*s)*R,oy=(P[i][0]*s+P[i][1]*c)*R;int X=(int)(x+ox),Y=(int)(y+oy);v+=smap[Y*SM+X]<=z?1:0;}
 return v/12;}
/* ================= surface colour ================= */
static inline v3 palc(int pal,int m){float*c=PAL+((size_t)pal*NMAT+m)*3;return V(c[0],c[1],c[2]);}
static v3 sample_tex(int id,float u,float v){
 int w=TW[id],h=TH[id];float x=clampf(u,0,1)*(w-1),y=clampf(v,0,1)*(h-1);int ix=(int)x,iy=(int)y;float fx=x-ix,fy=y-iy;int ix1=ix+1<w?ix+1:ix,iy1=iy+1<h?iy+1:iy;
 const unsigned char*T=TEXD[id];float r[3];for(int k=0;k<3;k++){float a=lin8[T[(iy*w+ix)*3+k]],b=lin8[T[(iy*w+ix1)*3+k]],c=lin8[T[(iy1*w+ix)*3+k]],d=lin8[T[(iy1*w+ix1)*3+k]];r[k]=(a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy;}
 return V(r[0],r[1],r[2]);}
/* returns linear albedo; *emis gets self light, bumps the normal */
static v3 surface(const Inst*I,const Mesh*M,int mat,v3 p,float u,float v,v3 w,v3*n,float*emis){
 v3 c=palc(I->pal,mat);c=V(tolin(c.x),tolin(c.y),tolin(c.z));*emis=0;
 int fn=M->part>=0?parts[M->part].fn:-1;float bumpa=0,bumpf=30;
 switch(mat){
 case M_SKIN:{float k=1+.12f*(vnoise(p.x*16,p.y*16,p.z*16)-.5f)+.06f*(vnoise(p.x*55,p.y*55,p.z*55)-.5f);c=mul(c,k);bumpa=.02f;bumpf=45;
   if(fn==0){int sh=parts[M->part].a;v3 a=V(fabsf(p.x),p.y,p.z);
     float bl=mx(0,1-len(V((a.x-.43f)*3.0f,(p.y-.5f)*4.0f,(p.z-.68f)*2)));float kb=sh==3?.55f:sh==1?.45f:.3f;c=V(c.x*(1+.1f*bl*kb*2),c.y*(1-.55f*bl*kb),c.z*(1-.42f*bl*kb));
     float no=mx(0,1-len(sub(p,V(0,.55f,1.02f)))*4.5f);c=V(c.x,c.y*(1-.16f*no),c.z*(1-.14f*no));
     if(sh==0||sh==2){float sb=(p.y<.42f&&p.z>.2f&&p.y>-.2f)?clampf((.42f-p.y)*9,0,1):0;c=V(c.x*(1-.09f*sb),c.y*(1-.06f*sb),c.z*(1-.02f*sb));}
     if(sh==1){float es=mx(0,1-len(V((a.x-.3f)*3.4f,(p.y-.93f)*7,(p.z-.75f)*2.5f)));c=V(c.x*(1-.1f*es),c.y*(1-.25f*es),c.z*(1-.12f*es));}}}break;
 case M_CONC:{v3 q=M->part>=0?p:w;float m=vnoise(q.x*2.3f,q.y*2.3f,q.z*2.3f),g=vnoise(q.x*19,q.y*19,q.z*19);
   float st=vnoise(q.x*7.5f,q.y*.55f,q.z*7.5f);c=mul(c,(.8f+.28f*m+.14f*g)*(1-.32f*clampf((st-.55f)*3,0,1)));
   float yy=q.y*2.2f+50;if(yy-floorf(yy)<.035f)c=mul(c,.78f);bumpa=.07f;bumpf=22;}break;
 case M_COPPER:{float an=atan2f(p.x,p.z),r=hypotf(p.x,p.z);int sg=(int)floorf(an*64/6.2831853f+.5f),rg=(int)floorf(r*1.3f);
   c=mul(c,.78f+.42f*hash3(sg,rg,5));float pat=vnoise(p.x*1.8f,p.y*5,p.z*1.8f)+.35f*vnoise(p.x*11,p.y*11,p.z*11);
   float k=clampf((pat-1.0f+I->p[1])*2.2f,0,1);c=add(mul(c,1-k),mul(V(tolin(.34f),tolin(.55f),tolin(.47f)),k));
   float rs=r*1.3f-floorf(r*1.3f);if(rs<.05f)c=mul(c,.65f);bumpa=.02f;bumpf=14;}break;
 case M_REDGLASS:{float f=hash3((int)floorf(p.x*5+p.y*2),(int)floorf(p.y*5-p.x*2),3);c=mul(c,.6f+.8f*f);*emis=I->p[3]*(1.3f+1.5f*f);}break;
 case M_WBAND:{float an=atan2f(p.x,p.z)*72/6.2831853f+72;int sg=(int)floorf(an);float fr=an-sg;
   if(fr<.09f||fabsf(p.y-2.01f)<.012f){c=V(tolin(.16f),tolin(.15f),tolin(.16f));}
   else{float lit=hash3(sg,11,4);if(lit>I->p[1]){*emis=1.2f*(.75f+.5f*vnoise(sg*.7f,p.y*6,0));}else{c=V(tolin(.09f),tolin(.11f),tolin(.17f));}}}break;
 case M_EYE:{float l=len(p);v3 d=mul(p,1/mx(l,1e-6f));float k=d.z;c=V(tolin(.93f),tolin(.91f),tolin(.88f));
   c=mul(c,1-.25f*clampf((.75f-k)*2,0,1));
   float ang=atan2f(d.y,d.x);if(k>.845f){v3 ic=palc(I->pal,M_EYE);ic=V(tolin(ic.x),tolin(ic.y),tolin(ic.z));float r=(1-k)/.155f;
     c=mul(ic,(.55f+.9f*(1-r))*(1+.35f*sinf(ang*31)*sinf(ang*17+r*9)));if(r>.82f)c=mul(ic,.18f);}
   if(k>.958f)c=V(.004f,.004f,.006f);
   v3 g=nrm(V(-.3f,.34f,1));float h=len(sub(d,g));if(h<.12f){c=V(1,1,1);*emis=.9f*clampf((.12f-h)*60,0,1);}
   v3 g2=nrm(V(.22f,-.2f,1));if(len(sub(d,g2))<.05f){c=V(.8f,.85f,.9f);*emis=.45f;}}break;
 case M_HAIR:{float s=vnoise(p.x*46+sinf(p.y*7)*3,p.y*9,p.z*46);float s2=vnoise(p.x*110,p.y*16,p.z*110);c=mul(c,.55f+.7f*s+.35f*s2);bumpa=.09f;bumpf=34;}break;
 case M_HAT:case M_COAT:case M_VEST:case M_LAPEL:case M_PANTS:case M_CLOTH:case M_CLOTH2:case M_BAND:case M_CUFF:{
   float wv=sinf((p.x+p.y)*105)*sinf((p.x-p.y+p.z)*105);float m=vnoise(p.x*7,p.y*7,p.z*7);c=mul(c,1+.05f*wv+.18f*(m-.5f));bumpa=.018f;bumpf=60;
   if(mat==M_VEST){float d=(sinf(p.x*46)*sinf(p.y*46));if(d>.55f)c=mul(c,1.45f);}}break;
 case M_WHITE:{c=mul(c,1+.08f*(vnoise(p.x*14,p.y*14,p.z*14)-.5f));bumpa=.015f;bumpf=55;}break;
 case M_LIP:bumpa=.03f;bumpf=50;break;
 case M_GOLD:{c=mul(c,.85f+.3f*vnoise(p.x*30,p.y*30,p.z*30));}break;
 case M_WOOD:case M_WOOD2:case M_TRUNK:{v3 q=M->part>=0?p:w;float g;if(M->part>=0&&parts[M->part].fn==25){g=fabsf(fmodf(q.y*3.2f+vnoise(q.x*6,q.y,q.z*6)*.6f,1.f)-.5f)*2;c=mul(c,.6f+.6f*g);bumpa=.15f;bumpf=14;}
   else{g=vnoise(q.x*3,q.y*26,q.z*3);float pl=fmodf((M->part>=0?q.y:q.x)*1.9f+50,1.f);c=mul(c,.72f+.55f*g);if(pl<.06f)c=mul(c,.5f);bumpa=.03f;bumpf=25;}}break;
 case M_COBBLE:{float cz=w.z*2.3f;float cx=w.x*1.9f+(((int)floorf(cz))&1)*.5f;cx+=(vnoise(w.x*2,0,w.z*2)-.5f)*.25f;float fx=cx-floorf(cx)-.5f,fz=cz-floorf(cz)-.5f;
   float d=mx(fabsf(fx),fabsf(fz))*.6f+hypotf(fx,fz)*.5f;float r=.7f+.6f*hash3((int)floorf(cx),(int)floorf(cz),3);c=mul(c,r*(d>.42f?.35f:1));
   if(d<=.42f){n->x+=fx*.9f;n->z+=fz*.9f;}}break;
 case M_SAND:{float g=vnoise(w.x*14,0,w.z*14),g2=vnoise(w.x*1.4f,0,w.z*1.4f);c=mul(c,.82f+.22f*g+.2f*g2);float rip=sinf(w.z*9+vnoise(w.x*1.5f,0,w.z*1.5f)*7);n->z+=rip*.13f;}break;
 case M_GRASS:case M_LEAF2:case M_LEAF:{v3 q=M->part>=0?p:w;float m=vnoise(q.x*2.2f,q.y*2.2f,q.z*2.2f),m2=vnoise(q.x*11,q.y*11,q.z*11);c=mul(c,.6f+.55f*m+.3f*m2);
   if(M->part<0&&M->twosided&&fn<0&&mat!=M_GRASS&&v>0&&v<1){float mid=fabsf(v-.5f);if(mid<.035f)c=mul(c,1.7f);else c=mul(c,1+.22f*sinf((u*30-mid*16)*3.14159f));}
   if(mat==M_GRASS){bumpa=.3f;bumpf=12;}}break;
 case M_HOUSE:case M_HOUSE2:case M_HOUSE3:{float by_=p.y*5.2f;float bx=(p.x+p.z)*2.7f+(((int)floorf(by_))&1)*.5f;float mort=(by_-floorf(by_)<.11f||bx-floorf(bx)<.05f);
   c=mul(c,mort?.62f:.82f+.36f*hash3((int)floorf(bx),(int)floorf(by_),7));c=mul(c,.85f+.3f*vnoise(p.x*1.3f,p.y*1.3f,p.z));}break;
 case M_ROOF:{float by_=p.y*6;float bx=p.x*4+(((int)floorf(by_))&1)*.5f;c=mul(c,(by_-floorf(by_)<.18f)?.55f:.8f+.4f*hash3((int)floorf(bx),(int)floorf(by_),9));}break;
 case M_WINDOW:{float lit=hash3((int)floorf(w.x*1.11f),(int)floorf((w.y-.45f)/1.32f+.5f),(int)floorf(w.z*.5f));
   if(lit>I->p[1]){*emis=1.35f*(.65f+.6f*vnoise(w.x*2.2f,w.y*2.2f,w.z));}else{c=V(tolin(.1f),tolin(.12f),tolin(.2f));}}break;
 case M_LAMP:*emis=2.6f;break;
 case M_FLAME:{v3 fc=palc(I->pal,M_FLAME);if(fc.y<.5f){float tip=clampf(p.y*1.1f,0,1);*emis=1.9f-.7f*tip;c=V(1,tolin(fc.y)*(1.9f-1.5f*tip),tolin(fc.z));}else{*emis=3.6f;c=V(1,tolin(.75f)+.2f*(p.y<0),tolin(.35f));}}break;
 case M_STONE:case M_MARBLE:case M_ROCK:case M_MOUNT:{v3 q=M->part>=0?p:w;float m=vnoise(q.x*3,q.y*3,q.z*3),m2=vnoise(q.x*17,q.y*17,q.z*17);
   c=mul(c,.78f+.3f*m+.14f*m2);if(M->part>=0&&parts[M->part].fn>=62&&parts[M->part].fn<=71){c=mul(c,1.f/(.78f+.3f*m+.14f*m2)*(.93f+.09f*m+.04f*m2));
      if(mat==M_MARBLE){float by_=p.y*3.4f,bx=(p.x+p.z)*2.1f+(((int)floorf(by_))&1)*.5f;if(by_-floorf(by_)<.045f||bx-floorf(bx)<.022f)c=mul(c,.86f);else c=mul(c,.95f+.1f*hash3((int)floorf(bx),(int)floorf(by_),11));}}
    else if(mat==M_MARBLE){float vein=fabsf(sinf((q.x+q.z)*2.2f+m*5));if(vein<.09f)c=mul(c,.72f);
      if(M->part<0){int chk=((int)floorf(w.x*.9f)+(int)floorf(w.z*.9f))&1;if(chk)c=mul(c,.33f);}}
   if(mat==M_ROCK){bumpa=M->part<0&&fn<0&&I->deform==0&&M->twosided?.07f:.25f;bumpf=9;}if(mat==M_STONE&&M->part<0){float by_=w.y*1.8f;float bx=w.x*1.1f+(((int)floorf(by_))&1)*.5f;if(by_-floorf(by_)<.05f||bx-floorf(bx)<.025f)c=mul(c,.55f);}}break;
 case M_CURTAIN:{float f=sinf(w.x*6.0f+sinf(w.x*1.7f)*2);c=mul(c,.55f+.5f*f*f);n->x+=cosf(w.x*6.0f+sinf(w.x*1.7f)*2)*.9f;}break;
 case M_TEX:{c=I->tex>=0?sample_tex(I->tex,u,v):c;c=mul(c,1+.06f*(vnoise(u*240,v*240,1)-.5f));
   if(I->tex>=0&&(I->p[3]>0||I->p[1]>0)){float tx=floorf(u*TW[I->tex]/11.f),ty=floorf(v*TH[I->tex]/11.f);float hh=hash3((int)tx,(int)ty,I->tex);
     if(I->p[3]>0){float order=(1-v)*.62f+.38f*hh;float d=I->p[3]*1.08f-order;
       if(d<0){c=V(tolin(.42f),tolin(.39f),tolin(.36f));c=mul(c,.75f+.4f*vnoise(u*60,v*60,2));}
       else if(d<.05f&&I->p[3]<1){*emis=1.5f*(1-d/.05f);}}
     if(I->p[1]>0&&!(I->p[0]>0&&u<I->p[0])){float big=vnoise(u*5.5f,v*7,I->tex*1.7f)+.45f*vnoise(u*19,v*24,3)+.18f*hh;
       float g=c.x*.3f+c.y*.6f+c.z*.1f;c=add(mul(c,1-.5f*I->p[1]),mul(V(g,g,g),.5f*I->p[1]));c=mul(c,1-.3f*I->p[1]*vnoise(u*8,v*3,5));
       if(big<I->p[1]*1.05f){c=V(tolin(.4f),tolin(.37f),tolin(.34f));c=mul(c,.6f+.6f*vnoise(u*90,v*90,4));}}
     if(I->p[0]>0&&fabsf(u-I->p[0])<.012f)*emis=2.0f;}
   }break;
 case M_FALL:{float t=E[59];float a1=vnoise(u*150,v*6-t*4.2f,1.5f),a2=vnoise(u*420,v*17-t*9.5f,5.5f),a3=vnoise(u*34,v*3-t*2.2f,9.5f);
   float k=clampf((a1*.55f+a2*.3f+a3*.5f-.62f)*2.1f+v*v*.75f+(v<.05f?.5f:0),0,1);
   v3 deep=V(tolin(.06f),tolin(.38f),tolin(.38f)),foam=V(tolin(.9f),tolin(.95f),tolin(.98f));c=add(mul(deep,1-k),mul(foam,k));*emis=.05f+.12f*k;}break;
 case M_FLAG:{if(I->tex>=0)c=sample_tex(I->tex,u,v);}break;
 case M_SAIL:{float s=fmodf(u*6,1.f);c=mul(c,(s<.04f?.72f:1)*(.9f+.2f*vnoise(u*9,v*9,I->p[0])));}break;
 case M_CANVAS:{c=mul(c,.86f+.2f*vnoise(p.x*5,p.y*5,p.z*5)+.08f*vnoise(p.x*40,p.y*40,p.z*40));bumpa=.04f;bumpf=20;}break;
 case M_LEATHER:{c=mul(c,.8f+.4f*vnoise(p.x*9,p.y*9,p.z*9));bumpa=.06f;bumpf=30;}break;
 case M_PAPER:c=mul(c,.92f+.16f*vnoise(p.x*20,p.y*20,p.z*20));break;
 case M_FUR:{float s=vnoise(p.x*58+sinf(p.y*9)*2.5f,p.y*14,p.z*58),s2=vnoise(p.x*130,p.y*34,p.z*130),m=vnoise(p.x*3.3f,p.y*3.3f,p.z*3.3f);c=mul(c,(.42f+.7f*s+.52f*s2)*(.78f+.42f*m));bumpa=.11f;bumpf=40; if(fn==146&&p.z>0){float k=clampf((1-hypotf(p.x/.46f,(p.y+1.15f)/.98f))*1.8f,0,1)*clampf(p.z*4,0,1);c=mul(c,1+.95f*k);c.z*=1+.12f*k;}
   if(fn==144){float k=clampf((fabsf(p.x)-.22f)*5,0,1)*clampf((.72f-p.y)*4,0,1)*clampf((p.z+.25f)*4,0,1);c=mul(c,1+.8f*k);}}break;
 default:break;}
 if(bumpa>0){v3 q=mul(M->part>=0?p:w,bumpf);float e=.4f,c0=vnoise(q.x,q.y,q.z);
  v3 g=V((vnoise(q.x+e,q.y,q.z)-c0)/e,(vnoise(q.x,q.y+e,q.z)-c0)/e,(vnoise(q.x,q.y,q.z+e)-c0)/e);
  g=sub(g,mul(*n,dot(g,*n)));*n=sub(*n,mul(g,bumpa));}
 *n=nrm(*n);
 if(I->p[2]>0&&mat!=M_TEX&&mat!=M_WBAND&&mat!=M_REDGLASS){float nz_=vnoise(w.x*2.6f,w.y*2.6f,w.z*2.6f)+.35f*vnoise(w.x*13,w.y*13,w.z*13);
   float k=clampf((n->y-.42f)*3.2f,0,1)*clampf((I->p[2]*1.55f-nz_)*4,0,1);
   if(k>0){float sp=hash3((int)floorf(w.x*55),(int)floorf(w.y*55),(int)floorf(w.z*55))>.992f?1.5f:1;c=add(mul(c,1-k),mul(V(.72f,.77f,.9f),k*sp*(.9f+.14f*nz_)));}}
 return c;}
/* ================= passes ================= */
static void gbuffer_pass(void){
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<RH;y++)for(int x=0;x<RW;x++){size_t q=(size_t)y*RW+x;if(zb[q]<=0){gm[q]=0;gao[q]=1;continue;}
  Inst*I=&inst[ib[q]];Mesh*M=&meshes[I->mesh];const int*t=M->t+3*tb[q];const Vtx*a=&M->v[t[0]],*b=&M->v[t[1]],*c=&M->v[t[2]];float u0=bu[q],u1=bv[q],u2=1-u0-u1;
  v3 p=V(a->p[0]*u0+b->p[0]*u1+c->p[0]*u2,a->p[1]*u0+b->p[1]*u1+c->p[1]*u2,a->p[2]*u0+b->p[2]*u1+c->p[2]*u2);
  v3 nl=V(a->n[0]*u0+b->n[0]*u1+c->n[0]*u2,a->n[1]*u0+b->n[1]*u1+c->n[1]*u2,a->n[2]*u0+b->n[2]*u1+c->n[2]*u2);
  float ao=a->ao*u0+b->ao*u1+c->ao*u2;float u=a->uv[0]*u0+b->uv[0]*u1+c->uv[0]*u2,v=a->uv[1]*u0+b->uv[1]*u1+c->uv[1]*u2;
  int mat=a->mat;if(b->mat!=mat||c->mat!=mat){if(M->part>=0)mat=part_map(&parts[M->part],sub(p,mul(nrm(nl),.002f))).m;if(!mat)mat=u0>u1?(u0>u2?a->mat:c->mat):(u1>u2?b->mat:c->mat);}
  const float*R=I->M;v3 c0=V(R[0],R[4],R[8]),c1=V(R[1],R[5],R[9]),c2=V(R[2],R[6],R[10]);
  v3 n=add(add(mul(cross(c1,c2),nl.x),mul(cross(c2,c0),nl.y)),mul(cross(c0,c1),nl.z));if(det3(R)<0)n=mul(n,-1);n=nrm(n);
  const PV*o=pv+pvoff[ib[q]];const PV*wa=&o[t[0]],*wb=&o[t[1]],*wc=&o[t[2]];
  v3 w=V(wa->wx*u0+wb->wx*u1+wc->wx*u2,wa->wy*u0+wb->wy*u1+wc->wy*u2,wa->wz*u0+wb->wz*u1+wc->wz*u2);
  if(I->deform==1||I->deform==2||I->deform==4){v3 e1=V(wb->wx-wa->wx,wb->wy-wa->wy,wb->wz-wa->wz),e2=V(wc->wx-wa->wx,wc->wy-wa->wy,wc->wz-wa->wz);v3 fnm=nrm(cross(e1,e2));
    if(I->deform==2){float e=.12f,h0=seawave(w.x,w.z,E[59],I->p[0]);fnm=nrm(V(-(seawave(w.x+e,w.z,E[59],I->p[0])-h0)/e,1,-(seawave(w.x,w.z+e,E[59],I->p[0])-h0)/e));}n=fnm;}
  if(M->twosided&&dot(n,sub(w,eye))>0)n=mul(n,-1);
  float emis;v3 al=surface(I,M,mat,p,u,v,w,&n,&emis);
  if(mat==M_SEA&&I->deform==2){float dist=len(sub(w,eye)),am=.34f*clampf(1-dist/75,0,1)+.05f;float t=E[59];
    float e=.07f,ax=w.x*1.9f+t*.7f,az=w.z*2.3f-t*.9f,h0=vnoise(ax,t*.45f,az)+.5f*vnoise(ax*2.7f-t,t*.8f,az*2.7f);
    float hx=vnoise(ax+e,t*.45f,az)+.5f*vnoise((ax+e)*2.7f-t,t*.8f,az*2.7f),hz_=vnoise(ax,t*.45f,az+e)+.5f*vnoise(ax*2.7f-t,t*.8f,(az+e)*2.7f);
    n.x-=(hx-h0)/e*am*.5f;n.z-=(hz_-h0)/e*am*.5f;n=nrm(n);}
  if(mat==M_SEA){float h=w.y-I->M[7];float fo=clampf((h-.22f*I->p[0])*7,0,1)*vnoise(w.x*7,E[59]*2,w.z*7);fo*=clampf(I->p[0],0,1)*.6f;al=add(al,V(fo*.6f,fo*.65f,fo*.7f));}
  gal[q*3]=al.x;gal[q*3+1]=al.y;gal[q*3+2]=al.z;gn[q*3]=n.x;gn[q*3+1]=n.y;gn[q*3+2]=n.z;gm[q]=mat;gao[q]=ao;hdr[q*3]=emis;}
}
static void ssao_pass(void){
 const int w=RW/3,h=RH/3;static float*tmp=NULL;if(!tmp)tmp=malloc(sizeof(float)*w*h);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t q=(size_t)(y*3+1)*RW+x*3+1;tmp[y*w+x]=1;if(zb[q]<=0)continue;float z=1/zb[q];if(z>30)continue;
  v3 P=V((x*3+1.5f-cx_)/focal*z,-(y*3+1.5f-cy_)/focal*z,z);v3 nw=V(gn[q*3],gn[q*3+1],gn[q*3+2]);v3 N=V(dot(nw,rt),dot(nw,up),dot(nw,fw));
  float R=.34f;float rp=mn(R*focal/z,150);float occ=0;float a0=hash3(x&3,y&3,11)*6.283f;
  for(int i=0;i<10;i++){float a=a0+i*2.39996f,r=rp*sqrtf((i+.5f)/10);int sx=(int)(x*3+1+cosf(a)*r),sy=(int)(y*3+1+sinf(a)*r);if(sx<0||sy<0||sx>=RW||sy>=RH)continue;float iz=zb[(size_t)sy*RW+sx];if(iz<=0)continue;float zz=1/iz;
   v3 S=V((sx+.5f-cx_)/focal*zz,-(sy+.5f-cy_)/focal*zz,zz);v3 d=sub(S,P);float l=len(d);if(l<1e-4f||l>R*1.7f)continue;
   float c=dot(d,N)*-1; /* camera looks along +z, normals face -z */
   c=(d.x*N.x+d.y*N.y+d.z*N.z)/l;occ+=mx(0,c-.12f)*(1-clampf((l-R)/(R*.7f),0,1));}
  tmp[y*w+x]=clampf(1-occ*.26f,0,1);}
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float s=0,ws=0;size_t q0=(size_t)(y*3+1)*RW+x*3+1;float z0=zb[q0];
  for(int j=-2;j<=1;j++)for(int i=-2;i<=1;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=w||Y>=h)continue;float z=zb[(size_t)(Y*3+1)*RW+X*3+1];float wg=fabsf(z-z0)<z0*.04f+1e-4f?1:.04f;s+=tmp[Y*w+X]*wg;ws+=wg;}
  ssao[y*w+x]=ws>0?s/ws:1;}
}
static void sky_color(int x,int y,float*o){
 float v=(y+.5f)/RH,h=E[20];float c[3];
 float t1=clampf(v/(h*.62f),0,1),t2=clampf((v-h*.62f)/(h*.38f),0,1);t2=t2*t2;
 for(int k=0;k<3;k++){c[k]=E[11+k]+(E[14+k]-E[11+k])*t1;c[k]+=(E[17+k]-c[k])*t2;c[k]=tolin(c[k]);}
 float X=(x+.5f)/1.5f,Y=(y+.5f)/1.5f;
 if(E[47]>0&&v<h*.8f){int ix=(int)(X/14),iy=(int)(Y/14);float r=hash3(ix,iy,77);if(r>.93f){float sx=(ix+hash3(ix,iy,78))*14,sy=(iy+hash3(ix,iy,79))*14;float d=hypotf(X-sx,Y-sy);
   float tw=.6f+.4f*sinf(E[59]*3+r*400);float b=clampf(1.8f-d,0,1)*tw*E[47]*(1-v/(h*.8f));c[0]+=b;c[1]+=b*.95f;c[2]+=b;}}
 if(E[50]>0){float d=hypotf(X-E[48],Y-E[49]),r=E[50];float disc=clampf(r-d,0,1),glow=expf(-mx(d-r,0)/(r*1.2f));
   if(E[51]>.5f){float g[3]={1,.72f,.35f};for(int k=0;k<3;k++)c[k]=c[k]*(1-disc)+disc*(k==0?3.0f:k==1?2.2f:1.1f)+glow*g[k]*.45f*(1-disc);}
   else{float cr=1-.3f*clampf((vnoise(X/26,Y/26,3)-.5f)*3,0,1);float mc[3]={1.0f,.86f,.6f};for(int k=0;k<3;k++)c[k]=c[k]*(1-disc)+disc*mc[k]*cr*1.25f+glow*mc[k]*.12f*(1-disc);}}
 if(E[52]>0){float nx=X/300+E[59]*E[53],ny=Y/95;float nz=vnoise(nx,ny,0)*.55f+vnoise(nx*2.3f,ny*2.3f,1)*.3f+vnoise(nx*6,ny*6,2)*.15f;float a=clampf((nz-.5f)*3.2f,0,1)*E[52]*clampf((h-v)*4,0,1);
   float cc[3];for(int k=0;k<3;k++)cc[k]=tolin(mn(1,E[17+k]*.55f+E[14+k]*.3f+.12f));for(int k=0;k<3;k++)c[k]+=(cc[k]-c[k])*a;}
 o[0]=c[0];o[1]=c[1];o[2]=c[2];}
static void light_pass(void){
 v3 key=V(E[24],E[25],E[26]),fill=V(E[27],E[28],E[29]),rimc=V(E[30],E[31],E[32]),amb=V(E[33],E[34],E[35]),gnd=V(E[36],E[37],E[38]);
 v3 F=nrm(add(add(mul(rt,.8f),mul(up,.15f)),mul(fw,-.55f))),R=nrm(add(add(mul(rt,.7f),mul(up,.42f)),mul(fw,.55f)));
 float fog[3]={tolin(E[39]),tolin(E[40]),tolin(E[41])};
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<RH;y++){for(int x=0;x<RW;x++){size_t q=(size_t)y*RW+x;
  if(!gm[q]){sky_color(x,y,hdr+q*3);continue;}
  float emis=hdr[q*3];int m=gm[q];v3 A=V(gal[q*3],gal[q*3+1],gal[q*3+2]),n=V(gn[q*3],gn[q*3+1],gn[q*3+2]);
  float z=1/zb[q];v3 w=add(eye,mul(add(add(fw,mul(rt,(x+.5f-cx_)/focal)),mul(up,-(y+.5f-cy_)/focal)),z));v3 Vv=nrm(sub(eye,w));
  float fx=x/3.f-.33f,fy=y/3.f-.33f;int ix=(int)mx(fx,0),iy=(int)mx(fy,0);int ix1=ix+1<RW/3?ix+1:ix,iy1=iy+1<RH/3?iy+1:iy;if(ix>=RW/3)ix=RW/3-1;if(iy>=RH/3)iy=RH/3-1;float ax=clampf(fx-ix,0,1),ay=clampf(fy-iy,0,1);
  float so=(ssao[iy*(RW/3)+ix]*(1-ax)+ssao[iy*(RW/3)+ix1]*ax)*(1-ay)+(ssao[iy1*(RW/3)+ix]*(1-ax)+ssao[iy1*(RW/3)+ix1]*ax)*ay;
  float ao=gao[q]*so;
  float dk=dot(n,L),df=dot(n,F),nv=clampf(dot(n,Vv),0,1);
  float sh=(dk>-.5f)?shadow_at(w,n,hash3(x,y,5)*6.283f):0;
  int skin=m==M_SKIN||m==M_LIP,foliage=m==M_LEAF||m==M_LEAF2,sail=m==M_SAIL||m==M_CANVAS||m==M_FLAG;
  float wrap=clampf((dk+.45f)/1.45f,0,1);float lit=(skin?wrap:clampf(dk,0,1))*(.14f+.86f*sh);
  if(foliage||sail)lit=clampf(fabsf(dk)*.8f+.2f,0,1)*(.2f+.8f*sh);
  float aoc=.35f+.65f*ao;
  float kf=clampf(df*.6f+.4f,0,1)*ao,ks=clampf(n.y*.5f+.5f,0,1)*ao,kg=clampf(-n.y,0,1)*ao;
  v3 col=V(A.x*(key.x*lit*aoc+fill.x*kf+amb.x*ks+gnd.x*kg),A.y*(key.y*lit*aoc+fill.y*kf+amb.y*ks+gnd.y*kg),A.z*(key.z*lit*aoc+fill.z*kf+amb.z*ks+gnd.z*kg));
  if(skin){float term=clampf(1-fabsf(dk-.06f)*2.6f,0,1)*(.3f+.7f*sh);col=add(col,V(.13f*term*A.x*1.6f,.028f*term*A.y,.008f*term*A.z));col=add(col,mul(V(.05f,.008f,.004f),(1-nv)*ao));}
  float gloss,spec;switch(m){case M_EYE:gloss=420;spec=2.4f;break;case M_GOLD:case M_GEM:gloss=55;spec=1.3f;break;case M_HAIR:gloss=42;spec=.16f;break;case M_SKIN:gloss=22;spec=.1f;break;case M_LIP:case M_TONGUE:case M_TEETH:gloss=60;spec=.28f;break;
    case M_LEATHER:case M_BOOT:gloss=40;spec=.3f;break;case M_COPPER:gloss=48;spec=.5f;break;case M_REDGLASS:gloss=240;spec=1.7f;break;case M_MARBLE:gloss=120;spec=.4f;break;case M_SEA:gloss=170;spec=1.6f;break;case M_LEAF:case M_LEAF2:gloss=30;spec=.14f;break;case M_WOOD:case M_WOOD2:gloss=35;spec=.1f;break;
    case M_IRON:gloss=30;spec=.35f;break;case M_COBBLE:gloss=45;spec=.22f;break;case M_WINDOW:gloss=200;spec=.6f;break;default:gloss=14;spec=.035f;}
  v3 hv=nrm(add(L,Vv));float hs=clampf(dot(n,hv),0,1);
  if(hs>.5f){float s=powf(hs,gloss)*spec*sh;v3 sc=m==M_GOLD?mul(A,2.2f):V(1,.9f,.75f);col=add(col,V(sc.x*s*key.x*.45f,sc.y*s*key.y*.5f,sc.z*s*key.z*.6f));}
  float fr=powf(1-nv,2.4f);
  float rim=clampf(dot(n,R)*.9f+.3f,0,1)*fr*ao;if(m==M_COBBLE||m==M_SAND||m==M_GRASS||m==M_SEA||m==M_MARBLE)rim*=.12f;if(m==M_CONC||m==M_ROCK)rim*=.45f;if(m==M_HAT)rim*=1.2f;
  col=add(col,mul(rimc,rim*(.35f+1.2f*mn(1,A.x+A.y+A.z))*.7f));
  if(m==M_HAT||m==M_HAIR)col=add(col,mul(A,fr*.9f));
  if(m==M_FUR){col=add(col,mul(add(mul(A,1.6f),mul(rimc,.035f)),powf(1-nv,1.8f)*(.35f+.65f*ao)));}
  if(m==M_GOLD){float e=clampf(n.y*.5f+.5f,0,1);col=add(col,mul(V(A.x*(.15f+.5f*e),A.y*(.13f+.42f*e),A.z*(.12f+.3f*e)),1));}
  if(m==M_SEA||m==M_EYE){float f=.03f+.6f*powf(1-nv,4);if(m==M_EYE)f*=.3f;v3 sk=V(tolin(E[17])*.5f+tolin(E[14])*.5f,tolin(E[18])*.5f+tolin(E[15])*.5f,tolin(E[19])*.5f+tolin(E[16])*.5f);col=add(col,mul(sub(sk,col),f));}
  for(int k=0;k<4;k++){const float*pl=E+60+k*7;if(pl[6]<=0)continue;v3 d=sub(V(pl[0],pl[1],pl[2]),w);float l=len(d),r=pl[6];if(l>r*3)continue;d=mul(d,1/mx(l,1e-4f));
    float att=1/(1+(l/r)*(l/r)*4);att*=clampf((r*3-l)/r,0,1);float nd=dot(n,d);float dif=(skin?clampf((nd+.4f)/1.4f,0,1):clampf(nd,0,1))*att*(.5f+.5f*ao);
    col=add(col,V(A.x*pl[3]*dif,A.y*pl[4]*dif,A.z*pl[5]*dif));
    v3 hh=nrm(add(d,Vv));float s=clampf(dot(n,hh),0,1);if(s>.5f){s=powf(s,gloss)*spec*att*.6f;col=add(col,V(pl[3]*s,pl[4]*s,pl[5]*s));}}
  for(int k=0;k<2;k++){const float*B=E+96+k*10;if(B[6]<=0)continue;v3 v=sub(w,V(B[0],B[1],B[2]));float l=len(v);if(l>B[9]*1.5f||l<.05f)continue;
    v=mul(v,1/l);float ca=dot(v,V(B[3],B[4],B[5]));float cc=B[6];if(ca<cc)continue;float ed=clampf((ca-cc)/(1-cc)*2.2f,0,1);
    float att=ed/(1+(l/B[9])*(l/B[9])*2);float nd=clampf(-dot(n,v),0,1)*.8f+.2f;float g=att*nd*(B[7]>0||B[8]>0?1:1);
    float cr=E[116+k*3],cg=E[117+k*3],cb=E[118+k*3];col=add(col,V((A.x+.04f)*cr*g*2.2f,(A.y+.04f)*cg*g*2.2f,(A.z+.04f)*cb*g*2.2f));}
  if(emis>0){col=add(mul(col,.25f),mul(A,emis));}
  if(m==M_CLOUD)col=add(mul(A,.55f),mul(col,.45f));
  float f=E[44]*clampf((z-E[42])/(E[43]-E[42]+1e-3f),0,1);if(emis>0)f*=.55f;
  hdr[q*3]=col.x*(1-f)+fog[0]*f;hdr[q*3+1]=col.y*(1-f)+fog[1]*f;hdr[q*3+2]=col.z*(1-f)+fog[2]*f;
 }}
}
/* ================= post: downsample, depth of field, bloom, grade ================= */
static float*full,*fz,*half,*hz,*hcoc,*blr,*bl1,*bl2;
static inline float coc_of(float z){float f=E[8];float c=E[9]*fabsf(1-f/mx(z,.1f));if(z<f*1.12f&&z>f*.88f)c=0;else if(z>=f*1.12f)c=E[9]*(1-f*1.12f/z);return mn(c,E[10]);}
static void boxblur(float*a,float*t,int w,int h,int r){
 #pragma omp parallel for
 for(int y=0;y<h;y++){float s[3]={0,0,0};for(int x=-r;x<=r;x++){int X=x<0?0:x>=w?w-1:x;for(int k=0;k<3;k++)s[k]+=a[(y*w+X)*3+k];}
  for(int x=0;x<w;x++){for(int k=0;k<3;k++)t[(y*w+x)*3+k]=s[k]/(2*r+1);int i=x+r+1<w?x+r+1:w-1,o=x-r>0?x-r:0;for(int k=0;k<3;k++)s[k]+=a[(y*w+i)*3+k]-a[(y*w+o)*3+k];}}
 #pragma omp parallel for
 for(int x=0;x<w;x++){float s[3]={0,0,0};for(int y=-r;y<=r;y++){int Y=y<0?0:y>=h?h-1:y;for(int k=0;k<3;k++)s[k]+=t[(Y*w+x)*3+k];}
  for(int y=0;y<h;y++){for(int k=0;k<3;k++)a[(y*w+x)*3+k]=s[k]/(2*r+1);int i=y+r+1<h?y+r+1:h-1,o=y-r>0?y-r:0;for(int k=0;k<3;k++)s[k]+=t[(i*w+x)*3+k]-t[(o*w+x)*3+k];}}}
/* ================= water reflections (screen space) ================= */
static void reflect_pass(void){
 const int w2=RW/2,h2=RH/2;static float*rf=NULL;if(!rf)rf=malloc(sizeof(float)*w2*h2*4);
 int any=0;for(int i=0;i<ninst;i++)if(inst[i].deform==2){any=1;break;}if(!any)return;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){float*o=rf+((size_t)y*w2+x)*4;o[3]=0;size_t q=(size_t)(y*2)*RW+x*2;
  if(!gm[q]||gm[q]!=M_SEA||inst[ib[q]].deform!=2)continue;
  float z=1/zb[q];v3 w=add(eye,mul(add(add(fw,mul(rt,(x*2+.5f-cx_)/focal)),mul(up,-(y*2+.5f-cy_)/focal)),z));v3 Vv=nrm(sub(eye,w));
  v3 n=V(gn[q*3],gn[q*3+1],gn[q*3+2]);float nv=clampf(dot(n,Vv),0,1);v3 r=sub(mul(n,2*dot(n,Vv)),Vv);if(r.y<.015f)r.y=.015f+(.015f-r.y)*.4f;r=nrm(r);
  float t=.25f,step=.22f;int hit=0;float c[3]={0,0,0};float jit=hash3(x,y,3);t+=step*jit;
  for(int i=0;i<44;i++,t+=step,step*=1.13f){v3 d=sub(add(w,mul(r,t)),eye);float pz=dot(d,fw);if(pz<.5f)break;
    int sx=(int)(cx_+focal*dot(d,rt)/pz),sy=(int)(cy_-focal*dot(d,up)/pz);if(sx<0||sx>=RW-1||sy<0||sy>=RH-1)break;
    size_t p=(size_t)sy*RW+sx;if(zb[p]<=0||gm[p]==M_SEA)continue;float zs=1/zb[p];
    if(pz>zs&&pz-zs<mx(1.1f,step*1.6f)){for(int k=0;k<3;k++)c[k]=(mn(hdr[p*3+k],6)+mn(hdr[(p+1)*3+k],6)+mn(hdr[(p+RW)*3+k],6)+mn(hdr[(p+RW+1)*3+k],6))*.25f;hit=1;break;}}
  if(!hit){float pz=dot(r,fw);int sx=RW/2,sy=0;if(pz>.05f){float a=cx_+focal*dot(r,rt)/pz,b=cy_-focal*dot(r,up)/pz;sx=(int)clampf(a,0,RW-1);sy=(int)clampf(b,0,RH-1);}sky_color(sx,sy,c);}
  float f=.14f+.72f*powf(1-nv,2.6f);o[0]=c[0];o[1]=c[1];o[2]=c[2];o[3]=f;}
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<RH;y++)for(int x=0;x<RW;x++){size_t q=(size_t)y*RW+x;if(!gm[q]||gm[q]!=M_SEA||inst[ib[q]].deform!=2)continue;
  const float*o=rf+((size_t)(y/2)*w2+x/2)*4;float f=o[3];if(f<=0)continue;for(int k=0;k<3;k++)hdr[q*3+k]=hdr[q*3+k]*(1-f*.75f)+o[k]*f;}
}
/* ================= light shafts ================= */
#define BW (OW/4)
#define BH (OH/4)
static float beam[BW*BH*3],beamt[BW*BH*3];static int beam_on;
static void beam_pass(void){
 beam_on=0;for(int k=0;k<2;k++)if(E[96+k*10+6]>0&&(E[96+k*10+7]>0))beam_on=1;if(!beam_on)return;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<BH;y++)for(int x=0;x<BW;x++){float*o=beam+(y*BW+x)*3;o[0]=o[1]=o[2]=0;
  int X=x*8+4,Y=y*8+4;size_t q=(size_t)Y*RW+X;v3 rd_=add(add(fw,mul(rt,(X+.5f-cx_)/focal)),mul(up,-(Y+.5f-cy_)/focal));float sc=len(rd_);v3 rd=mul(rd_,1/sc);
  float tmax=zb[q]>0?sc/zb[q]:140;
  for(int k=0;k<2;k++){const float*B=E+96+k*10;float inten=B[7],cc=B[6],L_=B[9];if(cc<=0||inten<=0)continue;v3 A=V(B[0],B[1],B[2]),D=V(B[3],B[4],B[5]);
    float tn=sqrtf(mx(0,1-cc*cc))/cc;v3 C=add(A,mul(D,L_*.55f));float R=L_*sqrtf(.3025f+tn*tn);v3 oc=sub(eye,C);float b=dot(oc,rd),h=b*b-(dot(oc,oc)-R*R);if(h<=0)continue;h=sqrtf(h);
    float t0=mx(.4f,-b-h),t1=mn(tmax,-b+h);if(t1<=t0)continue;const int N=56;float dt=(t1-t0)/N,acc=0,t=t0+dt*hash3(x,y,17+k);
    for(int i=0;i<N;i++,t+=dt){v3 P=add(eye,mul(rd,t));v3 v=sub(P,A);float l=len(v);if(l<.05f||l>L_)continue;float ca=dot(v,D)/l;if(ca<cc)continue;
      float ed=clampf((ca-cc)/(1-cc)*1.7f,0,1);ed*=ed*(3-2*ed);float fall=(1-l/L_)*(1.f/(1+l*.05f));
      float dust=.6f+.8f*vnoise(P.x*.55f+E[59]*.6f,P.y*.55f-E[59]*.25f,P.z*.55f);acc+=ed*fall*dust*dt;}
    acc*=inten*.11f;o[0]+=E[116+k*3]*acc;o[1]+=E[117+k*3]*acc;o[2]+=E[118+k*3]*acc;}}
 boxblur(beam,beamt,BW,BH,1);
}
/* ================= volumes: smoke, fire, glowing air, ground fog ================= */
#define NV 8
#define VW (OW/3)
#define VH (OH/3)
#define N3 64
static float noise3[N3*N3*N3];static float vol[VW*VH*4],vz[VW*VH];static int vol_on;
static void noise_init(void){for(int z=0;z<N3;z++)for(int y=0;y<N3;y++)for(int x=0;x<N3;x++)noise3[(z*N3+y)*N3+x]=hash3(x+11,y+23,z+37);}
static inline float n3(float x,float y,float z){
 int ix=(int)floorf(x),iy=(int)floorf(y),iz=(int)floorf(z);float fx=x-ix,fy=y-iy,fz=z-iz;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 int x0=ix&(N3-1),x1=(ix+1)&(N3-1),y0=(iy&(N3-1))*N3,y1=((iy+1)&(N3-1))*N3,z0=(iz&(N3-1))*N3*N3,z1=((iz+1)&(N3-1))*N3*N3;
 float a=noise3[z0+y0+x0]+(noise3[z0+y0+x1]-noise3[z0+y0+x0])*fx,b=noise3[z0+y1+x0]+(noise3[z0+y1+x1]-noise3[z0+y1+x0])*fx;
 float c=noise3[z1+y0+x0]+(noise3[z1+y0+x1]-noise3[z1+y0+x0])*fx,d=noise3[z1+y1+x0]+(noise3[z1+y1+x1]-noise3[z1+y1+x0])*fx;
 float e=a+(b-a)*fy,f=c+(d-c)*fy;return e+(f-e)*fz;}
static inline float fbm3(float x,float y,float z){return n3(x,y,z)*.56f+n3(x*2.03f+7,y*2.03f,z*2.03f)*.29f+n3(x*4.11f,y*4.11f+3,z*4.11f)*.15f;}
/* V: type, centre, radii, density, colour, strength, noise scale, rise speed */
static inline float vol_dens(const float*V_,v3 P,float*hq){
 int type=(int)V_[0];float qx=(P.x-V_[1])/V_[4],qy=(P.y-V_[2])/V_[5],qz=(P.z-V_[3])/V_[6];float h=clampf(qy*.5f+.5f,0,1);*hq=h;
 if(qy<-1.15f||qy>1.15f)return 0;
 float sc=V_[12],t=E[59]*V_[13];
 if(type==1){ /* smoke: a billowing plume, narrow at the bottom */
  float w=.45f+.62f*h;float r2=(qx*qx+qz*qz)/(w*w)+qy*qy*qy*qy;if(r2>1.7f)return 0;
  float wx=(n3(P.x*sc*.5f,P.y*sc*.5f-t*.5f,P.z*sc*.5f)-.5f)*1.6f;
  float nz=fbm3(P.x*sc+wx,P.y*sc-t,P.z*sc-wx);float d=(1-sqrtf(r2))*1.5f+(nz-.52f)*3.2f;return clampf(d,0,1);}
 if(type==2){ /* fire: tongues, wide at the base */
  float w=1.05f-.7f*h;float r2=(qx*qx+qz*qz)/(w*w);if(r2>1.6f)return 0;
  float nz=fbm3(P.x*sc,P.y*sc*.55f-t,P.z*sc);float d=(1-sqrtf(r2))*1.3f+(nz-.5f)*3.4f-h*h*1.1f;return clampf(d,0,1);}
 if(type==3){ /* glowing column of ionised air */
  float r2=qx*qx+qz*qz;if(r2>1)return 0;float e=1-r2;float fade=clampf((1-qy)*.8f,0,1)*clampf((qy+1.05f)*4,0,1);
  float nz=n3(P.x*sc,P.y*sc*.35f-t,P.z*sc);return e*e*fade*(.55f+.9f*nz);}
 /* ground fog */
 float r2=qx*qx+qz*qz+qy*qy;if(r2>1)return 0;float nz=fbm3(P.x*sc+t,P.y*sc*2,P.z*sc+t*.6f);return clampf((nz-.42f)*2.6f,0,1)*(1-r2);}
static void volume_pass(void){
 vol_on=0;for(int i=0;i<NV;i++)if(E[128+i*14]>0&&E[128+i*14+7]>0)vol_on=1;if(!vol_on)return;
 v3 key=V(E[24],E[25],E[26]),amb=V(E[33],E[34],E[35]);
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<VH;y++)for(int x=0;x<VW;x++){float*o=vol+((size_t)y*VW+x)*4;o[0]=o[1]=o[2]=0;o[3]=1;
  int X=x*6+3,Y=y*6+3;size_t q=(size_t)Y*RW+X;v3 rd_=add(add(fw,mul(rt,(X+.5f-cx_)/focal)),mul(up,-(Y+.5f-cy_)/focal));float sc_=len(rd_);v3 rd=mul(rd_,1/sc_);
  float zmax=zb[q]>0?sc_/zb[q]:220;vz[(size_t)y*VW+x]=zb[q]>0?1/zb[q]:1000;
  float t0=1e9f,t1=-1e9f,step=1e9f;int hit[NV],nh=0;
  for(int i=0;i<NV;i++){const float*W=E+128+i*14;if(W[0]<=0||W[7]<=0)continue;
   v3 o_=V((eye.x-W[1])/W[4],(eye.y-W[2])/W[5],(eye.z-W[3])/W[6]),d_=V(rd.x/W[4],rd.y/W[5],rd.z/W[6]);
   float a=dot(d_,d_),b=dot(o_,d_),c=dot(o_,o_)-2.0f,h=b*b-a*c;if(h<=0)continue;h=sqrtf(h);float ta=(-b-h)/a,tb_=(-b+h)/a;ta=mx(ta,.5f);tb_=mn(tb_,zmax);if(tb_<=ta)continue;
   hit[nh++]=i;t0=mn(t0,ta);t1=mx(t1,tb_);step=mn(step,mn(W[4],mn(W[5],W[6]))*.11f);}
  if(!nh)continue;
  step=mx(step,(t1-t0)/90);float T_=1,c0=0,c1=0,c2=0;float t=t0+step*hash3(x,y,41+(int)(E[59]*30));
  for(;t<t1&&T_>.02f;t+=step){v3 P=add(eye,mul(rd,t));
   for(int j=0;j<nh;j++){const float*W=E+128+hit[j]*14;float h;float d=vol_dens(W,P,&h);if(d<=.004f)continue;int type=(int)W[0];
    if(type==3){float g=d*W[11]*step*W[7];c0+=T_*W[8]*g;c1+=T_*W[9]*g;c2+=T_*W[10]*g;continue;}
    float sig=d*W[7];float a=1-expf(-sig*step);float cr,cg,cb;
    if(type==2){float k=d;float core=clampf((k-.62f)*3,0,1)*(1-h);
      cr=1.0f;cg=.07f+.36f*k*k+.35f*core;cb=.008f+.02f*k+.3f*core;float e=W[11]*(.14f+.85f*k*k);cr*=e*W[8];cg*=e*W[9];cb*=e*W[10];}
    else{float hl;float dl=vol_dens(W,add(P,mul(L,mn(W[4],W[6])*.28f)),&hl);float shade=expf(-dl*W[7]*mn(W[4],W[6])*.35f);
      float under=W[11]*(1-h)*(1-h)*(1-h);
      cr=W[8]*(amb.x*.9f+key.x*shade*.75f)+under*1.5f;cg=W[9]*(amb.y*.9f+key.y*shade*.75f)+under*.46f;cb=W[10]*(amb.z*.9f+key.z*shade*.75f)+under*.08f;}
    c0+=T_*a*cr;c1+=T_*a*cg;c2+=T_*a*cb;T_*=1-a;}}
  o[0]=c0;o[1]=c1;o[2]=c2;o[3]=T_;}
}
static void volume_apply(void){
 if(!vol_on)return;
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){float fx=mx((x-1)/3.f,0),fy=mx((y-1)/3.f,0);int ix=(int)fx,iy=(int)fy;if(ix>=VW)ix=VW-1;if(iy>=VH)iy=VH-1;int ix1=ix+1<VW?ix+1:ix,iy1=iy+1<VH?iy+1:iy;float ax=clampf(fx-ix,0,1),ay=clampf(fy-iy,0,1);
  float z=fz[(size_t)y*OW+x];size_t n[4]={(size_t)iy*VW+ix,(size_t)iy*VW+ix1,(size_t)iy1*VW+ix,(size_t)iy1*VW+ix1};float w[4]={(1-ax)*(1-ay),ax*(1-ay),(1-ax)*ay,ax*ay};
  float s[4]={0,0,0,0},ws=0;for(int k=0;k<4;k++){float wg=w[k]*(fabsf(vz[n[k]]-z)<z*.06f?1.f:.02f)+1e-5f;for(int c=0;c<4;c++)s[c]+=vol[n[k]*4+c]*wg;ws+=wg;}
  float*o=full+((size_t)y*OW+x)*3;float T_=s[3]/ws;o[0]=o[0]*T_+s[0]/ws;o[1]=o[1]*T_+s[1]/ws;o[2]=o[2]*T_+s[2]/ws;}
}
/* light rays streaming from one bright point (E[240]=strength, E[241..243]=position) */
static void godrays(float*b,int w,int h){
 float k=E[240];if(k<=0)return;v3 d=sub(V(E[241],E[242],E[243]),eye);float pz=dot(d,fw);if(pz<.5f)return;
 float sx=(cx_+focal*dot(d,rt)/pz)/RW*w,sy=(cy_-focal*dot(d,up)/pz)/RH*h;static float*t=NULL;if(!t)t=malloc(sizeof(float)*w*h*3);memcpy(t,b,sizeof(float)*w*h*3);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float dx=(sx-x)/48,dy=(sy-y)/48;float px=x,py=y,dec=1,s0=0,s1=0,s2=0;
  for(int i=0;i<40;i++){px+=dx;py+=dy;int X=(int)px,Y=(int)py;if(X<0||Y<0||X>=w||Y>=h)break;const float*p=t+((size_t)Y*w+X)*3;
   float dist=hypotf(px-sx,py-sy)/w;float near=clampf(1-dist*2.2f,0,1);s0+=p[0]*dec*near;s1+=p[1]*dec*near;s2+=p[2]*dec*near;dec*=.955f;}
  float*o=b+((size_t)y*w+x)*3;o[0]+=s0*k*.09f;o[1]+=s1*k*.09f;o[2]+=s2*k*.09f;}
}
static inline float aces(float x){return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);}
static void post(unsigned char*out){
 static float tmpq[540*960*3],tmpo[540*960*3];
 #pragma omp parallel for
 for(int y=0;y<OH;y++){for(int x=0;x<OW;x++){float*o=full+((size_t)y*OW+x)*3;
   size_t a=(size_t)(y*2)*RW+x*2,b=a+1,c=a+RW,d=c+1;
   for(int k=0;k<3;k++)o[k]=(mn(hdr[a*3+k],6)+mn(hdr[b*3+k],6)+mn(hdr[c*3+k],6)+mn(hdr[d*3+k],6))*.25f;
   float iz=mx(zb[a],mx(zb[b],mx(zb[c],zb[d])));fz[y*OW+x]=iz>0?1/iz:1000;}}
 const int w=OW/2,h=OH/2;
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t a=(size_t)(y*2)*OW+x*2;float*o=half+(y*w+x)*3;
  for(int k=0;k<3;k++)o[k]=(full[a*3+k]+full[(a+1)*3+k]+full[(a+OW)*3+k]+full[(a+OW+1)*3+k])*.25f;
  float z=mn(fz[a],mn(fz[a+1],mn(fz[a+OW],fz[a+OW+1])));hz[y*w+x]=z;hcoc[y*w+x]=coc_of(z)*.5f;}
 static float disc[56][2];static int init=0;if(!init){for(int i=0;i<56;i++){float r=sqrtf((i+.5f)/56),a=i*2.39996f;disc[i][0]=r*cosf(a);disc[i][1]=r*sinf(a);}init=1;}
 float maxr=E[10]*.5f;
 if(E[9]>0){
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){int q=y*w+x;float c0=hcoc[q],z0=hz[q];float*o=blr+q*3;
   float s[3]={half[q*3],half[q*3+1],half[q*3+2]},ws=1;
   float rr=c0;/* also look for blurred things in front */
   for(int i=0;i<8;i++){int X=x+(int)(disc[i*7][0]*maxr),Y=y+(int)(disc[i*7][1]*maxr);if(X<0||Y<0||X>=w||Y>=h)continue;if(hz[Y*w+X]<z0*.8f)rr=mx(rr,hcoc[Y*w+X]);}
   if(rr>.6f){for(int i=0;i<56;i++){float dx=disc[i][0]*rr,dy=disc[i][1]*rr;int X=x+(int)lrintf(dx),Y=y+(int)lrintf(dy);if(X<0)X=0;if(Y<0)Y=0;if(X>=w)X=w-1;if(Y>=h)Y=h-1;int p=Y*w+X;
      float cs=hcoc[p];if(hz[p]>z0*1.05f)cs=mn(cs,c0*1.6f);float wg=clampf(cs-hypotf(dx,dy)+1.2f,0,1);
      float lum=half[p*3]+half[p*3+1]+half[p*3+2];wg*=1+mx(0,lum-2.2f)*.7f;s[0]+=half[p*3]*wg;s[1]+=half[p*3+1]*wg;s[2]+=half[p*3+2]*wg;ws+=wg;}}
   o[0]=s[0]/ws;o[1]=s[1]/ws;o[2]=s[2]/ws;bl2[q*3]=rr;}
  #pragma omp parallel for
  for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){float fx=mx(x*.5f-.25f,0),fy=mx(y*.5f-.25f,0);int ix=(int)fx,iy=(int)fy,ix1=ix+1<w?ix+1:ix,iy1=iy+1<h?iy+1:iy;float ax=fx-ix,ay=fy-iy;
   float own=coc_of(fz[y*OW+x]);float near=mx(own,bl2[(iy*w+ix)*3]*2);float m=clampf((near-.7f)/2.2f,0,1);if(m<=0)continue;float*o=full+((size_t)y*OW+x)*3;
   for(int k=0;k<3;k++){float b=(blr[(iy*w+ix)*3+k]*(1-ax)+blr[(iy*w+ix1)*3+k]*ax)*(1-ay)+(blr[(iy1*w+ix)*3+k]*(1-ax)+blr[(iy1*w+ix1)*3+k]*ax)*ay;o[k]+=(b-o[k])*m;}}
 }
 volume_apply();
 if(beam_on){
  #pragma omp parallel for
  for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){float fx=mx(x*.25f-.375f,0),fy=mx(y*.25f-.375f,0);int ix=(int)fx,iy=(int)fy,ix1=ix+1<BW?ix+1:ix,iy1=iy+1<BH?iy+1:iy;if(ix>=BW)ix=BW-1;if(iy>=BH)iy=BH-1;if(ix1>=BW)ix1=BW-1;if(iy1>=BH)iy1=BH-1;float ax=fx-ix,ay=fy-iy;float*o=full+((size_t)y*OW+x)*3;
   for(int k=0;k<3;k++)o[k]+=(beam[(iy*BW+ix)*3+k]*(1-ax)+beam[(iy*BW+ix1)*3+k]*ax)*(1-ay)+(beam[(iy1*BW+ix)*3+k]*(1-ax)+beam[(iy1*BW+ix1)*3+k]*ax)*ay;}}
 /* bloom */
 const int bw=OW/4,bh=OH/4;
 #pragma omp parallel for
 for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){float s[3]={0,0,0};for(int j=0;j<4;j++)for(int i=0;i<4;i++){float*p=full+((size_t)(y*4+j)*OW+x*4+i)*3;float l=mx(p[0],mx(p[1],p[2]));float k=mx(l-.95f,0)/mx(l,1e-4f);for(int c=0;c<3;c++)s[c]+=p[c]*k;}
   for(int c=0;c<3;c++)bl1[(y*bw+x)*3+c]=s[c]/16;}
 godrays(bl1,bw,bh);boxblur(bl1,tmpq,bw,bh,3);boxblur(bl1,tmpq,bw,bh,3);memcpy(tmpo,bl1,sizeof(float)*bw*bh*3);boxblur(tmpo,tmpq,bw,bh,14);boxblur(tmpo,tmpq,bw,bh,14);
 static unsigned char gam[4097];static int gi=0;if(!gi){for(int i=0;i<=4096;i++)gam[i]=(unsigned char)(powf(i/4096.f,1/2.2f)*255+.5f);gi=1;}
 float expo=E[45],vig=E[46],sat=E[58],flash=E[88],gr=E[89];int frame=(int)(E[59]*30+.5f);
 #pragma omp parallel for
 for(int y=0;y<OH;y++){for(int x=0;x<OW;x++){float*p=full+((size_t)y*OW+x)*3;
  float fx=mx(x*.25f-.375f,0),fy=mx(y*.25f-.375f,0);int ix=(int)fx,iy=(int)fy,ix1=ix+1<bw?ix+1:ix,iy1=iy+1<bh?iy+1:iy;float ax=fx-ix,ay=fy-iy;float c[3];
  for(int k=0;k<3;k++){float b1=(bl1[(iy*bw+ix)*3+k]*(1-ax)+bl1[(iy*bw+ix1)*3+k]*ax)*(1-ay)+(bl1[(iy1*bw+ix)*3+k]*(1-ax)+bl1[(iy1*bw+ix1)*3+k]*ax)*ay;
    float b2=(tmpo[(iy*bw+ix)*3+k]*(1-ax)+tmpo[(iy*bw+ix1)*3+k]*ax)*(1-ay)+(tmpo[(iy1*bw+ix)*3+k]*(1-ax)+tmpo[(iy1*bw+ix1)*3+k]*ax)*ay;c[k]=(p[k]+b1*.35f+b2*.4f)*expo;}
  float dx=(x-OW*.5f)/(float)OW,dy=(y-OH*.46f)/(float)OH;float r=sqrtf(dx*dx*1.7f+dy*dy)-.3f;float v=1-vig*clampf(r*1.7f,0,1)*clampf(r*1.7f,0,1);
  for(int k=0;k<3;k++)c[k]=aces(c[k]*v);
  float l=c[0]*.3f+c[1]*.55f+c[2]*.15f;for(int k=0;k<3;k++)c[k]=l+(c[k]-l)*sat;
  float g=(hash3(x,y,frame)-.5f)*gr;unsigned char*o=out+((size_t)y*OW+x)*3;
  for(int k=0;k<3;k++){float u=clampf(c[k],0,1);int val=gam[(int)(u*4096)]+(int)lrintf(g*255)+(int)(flash*255*(k==2?.95f:1));o[k]=val<0?0:val>255?255:val;}}}
}
static int rd(void*p,size_t n){return fread(p,1,n,stdin)==n;}
int main(int argc,char**argv){
 static Part P[512];NPART=make_parts(P);memcpy(parts,P,sizeof P);
 if(argc>1&&!strcmp(argv[1],"build")){
  for(int i=0;i<NPART;i++){build_part(&parts[i],&meshes[i]);meshes[i].part=i;fprintf(stderr,"%s %d\n",meshes[i].name,meshes[i].nt);}NMESH=NPART;save_all();return 0;}
 load_all();param_meshes();
 if(argc>1&&!strcmp(argv[1],"list")){for(int i=0;i<NMESH;i++)printf("M %s\n",meshes[i].name);
   #define X(n) printf("T " #n "\n");
   MATS
   #undef X
   return 0;}
 for(int i=0;i<256;i++)lin8[i]=powf(i/255.f,2.2f);noise_init();
 size_t R=(size_t)RW*RH;zb=malloc(R*4);bu=malloc(R*4);bv=malloc(R*4);ib=malloc(R*4);tb=malloc(R*4);gal=malloc(R*12);gn=malloc(R*12);gm=malloc(R);gao=malloc(R*4);hdr=malloc(R*12);
 smap=malloc(sizeof(float)*SM*SM);ssao=malloc(sizeof(float)*(RW/3)*(RH/3));full=malloc(sizeof(float)*OW*OH*3);fz=malloc(sizeof(float)*OW*OH);half=malloc(sizeof(float)*OW*OH);hz=malloc(sizeof(float)*OW*OH/4);hcoc=malloc(sizeof(float)*OW*OH/4);
 blr=malloc(sizeof(float)*OW*OH);bl1=malloc(sizeof(float)*OW*OH);bl2=malloc(sizeof(float)*OW*OH);unsigned char*out=malloc((size_t)OW*OH*3);
 if(!rd(&NPAL,4))die("no palettes\n");PAL=malloc(sizeof(float)*NPAL*NMAT*3);if(!rd(PAL,sizeof(float)*NPAL*NMAT*3))die("short palettes\n");
 if(!rd(&NTEX,4))die("no textures\n");for(int i=0;i<NTEX;i++){if(!rd(&TW[i],4)||!rd(&TH[i],4))die("tex\n");TEXD[i]=malloc((size_t)TW[i]*TH[i]*3);if(!rd(TEXD[i],(size_t)TW[i]*TH[i]*3))die("tex data\n");}
 while(rd(E,sizeof E)){
  if(!rd(&ninst,4))break;if(ninst>icap){icap=ninst*2;inst=realloc(inst,icap*sizeof(Inst));pvoff=realloc(pvoff,icap*sizeof(size_t));}
  if(!rd(inst,sizeof(Inst)*ninst))break;
  size_t tot=0;for(int i=0;i<ninst;i++){if(inst[i].mesh<0||inst[i].mesh>=NMESH)die("bad mesh id\n");pvoff[i]=tot;tot+=meshes[inst[i].mesh].nv;}
  if(tot>pvcap){pvcap=tot*3/2;pv=realloc(pv,pvcap*sizeof(PV));}
  eye=V(E[0],E[1],E[2]);fw=nrm(sub(V(E[3],E[4],E[5]),eye));v3 r0=nrm(cross(fw,V(0,1,0))),u0=cross(r0,fw);float cr=cosf(E[7]),sr=sinf(E[7]);rt=add(mul(r0,cr),mul(u0,sr));up=sub(mul(u0,cr),mul(r0,sr));
  focal=(RH*.5f)/tanf(E[6]*.5f*3.14159265f/180);cx_=RW*.5f;cy_=RH*.5f;
  L=nrm(V(E[21],E[22],E[23]));Lr=nrm(cross(V(0,1,0),L));Lu=cross(L,Lr);Sc=V(E[54],E[55],E[56]);Ss=E[57];
  #pragma omp parallel for schedule(dynamic,4)
  for(int i=0;i<ninst;i++)transform_inst(i);
  memset(zb,0,R*4);
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<8;b++)raster_band(b*RH/8,(b+1)*RH/8);
  shadow_pass();gbuffer_pass();ssao_pass();light_pass();reflect_pass();beam_pass();volume_pass();post(out);
  fwrite(out,1,(size_t)OW*OH*3,stdout);fflush(stdout);}
 return 0;}
