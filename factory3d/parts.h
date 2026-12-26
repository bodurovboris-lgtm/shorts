/* signed distance models of every solid part (local coordinates, pivot already removed) */
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(v3 a){return sqrtf(dot(a,a));}static inline v3 nrm(v3 a){float l=len(a);return l>1e-9f?mul(a,1/l):V(0,1,0);}
static inline float mn(float a,float b){return a<b?a:b;}static inline float mx(float a,float b){return a>b?a:b;}
static inline float clampf(float x,float a,float b){return mn(mx(x,a),b);}
static inline float smin(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline float sph(v3 p,v3 c,float r){return len(sub(p,c))-r;}
static inline float ell(v3 p,v3 c,v3 r){v3 q=sub(p,c);v3 a=V(q.x/r.x,q.y/r.y,q.z/r.z),b=V(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z));float k0=len(a),k1=len(b);return k0*(k0-1)/(k1+1e-6f);}
static inline float cap(v3 p,v3 a,v3 b,float ra,float rb){v3 pa=sub(p,a),ba=sub(b,a);float h=clampf(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-(ra+(rb-ra)*h);}
static inline float box(v3 p,v3 c,v3 b,float r){v3 q=sub(p,c);q=V(fabsf(q.x)-b.x+r,fabsf(q.y)-b.y+r,fabsf(q.z)-b.z+r);v3 o=V(mx(q.x,0),mx(q.y,0),mx(q.z,0));return len(o)+mn(mx(q.x,mx(q.y,q.z)),0)-r;}
static inline float cyl(v3 p,v3 c,float r,float h,float rr){float dx=hypotf(p.x-c.x,p.z-c.z)-r+rr,dy=fabsf(p.y-c.y)-h+rr;return mn(mx(dx,dy),0)+hypotf(mx(dx,0),mx(dy,0))-rr;}
static inline float tor(v3 p,v3 c,float R,float r){v3 q=sub(p,c);return hypotf(hypotf(q.x,q.z)-R,q.y)-r;}
static inline float poly(float x,float y,const float*v,int n){float d=(x-v[0])*(x-v[0])+(y-v[1])*(y-v[1]),sg=1;
 for(int i=0,j=n-1;i<n;j=i,i++){float ex=v[2*j]-v[2*i],ey=v[2*j+1]-v[2*i+1],wx=x-v[2*i],wy=y-v[2*i+1];float h=clampf((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1),bx=wx-ex*h,by=wy-ey*h;d=mn(d,bx*bx+by*by);
  int c1=y>=v[2*i+1],c2=y<v[2*j+1],c3=ex*wy>ey*wx;if((c1&&c2&&c3)||(!c1&&!c2&&!c3))sg=-sg;}return sg*sqrtf(d);}

#define MATS X(NONE)X(SKIN)X(EYE)X(HAIR)X(HAT)X(BAND)X(GOLD)X(COAT)X(VEST)X(WHITE)X(LIP)X(MOUTH)X(TEETH)X(TONGUE)X(LAPEL)X(CUFF)X(PANTS)X(BOOT)\
 X(WOOD)X(WOOD2)X(IRON)X(STONE)X(HOUSE)X(HOUSE2)X(HOUSE3)X(WINDOW)X(FRAME)X(ROOF)X(LAMP)X(GLASS)X(COBBLE)X(SAND)X(GRASS)X(LEAF)X(LEAF2)X(TRUNK)X(ROCK)\
 X(CANVAS)X(CLOTH)X(CLOTH2)X(LEATHER)X(ROPE)X(TEX)X(SEA)X(FLAG)X(SAIL)X(FLAME)X(WAX)X(MARBLE)X(CURTAIN)X(PAPER)X(FUR)X(GEM)X(CLOUD)X(MOUNT)
#define X(n) M_##n,
enum{MATS NMAT};
#undef X
typedef struct{float d;int m;}H;
static inline void U(H*h,float d,int m){if(d<h->d){h->d=d;h->m=m;}}

/* ---------------- heads: shape 0 man, 1 woman, 2 old, 3 child ---------------- */
static const float MOUTHS[8][4]={ /* half width, half height, curve, tilt */
 {.25f,.004f,.95f,0},{.24f,.004f,.55f,.2f},{.2f,.05f,.45f,0},{.25f,.085f,.5f,0},{.2f,.135f,.2f,0},{.32f,.11f,.62f,0},{.22f,.004f,-.85f,0},{.13f,.14f,0,0}};
static void head(v3 p,H*h,int shape,int mouth_){
 p.y+=.35f;v3 q=p,a=V(fabsf(q.x),q.y,q.z);
 const float*M=MOUTHS[mouth_];float mw=M[0],mh=M[1],cur=M[2],tilt=M[3];
 if(shape==1)mw*=.82f;if(shape==3){mw*=.78f;mh*=.85f;}
 float skin=ell(q,V(0,1.12,0),shape==3?V(.8,.87,.77):V(.76,.92,.76));
 if(shape==1)skin=smin(skin,ell(q,V(0,.66,.13),V(.46,.5,.56)),.3f);
 else if(shape==3)skin=smin(skin,ell(q,V(0,.7,.14),V(.5,.46,.56)),.3f);
 else skin=smin(skin,ell(q,V(0,.66,.14),V(.55,.52,.6)),.28f);
 skin=smin(skin,ell(q,V(0,.33,.5),shape==0||shape==2?V(.24,.17,.22):V(.17,.13,.17)),.22f);
 float chk=shape==3?.3f:shape==2?.22f:shape==1?.24f:.27f;
 skin=smin(skin,ell(a,V(.36,.84,.46),V(chk,chk*.82f,chk)),.2f);
 float es=shape==3?1.12f:shape==1?1.07f:1.f;
 skin=smax(skin,-ell(a,V(.3,1.17,.82),V(.25f*es,.18f*es,.24)),.1f);
 skin=smin(skin,cap(a,V(.05,1.47,.7),V(.48,1.42,.6),shape==1||shape==3?.06f:.085f,.05f),.13f);
 if(shape==1)skin=smin(skin,cap(q,V(0,1.13,.73),V(0,.92,.93),.035f,.078f),.09f);
 else if(shape==3)skin=smin(skin,cap(q,V(0,1.05,.74),V(0,.93,.9),.04f,.085f),.09f);
 else if(shape==2)skin=smin(skin,cap(q,V(0,1.22,.72),V(0,.86,1.02),.06f,.15f),.08f);
 else skin=smin(skin,cap(q,V(0,1.2,.72),V(0,.9,1.0),.055f,.12f),.09f);
 if(shape==0||shape==2){skin=smin(skin,sph(a,V(.1,.87,.86),.085f),.07f);skin=smax(skin,-sph(a,V(.07,.8,.93),.038f),.02f);}
 if(shape==2){for(int i=0;i<3;i++){float y=1.6f+i*.1f;skin=smax(skin,-cap(a,V(0,y,.76f-i*.05f),V(.34,y-.02f,.62f-i*.05f),.012f,.012f),.015f);}
   skin=smax(skin,-cap(a,V(.17,.86,.82),V(.4,.6,.68),.018f,.012f),.04f);skin=smax(skin,-cap(a,V(.5,1.1,.68),V(.62,1.02,.56),.012f,.008f),.02f);}
 v3 m=V(q.x,q.y-q.x*q.x*cur-q.x*tilt,q.z);
 float y0=.55f;
 if(mh>.02f){float mouth=ell(m,V(0,y0,.8),V(mw,mh,.2));skin=smax(skin,-mouth,.03f);}
 else skin=smax(skin,-cap(V(a.x,m.y,m.z),V(0,y0,.8),V(mw,y0,.72),.012f,.008f),.02f);
 U(h,skin,M_SKIN);
 if(mh>.02f){
  U(h,ell(m,V(0,y0,.62),V(mw*1.05f,mh*1.25f,.14)),M_MOUTH);
  if(mh>.04f)U(h,smax(box(m,V(0,y0+mh*.62f,.72),V(mw*.7f,mh*.34f,.04),.02f),ell(m,V(0,y0+.02f,.77),V(mw*.95f,mh*1.05f,.18)),.01f),M_TEETH);
  if(mh>.08f)U(h,ell(m,V(0,y0-mh*.72f,.68),V(mw*.55f,mh*.4f,.11)),M_TONGUE);
 }
 float lr=shape==1?1.35f:shape==2?.8f:1.f;
 v3 lm=V(a.x,m.y,m.z);
 U(h,smin(cap(lm,V(0,y0-mh-.02f*(mh<.02f),.755),V(mw*.6f,y0-mh*.72f-.008f,.745),.042f*lr,.036f*lr),cap(lm,V(mw*.6f,y0-mh*.72f-.008f,.745),V(mw*.93f,y0,.7),.036f*lr,.016f),.02f),M_LIP);
 U(h,smin(cap(lm,V(0,y0+mh+.006f,.778),V(mw*.5f,y0+mh*.8f+.014f,.765),.026f*lr,.03f*lr),cap(lm,V(mw*.5f,y0+mh*.8f+.014f,.765),V(mw*.93f,y0+.004f,.7),.03f*lr,.014f),.02f),M_LIP);
 float ear=ell(a,V(.77,1.05,0),V(.1,.22,.16));ear=smax(ear,-ell(a,V(.86,1.05,.04),V(.07,.13,.09)),.02f);U(h,ear,M_SKIN);
}
/* ---------------- eyes ---------------- */
static void eyeball(v3 p,H*h){U(h,sph(p,V(0,0,0),.17f),M_EYE);}
static void lid_up(v3 p,H*h,int lash){float l=smax(sph(p,V(0,0,0),.19f),-(p.y-.01f),.012f);l=smax(l,-(sph(p,V(0,0,0),.176f)),.006f);U(h,l,M_SKIN);
 v3 a=V(p.x,p.y,p.z);U(h,cap(a,V(-.165,.012,.085),V(-.07,.014,.176),.012f,.019f),M_HAIR);U(h,cap(a,V(-.07,.014,.176),V(.07,.014,.176),.019f+.004f*lash,.019f+.004f*lash),M_HAIR);U(h,cap(a,V(.07,.014,.176),V(.165,.012,.085),.019f,.012f),M_HAIR);
 if(lash){for(int i=-1;i<=1;i+=2){U(h,cap(p,V(i*.13f,.015f,.13),V(i*.2f,.075f,.15),.016f,.012f),M_HAIR);U(h,cap(p,V(i*.08f,.015f,.17),V(i*.11f,.07f,.21),.015f,.012f),M_HAIR);}}}
static void lid_down(v3 p,H*h){float l=smax(sph(p,V(0,0,0),.186f),p.y+.01f,.012f);l=smax(l,-(sph(p,V(0,0,0),.176f)),.006f);U(h,l,M_SKIN);}
/* brow for the +x side, pivot at its middle */
static void brow(v3 p,H*h,int kind){float r=kind==1?.62f:kind==2?1.25f:1.f;
 U(h,cap(p,V(-.2,-.02,.0),V(-.02,.045,-.01),.038f*r,.05f*r),M_HAIR);U(h,cap(p,V(-.02,.045,-.01),V(.22,-.03,-.13),.05f*r,.015f),M_HAIR);}
/* ---------------- hair (head coords) ---------------- */
static float strand(v3 q,float k){return sinf(q.x*38+sinf(q.y*11)*2)*sinf(q.z*33+q.y*9)*k;}
static void hair(v3 p,H*h,int kind){
 p.y+=.35f;v3 q=p,a=V(fabsf(q.x),q.y,q.z);float d=60;
 float base=ell(q,V(0,1.22,-.1),V(.84,.88,.82));
 switch(kind){
 case 0:{d=smax(base,mn(q.z-.18f,-(q.y-1.62f)),.06f);d=smin(d,cap(a,V(.7,1.52,.2),V(.66,1.05,.36),.13f,.1f),.1f);d=smin(d,cap(a,V(.66,1.05,.36),V(.52,.72,.5),.1f,.05f),.06f);
   d=smin(d,cap(q,V(-.35,1.92,.42),V(.45,1.86,.46),.16f,.09f),.12f);}break;
 case 1:{/* woman: centre parting, side waves, bun */
   float cut=mn(q.z-.2f,-(q.y-1.34f-.34f*(1-mn(1,a.x*2.2f))));d=smax(base,cut,.06f);
   d=smin(d,sph(q,V(0,1.72,-.72),.4f),.12f);d=smin(d,cap(a,V(.66,1.55,.3),V(.74,.98,.28),.17f,.14f),.12f);d=smin(d,sph(a,V(.68,.78,.24),.14f),.09f);
   d=smax(d,-cap(q,V(0,2.14,.3),V(0,2.12,-.2),.02f,.02f),.04f);}break;
 case 2:{/* old: white round the sides */
   d=smax(base,mx(q.y-1.55f,mn(q.z-.05f,-(q.y-1.5f))),.07f);d=smin(d,sph(a,V(.72,1.35,-.05),.24f),.12f);d=smin(d,sph(a,V(.66,1.0,-.2),.22f),.12f);d=smin(d,cap(a,V(.7,1.2,.3),V(.58,.8,.45),.09f,.05f),.06f);}break;
 case 3:{/* child: messy fringe */
   d=smax(base,mn(q.z-.22f,-(q.y-1.66f)),.06f);
   for(int i=0;i<5;i++){float x=-.48f+i*.23f;d=smin(d,cap(q,V(x,1.96,.34),V(x+.14f,1.66f+.04f*(i&1),.66),.14f,.03f),.07f);}
   d=smin(d,cap(q,V(0,2.0,-.1),V(.18,2.34,-.05),.14f,.02f),.08f);}break;
 case 4:{/* lady: curls */
   float cut=mn(q.z-.2f,-(q.y-1.55f));d=smax(base,cut,.06f);
   static const float C[][4]={{.74,1.35,.2,.18},{.82,1.05,.12,.17},{.76,.76,.1,.17},{.8,.5,-.02,.16},{.66,.3,-.1,.15},{.6,1.75,.3,.2},{.25,1.98,.42,.18},{.5,.95,-.55,.3}};
   for(int i=0;i<8;i++)d=smin(d,sph(a,V(C[i][0],C[i][1],C[i][2]),C[i][3]),.05f);d=smin(d,sph(q,V(0,.75,-.6),.42f),.15f);}break;
 case 5:{/* settler: shaggy */
   d=smax(base,mn(q.z-.1f,-(q.y-1.58f)),.06f);for(int i=0;i<6;i++){float x=-.62f+i*.25f;d=smin(d,cap(q,V(x,1.9,.36),V(x-.1f,1.62,.66),.13f,.03f),.08f);}
   d=smin(d,cap(a,V(.72,1.5,0),V(.74,.85,-.1),.16f,.1f),.1f);d=smin(d,ell(q,V(0,.95,-.45),V(.66,.5,.4)),.15f);}break;
 }
 U(h,d+strand(q,.0045f),M_HAIR);
}
/* ---------------- moustaches and beards ---------------- */
static void facial(v3 p,H*h,int kind){
 p.y+=.35f;v3 q=p,a=V(fabsf(q.x),q.y,q.z);
 if(kind==0){float st=cap(a,V(.0,.735,.93),V(.2,.69,.9),.058f,.066f);
  st=smin(st,cap(a,V(.2,.69,.9),V(.42,.695,.76),.066f,.04f),.03f);st=smin(st,cap(a,V(.42,.695,.76),V(.54,.79,.68),.04f,.022f),.02f);
  st=smin(st,cap(a,V(.54,.79,.68),V(.5,.87,.68),.022f,.014f),.01f);U(h,st+sinf((q.x*3+q.y)*42)*.002f,M_HAIR);}
 else if(kind==1){float st=cap(a,V(0,.74,.92),V(.26,.66,.86),.095f,.085f);st=smin(st,cap(a,V(.26,.66,.86),V(.4,.52,.76),.085f,.04f),.04f);
  U(h,st+sinf((q.x*5+q.y)*40)*.004f,M_HAIR);}
 else{float b=ell(q,V(0,.34,.34),V(.56,.44,.48));b=smin(b,cap(a,V(.6,1.0,.34),V(.42,.5,.52),.1f,.18f),.14f);b=smin(b,ell(q,V(0,.02,.5),V(.3,.3,.26)),.18f);
  b=smax(b,-ell(q,V(0,.6,.78),V(.34,.16,.3)),.06f);
  float st=cap(a,V(0,.74,.93),V(.34,.62,.8),.085f,.04f);b=smin(b,st,.02f);
  U(h,b+strand(mul(q,1.6f),.012f),M_HAIR);}
}
/* ---------------- hats (head coords) ---------------- */
static void hat(v3 p,H*h,int kind){
 p.y+=.35f;v3 q=p,a=V(fabsf(q.x),q.y,q.z);
 if(kind==0){ /* top hat */
  float flare=.62f+clampf((q.y-1.85f)*.09f,0,.12f);
  U(h,cyl(q,V(0,2.4,-.04),flare,.6f,.07f),M_HAT);
  v3 tb=V(q.x,q.y-q.x*q.x*.11f,q.z);U(h,cyl(tb,V(0,1.82,-.02),1.06f,.04f,.035f),M_HAT);
  U(h,tor(tb,V(0,1.82,-.02),1.03f,.045f),M_HAT);
  U(h,cyl(q,V(0,2.0,-.04),flare+.012f,.12f,.01f),M_BAND);
  float bk=box(q,V(0,2.0,.615),V(.13,.11,.035),.02f);bk=mx(bk,-box(q,V(0,2.0,.65),V(.07,.055,.08),.01f));U(h,bk,M_GOLD);
 }else if(kind==1){ /* crown */
  float an=atan2f(q.x,q.z);float k=fabsf(fmodf(an*8/6.2831853f+16.5f,1.f)-.5f)*2; /* 8 points */
  float top=2.32f+.34f*(1-k)*(1-k);float r=hypotf(q.x,q.z+.04f);
  float ring=mx(mx(fabsf(r-.6f-(q.y-2.0f)*.18f)-.05f,1.95f-q.y),q.y-top);U(h,ring*.8f,M_GOLD);
  U(h,tor(q,V(0,1.98,-.04),.62f,.07f),M_GOLD);U(h,ell(q,V(0,2.14,-.04),V(.56,.38,.56)),M_BAND);
  for(int i=0;i<8;i++){float t=i*.7853982f;float rr=.67f;U(h,sph(q,V(sinf(t)*rr,2.68f,cosf(t)*rr-.04f),.075f),M_GOLD);U(h,sph(q,V(sinf(t)*.64f,2.0f,cosf(t)*.64f-.04f),.066f),i&1?M_GEM:M_WHITE);}
 }else if(kind==2){ /* bonnet */
  float o=ell(q,V(0,1.3,-.14),V(.98,1.04,.92));float in=ell(q,V(0,1.28,-.1),V(.89,.96,.86));
  float d=mx(o,-in);d=mx(d,q.z-.24f+(q.y-1.3f)*-.12f);d=mx(d,.62f-q.y);U(h,d,M_HAT);
  float brim=mx(fabsf(ell(q,V(0,1.3,.18),V(.97,1.03,.34)))-.035f,.18f-q.z);brim=mx(brim,q.z-.4f);brim=mx(brim,.75f-q.y);U(h,brim,M_WHITE);
  U(h,cap(a,V(.82,.78,.18),V(.5,.36,.46),.035f,.03f),M_BAND);U(h,cap(a,V(.5,.36,.46),V(.06,.16,.62),.03f,.028f),M_BAND);U(h,sph(q,V(0,.14,.62),.075f),M_BAND);U(h,ell(a,V(.13,.1,.63),V(.12,.07,.05)),M_BAND);
 }else if(kind==3){ /* flat cap */
  float d=ell(q,V(0,1.9,-.06),V(.93,.4,.92));d=mx(d,1.8f-q.y-q.z*.06f);U(h,d,M_HAT);
  U(h,ell(q,V(0,1.79,.68),V(.6,.07,.4)),M_HAT);U(h,sph(q,V(0,2.3,-.06),.07f),M_HAT);
  U(h,mx(ell(q,V(0,1.9,-.06),V(.945,.41,.935)),mx(1.8f-q.y-q.z*.06f,q.y-1.9f)),M_BAND);
 }else if(kind==5){ /* ranger campaign hat */
  U(h,cyl(q,V(0,1.88,-.02),1.3f,.04f,.035f),M_HAT);U(h,tor(q,V(0,1.88,-.02),1.27f,.04f),M_HAT);
  float c=cap(q,V(0,1.95,-.04),V(0,2.55,-.04),.68f,.34f);c=mx(c,1.88f-q.y);
  for(int i=0;i<4;i++){float an=.785f+i*1.5708f;c=mx(c,-sph(q,V(sinf(an)*.45f,2.78f,cosf(an)*.45f-.04f),.27f));}
  U(h,c,M_HAT);U(h,mx(cap(q,V(0,1.95,-.04),V(0,2.55,-.04),.7f,.36f),fabsf(q.y-2.03f)-.09f),M_BAND);U(h,sph(q,V(0,2.06,.64),.11f),M_GOLD);
 }else{ /* lady hat with feather */
  v3 t=V(q.x,q.y-q.z*.14f+q.x*.06f,q.z);
  U(h,cyl(t,V(0,1.94,-.12),1.32f,.04f,.035f),M_HAT);U(h,ell(t,V(0,2.06,-.12),V(.66,.42,.66)),M_HAT);
  U(h,tor(t,V(0,2.02,-.12),.66f,.085f),M_BAND);
  for(int i=0;i<3;i++){float o=i*.14f;v3 p0=V(.5f,2.1f,.3f-o*.4f),p1=V(.95f,2.6f+o,.05f-o),p2=V(.75f,2.98f+o*.6f,-.5f-o);
   U(h,cap(q,p0,p1,.06f,.12f),i==1?M_BAND:M_WHITE);U(h,cap(q,p1,p2,.12f,.02f),i==1?M_BAND:M_WHITE);}
  U(h,sph(t,V(.52,2.06,.36),.12f),M_GOLD);
 }
}
/* ---------------- torsos (root = base of neck) ---------------- */
static float trunk_(v3 p){v3 a=V(fabsf(p.x),p.y,p.z);float t=ell(p,V(0,-.92,-.05),V(1.22,.95,.68));
 t=smin(t,ell(p,V(0,-1.9,-.05),V(1.02,1.3,.62)),.35f);t=smin(t,cap(a,V(0,-.3,-.08),V(1.05,-.56,-.08),.3f,.3f),.3f);return t;}
static void neck(v3 p,H*h){U(h,cap(p,V(0,.55,-.04),V(0,-.1,-.04),.3f,.34f),M_SKIN);}
static void torso(v3 p,H*h,int kind){
 v3 a=V(fabsf(p.x),p.y,p.z);float t=trunk_(p);float front=.12f-p.z;
 static const float LP[]={.19f,.04f,.44f,-.09f,.82f,-.54f,.6f,-.62f,.71f,-.78f,.14f,-1.58f,.12f,-1.0f,.3f,-.45f};
 static const float CO[]={.05f,.17f,.36f,.06f,.33f,-.28f,.13f,-.14f};
 static const float CR[]={-.2f,-.1f,.2f,-.1f,.13f,-.45f,.23f,-.74f,.02f,-1.06f,-.22f,-.76f,-.13f,-.45f};
 float collar=mx(mx(t-.13f,poly(a.x,p.y,CO,4)),front)-.012f;
 if(kind==0||kind==1){ /* gentleman, banker: coat, vest, lapels, cravat */
  int m=M_COAT;float vw=.12f+clampf((p.y+.2f)*.42f,0,.5f);if(p.z>.2f&&a.x<vw)m=M_VEST;
  U(h,t,m);U(h,mx(mx(t-.075f,poly(a.x,p.y,LP,8)),front)-.006f,M_LAPEL);U(h,collar,M_WHITE);
  float fold=sinf(atan2f(p.x,-p.y+.05f)*26)*.012f;U(h,(mx(mx(t-.12f-fold,poly(p.x,p.y,CR,7)),front)-.02f)*.8f,M_WHITE);
  U(h,cap(p,V(0,-.02,.42),V(0,-.2,.56),.2f,.17f)+sinf(p.y*60)*.006f,M_WHITE);
  U(h,sph(p,V(0,-.29,.76),.085f),M_BAND);
  for(int i=0;i<4;i++)U(h,sph(a,V(.6f-.04f*i,-.92f-.3f*i,.57f-.02f*i),.07f),M_GOLD);
  for(int i=0;i<4;i++)U(h,sph(p,V(0,-1.25f-.24f*i,.62f-.015f*i),.038f),M_GOLD);
  if(kind==1){U(h,cap(p,V(.04,-1.42,.66),V(.3,-1.66,.62),.022f,.022f),M_GOLD);U(h,cap(p,V(.3,-1.66,.62),V(.5,-1.5,.55),.022f,.022f),M_GOLD);U(h,sph(p,V(.5,-1.5,.56),.075f),M_GOLD);}
 }else if(kind==2){ /* prince: tunic, sash, epaulettes, medals */
  U(h,t,M_COAT);U(h,cyl(p,V(0,.0,-.04),.42f,.14f,.05f),M_CUFF);U(h,tor(p,V(0,.13,-.04),.42f,.03f),M_GOLD);
  U(h,mx(t-.05f,fabsf((p.x*.72f+(p.y+1.25f)*-.7f))-.22f),M_BAND);
  U(h,mx(t-.06f,fabsf(fabsf(p.x*.72f+(p.y+1.25f)*-.7f)-.22f)-.028f),M_GOLD);
  U(h,mx(t-.07f,fabsf(p.y+2.1f)-.12f),M_GOLD);U(h,box(p,V(0,-2.1,.64),V(.2,.17,.08),.04f),M_GOLD);U(h,sph(p,V(0,-2.1,.73),.07f),M_GEM);
  for(int i=0;i<4;i++)for(int s=-1;s<=1;s+=2)U(h,sph(p,V(s*.16f,-.55f-.3f*i,.62f),.06f),M_GOLD);
  U(h,ell(a,V(1.12,-.34,-.06),V(.42,.12,.4)),M_GOLD);for(int i=0;i<9;i++){float an=-1.6f+i*.4f;float x=1.12f+cosf(an)*.38f,z=-.06f+sinf(an)*.36f;U(h,cap(a,V(x,-.38,z),V(x+.05f,-.68,z),.036f,.028f),M_GOLD);}
  static const float MX[3][2]={{-.62,-.78},{-.42,-.82},{-.52,-1.04}};
  for(int i=0;i<3;i++){U(h,box(p,V(MX[i][0],MX[i][1]+.11f,.6),V(.05,.09,.04),.01f),i?M_BAND:M_WHITE);U(h,sph(p,V(MX[i][0],MX[i][1],.63),.082f),M_GOLD);}
 }else if(kind==3){ /* woman: fitted dress, white fichu, brooch */
  float w=ell(p,V(0,-.9,-.05),V(1.04,.86,.6));w=smin(w,ell(p,V(0,-1.85,-.05),V(.76,1.0,.52)),.3f);w=smin(w,cap(a,V(0,-.3,-.08),V(.96,-.6,-.08),.27f,.27f),.3f);w=smin(w,ell(p,V(0,-2.9,-.05),V(1.15,.8,.7)),.3f);
  U(h,w,M_COAT);
  float v=mx(mx(w-.06f,front),-(p.y+1.35f-a.x*1.35f));v=mx(v,a.x-.9f-(p.y+.2f)*.3f);U(h,v,M_WHITE);
  U(h,mx(w-.075f,mx(front,fabsf(p.y+1.35f-a.x*1.35f)-.035f)),M_CLOTH2);
  U(h,mx(w-.05f,fabsf(p.y+2.05f)-.09f),M_BAND);U(h,sph(p,V(0,-1.28,.62),.1f),M_GOLD);U(h,sph(p,V(0,-1.28,.7),.055f),M_GEM);
  U(h,tor(p,V(0,.02,-.02),.34f,.055f),M_WHITE);
 }else{ /* working man: waistcoat, shirt, neckerchief */
  int m=M_WHITE;float vw=.2f+clampf((p.y+1.1f)*.5f,0,.45f);if(a.x>vw||p.z<.15f)m=M_VEST;if(a.x>.82f&&p.y<-.3f)m=M_WHITE;
  U(h,t,m);U(h,mx(mx(t-.04f,fabsf(a.x-vw)-.035f),front),M_LAPEL);U(h,collar,M_WHITE);
  static const float KR[]={-.3f,.04f,.3f,.04f,.02f,-.66f,-.02f,-.66f};U(h,mx(mx(t-.1f,poly(p.x,p.y,KR,4)),front)-.02f,M_BAND);
  U(h,tor(p,V(0,.02,-.03),.34f,.085f),M_BAND);U(h,sph(p,V(0,-.04,.4),.13f),M_BAND);
  for(int i=0;i<4;i++)U(h,sph(p,V(.02,-.9f-.32f*i,.68f-.02f*i),.055f),M_WOOD);
  U(h,mx(t-.035f,fabsf(p.y+2.3f)-.11f),M_LEATHER);U(h,box(p,V(0,-2.3,.6),V(.15,.12,.07),.03f),M_GOLD);
 }
}
/* legs from the waist down, and a long skirt */
static void legs(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,ell(p,V(0,-2.55,-.05),V(.95,.55,.6)),M_PANTS);
 U(h,cap(a,V(.45,-2.6,-.05),V(.5,-3.9,-.02),.42f,.3f),M_PANTS);U(h,cap(a,V(.5,-3.9,-.02),V(.54,-4.8,-.02),.3f,.22f),M_PANTS);
 U(h,cap(a,V(.53,-4.4,-.02),V(.54,-4.95,0),.3f,.28f),M_BOOT);U(h,ell(a,V(.56,-5.05,.22),V(.32,.22,.52)),M_BOOT);
 U(h,tor(a,V(.53,-4.42,-.02),.27f,.05f),M_LEATHER);}
static void skirt(v3 p,H*h){float t=clampf((-2.2f-p.y)/2.9f,0,1);float an=atan2f(p.x,p.z);
 float r=.76f+t*.78f+sinf(an*11)*.07f*t;float d=mx(mx(hypotf(p.x,p.z*1.25f)-r,p.y+2.2f),-5.15f-p.y)*.8f;U(h,d,M_COAT);
 U(h,mx(mx(hypotf(p.x,p.z*1.25f)-r-.03f,p.y+4.85f),-5.0f-p.y)*.8f,M_CLOTH2);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,ell(a,V(.45,-5.2,.62),V(.26,.17,.4)),M_BOOT);}
