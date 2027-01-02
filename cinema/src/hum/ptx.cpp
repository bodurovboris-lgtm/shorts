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
#define NA 16
struct Mesh{vector<V>P,N;vector<float>A;vector<int>F;vector<uint8_t>M;};
static Mesh SK,OT;static BVH bS,bO,bH;
static vector<V>HP;static vector<float>HR;static vector<int>HS,HI;struct Str{V sa;float eta,bm,bn;};static vector<Str>ST;
struct Light{V c,u,v,n,L;float A;};static vector<Light>LT;static float ENV[8];
static float MAT[32][16];static float SP[64];// skin params
struct Surf{V p,n,ng,wo;float A[NA];int m;V e1,e2,r1,r2;};
static V restT(const Surf&s,V t){float a=dot(s.e1,s.e1),b=dot(s.e1,s.e2),c=dot(s.e2,s.e2),d=dot(t,s.e1),e=dot(t,s.e2),q=a*c-b*b;if(fabsf(q)<1e-20f)return t;float u=(c*d-b*e)/q,v=(a*e-b*d)/q;V r=s.r1*u+s.r2*v;float l=len(r);return l>2.5f||l<.3f?nrm(r):r;}
#include "skin.inc"
// ---- GGX
inline float D_(float a,float c){float t=c*c*(a*a-1)+1;return a*a/(PI*t*t);}inline float G1(float a,float c){return 2*c/(c+sqrtf(a*a+(1-a*a)*c*c));}inline float F_(float f0,float c){float m=1-c;float q=m*m;return f0+(1-f0)*q*q*m;}
inline V ggxH(V wo,V n,float a,Rng&r){V t,b;basis(n,t,b);V w(dot(wo,t),dot(wo,b),dot(wo,n));V vh=nrm(V(a*w.x,a*w.y,w.z));float l=vh.x*vh.x+vh.y*vh.y;V T1=l>0?V(-vh.y,vh.x,0)*(1/sqrtf(l)):V(1,0,0),T2=cross(vh,T1);float q=sqrtf(r()),ph=2*PI*r();float t1=q*cosf(ph),t2=q*sinf(ph),s=.5f*(1+vh.z);t2=(1-s)*sqrtf(max(0.f,1-t1*t1))+s*t2;V h=T1*t1+T2*t2+vh*sqrtf(max(0.f,1-t1*t1-t2*t2));h=nrm(V(a*h.x,a*h.y,max(1e-6f,h.z)));return t*h.x+b*h.y+n*h.z;}
inline V cosd(V n,Rng&r,float&c){V t,b;basis(n,t,b);float u=r(),p=2*PI*r(),s=sqrtf(u);c=sqrtf(max(1e-6f,1-u));return t*(s*cosf(p))+b*(s*sinf(p))+n*c;}
// ---- hair (Chiang et al. 2016)
inline float I0(float x){float v=0,x2=1;int64_t f=1;int i4=1;for(int i=0;i<10;i++){if(i>1)f*=i;v+=x2/(float(i4)*f*f);x2*=x*x;i4*=4;}return v;}inline float lI0(float x){return x>12?x+.5f*(-logf(2*PI)+logf(1/x)+1/(8*x)):logf(I0(x));}
inline float Mp(float ci,float co,float si,float so,float v){float a=ci*co/v,b=si*so/v;return v<=.1f?expf(lI0(a)-b-1/v+.6931f+logf(1/(2*v))):expf(-b)*I0(a)/(sinhf(1/v)*2*v);}
inline float lgc(float x,float s){x=fabsf(x);float e=expf(-x/s);return e/(s*(1+e)*(1+e));}inline float lgcdf(float x,float s){return 1/(1+expf(-x/s));}
inline float tlg(float x,float s){return lgc(x,s)/(lgcdf(PI,s)-lgcdf(-PI,s));}
struct HB{V T,Y,Z;float h,eta,v[4],s,go,sto,cto,pho,s2[3],c2[3];V ap[4];float pd[4];float gt;
 void init(V wo,V t,float hh,const Str&q){T=t;h=hh;eta=1.55f;Y=nrm(wo-T*dot(wo,T));Z=cross(T,Y);sto=dot(wo,T);cto=sqrtf(max(0.f,1-sto*sto));pho=0;go=asinf(cl(h,-1,1));float b=q.bm;v[0]=.726f*b+.812f*b*b+3.7f*powf(b,20);v[0]*=v[0];v[1]=.25f*v[0];v[2]=4*v[0];v[3]=v[2];float bn=q.bn;s=.626657f*(.265f*bn+1.194f*bn*bn+5.372f*powf(bn,22));s2[0]=sinf(.0436f);c2[0]=cosf(.0436f);for(int i=1;i<3;i++){s2[i]=2*c2[i-1]*s2[i-1];c2[i]=c2[i-1]*c2[i-1]-s2[i-1]*s2[i-1];}
  float st=sto/eta,ct=sqrtf(1-st*st),ep=sqrtf(eta*eta-sto*sto)/max(cto,1e-4f),sg=h/ep,cg=sqrtf(max(0.f,1-sg*sg));gt=asinf(cl(sg,-1,1));V tr=vexp(q.sa*(-2*cg/ct));float co=cto*sqrtf(max(0.f,1-h*h));float r0=(1-eta)/(1+eta);r0*=r0;float f=F_(r0,co);ap[0]=V(f);ap[1]=tr*((1-f)*(1-f));ap[2]=ap[1]*tr*f;ap[3]=ap[2]*f*tr/(V(1)-tr*f);float sm=0;for(int i=0;i<4;i++){pd[i]=(ap[i].x+ap[i].y+ap[i].z)/3;sm+=pd[i];}for(int i=0;i<4;i++)pd[i]/=sm;}
 float Phi(int p){return 2*p*gt-2*go+p*PI;}
 void tilt(int p,float&so,float&co){if(p==0){so=sto*c2[1]-cto*s2[1];co=cto*c2[1]+sto*s2[1];}else if(p==1){so=sto*c2[0]+cto*s2[0];co=cto*c2[0]-sto*s2[0];}else if(p==2){so=sto*c2[2]+cto*s2[2];co=cto*c2[2]-sto*s2[2];}else{so=sto;co=cto;}co=fabsf(co);}
 V f(V wi,float&pdf){float si=dot(wi,T),ci=sqrtf(max(0.f,1-si*si));float ph=atan2f(dot(wi,Z),dot(wi,Y));V r(0);pdf=0;for(int p=0;p<3;p++){float so,co;tilt(p,so,co);float d=ph-Phi(p);while(d>PI)d-=2*PI;while(d<-PI)d+=2*PI;float m=Mp(ci,co,si,so,v[p])*tlg(d,s);r+=ap[p]*m;pdf+=pd[p]*m;}float m=Mp(ci,cto,si,sto,v[3])/(2*PI);r+=ap[3]*m;pdf+=pd[3]*m;return r;}// includes cos
 V sample(Rng&r){float u=r();int p=0;while(p<3&&u>=pd[p])u-=pd[p++];float so,co;tilt(p,so,co);float u1=max(r(),1e-5f),c=1+v[p]*logf(u1+(1-u1)*expf(-2/v[p]));float sn=sqrtf(max(0.f,1-c*c)),cp=cosf(2*PI*r());float si=-c*so+sn*cp*co,ci=sqrtf(max(0.f,1-si*si));float dp;if(p<3){float k0=lgcdf(-PI,s),k1=lgcdf(PI,s),x=-s*logf(1/(r()*(k1-k0)+k0)-1);dp=Phi(p)+cl(x,-PI,PI);}else dp=2*PI*r();return T*si+Y*(ci*cosf(dp))+Z*(ci*sinf(dp));}};
