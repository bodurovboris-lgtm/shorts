#include <cstdio>
#include "top.inc"
#include <mutex>
#define NA 16
template<class F>static void pf(int n,F f){atomic<int>r{0};auto w=[&]{for(;;){int j=r.fetch_add(4);if(j>=n)break;for(int k=j;k<min(n,j+4);k++)f(k);}};thread a(w),b(w);a.join();b.join();}
struct X34{V x{1,0,0},y{0,1,0},z{0,0,1},t{0,0,0};V p(V q)const{return x*q.x+y*q.y+z*q.z+t;}V d(V q)const{return x*q.x+y*q.y+z*q.z;}V ip(V q)const{q=q-t;return V(dot(x,q),dot(y,q),dot(z,q));}V id(V q)const{return V(dot(x,q),dot(y,q),dot(z,q));}};
struct Str{V sa;float eta,bm,bn;};
struct Obj{bool on=false,hair=false,rigid=false;int vis=1;vector<V>P,N,Pp;vector<float>A;vector<int>F;vector<uint8_t>M;int mb=0;float sp[64];BVH b;X34 T,Tp;vector<float>HR;vector<int>HS,HI;vector<Str>ST;V lo,hi;};
static vector<Obj>OB;static vector<int>ACT;
static float MAT[2048][16];static thread_local const float*SP=nullptr;
struct Surf{V p,n,ng,wo;float A[NA];int m;V e1,e2,r1,r2;V pp;};
static V restT(const Surf&s,V t){float a=dot(s.e1,s.e1),b=dot(s.e1,s.e2),c=dot(s.e2,s.e2),d=dot(t,s.e1),e=dot(t,s.e2),q=a*c-b*b;if(fabsf(q)<1e-20f)return t;float u=(c*d-b*e)/q,v=(a*e-b*d)/q;V r=s.r1*u+s.r2*v;float l=len(r);return l>2.5f||l<.3f?nrm(r):r;}
#include "skin.inc"
#include "brdf.inc"
// ---- texture atlas + sky
static vector<vector<uint8_t>>TX;static int TW=0,TH=0;static float LUT[256];static vector<float>SK_;static int SW=0,SH=0;static float G_[64];
static V tex(const vector<float>&T,int W,int H,float u,float v,bool wr){float x=u*W-.5f,y=v*H-.5f;int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;auto g=[&](int i,int j){i=wr?((i%W)+W)%W:min(max(i,0),W-1);j=min(max(j,0),H-1);const float*q=&T[(j*(size_t)W+i)*3];return V(q[0],q[1],q[2]);};return mix(mix(g(i,j),g(i+1,j),a),mix(g(i,j+1),g(i+1,j+1),a),b);}
static V atex(float u,float v,float px){int L=px>1?min((int)TX.size()-1,(int)(log2f(px)+.5f)):0;const auto&T=TX[L];int W=TW>>L,H=TH>>L;float x=u*W-.5f,y=v*H-.5f;int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;auto g=[&](int i,int j){i=min(max(i,0),W-1);j=min(max(j,0),H-1);const uint8_t*q=&T[(j*(size_t)W+i)*3];return V(LUT[q[0]],LUT[q[1]],LUT[q[2]]);};return mix(mix(g(i,j),g(i+1,j),a),mix(g(i,j+1),g(i+1,j+1),a),b);}
static V sky(V d){if(!SW)return V(.1f);return tex(SK_,SW,SH,atan2f(d.x,-d.z)/(2*PI)+.5f,acosf(cl(d.y,-1,1))/PI,true);}
static vector<float>SL;static int LW=0,LH=0;
static V env(V d){if(!LW)return V(.1f);return tex(SL,LW,LH,atan2f(d.x,-d.z)/(2*PI)+.5f,acosf(cl(d.y,-1,1))/PI,true);}
// ---- lights
struct Light{int k;V c,u,v,n,L;float A,r;float ct,cs;};static vector<Light>LT;static V SUN,SUNL;static float SUNR=.01f;
#include "mat.inc"
struct Hit{float t,u,v;int id,o;};
static inline bool box(const Obj&b,V o,V iv,float tm){float t0=0,t1=tm;for(int k=0;k<3;k++){float a=(b.lo[k]-o[k])*iv[k],c=(b.hi[k]-o[k])*iv[k];if(a>c)swap(a,c);t0=max(t0,a);t1=min(t1,c);}return t0<=t1;}
static inline V inv(V d){return V(1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z));}
static Hit trace(V o,V d,float tmin,float tmax,int mask){Hit h{tmax,0,0,-1,-1};V iv=inv(d);for(int k:ACT){const Obj&b=OB[k];if(!(b.vis&mask)||!box(b,o,iv,h.t))continue;V oo=o,dd=d;if(b.rigid){oo=b.T.ip(o);dd=b.T.id(d);}int i=b.b.hit(oo,dd,tmin,h.t,h.u,h.v);if(i>=0)h.id=i,h.o=k;}return h;}
static bool occ(V o,V d,float tmin,float tmax){V iv=inv(d);for(int k:ACT){const Obj&b=OB[k];if(!(b.vis&2)||!box(b,o,iv,tmax))continue;V oo=o,dd=d;if(b.rigid){oo=b.T.ip(o);dd=b.T.id(d);}float t=tmax,u,v;if(b.b.hit(oo,dd,tmin,t,u,v,true)>=0)return true;}return false;}
static void surf(const Obj&M,const Hit&h,V o,V d,Surf&s){const int*f=&M.F[h.id*3];float w=1-h.u-h.v;V a=M.P[f[0]],b=M.P[f[1]],c=M.P[f[2]];s.p=a*w+b*h.u+c*h.v;s.ng=nrm(cross(b-a,c-a));s.e1=b-a;s.e2=c-a;s.n=nrm(M.N[f[0]]*w+M.N[f[1]]*h.u+M.N[f[2]]*h.v);if(dot(s.ng,s.n)<0)s.ng=-s.ng;
 s.pp=M.Pp.empty()?s.p:M.Pp[f[0]]*w+M.Pp[f[1]]*h.u+M.Pp[f[2]]*h.v;
 if(M.rigid){s.p=M.T.p(s.p);s.pp=M.Tp.p(s.pp);s.n=M.T.d(s.n);s.ng=M.T.d(s.ng);s.e1=M.T.d(s.e1);s.e2=M.T.d(s.e2);}
 const float*q=&M.A[f[0]*NA],*w_=&M.A[f[1]*NA],*z=&M.A[f[2]*NA];V r0(q[0],q[1],q[2]);s.r1=V(w_[0],w_[1],w_[2])-r0;s.r2=V(z[0],z[1],z[2])-r0;for(int k=0;k<NA;k++)s.A[k]=q[k]*w+w_[k]*h.u+z[k]*h.v;s.m=M.M[h.id]==0&&M.mb>0?0:M.mb+M.M[h.id];s.wo=-d;}