/* ---------------- arms: shoulder at origin, along -y ---------------- */
static void upper(v3 p,H*h){U(h,smin(cap(p,V(0,.02,0),V(0,-1.12,0),.31f,.235f),sph(p,V(0,-.02,0),.33f),.1f),M_COAT);}
static void upper_puff(v3 p,H*h){U(h,smin(cap(p,V(0,.0,0),V(0,-1.12,0),.24f,.18f),sph(p,V(0,-.16,0),.37f),.15f),M_COAT);}
static void fore(v3 p,H*h,int kind){ /* 0 coat cuff, 1 rolled shirt sleeve, 2 lace */
 if(kind==1){U(h,cap(p,V(0,0,0),V(0,-.45,0),.235f,.215f),M_WHITE);U(h,tor(p,V(0,-.46,0),.19f,.07f),M_WHITE);U(h,cap(p,V(0,-.45,0),V(0,-1.0,0),.185f,.125f),M_SKIN);return;}
 U(h,cap(p,V(0,0,0),V(0,-.8,0),.235f,.18f),M_COAT);
 U(h,cyl(p,V(0,-.74,0),.215f,.15f,.05f),M_CUFF);
 if(kind==0){U(h,cyl(p,V(0,-.91,0),.17f,.05f,.03f),M_WHITE);for(int i=0;i<2;i++)U(h,sph(p,V(0,-.68f-.13f*i,.22),.045f),M_GOLD);}
 else{float an=atan2f(p.x,p.z);U(h,cyl(p,V(0,-.93,0),.175f+.03f*sinf(an*14),.07f,.03f),M_WHITE);}
 U(h,cap(p,V(0,-.85,0),V(0,-1.02,0),.13f,.12f),M_SKIN);
}
/* hands: wrist at origin, fingers along -y, palm facing +z, thumb on +x */
static void hand(v3 p,H*h,int pose){
 float d=ell(p,V(0,-.2,0),V(.2,.24,.11));d=smin(d,cap(p,V(0,.02,0),V(0,-.12,0),.13f,.14f),.07f);
 static const float FX[4]={.14f,.048f,-.048f,-.135f},FL[4]={.95f,1.06f,1.0f,.8f};
 for(int i=0;i<4;i++){float x=FX[i],L=FL[i];v3 k0=V(x,-.33f,0),k1,k2,k3;
  if(pose==0){float s=x*.45f;k1=V(x+s*.3f,-.33f-.16f*L,.01f);k2=V(x+s*.7f,-.33f-.29f*L,.04f);k3=V(x+s,-.33f-.38f*L,.08f);}
  else if(pose==1){k1=V(x,-.45f,.07f);k2=V(x,-.42f,.22f);k3=V(x,-.31f,.24f);}           /* grip */
  else if(pose==2){if(i==0){k1=V(x,-.5f,0);k2=V(x,-.64f,0);k3=V(x,-.76f,.01f);}else{k1=V(x,-.42f,.1f);k2=V(x,-.3f,.17f);k3=V(x,-.22f,.12f);}}
  else{k1=V(x,-.47f*1,.04f);k2=V(x,-.55f,.13f);k3=V(x,-.55f,.22f);if(pose==4){k1=V(x,-.42f,.11f);k2=V(x,-.3f,.18f);k3=V(x,-.22f,.12f);}}
  float f=cap(p,k0,k1,.066f,.062f);f=smin(f,cap(p,k1,k2,.062f,.056f),.02f);f=smin(f,cap(p,k2,k3,.056f,.05f),.02f);d=smin(d,f,.022f);}
 v3 t0=V(.13f,-.1f,.02f),t1,t2;
 if(pose==0){t1=V(.3f,-.26f,.05f);t2=V(.4f,-.4f,.08f);}else if(pose==1){t1=V(.22f,-.25f,.16f);t2=V(.12f,-.32f,.25f);}else if(pose==3){t1=V(.27f,-.28f,.09f);t2=V(.27f,-.42f,.14f);}else{t1=V(.19f,-.26f,.15f);t2=V(.04f,-.33f,.2f);}
 d=smin(d,smin(cap(p,t0,t1,.095f,.074f),cap(p,t1,t2,.074f,.054f),.02f),.05f);
 U(h,d,M_SKIN);
}
/* ---------------- props ---------------- */
static void coin(v3 p,H*h){float r=hypotf(p.x,p.y);U(h,mx(r-.2f,fabsf(p.z)-.03f)-.006f,M_GOLD);U(h,hypotf(r-.17f,p.z)-.036f,M_GOLD);U(h,box(p,V(0,0,0),V(.04,.09,.05),.02f),M_GOLD);}
static void pouch(v3 p,H*h){float d=ell(p,V(0,0,0),V(.55,.46,.45));d=smin(d,cap(p,V(0,.3,0),V(0,.6,0),.22f,.13f),.2f);d=smin(d,cap(p,V(0,.58,0),V(0,.72,0),.14f,.25f),.08f);
 U(h,d+sinf(atan2f(p.x,p.z)*10)*.008f*clampf(p.y*4,0,1),M_LEATHER);U(h,tor(p,V(0,.55,0),.17f,.045f),M_ROPE);U(h,cyl(V(p.x,p.z-.44f,p.y),V(0,0,-.02f),.2f,.035f,.02f),M_GOLD);}