// ---- scene queries
struct Hit{float t,u,v;int id,k;};// k 0 skin 1 other 2 hair
inline Hit trace(V o,V d,float tmin,float tmax=1e9f){Hit h{tmax,0,0,-1,-1};int i=bS.hit(o,d,tmin,h.t,h.u,h.v);if(i>=0)h.id=i,h.k=0;i=bO.hit(o,d,tmin,h.t,h.u,h.v);if(i>=0)h.id=i,h.k=1;i=bH.hit(o,d,tmin,h.t,h.u,h.v);if(i>=0)h.id=i,h.k=2;return h;}
inline bool occ(V o,V d,float tmin,float tmax){float u,v,t=tmax;if(bO.hit(o,d,tmin,t,u,v,true)>=0)return true;t=tmax;if(bH.hit(o,d,tmin,t,u,v,true)>=0)return true;t=tmax;return bS.hit(o,d,tmin,t,u,v,true)>=0;}
inline V env(V d){float u=.5f*(d.y+1);V a(ENV[0],ENV[1],ENV[2]),b(ENV[3],ENV[4],ENV[5]);return mix(a,b,u);}
inline V hitL(V o,V d,float tmax,float&pdf){V L(0);pdf=0;for(auto&l:LT){float c=-dot(d,l.n);if(c<=1e-4f)continue;float t=dot(o-l.c,l.n)/c;if(t<=1e-3f||t>=tmax)continue;V q=o+d*t-l.c;float a=dot(q,l.u)/dot(l.u,l.u),b=dot(q,l.v)/dot(l.v,l.v);if(fabsf(a)>1||fabsf(b)>1)continue;float e=ss(1.f,.75f,fabsf(a))*ss(1.f,.75f,fabsf(b));L+=l.L*e;pdf+=t*t/(c*l.A*LT.size());}return L;}
struct LS{V d,L;float t,pdf;};
inline bool sampL(V p,Rng&r,LS&s){if(LT.empty())return false;auto&l=LT[min((int)(r()*LT.size()),(int)LT.size()-1)];float a=2*r()-1,b=2*r()-1;V q=l.c+l.u*a+l.v*b-p;s.t=len(q);s.d=q*(1/s.t);float c=-dot(s.d,l.n);if(c<=1e-4f)return false;s.pdf=s.t*s.t/(c*l.A*LT.size());s.L=l.L*(ss(1.f,.75f,fabsf(a))*ss(1.f,.75f,fabsf(b)));return true;}
inline float mis(float a,float b){return a*a/(a*a+b*b);}
static void surf(const Mesh&M,const Hit&h,V o,V d,Surf&s){const int*f=&M.F[h.id*3];float w=1-h.u-h.v;V a=M.P[f[0]],b=M.P[f[1]],c=M.P[f[2]];s.p=a*w+b*h.u+c*h.v;s.ng=nrm(cross(b-a,c-a));s.e1=b-a;s.e2=c-a;{const float*q=&M.A[f[0]*NA],*w_=&M.A[f[1]*NA],*z=&M.A[f[2]*NA];V r0(q[0],q[1],q[2]);s.r1=V(w_[0],w_[1],w_[2])-r0;s.r2=V(z[0],z[1],z[2])-r0;}s.n=nrm(M.N[f[0]]*w+M.N[f[1]]*h.u+M.N[f[2]]*h.v);if(dot(s.ng,s.n)<0)s.ng=-s.ng;for(int k=0;k<NA;k++)s.A[k]=M.A[f[0]*NA+k]*w+M.A[f[1]*NA+k]*h.u+M.A[f[2]*NA+k]*h.v;s.m=M.M[h.id];s.wo=-d;}
static V radiance(V o,V d,Rng&r,V*AOV){V L(0),T(1);bool dif=false;V L0(0);float lp=0;bool spec=true;float tmin=1e-4f;int hb=0;bool first=true;float wid=0;
 for(int dep=0;dep<40;dep++){Hit h=trace(o,d,tmin);float pl;V Le=hitL(o,d,h.t,pl);if(pl>0&&dep>0){L+=T*Le*(spec?1.f:mis(lp,pl));}
  if(h.k<0){if(dep==0){if(ENV[6]>0)L+=T*V(ENV[6],ENV[6]*1.02f,ENV[6]*1.06f)*.88f;}else L+=T*env(d);break;}
  if(h.k==2){int s=HS[h.id];V e=HP[s+1]-HP[s];V p=o+d*h.t;V tn=nrm(e);HB b;const Str&q=ST[HI[h.id]];b.init(-d,tn,h.u,q);float rad=mix(HR[s],HR[s+1],h.v);first=false;
   LS ls;if(sampL(p,r,ls)){float pb;V f=b.f(ls.d,pb);if(mxc(f)>0&&!occ(p,ls.d,rad*2.2f,ls.t*.9999f))L+=T*f*ls.L*(mis(ls.pdf,pb)/ls.pdf);}
   d=b.sample(r);V f=b.f(d,lp);if(lp<=1e-8f)break;T*=f*(1/lp);o=p;tmin=rad*2.2f;spec=false;if(++hb>24)break;if(hb>4){float q_=cl(mxc(T),.05f,.97f);if(r()>q_)break;T*=V(1/q_);}continue;}
  Surf s;surf(h.k==0?SK:OT,h,o,d,s);V n=s.n,wo=s.wo;if(dot(s.ng,wo)<0&&h.k==1){n=-n;s.ng=-s.ng;}if(dot(n,wo)<.02f)n=nrm(n+wo*(.03f-dot(n,wo)));
  V alb(.5f);float ro=.5f,f0=.04f,ro2=0,lw=0,spw=1;V mfp(0);V sheen(0);V dn=n;
  if(h.k==0){SkinOut k;skin(s.A,s.p,n,wo,dep==0||spec,k,&s);n=k.n;alb=k.alb;ro=k.ro;ro2=k.ro2;lw=.28f;f0=.028f;spw=k.sp;mfp=k.mfp;dn=k.nd;}
  else{other(s,n,dn,alb,ro,f0,spw,sheen,mfp,r,dep==0);}
  if(dot(n,wo)<.02f)n=nrm(n+wo*(.03f-dot(n,wo)));
  bool eyeb=h.k==1&&MAT[s.m][6]==1;bool smo=first;if(smo){AOV[0]+=alb;AOV[1]+=n;}first=false;
  float cw=dot(n,wo);float a1=max(ro*ro,.0009f),a2=max(ro2*ro2,.0009f);float Fo=min(F_(f0,cw)*spw,.55f);float ps=cl(Fo*2.5f,eyeb?.4f:.08f,.75f);
  auto sbr=[&](V wi,float&pdf)->float{float ci=dot(n,wi);if(ci<=0){pdf=0;return 0;}V hh=nrm(wi+wo);float ch=dot(n,hh),co=max(dot(wo,hh),1e-4f);float D=D_(a1,ch),f=D*G1(a1,cw)*G1(a1,ci);pdf=D*G1(a1,cw)/(4*cw);if(lw>0){float d2=D_(a2,ch);f=mix(f,d2*G1(a2,cw)*G1(a2,ci),lw);pdf=mix(pdf,d2*G1(a2,cw)/(4*cw),lw);}return min(F_(f0,co)*spw,.9f)*f/(4*cw);};
  float eps=3e-4f;LS ls;V p0=s.p+s.ng*eps;
  if(sampL(p0,r,ls)&&dot(ls.d,s.ng)>0){float pdf;float f=sbr(ls.d,pdf);V fd(0);float cd=dot(dn,ls.d);if(mfp.x<=0&&cd>0)fd=alb*(cd/PI*(1-F_(f0,cw)*spw));if(sheen.x>0){V hh=nrm(wo+ls.d);float sh=sqrtf(max(0.f,1-dot(n,hh)*dot(n,hh)));fd+=sheen*(powf(sh,3.f)*max(0.f,dot(n,ls.d))*.4f);}
   if((f>0||mxc(fd)>0)&&!occ(p0,ls.d,1e-4f,ls.t*.9999f)){float pb=ps*pdf+(mfp.x<=0?(1-ps)*max(0.f,cd)/PI:0);V q_=T*ls.L*(mis(ls.pdf,pb)/ls.pdf);V sp_=q_*f;float ms=mxc(sp_);if(ms>1.6f)sp_*=V(1.6f/ms);L+=sp_+q_*fd;if(smo)AOV[2]+=q_*fd;}}
  if(r()<ps){V hh=ggxH(wo,n,r()<lw?a2:a1,r);V wi=hh*(2*dot(wo,hh))-wo;if(dot(wi,s.ng)<=0)break;float pdf;float f=sbr(wi,pdf);if(pdf<=0)break;T*=V(f/(pdf*ps));lp=ps*pdf;d=wi;o=p0;spec=ro<.12f;tmin=1e-4f;}
  else{T*=V(1/(1-ps));if(smo){dif=true;L0=L;}
   if(mfp.x<=0){float c;V wi=cosd(dn,r,c);if(dot(wi,s.ng)<=0)break;float pd_;float sp_=0;(void)sp_;V f=alb*(1-F_(f0,cw)*spw);if(sheen.x>0){V hh=nrm(wo+wi);float sh=sqrtf(max(0.f,1-dot(n,hh)*dot(n,hh)));f+=sheen*(powf(sh,3.f)*.4f*PI);}T*=f;sbr(wi,pd_);lp=(1-ps)*c/PI+ps*pd_;d=wi;o=p0;spec=false;tmin=1e-4f;}
   else{// random walk
    T*=V(1-Fo);V A=alb,al,sg;for(int c=0;c<3;c++){float a=cl(A[c],.01f,.97f);al[c]=1-expf(-5.09406f*a+2.61188f*a*a-4.31805f*a*a*a);float ss_=1.9f-a+3.5f*(a-.8f)*(a-.8f);sg[c]=1/max(mfp[c]*ss_*.55f,1e-4f);}float c;V wd=cosd(-dn,r,c);V q=s.p-s.ng*eps;bool ok=false;Surf e;V W(1);
    for(int i=0;i<160;i++){V P=W*al;float sm=P.x+P.y+P.z;P=P*(1/max(sm,1e-12f));float u=r();int ch=u<P.x?0:u<P.x+P.y?1:2;float t=-logf(max(1e-7f,1-r()))/sg[ch];Hit k{t,0,0,-1,0};k.id=bS.hit(q,wd,1e-5f,k.t,k.u,k.v);V tr=vexp(sg*-k.t);if(k.id>=0){float pd_=dot(P,tr);W*=tr*(1/pd_);surf(SK,k,q,wd,e);ok=true;break;}float pd_=dot(P,tr*sg);W*=al*sg*tr*(1/pd_);q=q+wd*t;float z=2*r()-1,ph=2*PI*r(),x=sqrtf(max(0.f,1-z*z));wd=V(x*cosf(ph),x*sinf(ph),z);if(i>6){float q_=cl(mxc(W)*1.1f,.1f,1.f);if(r()>q_)break;W*=V(1/q_);}}
    if(!ok)break;T*=W;V ne=e.n;if(dot(ne,wd)<0){ne=-ne;e.ng=-e.ng;if(true)break;}
    V p1=e.p+e.ng*eps;if(dot(e.p-s.p,e.p-s.p)<4e-4f)ne=nrm(ne+(dn-s.n));
    if(sampL(p1,r,ls)){float cd=dot(ne,ls.d);if(cd>0&&dot(e.ng,ls.d)>0&&!occ(p1,ls.d,1e-4f,ls.t*.9999f))L+=T*ls.L*(cd/PI*1.06f*(1-F_(.028f,cd))*mis(ls.pdf,cd/PI)/ls.pdf);}
    d=cosd(ne,r,c);if(dot(d,e.ng)<=0)break;T*=V(1.06f*(1-F_(.028f,c)));lp=c/PI;o=p1;spec=false;tmin=1e-4f;}}
  if(dep>2){float q_=cl(mxc(T),.05f,.95f);if(r()>q_)break;T*=V(1/q_);}}
 (void)wid;if(dif)AOV[2]+=L-L0;return L;}