// one light sample: returns irradiance-type radiance*cos handled by the caller
struct LS{V d,L;float t;};
static inline float fall(const Light&l,V p){V q=l.c-p;float d2=dot(q,q)+l.A*.05f+.01f;float w=mxc(l.L)*l.A/d2;if(l.k==0){float c=-dot(q,l.n)/-sqrtf(d2);c=dot(p-l.c,l.n)/sqrtf(d2);w*=cl(c*1.2f+.15f,.0f,1);}else if(l.cs>0){float c=dot(p-l.c,l.n)/sqrtf(d2);w*=ss(l.ct,l.cs,c);}return w;}
static bool sampL(V p,Rng&r,LS&s){int n=LT.size();if(!n)return false;float w[64],sm=0;if(n>64)n=64;for(int i=0;i<n;i++)sm+=w[i]=fall(LT[i],p);if(sm<1e-7f)return false;float u=r()*sm;int i=0;while(i<n-1&&u>=w[i])u-=w[i++];if(w[i]<=0)return false;float pr=w[i]/sm;const Light&l=LT[i];
 if(l.k==0){V q=l.c+l.u*(2*r()-1)+l.v*(2*r()-1)-p;s.t=len(q);s.d=q*(1/s.t);float c=-dot(s.d,l.n);if(c<=1e-4f)return false;s.L=l.L*(c*l.A/(s.t*s.t)/pr);}
 else{float z=2*r()-1,ph=2*PI*r(),x=sqrtf(max(0.f,1-z*z));V q=l.c+V(x*cosf(ph),x*sinf(ph),z)*(l.r*.95f)-p;s.t=len(q);s.d=q*(1/s.t);float sp=1;if(l.cs>0)sp=ss(l.ct,l.cs,-dot(s.d,l.n)*-1>0?dot(-s.d,l.n)*-1:dot(-s.d,l.n)),sp=ss(l.ct,l.cs,dot(-s.d,l.n));s.L=l.L*(sp*l.A/(s.t*s.t)/pr);s.t=max(.01f,s.t-l.r);}
 return true;}