static void suitcase(v3 p,H*h){U(h,box(p,V(0,0,0),V(.85,.55,.3),.09f),M_CLOTH);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(.45,0,0),V(.08,.57,.32),.03f),M_LEATHER);U(h,cap(a,V(.22,.56,0),V(.2,.74,0),.05f,.05f),M_LEATHER);U(h,cap(a,V(0,.74,0),V(.2,.74,0),.055f,.055f),M_LEATHER);
 U(h,box(a,V(.83,.53,0),V(.08,.08,.33),.04f),M_GOLD);U(h,box(a,V(.83,-.53,0),V(.08,.08,.33),.04f),M_GOLD);U(h,box(a,V(.45,.2,.32),V(.07,.06,.03),.02f),M_GOLD);}
static void scepter(v3 p,H*h){U(h,cap(p,V(0,-1.3,0),V(0,1.0,0),.07f,.07f),M_GOLD);for(int i=0;i<3;i++)U(h,tor(p,V(0,-1.0f+i*.9f,0),.08f,.035f),M_GOLD);
 U(h,sph(p,V(0,1.18,0),.22f),M_GOLD);U(h,sph(p,V(0,1.18,0),.17f)-0,M_GOLD);U(h,sph(p,V(0,1.18,.17),.1f),M_GEM);U(h,cap(p,V(0,1.38,0),V(0,1.66,0),.05f,.05f),M_GOLD);U(h,cap(p,V(-.11,1.54,0),V(.11,1.54,0),.045f,.045f),M_GOLD);U(h,sph(p,V(0,-1.34,0),.12f),M_GOLD);}