extern "C"{
void mesh(int which,const float*P,const float*N,const float*A,int nv,const int*F,const uint8_t*M,int nf){Mesh&m=which?OT:SK;m.P.assign((V*)P,(V*)P+nv);m.N.assign((V*)N,(V*)N+nv);m.A.assign(A,A+nv*NA);m.F.assign(F,F+nf*3);m.M.assign(M,M+nf);BVH&b=which?bO:bS;b.kind=0;vector<BVH::P>p(nf);for(int i=0;i<nf;i++){V a=m.P[F[i*3]],c=m.P[F[i*3+1]],d=m.P[F[i*3+2]];for(int k=0;k<3;k++){p[i].lo[k]=min(a[k],min(c[k],d[k]))-1e-6f;p[i].hi[k]=max(a[k],max(c[k],d[k]))+1e-6f;}p[i].c=(p[i].lo+p[i].hi)*.5f;p[i].i=i;}
 b.build(p,[&](Leaf&l,int j,int i){V a=m.P[F[i*3]],e=m.P[F[i*3+1]]-a,f=m.P[F[i*3+2]]-a;for(int k=0;k<3;k++){l.d[k][j]=a[k];l.d[k+3][j]=e[k];l.d[k+6][j]=f[k];}});}
// strands: points concatenated, off[ns+1]; mat per strand: sa(3),bm,bn
void hair(const float*P,const float*R,const int*off,const float*S,int ns){HP.clear();HR.clear();HS.clear();HI.clear();ST.clear();if(ns==0){bH.N.clear();return;}int n=off[ns];HP.assign((V*)P,(V*)P+n);HR.assign(R,R+n);for(int i=0;i<ns;i++){ST.push_back({V(S[i*5],S[i*5+1],S[i*5+2]),1.55f,S[i*5+3],S[i*5+4]});for(int j=off[i];j+1<off[i+1];j++){HS.push_back(j);HI.push_back(i);}}
 vector<BVH::P>p(HS.size());for(size_t i=0;i<p.size();i++){V a=HP[HS[i]],b=HP[HS[i]+1];float r=max(HR[HS[i]],HR[HS[i]+1]);for(int k=0;k<3;k++){p[i].lo[k]=min(a[k],b[k])-r;p[i].hi[k]=max(a[k],b[k])+r;}p[i].c=(a+b)*.5f;p[i].i=i;}bH.kind=1;
 bH.build(p,[&](Leaf&l,int j,int i){int s=HS[i];V a=HP[s],e=HP[s+1]-a;for(int k=0;k<3;k++){l.d[k][j]=a[k];l.d[k+3][j]=e[k];}l.d[6][j]=HR[s];l.d[7][j]=HR[s+1]-HR[s];});}
void lights(const float*q,int n,const float*e){LT.clear();for(int i=0;i<n;i++,q+=12){Light l;l.c=V(q[0],q[1],q[2]);l.u=V(q[3],q[4],q[5]);l.v=V(q[6],q[7],q[8]);V c=cross(l.u,l.v);l.n=nrm(c);l.A=4*len(c);l.L=V(q[9],q[10],q[11]);LT.push_back(l);}memcpy(ENV,e,32);}
void params(const float*s,const float*m){memcpy(SP,s,sizeof SP);memcpy(MAT,m,sizeof MAT);}
void render(const float*c,int W,int H,int spp,int seed,float*rgb,float*alb,float*nor,float*dfs){V o(c[0],c[1],c[2]),x(c[3],c[4],c[5]),y(c[6],c[7],c[8]),z(c[9],c[10],c[11]);float f=c[12],ap=c[13],fd=c[14];atomic<int>row{0};auto work=[&](){for(;;){int j=row++;if(j>=H)break;for(int i=0;i<W;i++){V s(0),A[3]={V(0),V(0),V(0)};Rng r{(uint64_t)(j*W+i)*0x9E3779B97F4A7C15ULL+seed*7919ULL};r();r();
   for(int k=0;k<spp;k++){int q=(int)sqrtf((float)spp);float jx,jy;if(k<q*q){jx=(k%q+r())/q;jy=(k/q+r())/q;}else{jx=r();jy=r();}auto tent=[](float u){return u<.5f?sqrtf(2*u)-1:1-sqrtf(2-2*u);};float px=(i+.5f+.9f*tent(jx)-W*.5f)/(H*.5f)*f,py=-(j+.5f+.9f*tent(jy)-H*.5f)/(H*.5f)*f;V d=x*px+y*py+z;V oo=o;if(ap>0){float a=2*PI*r(),q=ap*sqrtf(r());V l=x*(q*cosf(a))+y*(q*sinf(a));oo=o+l;d=d*fd-l;}d=nrm(d);V L=radiance(oo,d,r,A);float m=mxc(L);if(!(m<1e6f))continue;if(m>12)L=L*(12/m);s+=L;}
   float q=1.f/spp;for(int k=0;k<3;k++){rgb[(j*W+i)*3+k]=s[k]*q;alb[(j*W+i)*3+k]=A[0][k]*q;nor[(j*W+i)*3+k]=A[1][k]*q;dfs[(j*W+i)*3+k]=A[2][k]*q;}}}};
 thread a(work),b(work);a.join();b.join();}
}
extern "C" void bake(const float*A,const float*T,const float*B,const float*N,int n,float*alb,float*rough,float*nor,float*hei){auto w=[&](int a,int b){for(int i=a;i<b;i++){const float*q=A+i*NA;SkinOut o;Zone z=zone(q);V p(q[0],q[1],q[2]);V nn(N[i*3],N[i*3+1],N[i*3+2]),t(T[i*3],T[i*3+1],T[i*3+2]),b_(B[i*3],B[i*3+1],B[i*3+2]);skin(q,p,nn,nn,false,o);const float e=.0016f;float h=height(p,z,1),hx=(height(p+t*e,z,1)-h)/e,hy=(height(p+b_*e,z,1)-h)/e;V m=nrm(V(-hx,-hy,1));for(int k=0;k<3;k++){alb[i*3+k]=o.alb[k];nor[i*3+k]=m[k];}rough[i]=o.ro;hei[i]=h;}};thread x(w,0,n/2),y(w,n/2,n);x.join();y.join();}