static V hitL(V o,V d,float tmax){V L(0);for(auto&l:LT){if(l.k==0){if(l.r>0)continue;float c=-dot(d,l.n);if(c<=1e-4f)continue;float t=dot(o-l.c,l.n)/c;if(t<=1e-3f||t>=tmax)continue;V q=o+d*t-l.c;float a=dot(q,l.u)/dot(l.u,l.u),b=dot(q,l.v)/dot(l.v,l.v);if(fabsf(a)>1||fabsf(b)>1)continue;L+=l.L*(ss(1.f,.8f,fabsf(a))*ss(1.f,.8f,fabsf(b)));}else{V q=l.c-o;float b=dot(q,d);if(b<=0||b>tmax+l.r)continue;float d2=dot(q,q)-b*b;if(d2<l.r*l.r){if(l.cs>-.5f)L+=l.L;else if(l.cs<-1.5f){float k_=1-d2/(l.r*l.r);L+=l.L*(k_*k_*.35f);}}}}return L;}
static V hairCol(const Str&q){return V(max(.004f,expf(-q.sa.x*2.6f)*.42f),max(.004f,expf(-q.sa.y*2.6f)*.42f),max(.004f,expf(-q.sa.z*2.6f)*.42f));}
// cheap shading of a secondary hit
static V second(V o,V d,Rng&r,float tmin,V&hitn,float&dist,bool spec){Hit h=trace(o,d,tmin,G_[0],2);dist=h.t;V l0=spec?hitL(o,d,h.t):V(0);if(h.id<0)return (spec?sky(d):env(d))+l0;const Obj&M=OB[h.o];V p,n,al,em(0);
 if(M.hair){p=o+d*h.t;n=-d;al=hairCol(M.ST[M.HI[h.id]]);}
 else{Surf s;surf(M,h,o,d,s);p=s.p;n=s.n;if(dot(s.ng,s.wo)<0){n=-n;s.ng=-s.ng;}if(s.m==0){al=V(M.sp[0],M.sp[1],M.sp[2]);if(s.A[9]>.5f)al*=V(.5f);}else{matq(s,al,em);if(!spec)em=em*G_[7];}p=p+s.ng*(1e-3f+h.t*1e-4f);}
 V E=env(n)*G_[1]+V(G_[2],G_[3],G_[4]);LS ls;if(sampL(p,r,ls)){float c=dot(n,ls.d);if(c>0&&!occ(p,ls.d,2e-3f,ls.t*.999f))E+=ls.L*(c/PI);}if(mxc(SUNL)>0){V t,b;basis(SUN,t,b);float a=2*PI*r(),q=SUNR*sqrtf(r());V w=nrm(SUN+t*(q*cosf(a))+b*(q*sinf(a)));float c=dot(n,w);if(c>0&&!occ(p,w,2e-3f,G_[0]))E+=SUNL*(c/PI);}
 V q=al*E+em+l0;float fo=1-expf(-h.t*G_[8]);return mix(q,V(G_[9],G_[10],G_[11]),fo);}
struct Px{V alb,E,S,em,n;float z;V pp;int id;float ro;float sk;};
static void shade(V o,V d,Rng&r,Px&x){x.em=V(0);x.E=V(0);x.S=V(0);x.sk=0;x.ro=1;Hit h=trace(o,d,G_[6],G_[0],1);
 if(h.id<0){x.alb=V(0);x.em=sky(d)+V(0);x.n=V(0);x.z=1e6f;x.id=-1;x.pp=o+d*1e6f;return;}
 const Obj&M=OB[h.o];x.z=h.t;x.id=h.o;float eps=2e-4f+h.t*3e-5f;auto sun=[&](V&w){V t,b;basis(SUN,t,b);float a=2*PI*r(),q=SUNR*sqrtf(r());w=nrm(SUN+t*(q*cosf(a))+b*(q*sinf(a)));};
 if(M.hair){int s=M.HS[h.id];V e=M.P[s+1]-M.P[s];V p=o+d*h.t;V q=M.rigid?M.T.ip(p):p;x.pp=M.rigid?M.Tp.p(q):p;V tn=nrm(M.rigid?M.T.d(e):e);const Str&q_=M.ST[M.HI[h.id]];HB b;b.init(-d,tn,h.u,q_);float rad=mix(M.HR[s],M.HR[s+1],h.v);x.alb=hairCol(q_);V n=nrm(-d-tn*dot(-d,tn));x.n=-d;x.em=V(0);LS ls;V dl(0);
  if(sampL(p,r,ls)){float pb;V f=b.f(ls.d,pb);if(mxc(f)>0){float o_=occ(p,ls.d,rad*3.f+.02f,ls.t*.999f)?G_[12]:1.f;dl+=f*ls.L*o_;float sn=sqrtf(max(0.f,1-dot(tn,ls.d)*dot(tn,ls.d)));x.E+=ls.L*(sn*.22f/PI*o_);}}
  if(mxc(SUNL)>0){V w;sun(w);float pb;V f=b.f(w,pb);float o_=occ(p,w,rad*3.f+.02f,G_[0])?G_[12]:1.f;dl+=f*SUNL*o_;x.E+=SUNL*(.22f/PI*o_);}
  float m=mxc(dl);if(m>3)dl*=V(3/m);x.S=dl;x.ro=.26f;float c;V w=cosd(n,r,c);V hn;float ds;x.E+=second(p,w,r,rad*3+.03f,hn,ds,false)*.75f;return;}
 Surf s;surf(M,h,o,d,s);x.pp=s.pp;V n=s.n,wo=s.wo;bool sk=s.m==0;if(dot(s.ng,wo)<0&&!sk){n=-n;s.ng=-s.ng;s.n=-s.n;}if(dot(n,wo)<.02f)n=nrm(n+wo*(.03f-dot(n,wo)));
 V alb(.5f);float ro=.5f,f0=.04f,ro2=0,lw=0,spw=1,met=0;V mfp(0),sheen(0),dn=n;
 if(sk){SP=M.sp;SkinOut k;skin(s.A,s.p,n,wo,true,k,&s);n=k.n;alb=k.alb;ro=k.ro;ro2=k.ro2;lw=.28f;f0=.028f;spw=k.sp;dn=k.nd;x.sk=1;}
 else{SP=M.sp;if(MAT[s.m][6]>=20)envmat(s,n,dn,alb,ro,f0,met,x.em,h.t,M);else other(s,n,dn,alb,ro,f0,spw,sheen,mfp,r,true);}
 if(dot(n,wo)<.02f)n=nrm(n+wo*(.03f-dot(n,wo)));x.n=dn;V F0=mix(V(f0),alb,met);V da=alb*(1-met);x.alb=da;x.ro=ro;float cw=max(dot(n,wo),.02f);float a1=max(ro*ro,.002f),a2=max(ro2*ro2,.0009f);V p0=s.p+s.ng*eps;
 auto Fv=[&](float c){float m=1-c,q=m*m;q=q*q*m;return F0+(V(1)-F0)*q*(1-ro*.6f);};
 auto sb=[&](V wi)->V{float ci=dot(n,wi);if(ci<=0)return V(0);V hh=nrm(wi+wo);float ch=dot(n,hh),co=max(dot(wo,hh),1e-4f);float f=D_(a1,ch)*G1(a1,cw)*G1(a1,ci);if(lw>0)f=mix(f,D_(a2,ch)*G1(a2,cw)*G1(a2,ci),lw);return Fv(co)*(spw*f/(4*cw));};
 bool mir=ro<.24f;auto lit=[&](V w,V L,float t){float cd=dot(dn,w);V S=mir?V(0):sb(w)*L;float e=max(0.f,cd)/PI;if(sheen.x>0){V hh=nrm(wo+w);float sh=sqrtf(max(0.f,1-dot(n,hh)*dot(n,hh)));S+=sheen*L*(powf(sh,3.f)*max(0.f,dot(n,w))*.4f);}if((e>0||mxc(S)>0)&&dot(w,s.ng)>0&&!occ(p0,w,2e-4f,t)){x.E+=L*e;float m=mxc(S);if(m>G_[5])S*=V(G_[5]/m);x.S+=S;}};
 LS ls;if(sampL(p0,r,ls))lit(ls.d,ls.L,ls.t*.999f);if(mxc(SUNL)>0){V w;sun(w);lit(w,SUNL,G_[0]);}
 float c;V wi=cosd(dn,r,c);V hn;float ds;V L=V(0);if(dot(wi,s.ng)>0){L=second(p0,wi,r,2e-4f,hn,ds,false);float m=mxc(L);if(m>G_[13])L*=V(G_[13]/m);}x.E+=L;
 if(mir||met>.5f){V hh=ggxH(wo,n,a1,r);V w=hh*(2*dot(wo,hh))-wo;if(dot(w,s.ng)>0){V q=second(p0,w,r,2e-4f,hn,ds,true);float m=mxc(q);if(m>6)q*=V(6/m);x.S+=q*Fv(max(dot(wo,hh),0.f))*spw;}}else x.S+=L*Fv(cw)*(.55f*spw);}