static void lantern(v3 p,H*h){U(h,cyl(p,V(0,-.55,0),.36f,.08f,.04f),M_IRON);U(h,cyl(p,V(0,.3,0),.34f,.06f,.03f),M_IRON);U(h,cap(p,V(0,.36,0),V(0,.52,0),.24f,.05f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));U(h,cap(a,V(.24,-.5,.24),V(.24,.3,.24),.035f,.035f),M_IRON);U(h,ell(p,V(0,-.14,0),V(.11,.24,.11)),M_FLAME);
 U(h,mx(tor(V(p.x,p.z,p.y-.55f),V(0,0,0),.2f,.025f),.5f-p.y),M_IRON);U(h,cyl(p,V(0,-.42,0),.1f,.07f,.02f),M_GOLD);}
static void candle(v3 p,H*h){U(h,cyl(p,V(0,-.3,0),.1f,.42f,.03f),M_WAX);U(h,cyl(p,V(0,-.75,0),.3f,.05f,.04f),M_GOLD);U(h,ell(p,V(0,.3,0),V(.065,.15,.065)),M_FLAME);U(h,cap(p,V(0,.12,0),V(0,.2,0),.015f,.015f),M_IRON);}
static void crate(v3 p,H*h){U(h,box(p,V(0,0,0),V(.6,.6,.6),.04f),M_WOOD);v3 a=V(fabsf(p.x),fabsf(p.y),fabsf(p.z));
 U(h,box(a,V(.58,.58,0),V(.075,.075,.63),.02f),M_WOOD2);U(h,box(a,V(.58,0,.58),V(.075,.63,.075),.02f),M_WOOD2);U(h,box(a,V(0,.58,.58),V(.63,.075,.075),.02f),M_WOOD2);}
