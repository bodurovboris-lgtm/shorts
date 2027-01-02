// Physically based path tracer: random-walk subsurface skin, layered eyes, Chiang hair, sheen cloth, rect lights with MIS. Units: dm.
#include <immintrin.h>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <thread>
#include <atomic>
using namespace std;
struct V{float x,y,z;V(float a=0):x(a),y(a),z(a){}V(float a,float b,float c):x(a),y(b),z(c){}float&operator[](int i){return(&x)[i];}float operator[](int i)const{return(&x)[i];}};
#define O_(op) inline V operator op(V a,V b){return V(a.x op b.x,a.y op b.y,a.z op b.z);}
O_(+)O_(-)O_(*)O_(/)
inline V&operator+=(V&a,V b){a=a+b;return a;}inline V&operator*=(V&a,V b){a=a*b;return a;}inline V operator-(V a){return V(-a.x,-a.y,-a.z);}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
inline float len(V a){return sqrtf(dot(a,a));}inline V nrm(V a){return a*(1/max(len(a),1e-20f));}inline float mxc(V a){return max(a.x,max(a.y,a.z));}inline V vexp(V a){return V(expf(a.x),expf(a.y),expf(a.z));}
inline float cl(float a,float l=0,float h=1){return a<l?l:a>h?h:a;}inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}inline V mix(V a,V b,float t){return a*(1-t)+b*t;}inline float mix(float a,float b,float t){return a+(b-a)*t;}
struct Rng{uint64_t s;float operator()(){s=s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((s>>18)^s)>>27,r=s>>59;x=(x>>r)|(x<<((-r)&31));return (x>>8)*(1.f/16777216);}};
inline void basis(V n,V&a,V&b){float s=copysignf(1,n.z),q=-1/(s+n.z),c=n.x*n.y*q;a=V(1+s*n.x*n.x*q,s*c,-s*n.x);b=V(c,s+n.y*n.y*q,-n.y);}
const float PI=3.14159265f;
// ---- BVH8 over SoA leaves. kind 0 triangles, 1 hair segments
struct alignas(32) Node{float b[6][8];int c[8];int n[8];};
struct alignas(32) Leaf{float d[9][8];int id[8];};
struct BVH{int kind=0;vector<Node>N;vector<Leaf>L;
 struct P{V lo,hi,c;int i;};
 static float area(V l,V h){V d=h-l;return d.x<0?0:d.x*d.y+d.y*d.z+d.z*d.x;}
 struct R{int a,b;V lo,hi;};
 void bounds(vector<P>&p,R&r){r.lo=V(1e30f);r.hi=V(-1e30f);for(int i=r.a;i<r.b;i++)for(int k=0;k<3;k++){r.lo[k]=min(r.lo[k],p[i].lo[k]);r.hi[k]=max(r.hi[k],p[i].hi[k]);}}
 bool split(vector<P>&p,R r,R&x,R&y){if(r.b-r.a<=8)return false;V cl_(1e30f),ch(-1e30f);for(int i=r.a;i<r.b;i++)for(int k=0;k<3;k++){cl_[k]=min(cl_[k],p[i].c[k]);ch[k]=max(ch[k],p[i].c[k]);}
  float best=1e30f;int ba=-1,bb=0;const int B=16;for(int k=0;k<3;k++){float e=ch[k]-cl_[k];if(e<1e-9f)continue;V lo[B],hi[B];int c[B]={0};for(int j=0;j<B;j++)lo[j]=V(1e30f),hi[j]=V(-1e30f);float s=B/e*.9999f;
   int st=max(1,(r.b-r.a)/40000);for(int i=r.a;i<r.b;i+=st){int j=(p[i].c[k]-cl_[k])*s;c[j]++;for(int q=0;q<3;q++){lo[j][q]=min(lo[j][q],p[i].lo[q]);hi[j][q]=max(hi[j][q],p[i].hi[q]);}}
   float ra[B];V l(1e30f),h(-1e30f);int n=0;for(int j=B-1;j>0;j--){n+=c[j];for(int q=0;q<3;q++){l[q]=min(l[q],lo[j][q]);h[q]=max(h[q],hi[j][q]);}ra[j]=n?area(l,h)*n:0;}l=V(1e30f);h=V(-1e30f);n=0;
   for(int j=0;j<B-1;j++){n+=c[j];for(int q=0;q<3;q++){l[q]=min(l[q],lo[j][q]);h[q]=max(h[q],hi[j][q]);}float cst=(n?area(l,h)*n:0)+ra[j+1];if(cst<best&&n>0){best=cst;ba=k;bb=j;}}}
  int m;if(ba<0)m=(r.a+r.b)/2;else{float s=B/(ch[ba]-cl_[ba])*.9999f;m=partition(p.begin()+r.a,p.begin()+r.b,[&](const P&q){return int((q.c[ba]-cl_[ba])*s)<=bb;})-p.begin();if(m==r.a||m==r.b){m=(r.a+r.b)/2;nth_element(p.begin()+r.a,p.begin()+m,p.begin()+r.b,[&](const P&a,const P&b){return a.c[ba]<b.c[ba];});}}
  x={r.a,m};y={m,r.b};bounds(p,x);bounds(p,y);return true;}
 template<class F>int rec(vector<P>&p,R r,F&fill){int me=N.size();N.emplace_back();R c[8];int n=1;c[0]=r;bool fx[8]={0};while(n<8){int b=-1;float ba=-1;for(int i=0;i<n;i++)if(!fx[i]&&c[i].b-c[i].a>8){float a=area(c[i].lo,c[i].hi);if(a>ba)ba=a,b=i;}if(b<0)break;R x,y;if(!split(p,c[b],x,y)){fx[b]=1;continue;}c[b]=x;c[n++]=y;}
  Node nd;for(int i=0;i<8;i++){for(int k=0;k<3;k++){nd.b[k][i]=i<n?c[i].lo[k]:1e30f;nd.b[k+3][i]=i<n?c[i].hi[k]:-1e30f;}nd.c[i]=0;nd.n[i]=0;}
  for(int i=0;i<n;i++){if(c[i].b-c[i].a<=8){Leaf l;memset(&l,0,sizeof l);for(int j=0;j<8;j++){l.id[j]=-1;if(j<c[i].b-c[i].a){l.id[j]=p[c[i].a+j].i;fill(l,j,l.id[j]);}}nd.c[i]=L.size();nd.n[i]=1;L.push_back(l);}else{nd.c[i]=rec(p,c[i],fill);}}
  N[me]=nd;return me;}
 template<class F>void build(vector<P>&p,F fill){N.clear();L.clear();if(p.empty())return;R r{0,(int)p.size()};bounds(p,r);rec(p,r,fill);}
 // returns id or -1. hair: u = offset h
 int hit(V o,V d,float tmin,float&tmax,float&u,float&v,bool any=false)const{if(N.empty())return -1;int st[128],sp=0;st[sp++]=0;int id=-1;V iv(1/(fabsf(d.x)<1e-12f?1e-12f:d.x),1/(fabsf(d.y)<1e-12f?1e-12f:d.y),1/(fabsf(d.z)<1e-12f?1e-12f:d.z));
  __m256 ix=_mm256_set1_ps(iv.x),iy=_mm256_set1_ps(iv.y),iz=_mm256_set1_ps(iv.z),ox=_mm256_set1_ps(o.x),oy=_mm256_set1_ps(o.y),oz=_mm256_set1_ps(o.z),dx=_mm256_set1_ps(d.x),dy=_mm256_set1_ps(d.y),dz=_mm256_set1_ps(d.z),T0=_mm256_set1_ps(tmin);int sx=iv.x<0,sy=iv.y<0,sz=iv.z<0;float sd[128];sd[0]=0;
  while(sp){--sp;if(sd[sp]>tmax)continue;int c=st[sp];if(c<0){const Leaf&l=L[~c];
#define LD(k) _mm256_load_ps(l.d[k])
#define MU _mm256_mul_ps
#define SU _mm256_sub_ps
#define AD _mm256_add_ps
    __m256 TM=_mm256_set1_ps(tmax);__m256i idv=_mm256_load_si256((__m256i*)l.id);__m256 val=_mm256_castsi256_ps(_mm256_cmpgt_epi32(idv,_mm256_set1_epi32(-1)));
    if(kind==0){__m256 e1x=LD(3),e1y=LD(4),e1z=LD(5),e2x=LD(6),e2y=LD(7),e2z=LD(8);__m256 px=SU(MU(dy,e2z),MU(dz,e2y)),py=SU(MU(dz,e2x),MU(dx,e2z)),pz=SU(MU(dx,e2y),MU(dy,e2x));__m256 det=AD(MU(e1x,px),AD(MU(e1y,py),MU(e1z,pz)));__m256 inv=_mm256_div_ps(_mm256_set1_ps(1),det);__m256 tx=SU(ox,LD(0)),ty=SU(oy,LD(1)),tz=SU(oz,LD(2));__m256 U=MU(AD(MU(tx,px),AD(MU(ty,py),MU(tz,pz))),inv);__m256 qx=SU(MU(ty,e1z),MU(tz,e1y)),qy=SU(MU(tz,e1x),MU(tx,e1z)),qz=SU(MU(tx,e1y),MU(ty,e1x));__m256 W=MU(AD(MU(dx,qx),AD(MU(dy,qy),MU(dz,qz))),inv);__m256 T=MU(AD(MU(e2x,qx),AD(MU(e2y,qy),MU(e2z,qz))),inv);__m256 z=_mm256_set1_ps(-1e-6f);
     __m256 ok=_mm256_and_ps(_mm256_and_ps(_mm256_cmp_ps(U,z,_CMP_GE_OQ),_mm256_cmp_ps(W,z,_CMP_GE_OQ)),_mm256_and_ps(_mm256_cmp_ps(AD(U,W),_mm256_set1_ps(1.000001f),_CMP_LE_OQ),_mm256_and_ps(_mm256_cmp_ps(T,T0,_CMP_GT_OQ),_mm256_cmp_ps(T,TM,_CMP_LT_OQ))));int m=_mm256_movemask_ps(_mm256_and_ps(ok,val));if(m){alignas(32)float t[8],uu[8],vv[8];_mm256_store_ps(t,T);_mm256_store_ps(uu,U);_mm256_store_ps(vv,W);while(m){int i=__builtin_ctz(m);m&=m-1;if(t[i]<tmax){tmax=t[i];u=uu[i];v=vv[i];id=l.id[i];}}if(any)return id;}}
    else{// segment p0(0-2) e(3-5) r0(6) dr(7): closest approach of ray and axis
     __m256 wx=SU(ox,LD(0)),wy=SU(oy,LD(1)),wz=SU(oz,LD(2)),ex=LD(3),ey=LD(4),ez=LD(5);__m256 b=AD(MU(dx,ex),AD(MU(dy,ey),MU(dz,ez))),cc=AD(MU(ex,ex),AD(MU(ey,ey),MU(ez,ez))),dd=AD(MU(dx,wx),AD(MU(dy,wy),MU(dz,wz))),ee=AD(MU(ex,wx),AD(MU(ey,wy),MU(ez,wz)));__m256 D=_mm256_max_ps(SU(cc,MU(b,b)),_mm256_set1_ps(1e-14f));__m256 s=_mm256_div_ps(SU(ee,MU(b,dd)),D);s=_mm256_min_ps(_mm256_max_ps(s,_mm256_setzero_ps()),_mm256_set1_ps(1));__m256 T=SU(MU(s,b),dd);__m256 rx=SU(AD(wx,MU(T,dx)),MU(s,ex)),ry=SU(AD(wy,MU(T,dy)),MU(s,ey)),rz=SU(AD(wz,MU(T,dz)),MU(s,ez));__m256 r2=AD(MU(rx,rx),AD(MU(ry,ry),MU(rz,rz)));__m256 R=AD(LD(6),MU(s,LD(7)));
     __m256 ok=_mm256_and_ps(_mm256_cmp_ps(r2,MU(R,R),_CMP_LT_OQ),_mm256_and_ps(_mm256_cmp_ps(T,T0,_CMP_GT_OQ),_mm256_cmp_ps(T,TM,_CMP_LT_OQ)));int m=_mm256_movemask_ps(_mm256_and_ps(ok,val));if(m){alignas(32)float t[8],q[8],R_[8],S[8],X[8],Y[8],Z[8];_mm256_store_ps(t,T);_mm256_store_ps(q,r2);_mm256_store_ps(R_,R);_mm256_store_ps(S,s);_mm256_store_ps(X,rx);_mm256_store_ps(Y,ry);_mm256_store_ps(Z,rz);while(m){int i=__builtin_ctz(m);m&=m-1;if(t[i]<tmax){tmax=t[i];V e(l.d[3][i],l.d[4][i],l.d[5][i]);float sg=dot(cross(d,e),V(X[i],Y[i],Z[i]))>0?1:-1;u=sg*sqrtf(q[i])/R_[i];v=S[i];id=l.id[i];}}if(any)return id;}}
    continue;}
   const Node&n=N[c];__m256 tn=_mm256_max_ps(_mm256_max_ps(MU(SU(_mm256_load_ps(n.b[sx?3:0]),ox),ix),MU(SU(_mm256_load_ps(n.b[sy?4:1]),oy),iy)),_mm256_max_ps(MU(SU(_mm256_load_ps(n.b[sz?5:2]),oz),iz),T0));__m256 tf=_mm256_min_ps(_mm256_min_ps(MU(SU(_mm256_load_ps(n.b[sx?0:3]),ox),ix),MU(SU(_mm256_load_ps(n.b[sy?1:4]),oy),iy)),_mm256_min_ps(MU(SU(_mm256_load_ps(n.b[sz?2:5]),oz),iz),_mm256_set1_ps(tmax)));
   int m=_mm256_movemask_ps(_mm256_cmp_ps(tn,MU(tf,_mm256_set1_ps(1.00001f)),_CMP_LE_OQ));if(!m)continue;alignas(32)float t[8];_mm256_store_ps(t,tn);int s0=sp;while(m){int i=__builtin_ctz(m);m&=m-1;int cc=n.n[i]?~n.c[i]:n.c[i];int j=sp++;while(j>s0&&sd[j-1]<t[i]){sd[j]=sd[j-1];st[j]=st[j-1];j--;}sd[j]=t[i];st[j]=cc;}}
  return id;}
};