// ---- frame buffers
static int W=0,H=0;struct Buf{vector<V>E,S,C;vector<V>n;vector<float>z,nE,m1,m2;vector<int>id;};static Buf B0,B1;static vector<V>alb,em,mvp;static vector<float>rou,skm;static bool hist=false;static float PC[16];
static void proj(const float*c,V p,float&x,float&y,float&z){V q=p-V(c[0],c[1],c[2]);z=dot(q,V(c[9],c[10],c[11]));float f=c[12];float k=(H*.5f)/(f*max(z,1e-4f));x=dot(q,V(c[3],c[4],c[5]))*k+W*.5f-.5f;y=H*.5f-dot(q,V(c[6],c[7],c[8]))*k-.5f;}
static inline float lum(V a){return a.x*.3f+a.y*.55f+a.z*.15f;}
extern "C"{
int newobj(){OB.emplace_back();OB.back().on=true;OB.back().vis=3;memset(OB.back().sp,0,256);return OB.size()-1;}
void freeobj(int k){OB[k]=Obj();}
void active(const int*a,int n){ACT.assign(a,a+n);}
static void bounds(Obj&o){V lo(1e30f),hi(-1e30f);float e=0;if(o.hair)for(float r:o.HR)e=max(e,r);if(o.b.N.empty()){o.lo=o.hi=V(1e9f);return;}const Node&n=o.b.N[0];for(int i=0;i<8;i++)if(n.b[0][i]<1e29f)for(int k=0;k<3;k++){lo[k]=min(lo[k],n.b[k][i]);hi[k]=max(hi[k],n.b[k+3][i]);}if(o.rigid){V a(1e30f),b(-1e30f);for(int i=0;i<8;i++){V p=o.T.p(V(i&1?hi.x:lo.x,i&2?hi.y:lo.y,i&4?hi.z:lo.z));for(int k=0;k<3;k++){a[k]=min(a[k],p[k]);b[k]=max(b[k],p[k]);}}lo=a;hi=b;}o.lo=lo-V(.001f);o.hi=hi+V(.001f);}
static void fillt(const Obj&m,Leaf&l,int j,int i){const int*F=m.F.data();V a=m.P[F[i*3]],e=m.P[F[i*3+1]]-a,f=m.P[F[i*3+2]]-a;for(int k=0;k<3;k++){l.d[k][j]=a[k];l.d[k+3][j]=e[k];l.d[k+6][j]=f[k];}}
void mesh(int id,const float*P,const float*N,const float*A,int nv,const int*F,const uint8_t*M,int nf,int mb,const float*sp){Obj&m=OB[id];m.hair=false;m.P.assign((V*)P,(V*)P+nv);m.N.assign((V*)N,(V*)N+nv);m.Pp.clear();m.A.assign(A,A+(size_t)nv*NA);m.F.assign(F,F+nf*3);m.M.assign(M,M+nf);m.mb=mb;if(sp)memcpy(m.sp,sp,256);m.b.kind=0;vector<BVH::P>p(nf);for(int i=0;i<nf;i++){V a=m.P[F[i*3]],c=m.P[F[i*3+1]],d=m.P[F[i*3+2]];for(int k=0;k<3;k++){p[i].lo[k]=min(a[k],min(c[k],d[k]))-1e-5f;p[i].hi[k]=max(a[k],max(c[k],d[k]))+1e-5f;}p[i].c=(p[i].lo+p[i].hi)*.5f;p[i].i=i;}m.b.build(p,[&](Leaf&l,int j,int i){fillt(m,l,j,i);});bounds(m);}
static void refit(Obj&o,int n,V&lo,V&hi){Node&d=o.b.N[n];lo=V(1e30f);hi=V(-1e30f);for(int i=0;i<8;i++){if(d.b[0][i]>1e29f)continue;V a(1e30f),b(-1e30f);if(d.n[i]){Leaf&l=o.b.L[d.c[i]];for(int j=0;j<8;j++)if(l.id[j]>=0){fillt(o,l,j,l.id[j]);for(int q=0;q<3;q++){V p=o.P[o.F[l.id[j]*3+q]];for(int k=0;k<3;k++){a[k]=min(a[k],p[k]-1e-5f);b[k]=max(b[k],p[k]+1e-5f);}}}}else refit(o,d.c[i],a,b);Node&e=o.b.N[n];for(int k=0;k<3;k++){e.b[k][i]=a[k];e.b[k+3][i]=b[k];lo[k]=min(lo[k],a[k]);hi[k]=max(hi[k],b[k]);}}}
// new vertex positions for a deforming mesh; prev = positions one frame earlier (motion vectors)
void deform(int id,const float*P,const float*N,const float*Pp,const float*A){Obj&o=OB[id];int n=o.P.size();memcpy(o.P.data(),P,n*12);memcpy(o.N.data(),N,n*12);o.Pp.assign((V*)Pp,(V*)Pp+n);if(A)memcpy(o.A.data(),A,(size_t)n*NA*4);V a,b;refit(o,0,a,b);bounds(o);}
void xform(int id,const float*t,const float*tp){Obj&o=OB[id];o.rigid=true;memcpy(&o.T,t,48);memcpy(&o.Tp,tp,48);bounds(o);}
void visb(int id,int v){OB[id].vis=v;}
void hair(int id,const float*P,const float*R,const int*off,const float*S,int ns){Obj&o=OB[id];o.hair=true;int n=off[ns];o.P.assign((V*)P,(V*)P+n);o.HR.assign(R,R+n);o.HS.clear();o.HI.clear();o.ST.clear();for(int i=0;i<ns;i++){o.ST.push_back({V(S[i*5],S[i*5+1],S[i*5+2]),1.55f,S[i*5+3],S[i*5+4]});for(int j=off[i];j+1<off[i+1];j++){o.HS.push_back(j);o.HI.push_back(i);}}
 vector<BVH::P>p(o.HS.size());for(size_t i=0;i<p.size();i++){V a=o.P[o.HS[i]],b=o.P[o.HS[i]+1];float r=max(o.HR[o.HS[i]],o.HR[o.HS[i]+1]);for(int k=0;k<3;k++){p[i].lo[k]=min(a[k],b[k])-r;p[i].hi[k]=max(a[k],b[k])+r;}p[i].c=(a+b)*.5f;p[i].i=i;}o.b.kind=1;o.b.build(p,[&](Leaf&l,int j,int i){int s=o.HS[i];V a=o.P[s],e=o.P[s+1]-a;for(int k=0;k<3;k++){l.d[k][j]=a[k];l.d[k+3][j]=e[k];}l.d[6][j]=o.HR[s];l.d[7][j]=o.HR[s+1]-o.HR[s];});bounds(o);}
void mats(const float*m,int at,int n){memcpy(MAT[at],m,n*64);}
void atlas(const uint8_t*p,int w,int h){for(int i=0;i<256;i++){float c=i/255.f;LUT[i]=c<.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}TX.clear();TX.emplace_back(p,p+(size_t)w*h*3);TW=w;TH=h;for(int L=1;L<6;L++){int W=w>>L,H=h>>L;vector<uint8_t>q((size_t)W*H*3);const auto&o=TX.back();int W0=w>>(L-1);for(int j=0;j<H;j++)for(int i=0;i<W;i++)for(int k=0;k<3;k++)q[((size_t)j*W+i)*3+k]=(o[((size_t)j*2*W0+i*2)*3+k]+o[((size_t)j*2*W0+i*2+1)*3+k]+o[((size_t)(j*2+1)*W0+i*2)*3+k]+o[((size_t)(j*2+1)*W0+i*2+1)*3+k]+2)/4;TX.push_back(q);}}
void skymap(const float*p,int w,int h,const float*q,int lw,int lh){SK_.assign(p,p+(size_t)w*h*3);SW=w;SH=h;SL.assign(q,q+(size_t)lw*lh*3);LW=lw;LH=lh;}
// light: kind c u v n L r ct cs (20 floats)
void lights(const float*q,int n,const float*s){LT.clear();for(int i=0;i<n;i++,q+=20){Light l;l.k=q[0];l.c=V(q[1],q[2],q[3]);l.u=V(q[4],q[5],q[6]);l.v=V(q[7],q[8],q[9]);l.L=V(q[10],q[11],q[12]);l.r=q[13];l.ct=q[14];l.cs=q[15];if(l.k==0){V c=cross(l.u,l.v);l.n=nrm(c);l.A=4*len(c);}else{l.n=nrm(V(q[16],q[17],q[18]));l.A=PI*l.r*l.r;}LT.push_back(l);}SUN=nrm(V(s[0],s[1],s[2]));SUNL=V(s[3],s[4],s[5]);SUNR=s[6];}
void globals(const float*g){memcpy(G_,g,256);}
void resethist(){hist=false;}
// linear blend skinning with optional second (prev) matrices
void skinv(const float*P,const float*N,const uint16_t*J,const float*Wt,int n,const float*M,float*oP,float*oN){int ch=(n+63)/64;pf(ch,[&](int c){for(int i=c*64;i<min(n,c*64+64);i++){float m[12]={0};for(int k=0;k<4;k++){float w=Wt[i*4+k];if(w==0)continue;const float*q=M+J[i*4+k]*12;for(int a=0;a<12;a++)m[a]+=w*q[a];}const float*p=P+i*3;for(int a=0;a<3;a++)oP[i*3+a]=m[a*4]*p[0]+m[a*4+1]*p[1]+m[a*4+2]*p[2]+m[a*4+3];if(N){p=N+i*3;V v(m[0]*p[0]+m[1]*p[1]+m[2]*p[2],m[4]*p[0]+m[5]*p[1]+m[6]*p[2],m[8]*p[0]+m[9]*p[1]+m[10]*p[2]);v=nrm(v);oN[i*3]=v.x;oN[i*3+1]=v.y;oN[i*3+2]=v.z;}}});}
void vnorm(const float*P,const int*F,int nf,int nv,float*N){memset(N,0,nv*12);const V*p=(const V*)P;V*n=(V*)N;for(int i=0;i<nf;i++){V a=p[F[i*3]],c=cross(p[F[i*3+1]]-a,p[F[i*3+2]]-a);for(int k=0;k<3;k++)n[F[i*3+k]]+=c;}for(int i=0;i<nv;i++)n[i]=nrm(n[i]);}
// cam: eye x y z(fwd) tanhalf ; a = [alphaE, alphaS, taa]
void render(const float*c,const float*cp,int w,int h,int spp,int seed,const float*a,float*out,float*dep,float*mv){if(w!=W||h!=H){W=w;H=h;hist=false;}size_t n=(size_t)W*H;swap(B0,B1);for(auto*v:{&B0.E,&B0.S,&B0.C,&B0.n,&alb,&em,&mvp})v->resize(n);for(auto*v:{&B0.z,&B0.nE,&B0.m1,&B0.m2,&rou,&skm})v->resize(n);B0.id.resize(n);
 V o(c[0],c[1],c[2]),x(c[3],c[4],c[5]),y(c[6],c[7],c[8]),z(c[9],c[10],c[11]);float f=c[12];
 pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;Rng r{(uint64_t)q*0x9E3779B97F4A7C15ULL+(uint64_t)seed*0xD1342543DE82EF95ULL};r();r();V A(0),E(0),S(0),M(0),N(0);float zz=1e9f,ro=0,sk=0;int id=-1;V pp;float wE=0;
  for(int k=0;k<spp;k++){float jx=(k+r())/spp,jy=r();auto tent=[](float u){return u<.5f?sqrtf(2*u)-1:1-sqrtf(2-2*u);};float px=(i+.5f+.75f*tent(jx)-W*.5f)/(H*.5f)*f,py=-(j+.5f+.75f*tent(jy)-H*.5f)/(H*.5f)*f;V d=nrm(x*px+y*py+z);Px p;shade(o,d,r,p);auto ok=[](V v){return v.x==v.x&&v.y==v.y&&v.z==v.z&&mxc(v)<1e5f;};if(!ok(p.E))p.E=V(0);if(!ok(p.S))p.S=V(0);if(!ok(p.alb))p.alb=V(.3f);
   float fo=p.id<0?0:1-expf(-max(0.f,p.z-G_[14])*G_[8]);V fc(G_[9],G_[10],G_[11]);float kf=1-fo;A+=p.alb*kf;M+=p.em*kf+fc*fo;S+=p.S*kf;if(p.id>=0){E+=p.E;wE++;N+=p.n;}ro+=p.ro;sk+=p.sk;if(p.z<zz){zz=p.z;id=p.id;pp=p.pp;}}
  float u=1.f/spp;alb[q]=A*u;em[q]=M*u;B0.S[q]=S*u;B0.E[q]=wE>0?E*(1/wE):V(0);B0.n[q]=wE>0?nrm(N):V(0);B0.z[q]=zz;B0.id[q]=id;rou[q]=ro*u;skm[q]=sk*u;mvp[q]=pp;}});
 // temporal
 pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;float px,py,pz;proj(cp,mvp[q],px,py,pz);mv[q*2]=px-i;mv[q*2+1]=py-j;float L=lum(B0.E[q]);B0.nE[q]=1;B0.m1[q]=L;B0.m2[q]=L*L;if(!hist||B0.id[q]<0)continue;int ix=floorf(px),iy=floorf(py);float fx=px-ix,fy=py-iy,ws=0,nn=0,m1=0,m2=0;V E(0),S(0);for(int k=0;k<4;k++){int a_=ix+(k&1),b_=iy+(k>>1);if(a_<0||b_<0||a_>=W||b_>=H)continue;size_t t=(size_t)b_*W+a_;if(B1.id[t]!=B0.id[q])continue;V dl=mvp[q]-V(cp[0],cp[1],cp[2]);float ez=len(dl);if(fabsf(B1.z[t]-ez)>.02f*ez+.02f)continue;if(dot(B1.n[t],B0.n[q])<.75f)continue;float w=((k&1)?fx:1-fx)*((k>>1)?fy:1-fy)+1e-4f;ws+=w;E+=B1.E[t]*w;S+=B1.S[t]*w;nn+=B1.nE[t]*w;m1+=B1.m1[t]*w;m2+=B1.m2[t]*w;}
  if(ws<.02f)continue;float iw=1/ws;nn=min(nn*iw+1,40.f);float al=max(1/nn,a[0]),as=max(1/nn,max(a[1],rou[q]<.24f?.5f:0.f));B0.E[q]=mix(E*iw,B0.E[q],al);B0.S[q]=mix(S*iw,B0.S[q],as);B0.nE[q]=nn;B0.m1[q]=mix(m1*iw,L,al);B0.m2[q]=mix(m2*iw,L*L,al);}});
 hist=true;
 // a-trous on irradiance and specular
 static vector<V>e0,e1,s0,s1;static vector<float>v0,v1;e0=B0.E;s0=B0.S;e1.resize(n);s1.resize(n);v0.resize(n);v1.resize(n);
 pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;float vr=max(0.f,B0.m2[q]-B0.m1[q]*B0.m1[q]);if(B0.nE[q]<5){float a_=0,b_=0;int k=0;for(int y_=max(0,j-3);y_<=min(H-1,j+3);y_+=1)for(int x_=max(0,i-3);x_<=min(W-1,i+3);x_+=1){size_t t=(size_t)y_*W+x_;if(B0.id[t]!=B0.id[q]||dot(B0.n[t],B0.n[q])<.8f)continue;float l=lum(B0.E[t]);a_+=l;b_+=l*l;k++;}a_/=max(k,1);b_/=max(k,1);vr=max(vr,max(0.f,b_-a_*a_)*1.5f);}v0[q]=vr/max(1.f,min(B0.nE[q],1/max(a[0],.02f)));}});
 int IT=(int)a[3];for(int it=0;it<IT;it++){int st=1<<it;if(it==IT-1&&IT>3)st=(st*3)/4;pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;if(B0.id[q]<0){e1[q]=e0[q];s1[q]=s0[q];v1[q]=0;continue;}V E=e0[q],S=s0[q];float wE=1,wS=1,vs=v0[q],le=lum(E),ls=lum(S),sd=a[4]*sqrtf(max(v0[q],1e-8f))+.004f+.03f*le;float ss_=(.25f*ls+.02f)*(.4f+2.f*rou[q]);V n0=B0.n[q];float z0=B0.z[q];float hs=rou[q]<.24f?0.f:1.f;
   for(int y_=-1;y_<=1;y_++)for(int x_=-1;x_<=1;x_++){if(!x_&&!y_)continue;int a_=i+x_*st,b_=j+y_*st;if(a_<0||b_<0||a_>=W||b_>=H)continue;size_t t=(size_t)b_*W+a_;if(B0.id[t]!=B0.id[q])continue;float dn=dot(n0,B0.n[t]);if(dn<.6f)continue;float k=(x_&&y_)?.4f:.64f;float dz=fabsf(B0.z[t]-z0)/(z0*.004f*st+.02f);float wn=dn*dn;wn*=wn;wn*=wn;wn*=wn;float w=k*wn*expf(-dz);float d_=fabsf(lum(e0[t])-le)/sd;float w1=w*expf(-d_);E+=e0[t]*w1;wE+=w1;vs+=v0[t]*w1*w1;if(it<3){float w2=w*hs*expf(-fabsf(lum(s0[t])-ls)/ss_);S+=s0[t]*w2;wS+=w2;}}
   e1[q]=E*(1/wE);s1[q]=S*(1/wS);v1[q]=vs/(wE*wE);}});swap(e0,e1);swap(s0,s1);swap(v0,v1);if(it==0){for(size_t q=0;q<n;q++)if(B0.nE[q]<12)B0.E[q]=e0[q];}}
 // screen space subsurface: red travels furthest
 if(a[5]>0)for(int ps=0;ps<2;ps++){pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;if(skm[q]<.5f){e1[q]=e0[q];continue;}float R=a[5]*(H*.5f)/(f*B0.z[q]);if(R<.7f){e1[q]=e0[q];continue;}R=min(R,60.f);V s(0),w(0);for(int k=-8;k<=8;k++){int o_=(int)lrintf(k*R/8);int a_=ps?i:i+o_,b_=ps?j+o_:j;if(a_<0||b_<0||a_>=W||b_>=H)continue;size_t t=(size_t)b_*W+a_;if(skm[t]<.5f||fabsf(B0.z[t]-B0.z[q])>.25f)continue;float u=k/8.f;V g(expf(-u*u*3.5f),expf(-u*u*14.f),expf(-u*u*30.f));s+=e0[t]*g;w+=g;}e1[q]=s/w;}});swap(e0,e1);}
 // compose + TAA
 static vector<V>C;C.resize(n);auto tm=[](V c){return c*(1/(1+mxc(c)));};auto it_=[](V c){return c*(1/max(1e-3f,1-mxc(c)));};
 pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;C[q]=tm(alb[q]*e0[q]+s0[q]+em[q]);}});
 pf(H,[&](int j){for(int i=0;i<W;i++){size_t q=(size_t)j*W+i;V c0=C[q];float px=i+mv[q*2],py=j+mv[q*2+1];if(a[2]>0&&B1.C.size()==n&&PC[0]==1&&px>=0&&py>=0&&px<W-1&&py<H-1){V m(0),s(0);int k=0;for(int y_=max(0,j-1);y_<=min(H-1,j+1);y_++)for(int x_=max(0,i-1);x_<=min(W-1,i+1);x_++){V v=C[(size_t)y_*W+x_];m+=v;s+=v*v;k++;}m=m*(1.f/k);s=s*(1.f/k)-m*m;int ix=px,iy=py;float fx=px-ix,fy=py-iy;V p=mix(mix(B1.C[(size_t)iy*W+ix],B1.C[(size_t)iy*W+ix+1],fx),mix(B1.C[(size_t)(iy+1)*W+ix],B1.C[(size_t)(iy+1)*W+ix+1],fx),fy);for(int c_=0;c_<3;c_++){float g=1.1f*sqrtf(max(s[c_],0.f))+.002f;p[c_]=cl(p[c_],m[c_]-g,m[c_]+g);}c0=mix(p,c0,1-a[2]);}B0.C[q]=c0;V v=it_(c0);out[q*3]=v.x;out[q*3+1]=v.y;out[q*3+2]=v.z;V dr=nrm(x*((i+.5f-W*.5f)/(H*.5f)*f)-y*((j+.5f-H*.5f)/(H*.5f)*f)+z);dep[q]=B0.id[q]<0?1e6f:B0.z[q]*dot(dr,z);}});PC[0]=1;}
void probe(const float*c,float i,float j){V o(c[0],c[1],c[2]),x(c[3],c[4],c[5]),y(c[6],c[7],c[8]),z(c[9],c[10],c[11]);float f=c[12];V d=nrm(x*((i-W*.5f)/(H*.5f)*f)-y*((j-H*.5f)/(H*.5f)*f)+z);float tm=G_[6];for(int k=0;k<6;k++){Hit h=trace(o,d,tm,1e5,1);if(h.id<0)break;Surf s;surf(OB[h.o],h,o,d,s);Rng r{123};Px p;shade(o+d*(h.t-.35f),d,r,p);printf("t %.3f obj %d m %d n.wo %.2f ng.wo %.2f A %.2f %.2f %.2f uv %.2f %.2f d %.2f rib %.2f seam %.3f alb %.3f E %.3f %.3f\n",h.t,h.o,s.m-OB[h.o].mb,dot(s.n,-d),dot(s.ng,-d),s.A[0],s.A[1],s.A[2],s.A[10],s.A[11],s.A[12],s.A[13],s.A[14],p.alb.x,p.E.x,p.E.z);tm=h.t+.001f;}fflush(stdout);}
void newshot(){hist=false;PC[0]=0;}
#include "fx.inc"
}