static void barrel(v3 p,H*h){float r=.55f-p.y*p.y*.12f;U(h,mx(hypotf(p.x,p.z)-r,fabsf(p.y)-.75f)*.9f,M_WOOD);for(int i=-1;i<=1;i+=2){U(h,tor(p,V(0,i*.55f,0),.515f,.04f),M_IRON);U(h,tor(p,V(0,i*.25f,0),.545f,.035f),M_IRON);}}
/* ship: hull, deck rail and masts; sails are separate cloth */
static void ship(v3 p,H*h){
 float x=p.x;float w=1.15f*(1-mx(0,(x-1.2f)/2.6f))*(1-.25f*mx(0,(-x-2.0f)/1.4f));w=mx(w,.04f);
 float depth=.55f+.5f*w;float sheer=x*x*.045f;float y=p.y-sheer;
 float hull=mx(mx(hypotf(p.z/w,mn(y,0)/depth)-1,0)*w+mx(y,0),mx(-x-3.3f,x-3.7f));hull=mx(mx((hypotf(p.z/w,mn(y,0)/depth)-1)*mn(w,depth),y),mx(-x-3.3f,x-3.7f));
 U(h,hull*.7f,M_WOOD);
 U(h,mx(fabsf(hypotf(p.z/w,0)-1)*w-.045f,mx(mx(fabsf(y-.16f)-.16f,-x-3.3f),x-3.5f))*.7f,M_WOOD2);
 U(h,mx(mx((hypotf(p.z/w,mn(y,0)/depth)-1.015f)*mn(w,depth),fabsf(y+.14f)-.06f),mx(-x-3.3f,x-3.65f))*.7f,M_GOLD);
 for(int i=0;i<6;i++){U(h,sph(V(x,y,fabsf(p.z)),V(-2.1f+i*.75f,-.38f,w*.96f),.13f),M_LAMP);}
 U(h,box(p,V(-2.75,.55,0),V(.62,.42,.78),.08f),M_WOOD);U(h,box(p,V(-2.75,1.02,0),V(.72,.07,.88),.03f),M_WOOD2);
 for(int i=-1;i<=1;i++)U(h,box(p,V(-2.13,.56,i*.42f),V(.03,.17,.13),.02f),M_LAMP);
 U(h,cap(p,V(-.9,0,0),V(-.9,5.2,0),.11f,.06f),M_WOOD2);U(h,cap(p,V(1.3,0,0),V(1.3,4.6,0),.1f,.055f),M_WOOD2);
 U(h,cap(p,V(3.4,.45,0),V(5.2,1.35,0),.08f,.035f),M_WOOD2);
 U(h,cap(p,V(-.9,4.55,-1.45),V(-.9,4.55,1.45),.055f,.055f),M_WOOD2);U(h,cap(p,V(1.3,3.95,-1.3),V(1.3,3.95,1.3),.05f,.05f),M_WOOD2);
}
static void palm(v3 p,H*h){float y=p.y;float bend=y*y*.022f;v3 q=V(p.x-bend,p.y,p.z);float r=.34f-y*.018f+.035f*fabsf(sinf(y*9));
 U(h,mx(hypotf(q.x,q.z)-r,mx(-y,y-7.f))*.8f,M_TRUNK);for(int i=0;i<3;i++)U(h,sph(q,V(cosf(i*2.1f)*.28f,6.85f,sinf(i*2.1f)*.28f),.26f),M_WOOD);}
static void rock(v3 p,H*h){float d=ell(p,V(0,0,0),V(1,.62,.82));d=smin(d,ell(p,V(.55,-.1,.2),V(.6,.45,.55)),.2f);d=smax(d,dot(p,nrm(V(.5,.8,.3)))-.5f,.1f);d=smax(d,dot(p,nrm(V(-.7,.5,.4)))-.66f,.1f);
 U(h,d+sinf(p.x*9)*sinf(p.y*11)*sinf(p.z*8)*.035f,M_ROCK);}
static void tent(v3 p,H*h){float ax=fabsf(p.x);float slope=(ax*1.0f+p.y*.72f-1.7f)/1.232f;float outer=mx(mx(slope,-p.y-.0f),fabsf(p.z)-1.3f);
 float inner=mx(slope+.09f,-p.y-.5f);outer=mx(outer,-mx(inner,fabsf(p.z-.2f)-1.3f));float door=mx(ax*1.0f+(p.y)*.46f-.72f,-(p.z-1.0f));outer=mx(outer,-door);U(h,outer*.8f,M_CANVAS);
 U(h,cap(p,V(0,2.36,-1.4),V(0,2.36,1.4),.06f,.06f),M_WOOD2);U(h,cap(p,V(0,0,1.3),V(0,2.4,1.3),.055f,.055f),M_WOOD2);}
static void lamppost(v3 p,H*h){U(h,cyl(p,V(0,2.0,0),.09f,2.0f,.03f),M_IRON);U(h,cyl(p,V(0,.15,0),.24f,.18f,.06f),M_IRON);U(h,tor(p,V(0,.55,0),.12f,.05f),M_IRON);U(h,tor(p,V(0,3.6,0),.12f,.05f),M_IRON);
 U(h,box(p,V(0,4.3,0),V(.22,.3,.22),.07f),M_LAMP);v3 a=V(fabsf(p.x),p.y,fabsf(p.z));U(h,cap(a,V(.23,3.98,.23),V(.26,4.62,.26),.035f,.035f),M_IRON);
 U(h,cap(p,V(0,4.66,0),V(0,4.98,0),.36f,.03f),M_IRON);U(h,cap(p,V(0,3.8,0),V(0,4.02,0),.08f,.25f),M_IRON);U(h,sph(p,V(0,5.02,0),.07f),M_IRON);U(h,cap(p,V(-.45,3.45,0),V(.45,3.45,0),.035f,.035f),M_IRON);}
/* a house front, 3 wide, base at y=0, front face at z=0 */
static void house(v3 p,H*h,int kind){
 int wall=kind==0?M_HOUSE:kind==1?M_HOUSE2:M_HOUSE3;float ht=kind==0?6.2f:kind==1?7.4f:5.4f;
 U(h,box(p,V(0,ht/2,-.7),V(1.5,ht/2,.7),.03f),wall);
 for(int f=1;f<5;f++){float y=f*1.32f+.45f;if(y+.55f>ht)break;for(int i=-1;i<=1;i++){float x=i*.9f;
   float o=box(p,V(x,y,0),V(.3,.45,.09),.01f);if(o<h->d+.001f){h->d=mx(h->d,-box(p,V(x,y,0),V(.26,.4,.09),.01f));}
   U(h,mx(box(p,V(x,y,0),V(.34,.49,.06),.015f),-box(p,V(x,y,0),V(.26,.4,.2),.01f)),M_FRAME);
   U(h,box(p,V(x,y,-.06),V(.27,.41,.02),.005f),M_WINDOW);
   U(h,box(p,V(x,y,-.03),V(.018,.4,.02),.005f),M_FRAME);U(h,box(p,V(x,y,-.03),V(.26,.018,.02),.005f),M_FRAME);
   U(h,box(p,V(x,y-.52f,.08),V(.4,.05,.11),.02f),M_STONE);U(h,box(p,V(x,y+.54f,.03),V(.37,.055,.06),.02f),M_STONE);}}
 U(h,box(p,V(0,ht+.1f,-.62),V(1.62,.12,.85),.04f),M_STONE);
 if(kind!=2){float r=mx((fabsf(p.x)*.62f+(p.y-ht-1.15f))*.85f,mx(ht+.2f-p.y,fabsf(p.z+.72f)-.68f));U(h,r,M_ROOF);}
 else U(h,box(p,V(0,ht+.55f,-.75),V(1.5,.35,.6),.06f),M_ROOF);
 U(h,box(p,V(.85,ht+1.0f,-.8),V(.2,.55,.2),.03f),M_HOUSE3);U(h,cyl(p,V(.85,ht+1.65f,-.8),.09f,.12f,.02f),M_ROOF);
 U(h,box(p,V(-.55,.62,0),V(.42,.62,.07),.03f),M_WOOD);U(h,sph(p,V(-.3,.62,.1),.05f),M_GOLD);U(h,box(p,V(.6,.72,0),V(.55,.45,.06),.02f),M_WINDOW);U(h,box(p,V(.6,.22,.1),V(.66,.07,.14),.02f),M_STONE);
}
static void column(v3 p,H*h){float an=atan2f(p.x,p.z);float r=.34f-p.y*.008f+.014f*fabsf(sinf(an*9));U(h,mx(hypotf(p.x,p.z)-r,mx(-p.y,p.y-6.f)),M_MARBLE);
 U(h,box(p,V(0,.14,0),V(.52,.15,.52),.04f),M_MARBLE);U(h,tor(p,V(0,.34,0),.38f,.07f),M_MARBLE);U(h,box(p,V(0,6.12,0),V(.55,.14,.55),.03f),M_MARBLE);U(h,tor(p,V(0,5.9,0),.34f,.09f),M_GOLD);}
static void counter(v3 p,H*h){U(h,box(p,V(0,.6,0),V(3.2,.6,.45),.03f),M_WOOD);U(h,box(p,V(0,1.25,0),V(3.35,.07,.56),.03f),M_MARBLE);
 for(int i=-3;i<=3;i++){U(h,mx(box(p,V(i*.9f,.6,.46),V(.34,.42,.03),.02f),-box(p,V(i*.9f,.6,.47),V(.27,.35,.05),.02f)),M_WOOD2);U(h,sph(p,V(i*.9f,.6,.47),.07f),M_GOLD);}}
static void dome(v3 p,H*h){U(h,mx(sph(p,V(0,3,0),2.2f),3.f-p.y),M_STONE);U(h,cyl(p,V(0,2,0),2.3f,1.f,.1f),M_STONE);U(h,cap(p,V(0,5.1,0),V(0,6.9,0),.28f,.03f),M_STONE);U(h,sph(p,V(0,7.0,0),.16f),M_GOLD);
 for(int i=0;i<10;i++){float t=i*.6283f;U(h,box(p,V(sinf(t)*2.3f,2.1f,cosf(t)*2.3f),V(.14,.5,.14),.05f),M_WINDOW);}U(h,box(p,V(0,.5,0),V(3.2,.6,2.4),.05f),M_STONE);}
static void cloud(v3 p,H*h){float d=sph(p,V(0,0,0),1);d=smin(d,sph(p,V(1.1,-.18,0),.72f),.3f);d=smin(d,sph(p,V(-1.15,-.22,.1),.66f),.3f);d=smin(d,sph(p,V(.45,.55,-.1),.7f),.3f);d=smin(d,sph(p,V(-2.0,-.45,0),.38f),.25f);d=smin(d,sph(p,V(1.95,-.45,0),.4f),.25f);d=smax(d,-p.y-.55f,.2f);U(h,d,M_CLOUD);}

static void roller(v3 p,H*h){U(h,cap(p,V(0,-.5,0),V(0,.5,0),.062f,.062f),M_WOOD);v3 a=V(p.x,fabsf(p.y),p.z);U(h,sph(a,V(0,.56,0),.085f),M_GOLD);U(h,cyl(a,V(0,.49,0),.085f,.025f,.01f),M_GOLD);}
static void plank(v3 p,H*h){U(h,box(p,V(0,0,0),V(.5,.5,.5),.04f),M_WOOD);}
static void pframe(v3 p,H*h){U(h,mx(box(p,V(0,0,0),V(.58,.58,.05),.025f),-box(p,V(0,0,0),V(.49,.49,.2),.01f)),M_GOLD);}
static void flame(v3 p,H*h){float d=cap(p,V(0,0,0),V(.05,.95,0),.34f,.02f);d=smin(d,cap(p,V(-.28,-.02,0),V(-.5,.55,.05),.22f,.015f),.12f);d=smin(d,cap(p,V(.3,-.02,0),V(.52,.66,-.05),.22f,.015f),.12f);U(h,d,M_FLAME);}
/* old pickup truck seen from the side, nose toward +x, wheels on y=0 */
static void truck(v3 p,H*h){
 float cab=box(p,V(.3,1.95,0),V(.95,1.0,1.05),.3f);float win=box(p,V(.3,2.35,0),V(.7,.44,1.3),.14f);
 cab=mx(cab,-win);cab=mx(cab,-box(p,V(.3,2.3,0),V(.83,.6,.9),.1f));U(h,cab,M_CLOTH);
 U(h,box(p,V(1.95,1.3,0),V(.85,.5,.85),.26f),M_CLOTH);U(h,box(p,V(-1.85,1.3,0),V(1.25,.45,1.02),.1f),M_CLOTH);
 U(h,box(p,V(.3,3.02,0),V(1.0,.09,1.1),.07f),M_CLOTH2);U(h,box(p,V(2.86,1.02,0),V(.14,.16,.98),.07f),M_STONE);
 v3 a=V(p.x,p.y,fabsf(p.z));U(h,sph(a,V(2.78,1.45,.55),.17f),M_LAMP);
 for(int i=0;i<2;i++){float x=i?1.95f:-1.75f;float r=hypotf(a.x-x,a.y-.7f);
  U(h,mx(r-.7f,fabsf(a.z-1.05f)-.24f)-.02f,M_IRON);U(h,mx(r-.3f,fabsf(a.z-1.3f)-.05f),M_STONE);
  float f=mx(mx(fabsf(r-.86f)-.08f,fabsf(a.z-1.05f)-.28f),.75f-a.y);U(h,f,M_CLOTH);}
}
static void rowboat(v3 p,H*h){float d=ell(p,V(0,.75,0),V(2.7,1.0,1.15));d=mx(d,-ell(p,V(0,.95,0),V(2.45,.95,.95)));d=mx(d,p.y-.72f);U(h,d,M_WOOD);
 U(h,mx(mx(ell(p,V(0,.75,0),V(2.76,1.06,1.21)),-ell(p,V(0,.75,0),V(2.42,.9,.93))),fabsf(p.y-.7f)-.07f),M_WOOD2);}
static void fish(v3 p,H*h){float d=ell(p,V(0,0,0),V(.6,.3,.17));d=smin(d,cap(p,V(-.55,0,0),V(-.86,.22,0),.09f,.03f),.08f);d=smin(d,cap(p,V(-.55,0,0),V(-.86,-.22,0),.09f,.03f),.08f);U(h,d,M_GEM);
 U(h,sph(V(p.x,p.y,fabsf(p.z)),V(.36,.07,.14),.055f),M_WHITE);}
static void pine(v3 p,H*h){U(h,cyl(p,V(0,.6,0),.22f,.65f,.05f),M_TRUNK);
 for(int i=0;i<4;i++){float y=1.0f+i*1.05f,r=1.55f-i*.28f;float d=cap(p,V(0,y,0),V(0,y+1.7f,0),r,.04f);d=mx(d,y-p.y);U(h,d,i&1?M_LEAF2:M_LEAF);}}
/* table of every solid mesh: name, sdf, two ints, bounds, voxel */
typedef struct{char name[32];int fn,a,b;float lo[3],hi[3],vs;}Part;
static H part_map(const Part*q,v3 p){H h={60,0};switch(q->fn){
 case 0:head(p,&h,q->a,q->b);break;case 1:eyeball(p,&h);break;case 2:lid_up(p,&h,q->a);break;case 3:lid_down(p,&h);break;case 4:brow(p,&h,q->a);break;
 case 5:hair(p,&h,q->a);break;case 6:facial(p,&h,q->a);break;case 7:hat(p,&h,q->a);break;case 8:torso(p,&h,q->a);break;case 9:neck(p,&h);break;
 case 10:legs(p,&h);break;case 11:skirt(p,&h);break;case 12:upper(p,&h);break;case 13:upper_puff(p,&h);break;case 14:fore(p,&h,q->a);break;case 15:hand(p,&h,q->a);break;
 case 16:coin(p,&h);break;case 17:pouch(p,&h);break;case 18:suitcase(p,&h);break;case 19:scepter(p,&h);break;case 20:lantern(p,&h);break;case 21:candle(p,&h);break;
 case 22:crate(p,&h);break;case 23:barrel(p,&h);break;case 24:ship(p,&h);break;case 25:palm(p,&h);break;case 26:rock(p,&h);break;case 27:tent(p,&h);break;
 case 28:lamppost(p,&h);break;case 29:house(p,&h,q->a);break;case 30:column(p,&h);break;case 31:counter(p,&h);break;case 32:dome(p,&h);break;case 33:cloud(p,&h);break;case 34:roller(p,&h);break;case 35:plank(p,&h);break;case 36:pframe(p,&h);break;case 37:flame(p,&h);break;case 38:truck(p,&h);break;case 39:rowboat(p,&h);break;case 40:fish(p,&h);break;case 41:pine(p,&h);break;}
 return h;}
static int make_parts(Part*P){int n=0;
 #define ADD(nm,f,a_,b_,x0,y0,z0,x1,y1,z1,v) do{Part*q=&P[n++];snprintf(q->name,32,nm);q->fn=f;q->a=a_;q->b=b_;q->lo[0]=x0;q->lo[1]=y0;q->lo[2]=z0;q->hi[0]=x1;q->hi[1]=y1;q->hi[2]=z1;q->vs=v;}while(0)
 const char*sh[4]={"m","f","o","c"};
 for(int s=0;s<4;s++)for(int m=0;m<8;m++){ADD("x",0,s,m,-.95f,-.25f,-.85f,.95f,1.75f,1.15f,.0135f);snprintf(P[n-1].name,32,"head_%s%d",sh[s],m);}
 ADD("eye",1,0,0,-.2f,-.2f,-.2f,.2f,.2f,.2f,.008f);
 ADD("lidu",2,0,0,-.24f,-.04f,-.22f,.24f,.22f,.24f,.006f);ADD("lidu_f",2,1,0,-.24f,-.04f,-.22f,.24f,.22f,.24f,.006f);ADD("lidd",3,0,0,-.22f,-.22f,-.22f,.22f,.03f,.22f,.006f);
 ADD("brow",4,0,0,-.3f,-.13f,-.19f,.3f,.13f,.08f,.008f);ADD("brow_thin",4,1,0,-.3f,-.13f,-.19f,.3f,.13f,.08f,.007f);ADD("brow_thick",4,2,0,-.3f,-.15f,-.2f,.3f,.15f,.1f,.009f);
 for(int k=0;k<6;k++){ADD("x",5,k,0,-1.15f,-.3f,-1.2f,1.15f,2.15f,.95f,.016f);snprintf(P[n-1].name,32,"hair%d",k);}
 ADD("mus0",6,0,0,-.66f,.22f,.55f,.66f,.62f,1.05f,.007f);ADD("mus1",6,1,0,-.6f,.05f,.55f,.6f,.55f,1.1f,.009f);ADD("beard",6,2,0,-.8f,-.7f,-.1f,.8f,.8f,1.1f,.012f);
 ADD("tophat",7,0,0,-1.15f,1.35f,-1.15f,1.15f,2.7f,1.15f,.014f);ADD("crown",7,1,0,-.82f,1.5f,-.85f,.82f,2.46f,.82f,.01f);ADD("bonnet",7,2,0,-1.1f,-.6f,-1.15f,1.1f,2.1f,.75f,.015f);
 ADD("cap",7,3,0,-1.05f,1.32f,-1.05f,1.05f,2.1f,1.15f,.012f);ADD("ladyhat",7,4,0,-1.45f,1.15f,-1.55f,1.45f,3.0f,1.3f,.018f);
 const char*tn[5]={"torso_gent","torso_banker","torso_prince","torso_woman","torso_man"};
 for(int k=0;k<5;k++){ADD("x",8,k,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.0165f);snprintf(P[n-1].name,32,"%s",tn[k]);}
 ADD("neck",9,0,0,-.42f,-.5f,-.46f,.42f,.95f,.38f,.02f);
 ADD("legs",10,0,0,-1.05f,-5.35f,-.75f,1.05f,-1.95f,.82f,.025f);ADD("skirt",11,0,0,-1.75f,-5.4f,-1.35f,1.75f,-2.1f,1.35f,.028f);
 ADD("upper",12,0,0,-.4f,-1.4f,-.4f,.4f,.38f,.4f,.018f);ADD("upper_puff",13,0,0,-.45f,-1.35f,-.45f,.45f,.3f,.45f,.018f);
 ADD("fore",14,0,0,-.32f,-1.16f,-.32f,.32f,.27f,.32f,.012f);ADD("fore_shirt",14,1,0,-.32f,-1.16f,-.32f,.32f,.27f,.32f,.012f);ADD("fore_lace",14,2,0,-.32f,-1.16f,-.32f,.32f,.27f,.32f,.012f);
 const char*hn[5]={"hand_open","hand_grip","hand_point","hand_relax","hand_fist"};
 for(int k=0;k<5;k++){ADD("x",15,k,0,-.46f,-.86f,-.18f,.52f,.17f,.38f,.01f);snprintf(P[n-1].name,32,"%s",hn[k]);}
 ADD("coin",16,0,0,-.24f,-.24f,-.08f,.24f,.24f,.08f,.009f);ADD("pouch",17,0,0,-.65f,-.55f,-.55f,.65f,.9f,.56f,.018f);
 ADD("suitcase",18,0,0,-.98f,-.68f,-.42f,.98f,.86f,.42f,.02f);ADD("scepter",19,0,0,-.3f,-1.5f,-.3f,.3f,1.75f,.32f,.014f);
 ADD("lantern",20,0,0,-.44f,-.68f,-.44f,.44f,.82f,.44f,.014f);ADD("candle",21,0,0,-.36f,-.84f,-.36f,.36f,.5f,.36f,.012f);
 ADD("crate",22,0,0,-.72f,-.72f,-.72f,.72f,.72f,.72f,.02f);ADD("barrel",23,0,0,-.65f,-.8f,-.65f,.65f,.8f,.65f,.02f);
 ADD("ship",24,0,0,-3.6f,-1.25f,-1.6f,5.3f,5.3f,1.6f,.032f);ADD("palm",25,0,0,-.9f,-.1f,-.9f,2.0f,7.2f,.9f,.035f);
 ADD("rock",26,0,0,-1.15f,-.75f,-.95f,1.25f,.72f,.95f,.03f);ADD("tent",27,0,0,-2.45f,-.1f,-1.5f,2.45f,2.5f,1.5f,.028f);
 ADD("lamppost",28,0,0,-.55f,-.1f,-.45f,.55f,5.15f,.45f,.022f);
 ADD("house0",29,0,0,-1.75f,-.05f,-1.5f,1.75f,8.4f,.25f,.03f);ADD("house1",29,1,0,-1.75f,-.05f,-1.5f,1.75f,9.6f,.25f,.03f);ADD("house2",29,2,0,-1.75f,-.05f,-1.5f,1.75f,7.4f,.25f,.03f);
 ADD("column",30,0,0,-.62f,-.05f,-.62f,.62f,6.32f,.62f,.028f);ADD("counter",31,0,0,-3.45f,-.05f,-.6f,3.45f,1.36f,.62f,.024f);
 ADD("dome",32,0,0,-3.3f,-.2f,-2.5f,3.3f,7.2f,2.5f,.07f);ADD("cloud",33,0,0,-2.5f,-.75f,-1.1f,2.45f,1.35f,1.1f,.05f);
 ADD("roller",34,0,0,-.1f,-.68f,-.1f,.1f,.68f,.1f,.009f);ADD("plank",35,0,0,-.52f,-.52f,-.52f,.52f,.52f,.52f,.02f);ADD("pframe",36,0,0,-.6f,-.6f,-.07f,.6f,.6f,.07f,.012f);
 ADD("rangerhat",7,5,0,-1.4f,1.4f,-1.4f,1.4f,2.45f,1.4f,.016f);
 ADD("pine",41,0,0,-1.65f,-.1f,-1.65f,1.65f,5.95f,1.65f,.045f);
 ADD("flame",37,0,0,-.75f,-.4f,-.45f,.75f,1.05f,.45f,.018f);ADD("truck",38,0,0,-3.2f,-.05f,-1.45f,3.15f,3.2f,1.45f,.035f);
 ADD("rowboat",39,0,0,-2.85f,-.3f,-1.3f,2.85f,.85f,1.3f,.028f);ADD("fish",40,0,0,-1.0f,-.4f,-.22f,.66f,.4f,.22f,.012f);
 return n;}
