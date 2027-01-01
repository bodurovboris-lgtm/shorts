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
 X(CANVAS)X(CLOTH)X(CLOTH2)X(LEATHER)X(ROPE)X(TEX)X(SEA)X(FLAG)X(SAIL)X(FLAME)X(WAX)X(MARBLE)X(CURTAIN)X(PAPER)X(FUR)X(GEM)X(CLOUD)X(MOUNT)X(CONC)X(COPPER)X(REDGLASS)X(WBAND)X(FALL)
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
 case 6:{ /* swept back, wavy */
   d=smax(base,mn(q.z-.12f,-(q.y-1.74f)),.06f);
   for(int i=0;i<5;i++){float x=-.5f+i*.25f,hh=2.03f-.45f*x*x;d=smin(d,cap(q,V(x*.9f,hh-.1f,.5f),V(x,hh+.08f,.05f),.14f,.17f),.09f);d=smin(d,cap(q,V(x,hh+.08f,.05f),V(x*.9f,hh-.22f,-.55f),.17f,.12f),.09f);}
   d=smin(d,cap(a,V(.7,1.5,.2),V(.68,1.08,.3),.12f,.07f),.08f);d=smin(d,ell(q,V(0,1.1,-.5),V(.68,.55,.42)),.15f);
   d+=sinf(q.x*17+sinf(q.z*9)*2.5f)*.012f;}break;
 case 7:{/* buzz cut */
   d=ell(q,V(0,1.19f,-.03f),V(.79f,.895f,.79f));d=smax(d,mn(q.z-.12f,-(q.y-1.74f)),.05f);d=smax(d,1.0f-q.y,.08f);
   d+=sinf(q.x*61)*sinf(q.y*57)*sinf(q.z*59)*.006f;}break;
 case 8:{/* long straight, centre parting */
   float cut=mn(q.z-.24f,-(q.y-1.80f+.5f*mn(1,a.x*1.5f)));d=smax(ell(q,V(0,1.24f,-.08f),V(.86f,.90f,.86f)),cut,.06f);
   {v3 f=V(q.x,q.y,(q.z-.1f-clampf((1.1f-q.y)*.34f,0,.6f))*1.55f); /* one side falls in front of the shoulder */
    float fr=cap(f,V(-.62f,1.62f,0),V(-.84f,.8f,0),.22f,.33f);fr=smin(fr,cap(f,V(-.84f,.8f,0),V(-.86f,-.4f,0),.33f,.36f),.16f);
    fr=smin(fr,cap(f,V(-.86f,-.4f,0),V(-.7f,-1.75f,0),.36f,.12f),.18f);d=smin(d,fr*.68f,.14f);}
   {float bk=cap(q,V(.62f,1.6f,0),V(.84f,.7f,-.08f),.2f,.27f);bk=smin(bk,cap(q,V(.84f,.7f,-.08f),V(.86f,-1.1f,-.42f),.27f,.3f),.16f);d=smin(d,bk,.16f);}
   v3 bq=V(q.x,q.y,(q.z+.45f)*2.0f);d=smin(d,cap(bq,V(0,1.25f,0),V(0,-1.2f,-.1f),.92f,1.0f)*.55f,.18f);
   d=smax(d,-cap(q,V(0,2.15f,.55f),V(0,2.13f,-.3f),.022f,.022f),.03f);
   d+=sinf(q.x*47)*.0015f;}break;
 }
 U(h,d+strand(q,kind==8?.0012f:.0045f),M_HAIR);
}
/* ---------------- moustaches and beards ---------------- */
static void facial(v3 p,H*h,int kind){
 p.y+=.35f;v3 q=p,a=V(fabsf(q.x),q.y,q.z);
 if(kind==0){float st=cap(a,V(.0,.735,.93),V(.2,.69,.9),.058f,.066f);
  st=smin(st,cap(a,V(.2,.69,.9),V(.42,.695,.76),.066f,.04f),.03f);st=smin(st,cap(a,V(.42,.695,.76),V(.54,.79,.68),.04f,.022f),.02f);
  st=smin(st,cap(a,V(.54,.79,.68),V(.5,.87,.68),.022f,.014f),.01f);U(h,st+sinf((q.x*3+q.y)*42)*.002f,M_HAIR);}
 else if(kind==1){float st=cap(a,V(0,.74,.92),V(.26,.66,.86),.095f,.085f);st=smin(st,cap(a,V(.26,.66,.86),V(.4,.52,.76),.085f,.04f),.04f);
  U(h,st+sinf((q.x*5+q.y)*40)*.004f,M_HAIR);}
 else if(kind==3){ /* neat short beard and moustache */
  float st=cap(a,V(0,.72f,.92f),V(.28f,.66f,.84f),.062f,.045f);st=smin(st,cap(a,V(.28f,.66f,.84f),V(.44f,.55f,.72f),.045f,.018f),.02f);
  float b=cap(a,V(.66f,1.0f,.3f),V(.52f,.55f,.52f),.07f,.12f);b=smin(b,cap(a,V(.52f,.55f,.52f),V(.24f,.3f,.72f),.12f,.17f),.1f);b=smin(b,ell(q,V(0,.22f,.68f),V(.3f,.24f,.24f)),.14f);
  U(h,smin(b,st,.02f)+sinf((q.x*4+q.y)*45)*sinf(q.y*37)*.006f,M_HAIR);}
 else if(kind==4){ /* gauze respirator */
  float m=ell(q,V(0,.7f,.74f),V(.48f,.44f,.46f));m=mx(m,.64f-q.z);U(h,m,M_WHITE);
  U(h,cap(a,V(.34f,.74f,.82f),V(.76f,1.08f,.12f),.028f,.028f),M_IRON);U(h,cap(a,V(.3f,.46f,.82f),V(.74f,.9f,.1f),.028f,.028f),M_IRON);U(h,sph(q,V(0,.6f,1.19f),.11f),M_IRON);}
 else if(kind==5){ /* diving mask and mouthpiece */
  v3 e=V(a.x-.3f,q.y-1.17f,q.z-.9f);U(h,hypotf(hypotf(e.x,e.y*1.15f)-.29f,e.z)-.065f,M_IRON);
  U(h,box(q,V(0,1.17f,.93f),V(.06f,.05f,.04f),.02f),M_IRON);U(h,cap(a,V(.58f,1.17f,.84f),V(.8f,1.15f,.05f),.05f,.05f),M_IRON);
  U(h,cap(q,V(-.12f,.55f,.95f),V(.12f,.55f,.95f),.14f,.14f),M_IRON);U(h,cap(q,V(.14f,.55f,.95f),V(.75f,.3f,.4f),.075f,.075f),M_IRON);}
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
 }else if(kind==13){ /* kepi */
  v3 k=V(q.x,q.y-(q.z)*-.06f,q.z);U(h,cyl(k,V(0,1.98f,-.05f),.72f-clampf((q.y-1.9f)*.12f,0,.08f),.27f,.07f),M_HAT);
  U(h,mx(cyl(k,V(0,1.8f,-.05f),.745f,.07f,.02f),-1),M_BAND);U(h,cyl(k,V(0,1.8f,-.05f),.75f,.06f,.02f),M_BAND);
  U(h,mx(ell(q,V(0,1.71f,.56f),V(.6f,.055f,.42f)),.45f-q.z),M_IRON);U(h,sph(q,V(0,2.02f,.67f),.1f),M_GOLD);
 }else if(kind==14){ /* bowler */
  U(h,mx(ell(q,V(0,1.8f,-.06f),V(.8f,.68f,.82f)),1.78f-q.y),M_HAT);
  v3 tb=V(q.x,q.y-q.x*q.x*.09f,q.z);U(h,cyl(tb,V(0,1.77f,-.04f),1.02f,.04f,.035f),M_HAT);U(h,tor(tb,V(0,1.79f,-.04f),1.0f,.05f),M_HAT);
  U(h,tor(V(q.x,q.y,q.z),V(0,1.86f,-.06f),.79f,.05f),M_BAND);
 }else if(kind==15){ /* beret */
  float tl=(q.y-1.92f)+q.x*.22f;U(h,ell(V(q.x-.08f,tl+1.92f,q.z+.08f),V(0,1.94f,0),V(.98f,.24f,.96f)),M_HAT);
  U(h,tor(q,V(0,1.79f,-.04f),.7f,.075f),M_BAND);U(h,cap(q,V(.1f,2.12f,-.08f),V(.13f,2.3f,-.08f),.045f,.035f),M_HAT);
}else if(kind==16){ /* bicorne */
  float w=ell(q,V(0,2.0f,-.05f),V(1.28f,.6f,.36f));w=mx(w,1.82f-q.y-q.x*q.x*.04f);U(h,w,M_HAT);
  U(h,mx(ell(q,V(0,2.02f,-.05f),V(1.33f,.63f,.3f)),-ell(q,V(0,1.99f,-.05f),V(1.24f,.56f,.5f))),M_GOLD);
  U(h,ell(q,V(0,1.9f,-.02f),V(.72f,.34f,.66f)),M_HAT);U(h,sph(q,V(-.42f,2.22f,.3f),.14f),M_BAND);U(h,sph(q,V(-.42f,2.22f,.4f),.07f),M_WHITE);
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
 }else if(kind==6){ /* astrakhan fur cap */
  float d=ell(q,V(0,1.9,-.1),V(.89,.58,.89));d=mx(d,1.68f-q.y-q.z*.1f);d=smax(d,-cap(q,V(0,2.58,.8),V(0,2.58,-.9),.14f,.14f),.12f);
  d+=sinf(q.x*31+sinf(q.y*23)*2)*sinf(q.y*29+q.z*7)*sinf(q.z*27)*.018f;U(h,d,M_FUR);
 }else if(kind==7){ /* pharaoh's striped head cloth, cobra and false beard */
  float d=ell(q,V(0,1.55,-.08),V(.87,.68,.86));d=mx(d,-ell(q,V(0,.95,.72),V(.68,.7,.66)));d=mx(d,1.2f-q.y);
  float hw=.8f+clampf(1.7f-q.y,0,1.75f)*.3f;float fl=mx(mx(a.x-hw,fabsf(q.z+.3f)-.2f),mx(q.y-1.7f,-.1f-q.y))-.03f;d=smin(d,fl,.12f);
  d=smin(d,cap(a,V(.68,1.0,.2),V(.56,-.3,.66),.17f,.13f),.08f);
  U(h,d,sinf(q.y*30)>0?M_BAND:M_GOLD);
  U(h,smin(cap(a,V(0,1.72,.74),V(.42,1.66,.62),.055f,.055f),cap(a,V(.42,1.66,.62),V(.72,1.42,.3),.055f,.05f),.03f),M_GOLD);
  U(h,cap(q,V(0,1.75,.76),V(0,2.05,.82),.065f,.05f),M_GOLD);U(h,sph(q,V(0,2.1,.85),.085f),M_GOLD);
  U(h,cap(q,V(0,.27,.66),V(0,-.2,.8),.08f,.12f)+sinf(q.y*50)*.008f,sinf(q.y*50)>0?M_GOLD:M_BAND);
 }else if(kind==8){ /* emperor's flat crown with bead strings */
  U(h,cyl(q,V(0,1.93,-.04),.6f,.24f,.08f),M_IRON);U(h,tor(q,V(0,1.76,-.04),.66f,.06f),M_GOLD);
  U(h,box(q,V(0,2.27,0),V(.74,.055,1.06),.025f),M_IRON);U(h,box(V(fabsf(q.x),q.y,q.z),V(.74,2.27,0),V(.04,.075,1.08),.02f),M_GOLD);
  U(h,box(V(q.x,q.y,fabsf(q.z)),V(0,2.27,1.06),V(.76,.075,.04),.02f),M_GOLD);
  for(int i=-3;i<=3;i++){if(i==0)continue;float x=i*.215f;int n=fabsf((float)i)<2?3:6;
   for(int j=0;j<n;j++){float y=2.14f-j*.11f;int m=(i+j+9)%3==0?M_BAND:(i+j+9)%3==1?M_GOLD:M_SEA;U(h,sph(V(q.x,q.y,fabsf(q.z)),V(x,y,1.03f),.047f),m);}}
 }else if(kind==9){ /* straw hat */
  float r=hypotf(q.x,q.z+.05f);float top=2.55f-r*.66f;float d=mx(mx(q.y-top,(top-.11f)-q.y),r-1.3f)*.8f;d=smin(d,ell(q,V(0,2.0,-.05),V(.62,.4,.62)),.15f);
  d+=sinf(r*60)*.006f;U(h,d,M_ROPE);
 }else if(kind==10||kind==11){ /* turban; 11 = royal with jewel and plume */
  float w=ell(q,V(0,1.98f,-.08f),V(.9f,.46f,.92f));w=mx(w,(1.64f+q.z*.14f)-q.y);
  float an=atan2f(q.x,q.z);w+=sinf((q.y*2.2f+fabsf(an)*.55f)*15)*.017f;
  U(h,w*.85f,M_CLOTH);U(h,ell(q,V(0,2.3f,-.14f),V(.52f,.3f,.55f)),kind==11?M_CLOTH:M_CLOTH);
  if(kind==11){U(h,mx(ell(q,V(0,1.98f,-.08f),V(.94f,.5f,.96f)),fabsf(q.y-1.8f-q.z*.14f)-.085f),M_GOLD);
   U(h,sph(q,V(0,1.9f,.89f),.14f),M_GEM);U(h,tor(V(q.x,q.z-.89f,q.y-1.9f),V(0,0,0),.165f,.035f),M_GOLD);
   U(h,cap(q,V(0,2.04f,.86f),V(.05f,2.55f,.72f),.055f,.09f),M_WHITE);U(h,cap(q,V(.05f,2.55f,.72f),V(.02f,2.95f,.46f),.09f,.015f),M_WHITE);
   for(int i=-4;i<=4;i++){float x=i*.17f;U(h,sph(q,V(x,1.73f+.012f*i*i*.3f,sqrtf(mx(0,1-x*x/(.94f*.94f)))*.9f-.05f),.05f),M_WHITE);}}
 }else if(kind==12){ /* veil, tikka, earrings */
  float shell=ell(q,V(0,1.12f,-.1f),V(.93f,1.06f,.95f));
  float drape=cap(q,V(0,1.0f,-.45f),V(0,-.45f,-.62f),.72f,.95f);drape=mx(drape,q.z+.12f);
  float v=smin(shell,drape,.15f);v=mx(v,-ell(q,V(0,.86f,.62f),V(.77f,.98f,.82f)));v=mx(v,-ell(q,V(0,1.0f,-.05f),V(.82f,.95f,.82f)));
  U(h,v+sinf(atan2f(q.x,q.z)*26)*.008f,M_CLOTH);
  U(h,mx(v-.02f,fabsf(ell(q,V(0,.86f,.62f),V(.8f,1.01f,.85f)))-.045f),M_GOLD);
  U(h,mx(mx(ell(q,V(0,1.14f,0),V(.8f,.95f,.8f)),1.62f-q.y+fabsf(q.x)*.34f),.2f-q.z),M_HAIR);
  U(h,cap(q,V(0,2.06f,.35f),V(0,1.72f,.76f),.018f,.018f),M_GOLD);U(h,sph(q,V(0,1.66f,.8f),.07f),M_GEM);U(h,sph(q,V(0,1.56f,.79f),.045f),M_WHITE);
  v3 e=V(fabsf(q.x),q.y,q.z);U(h,sph(e,V(.78f,.72f,.12f),.065f),M_GOLD);U(h,cap(e,V(.78f,.72f,.12f),V(.8f,.5f,.14f),.018f,.018f),M_GOLD);U(h,sph(e,V(.8f,.44f,.14f),.085f),M_GEM);
 }else if(kind==17){ /* tall beaver hat with gold band, rosette and a big feather plume */
  float r=.66f+clampf((q.y-1.9f)*.07f,0,.07f);U(h,cyl(q,V(0,2.27f,-.05f),r,.47f,.1f),M_HAT);
  v3 tb=V(q.x,q.y-q.x*q.x*.08f,q.z);U(h,cyl(tb,V(0,1.82f,-.03f),.96f,.04f,.035f),M_HAT);U(h,tor(tb,V(0,1.82f,-.03f),.94f,.045f),M_HAT);
  U(h,cyl(q,V(0,1.99f,-.05f),r+.015f,.13f,.01f),M_GOLD);
  U(h,sph(q,V(-.3f,2.06f,.62f),.19f),M_BAND);U(h,sph(q,V(-.3f,2.06f,.78f),.085f),M_GOLD);
  float fz=sinf(q.x*47+q.y*31)*sinf(q.y*53-q.z*29)*.022f;
  v3 a0=V(-.42f,2.12f,.52f),a1=V(-.82f,2.92f,.34f),a2=V(-.6f,3.42f,-.05f),a3=V(-.14f,3.52f,-.34f);
  float f=cap(q,a0,a1,.06f,.2f);f=smin(f,cap(q,a1,a2,.2f,.19f),.06f);f=smin(f,cap(q,a2,a3,.19f,.03f),.06f);U(h,(f+fz)*.8f,M_WHITE);
  v3 b0=V(-.46f,2.12f,.42f),b1=V(-1.05f,2.68f,.12f),b2=V(-1.2f,3.05f,-.25f);
  float g=smin(cap(q,b0,b1,.05f,.15f),cap(q,b1,b2,.15f,.03f),.05f);U(h,(g+fz)*.8f,M_GEM);
  U(h,sph(q,V(-1.04f,2.74f,.22f),.09f),M_GOLD);
 }else if(kind==18){ /* rebel's lambskin kalpak */
  float f=1-clampf((q.y-1.8f)*.16f,0,.22f);v3 k=V(q.x,q.y-q.z*.07f,q.z);
  U(h,cyl(k,V(0,2.14f,-.05f),.8f*f,.5f,.24f)+sinf(q.x*31)*sinf(q.y*29)*sinf(q.z*33)*.018f,M_FUR);
  U(h,ell(q,V(0,1.98f,.74f),V(.11f,.14f,.05f)),M_GOLD);
 }else if(kind==19){ /* hard hat */
  U(h,mx(ell(q,V(0,1.72f,-.02f),V(.86f,.68f,.9f)),1.68f-q.y),M_HAT);U(h,cyl(q,V(0,1.7f,.04f),1.0f,.04f,.03f),M_HAT);
  U(h,cap(q,V(0,2.4f,-.55f),V(0,2.4f,.45f),.08f,.08f),M_HAT);U(h,box(q,V(0,1.98f,.78f),V(.16f,.1f,.08f),.04f),M_IRON);
 }else if(kind==20){ /* fez with tassel */
  U(h,cyl(q,V(0,2.14f,-.06f),.62f-clampf((q.y-1.9f)*.14f,0,.1f),.42f,.1f),M_BAND);
  U(h,cap(q,V(0,2.58f,-.06f),V(.5f,2.3f,-.3f),.025f,.025f),M_IRON);U(h,cap(q,V(.5f,2.3f,-.3f),V(.58f,1.95f,-.34f),.05f,.1f),M_IRON);
 }else if(kind==21){ /* firefighter's steel helmet with a comb */
  U(h,mx(ell(q,V(0,1.74f,-.02f),V(.88f,.74f,.9f)),1.66f-q.y),M_HAT);U(h,mx(ell(q,V(0,1.68f,-.02f),V(1.0f,.12f,1.02f)),-q.y+1.64f),M_HAT);
  U(h,mx(ell(q,V(0,1.82f,-.02f),V(.09f,.8f,.95f)),1.8f-q.y),M_GOLD);U(h,sph(q,V(0,1.95f,.86f),.1f),M_BAND);
 }else if(kind==22){ /* soft white cap worn in the control room */
  U(h,mx(ell(q,V(0,1.86f,-.04f),V(.8f,.62f,.82f)),1.72f-q.y),M_WHITE);U(h,mx(fabsf(len(sub(q,V(0,1.72f,-.04f)))-.8f)-.03f,fabsf(q.y-1.78f)-.08f),M_WHITE);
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
 if(kind==13){ /* hoodie with hood, pocket, strings and a small heart */
  float b=smin(t-.07f,ell(p,V(0,-2.1f,.02f),V(1.1f,.85f,.76f)),.3f);b=smax(b,-2.66f-p.y,.06f);
  U(h,b,M_COAT);
  U(h,smin(tor(V(p.x,p.y-.0f+p.z*.35f,p.z),V(0,.02f,-.1f),.46f,.14f),ell(p,V(0,-.28f,-.72f),V(.72f,.55f,.36f)),.2f),M_COAT);
  {static const float PK[]={-.42f,-1.65f,.42f,-1.65f,.68f,-2.4f,-.68f,-2.4f};float pk=mx(mx(b-.035f,poly(p.x,p.y,PK,4)),front);U(h,pk,M_CUFF);}
  U(h,mx(b-.035f,fabsf(p.y+2.55f)-.12f),M_CUFF);
  U(h,cap(a,V(.15f,-.06f,.46f),V(.19f,-.55f,.72f),.028f,.028f),M_IRON);U(h,cap(a,V(.19f,-.55f,.72f),V(.2f,-1.12f,.73f),.028f,.028f),M_IRON);
  U(h,sph(a,V(.2f,-1.16f,.73f),.05f),M_STONE);
  {float x=p.x-.56f,y=p.y+.82f;float hd=mn(hypotf(x-.085f,y-.05f)-.11f,hypotf(x+.085f,y-.05f)-.11f);
   static const float TR[]={-.185f,.02f,.185f,.02f,0,-.21f};hd=mn(hd,poly(x,y,TR,3));U(h,mx(mx(b-.05f,hd),front),M_BAND);}
  return;}
 if(kind==14){ /* black top, round neck */
  float w=ell(p,V(0,-.9f,-.05f),V(1.02f,.88f,.6f));w=smin(w,ell(p,V(0,-1.8f,-.05f),V(.9f,1.0f,.56f)),.3f);w=smin(w,cap(a,V(0,-.3f,-.08f),V(.96f,-.6f,-.08f),.27f,.27f),.3f);w=smin(w,ell(p,V(0,-2.3f,-.05f),V(.98f,.7f,.66f)),.3f);w=smax(w,-2.62f-p.y,.06f);
  float neckline=hypotf(p.x,(p.y-.04f)*1.25f)-.42f;
  U(h,w,M_COAT);U(h,mx(mx(w-.012f,neckline),front),M_SKIN);
  U(h,mx(mx(w-.028f,fabsf(neckline)-.035f),front),M_CUFF);
  return;}
 if(kind==10){ /* white work smock */
  U(h,t-.02f,M_WHITE);U(h,mx(mx(fabsf(p.x)-.028f,t-.035f),front),M_STONE);
  for(int i=0;i<5;i++)U(h,sph(p,V(.1f,-.55f-i*.42f,.64f-.004f*i*i),.055f),M_STONE);
  U(h,collar,M_WHITE);U(h,mx(mx(t-.06f,fabsf(p.y+2.3f)-.09f),-9),M_STONE);
  U(h,mx(mx(mx(fabsf(a.x-.55f)-.27f,fabsf(p.y+1.85f)-.025f),t-.04f),front),M_STONE);return;}
 if(kind==11){ /* police tunic */
  U(h,t,M_COAT);for(int i=0;i<5;i++){U(h,sph(a,V(.24f,-.55f-i*.38f,.63f-.004f*i*i),.062f),M_GOLD);}
  U(h,mx(t-.05f,fabsf(p.y+2.35f)-.13f),M_BOOT);U(h,box(p,V(0,-2.35f,.66f),V(.17f,.15f,.05f),.02f),M_GOLD);
  U(h,mx(collar-.02f,-9),M_CUFF);U(h,mx(mx(t-.05f,fabsf(p.y+.2f)-.07f),front),M_GOLD);
  U(h,ell(a,V(1.12f,-.4f,-.06f),V(.3f,.09f,.27f)),M_BAND);U(h,sph(p,V(-.55f,-.85f,.6f),.1f),M_GOLD);return;}
 if(kind==12){ /* striped sailor jersey */
  int m=fmodf(-p.y+.11f,.3f)<.14f?M_COAT:M_WHITE;U(h,t,m);U(h,collar,M_COAT);return;}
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
 }else if(kind==5){ /* modern dark suit, white shirt, red tie */
  int m=M_COAT;float vw=.04f+clampf((p.y+1.3f)*.3f,0,.36f);if(p.z>.15f&&a.x<vw&&p.y>-1.35f)m=M_WHITE;
  U(h,t,m);U(h,mx(mx(t-.07f,poly(a.x,p.y,LP,8)),front)-.006f,M_LAPEL);U(h,collar,M_WHITE);
  static const float TIE[]={-.07f,-.18f,.07f,-.18f,.13f,-1.05f,0,-1.25f,-.13f,-1.05f};
  U(h,mx(mx(t-.05f,poly(p.x,p.y,TIE,5)),front)-.01f,M_BAND);U(h,ell(p,V(0,-.13,.55),V(.11,.09,.12)),M_BAND);
  for(int i=0;i<3;i++)U(h,sph(p,V(.02,-1.55f-.36f*i,.6f-.02f*i),.055f),M_IRON);
  U(h,box(p,V(.66,-.93,.55),V(.17,.035,.06),.02f),M_WHITE);
 }else if(kind==7){U(h,t,M_SKIN); /* bare chest */
 }else if(kind==6){ /* Egypt: bare chest and broad collar */
  U(h,t,M_SKIN);float r=hypotf(p.x,(p.y-.08f)*1.3f);
  if(r>.3f&&r<1.12f){int b=(int)((r-.3f)*7.3f);int m=b%3==0?M_GOLD:b%3==1?M_SEA:M_BAND;U(h,mx(mx(t-.05f-.012f*(b%2),r-1.1f),.33f-r),m);}
 }else if(kind==8){ /* wrapped robe with broad collar and sash */
  int m=M_COAT;float d1=p.x-(-p.y*.55f-.3f);if(p.z>.1f&&fabsf(d1)<.11f&&p.y>-1.7f)m=M_BAND;
  float d2=-p.x-(-p.y*.55f-.3f);if(p.z>.1f&&fabsf(d2)<.11f&&p.y>-.75f)m=M_BAND;if(p.z>.2f&&p.y>-.55f&&a.x<.3f+p.y*.55f)m=M_WHITE;
  U(h,t,m);U(h,mx(t-.05f,fabsf(p.y+2.05f)-.2f),M_GOLD);U(h,mx(t-.065f,fabsf(p.y+2.05f)-.07f),M_BAND);
  if(p.z>.2f)U(h,mx(mx(t-.04f,hypotf(p.x+.45f,p.y+1.15f)-.24f),front),M_GOLD);
 }else if(kind==9){ /* jama with pearl strands and jewelled sash */
  int m=M_COAT;float d1=p.x-(-p.y*.55f-.3f);if(p.z>.1f&&fabsf(d1)<.09f&&p.y>-1.7f)m=M_GOLD;
  if(p.z>.2f&&p.y>-.55f&&a.x<.3f+p.y*.55f)m=M_WHITE;
  if(m==M_COAT&&sinf(p.x*19)*sinf(p.y*19+p.x*3)>.72f)m=M_GOLD;
  U(h,t,m);U(h,mx(t-.05f,fabsf(p.y+2.05f)-.2f),M_BAND);U(h,mx(t-.065f,fabsf(fabsf(p.y+2.05f)-.19f)-.035f),M_GOLD);
  if(p.z>.15f){
   for(int k=0;k<3;k++){float w_=.34f+.14f*k,dp=.62f+.36f*k;for(int i=-9;i<=9;i++){float u=i/9.f;float x=u*w_,y=-.12f-dp*(1-u*u);
      float zz=.34f+.2f*(1-u*u)+.05f*k;U(h,sph(p,V(x,y,zz),.05f),k==1&&(i%3)==0?M_GEM:M_WHITE);}}
   U(h,sph(p,V(0,-1.32f,.66f),.11f),M_GEM);}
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
 if(kind==3){U(h,cap(p,V(0,0,0),V(0,-.82f,0),.25f,.2f),M_COAT);U(h,cyl(p,V(0,-.83f,0),.19f,.11f,.04f),M_CUFF);U(h,cap(p,V(0,-.9f,0),V(0,-1.02f,0),.13f,.12f),M_SKIN);return;}
 if(kind==4){U(h,cap(p,V(0,0,0),V(0,-.14f,0),.25f,.215f),M_COAT);U(h,cap(p,V(0,-.14f,0),V(0,-1.02f,0),.185f,.115f),M_SKIN);return;}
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
/* a huge stepped neoclassical palace, base at y=0, front toward +z */
static void winrow(v3 p,H*h,float xc,float hw,float y0,int rows,float rh,float f){
 float lx=p.x-xc;if(fabsf(p.z-f)>.4f||fabsf(lx)>hw+.1f||p.y<y0-rh||p.y>y0+rows*rh)return;
 float n=floorf((hw-.12f)/.46f);float k=clampf(floorf(lx/.46f+.5f),-n,n);float j=clampf(floorf((p.y-y0)/rh+.5f),0,rows-1);
 v3 q=V(lx-k*.46f,p.y-y0-j*rh,p.z-f);h->d=mx(h->d,-box(q,V(0,0,0),V(.13,.27,.09),.01f));
 U(h,box(q,V(0,0,-.085),V(.14,.28,.02),.005f),M_WINDOW);}
static void palace(v3 p,H*h){
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,.25,-.7),V(8.8,.25,2.0),.05f),M_MARBLE);
 U(h,box(p,V(0,1.75,-.9),V(8.0,1.3,1.6),.03f),M_STONE);
 U(h,box(a,V(7.45,2.1,-.55),V(.95,1.65,1.5),.03f),M_STONE);
 U(h,box(p,V(0,3.7,-1.0),V(6.1,.75,1.4),.03f),M_STONE);
 U(h,box(p,V(0,5.0,-1.1),V(4.4,.65,1.2),.03f),M_STONE);
 U(h,box(p,V(0,6.05,-1.15),V(2.7,.5,.95),.03f),M_STONE);
 U(h,box(p,V(0,2.55,-.25),V(2.45,2.1,1.4),.03f),M_STONE);
 winrow(p,h,4.5f,2.0f,1.05f,2,.85f,.7f);winrow(p,h,-4.5f,2.0f,1.05f,2,.85f,.7f);
 winrow(p,h,7.45f,.95f,1.05f,3,.95f,.95f);winrow(p,h,-7.45f,.95f,1.05f,3,.95f,.95f);
 winrow(p,h,4.25f,1.8f,3.7f,1,.8f,.4f);winrow(p,h,-4.25f,1.8f,3.7f,1,.8f,.4f);
 winrow(p,h,0,4.4f,5.0f,1,.8f,.1f);winrow(p,h,0,2.7f,6.03f,1,.8f,-.2f);
 winrow(p,h,0,2.35f,1.25f,2,1.05f,1.15f);winrow(p,h,0,2.35f,4.05f,1,.8f,1.15f);
 /* cornices */
 U(h,box(p,V(0,3.08,-.88),V(8.15,.09,1.72),.03f),M_MARBLE);U(h,box(a,V(7.45,3.8,-.52),V(1.08,.11,1.62),.03f),M_MARBLE);
 U(h,box(p,V(0,4.48,-.98),V(6.25,.09,1.52),.03f),M_MARBLE);U(h,box(p,V(0,5.68,-1.08),V(4.55,.09,1.32),.03f),M_MARBLE);
 U(h,box(p,V(0,6.58,-1.15),V(2.85,.1,1.05),.03f),M_MARBLE);U(h,box(p,V(0,6.8,-1.15),V(1.6,.14,.7),.03f),M_STONE);
 /* portico */
 U(h,box(p,V(0,.72,1.45),V(2.55,.22,.4),.03f),M_MARBLE);
 float k=clampf(floorf(p.x/.66f+.5f),-3,3);v3 c=V(p.x-k*.66f,p.y,p.z-1.55f);
 U(h,mx(hypotf(c.x,c.z)-.13f,mx(.9f-p.y,p.y-3.35f)),M_MARBLE);
 U(h,box(c,V(0,3.36,0),V(.19,.07,.19),.02f),M_MARBLE);
 U(h,box(p,V(0,3.58,1.42),V(2.55,.17,.36),.03f),M_MARBLE);U(h,box(p,V(0,4.68,1.0),V(2.6,.1,.24),.03f),M_MARBLE);
 U(h,box(p,V(0,.95,1.15),V(.5,.55,.08),.02f),M_WOOD2);
}
static void bulb(v3 p,H*h){U(h,smin(sph(p,V(0,.15,0),.55f),cap(p,V(0,-.1,0),V(0,-.55,0),.34f,.24f),.2f),M_LAMP);
 U(h,cyl(p,V(0,-.75,0),.25f,.2f,.04f),M_IRON);for(int i=0;i<3;i++)U(h,tor(p,V(0,-.63f-.12f*i,0),.25f,.035f),M_STONE);U(h,sph(p,V(0,-.98,0),.12f),M_IRON);}
static void ball(v3 p,H*h){U(h,sph(p,V(0,0,0),1.f),M_IRON);U(h,tor(V(p.x,p.z,p.y-1.0f),V(0,0,0),.2f,.07f),M_IRON);}
static void chandelier(v3 p,H*h){
 static const float R[3][2]={{.95f,.75f},{-.15f,1.75f},{-1.05f,1.05f}};
 for(int i=0;i<3;i++){U(h,tor(p,V(0,R[i][0],0),R[i][1],.085f),M_GOLD);U(h,tor(p,V(0,R[i][0]-.2f,0),R[i][1]*.96f,.035f),M_GOLD);}
 U(h,cap(p,V(0,1.5,0),V(0,2.5,0),.07f,.07f),M_GOLD);U(h,sph(p,V(0,1.55,0),.22f),M_GOLD);U(h,cap(p,V(0,-1.05,0),V(0,-1.6,0),.06f,.06f),M_GOLD);U(h,sph(p,V(0,-1.75,0),.26f),M_WHITE);
 float an=atan2f(p.x,p.z),rad=hypotf(p.x,p.z);
 {float st=6.2831853f/8;float a=an-floorf(an/st+.5f)*st;v3 q=V(sinf(a)*rad,p.y,cosf(a)*rad);
  U(h,cap(q,V(0,1.55,0),V(0,.95,.75),.04f,.04f),M_GOLD);U(h,cap(q,V(0,.95,.75),V(0,-.15,1.75),.035f,.035f),M_GOLD);U(h,cap(q,V(0,-.15,1.75),V(0,-1.05,1.05),.035f,.035f),M_GOLD);U(h,cap(q,V(0,-1.05,1.05),V(0,-1.6,0),.035f,.035f),M_GOLD);}
 {float st=6.2831853f/16;float a=an-floorf(an/st+.5f)*st;v3 q=V(sinf(a)*rad,p.y,cosf(a)*rad);
  U(h,cap(q,V(0,-.3,1.72),V(0,-.62,1.72),.02f,.08f),M_WHITE);U(h,cap(q,V(0,-1.2,1.02),V(0,-1.45,1.02),.02f,.065f),M_WHITE);
  U(h,cap(q,V(0,-.05,1.77),V(0,.17,1.77),.035f,.035f),M_WAX);U(h,ell(q,V(0,.28,1.77),V(.06,.11,.06)),M_LAMP);U(h,ell(q,V(0,1.14,.76),V(.055,.1,.055)),M_LAMP);}
}

/* ---------------- the Moon story (1835) ---------------- */
static void moonballm(v3 p,H*h){float d=sph(p,V(0,0,0),2.f);
 static const float C[][4]={{.3,.5,.81,.5},{-.62,.1,.78,.36},{.55,-.42,.72,.3},{-.25,-.66,.71,.42},{-.5,.68,.53,.26},{.86,.22,.46,.34},{.05,-.1,.99,.2},{.2,.93,.3,.3},{-.93,-.28,.24,.4},{.45,.1,.89,.13},{-.3,.3,.9,.11},{.1,-.88,.46,.22},{.75,.62,.2,.3},{-.8,.45,-.4,.45},{.4,-.3,-.86,.6}};
 for(int i=0;i<15;i++){v3 n=nrm(V(C[i][0],C[i][1],C[i][2]));float r=C[i][3];d=smax(d,-sph(p,mul(n,2.f+r*.72f),r),.05f);
  v3 q=sub(p,mul(n,1.985f));float al=dot(q,n);float rr=len(sub(q,mul(n,al)));d=smin(d,hypotf(rr-r*.72f,al)-r*.075f,.07f);}
 d+=sinf(p.x*7)*sinf(p.y*8+p.z)*sinf(p.z*9)*.018f;U(h,d,M_ROCK);}
static void batwingm(v3 p,H*h){ /* a right wing: shoulder at the origin, tip toward +x */
 static const float W[]={0,.12f,1.0f,.95f,1.75f,1.3f,3.1f,.95f,2.62f,-.3f,1.72f,-.92f,.82f,-1.12f,0,-.8f};
 float d=poly(p.x,p.y,W,8);
 d=mx(d,-(hypotf(p.x-3.34f,p.y-.2f)-.62f));d=mx(d,-(hypotf(p.x-2.42f,p.y+1.12f)-.55f));d=mx(d,-(hypotf(p.x-1.3f,p.y+1.5f)-.56f));d=mx(d,-(hypotf(p.x-.38f,p.y+1.42f)-.5f));
 float bend=p.z+.07f*p.x*p.x*.25f;U(h,mx(d,fabsf(bend)-.022f),M_LEATHER);
 v3 q=V(p.x,p.y,bend);
 U(h,cap(q,V(0,.08f,0),V(1.0f,.93f,0),.12f,.085f),M_HAIR);U(h,cap(q,V(1.0f,.93f,0),V(1.75f,1.28f,0),.085f,.07f),M_HAIR);
 U(h,cap(q,V(1.75f,1.28f,0),V(3.08f,.95f,0),.06f,.022f),M_HAIR);U(h,cap(q,V(1.75f,1.28f,0),V(2.6f,-.28f,0),.05f,.02f),M_HAIR);
 U(h,cap(q,V(1.75f,1.28f,0),V(1.72f,-.9f,0),.048f,.018f),M_HAIR);U(h,cap(q,V(1.0f,.93f,0),V(.82f,-1.08f,0),.042f,.018f),M_HAIR);}
static void eyes2(v3 p,H*h,float x,float y,float z,float r){v3 a=V(fabsf(p.x),p.y,p.z);U(h,sph(a,V(x,y,z),r),M_WHITE);U(h,sph(a,V(x-.01f,y,z+r*.72f),r*.56f),M_IRON);U(h,sph(a,V(x+.01f,y+r*.3f,z+r*1.2f),r*.16f),M_WHITE);}
static void beaverm(v3 p,H*h){ /* a beaver standing on two legs, faces +z, about 3.4 high */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float b=ell(p,V(0,1.2f,0),V(.82f,1.12f,.72f));b=smin(b,ell(p,V(0,2.72f,.12f),V(.68f,.6f,.6f)),.28f);b=smin(b,sph(a,V(.34f,2.5f,.5f),.27f),.12f);
 b=smin(b,sph(a,V(.52f,3.28f,0),.17f),.06f);b=smin(b,cap(a,V(.66f,1.86f,.1f),V(.82f,1.3f,.4f),.24f,.18f),.1f);b=smin(b,cap(a,V(.82f,1.3f,.4f),V(.3f,1.22f,.92f),.18f,.13f),.06f);
 b+=sinf(p.x*26+sinf(p.y*9)*2)*sinf(p.y*23)*sinf(p.z*29)*.012f;
 float belly=ell(p,V(0,1.15f,.55f),V(.56f,.85f,.42f));
 U(h,b,(belly<.0f&&p.z>.45f&&fabsf(p.x)<.52f&&p.y<1.95f)?M_CLOTH2:M_LEATHER);
 U(h,sph(a,V(.54f,3.28f,.11f),.09f),M_CLOTH2);
 U(h,smin(sph(a,V(.17f,2.54f,.68f),.22f),ell(p,V(0,2.4f,.62f),V(.3f,.16f,.26f)),.06f),M_CLOTH2);
 U(h,ell(p,V(0,2.73f,.91f),V(.17f,.11f,.11f)),M_IRON);
 U(h,box(a,V(.072f,2.27f,.82f),V(.062f,.14f,.035f),.022f),M_TEETH);
 eyes2(p,h,.25f,2.95f,.6f,.12f);
 U(h,ell(a,V(.45f,.14f,.34f),V(.3f,.15f,.5f)),M_BOOT);
 {v3 t=V(p.x,p.y-.16f-mx(0,-p.z-1.2f)*.18f,p.z);float tl=ell(t,V(0,0,-1.25f),V(.58f,.13f,.95f));
  float cx=fabsf(fmodf((p.x+p.z)+10.f,.24f)-.12f),cz=fabsf(fmodf((p.x-p.z)+10.f,.24f)-.12f);tl+=(cx<.02f||cz<.02f)?.012f:0;U(h,tl*.8f,M_WOOD2);}}
static void ugoatm(v3 p,H*h){ /* goat with a single horn, faces +x */
 v3 a=V(p.x,p.y,fabsf(p.z));
 float b=ell(p,V(0,1.55f,0),V(1.08f,.62f,.52f));b=smin(b,cap(p,V(.7f,1.75f,0),V(1.22f,2.45f,0),.34f,.24f),.18f);b=smin(b,ell(p,V(1.42f,2.6f,0),V(.42f,.36f,.33f)),.1f);
 b=smin(b,cap(p,V(1.55f,2.5f,0),V(2.0f,2.28f,0),.22f,.15f),.08f);
 b=smin(b,cap(a,V(.68f,1.4f,.3f),V(.74f,.14f,.33f),.19f,.09f),.1f);b=smin(b,cap(a,V(-.66f,1.45f,.3f),V(-.82f,.14f,.33f),.23f,.09f),.1f);
 b=smin(b,cap(p,V(-1.0f,1.8f,0),V(-1.36f,2.2f,0),.14f,.06f),.06f);
 b=smin(b,cap(a,V(1.28f,2.85f,.24f),V(1.05f,2.96f,.56f),.11f,.03f),.04f);
 b+=sinf(p.x*21+sinf(p.y*11)*2)*sinf(p.y*27)*sinf(p.z*25)*.012f;U(h,b,M_COAT);
 U(h,cap(p,V(1.52f,2.86f,0),V(1.95f,3.86f,0),.12f,.012f)+sinf((p.y*2-p.x)*24)*.008f,M_GOLD);
 U(h,cap(p,V(1.78f,2.14f,0),V(1.74f,1.68f,0),.1f,.015f),M_WHITE);
 U(h,sph(p,V(2.08f,2.3f,0),.115f),M_CLOTH2);
 {v3 e=V(p.x,p.y,fabsf(p.z));U(h,sph(e,V(1.66f,2.7f,.27f),.11f),M_WHITE);U(h,sph(e,V(1.7f,2.7f,.355f),.062f),M_IRON);}
 U(h,cap(a,V(.74f,.2f,.33f),V(.76f,.06f,.34f),.11f,.14f),M_IRON);U(h,cap(a,V(-.82f,.2f,.33f),V(-.8f,.06f,.34f),.11f,.14f),M_IRON);}
static void bisonm(v3 p,H*h){ /* bison, faces +x */
 v3 a=V(p.x,p.y,fabsf(p.z));
 float b=ell(p,V(-.3f,1.45f,0),V(1.25f,.72f,.62f));float hump=ell(p,V(.45f,1.95f,0),V(.85f,.85f,.66f));
 b=smin(b,cap(a,V(.6f,1.2f,.34f),V(.66f,.14f,.36f),.24f,.12f),.1f);b=smin(b,cap(a,V(-1.05f,1.25f,.34f),V(-1.18f,.14f,.36f),.22f,.11f),.1f);
 b=smin(b,cap(p,V(-1.5f,1.6f,0),V(-1.85f,.85f,0),.07f,.05f),.04f);
 U(h,b,M_LEATHER);
 float sh=smin(hump,ell(p,V(1.45f,1.35f,0),V(.55f,.62f,.45f)),.25f);sh=smin(sh,cap(p,V(1.62f,1.05f,0),V(1.5f,.55f,0),.2f,.05f),.1f);
 sh+=sinf(p.x*19+sinf(p.y*13)*2)*sinf(p.y*21)*sinf(p.z*23)*.04f;U(h,sh*.85f,M_HAIR);
 U(h,ell(p,V(1.93f,1.18f,0),V(.26f,.3f,.27f)),M_LEATHER);
 U(h,cap(a,V(1.6f,1.82f,.34f),V(1.66f,1.9f,.66f),.1f,.07f),M_WAX);U(h,cap(a,V(1.66f,1.9f,.66f),V(1.74f,2.24f,.62f),.07f,.012f),M_WAX);
 U(h,sph(a,V(1.93f,1.45f,.33f),.09f),M_WHITE);U(h,sph(a,V(1.96f,1.45f,.4f),.052f),M_IRON);U(h,sph(a,V(2.16f,1.12f,.12f),.055f),M_IRON);
 U(h,cap(a,V(.66f,.2f,.36f),V(.68f,.06f,.37f),.13f,.16f),M_IRON);U(h,cap(a,V(-1.18f,.2f,.36f),V(-1.16f,.06f,.37f),.12f,.15f),M_IRON);}
static void crystalm(v3 p,H*h){ /* hexagonal crystal, base y 0, tip y 3 */
 float x=fabsf(p.x),z=fabsf(p.z);float hx=mx(x*.866f+z*.5f,z)-(.42f-p.y*.03f);
 float tip=(p.y-3.f)*.55f+mx(x*.866f+z*.5f,z)*.84f;U(h,mx(mx(hx,tip),-p.y),M_GEM);}
static void lensm(v3 p,H*h){ /* a glass lens in the xy plane, radius 1 */
 U(h,ell(p,V(0,0,0),V(.98f,.98f,.13f)),M_GLASS);U(h,tor(V(p.x,p.z,p.y),V(0,0,0),1.0f,.085f),M_GOLD);
 {float an=atan2f(p.y,p.x);float k=floorf(an/.5236f+.5f)*.5236f;U(h,sph(p,V(cosf(k)*1.0f,sinf(k)*1.0f,.08f),.04f),M_WOOD2);}}
static void scopem(v3 p,H*h){ /* great telescope tube along z, -2.6 back .. 2.6 front */
 float r=hypotf(p.x,p.y);float k=clampf((p.z+2.6f)/5.2f,0,1);float R=.42f+.3f*k;
 float d=mx(r-R,fabsf(p.z)-2.6f);d=mx(d,-mx(r-R+.09f,1.9f-p.z));U(h,d*.95f,M_HAT);
 static const float Z[]={-2.55f,-1.3f,0,1.25f,2.55f};
 for(int i=0;i<5;i++){float Rr=.42f+.3f*(Z[i]+2.6f)/5.2f;U(h,tor(V(p.x,p.z,p.y),V(0,Z[i],0),Rr,.07f),M_GOLD);}
 U(h,mx(r-.56f,fabsf(p.z-2.2f)-.04f),M_GLASS);
 U(h,cyl(V(p.x,p.z,p.y),V(0,-2.85f,0),.17f,.28f,.04f),M_GOLD);
 U(h,cap(p,V(.0f,.55f,-1.5f),V(0,.95f,-1.5f),.04f,.04f),M_GOLD);U(h,cap(p,V(0,.95f,-2.0f),V(0,.95f,-.7f),.11f,.14f),M_GOLD);
 U(h,sph(V(fabsf(p.x),p.y,p.z),V(.62f,0,.1f),.16f),M_GOLD);}
static void furtorsom(v3 p,H*h){ /* a soft fur coat for the moon people, body coords like a torso */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float t=ell(p,V(0,-.95f,-.05f),V(1.14f,.92f,.68f));t=smin(t,ell(p,V(0,-2.0f,-.05f),V(.94f,1.12f,.64f)),.35f);t=smin(t,cap(a,V(0,-.32f,-.08f),V(1.0f,-.56f,-.08f),.3f,.3f),.3f);
 t=smin(t,ell(p,V(0,-.24f,0),V(.55f,.34f,.5f)),.2f);
 float tuft=sinf(p.x*19+sinf(p.y*9)*2)*sinf(p.y*16+sinf(p.x*7))*sinf(p.z*21+p.y*5);
 float d=t+tuft*.05f;
 float belly=ell(p,V(0,-1.55f,.55f),V(.6f,.95f,.42f));
 U(h,d*.8f,(belly<0&&p.z>.3f)?M_CLOTH2:M_LEATHER);
 for(int i=-2;i<=2;i++){float x=i*.2f;U(h,cap(p,V(x,-.3f,.46f),V(x*1.3f,-.62f+fabsf((float)i)*.08f,.66f),.1f,.012f),M_LEATHER);}
}
typedef struct{char name[32];int fn,a,b;float lo[3],hi[3],vs;}Part;
/* ---------------- Egypt ---------------- */
static void course(v3 p,H*h,int n){ /* unit slab of blocks: half width 1, y 0..1 */
 float d=box(p,V(0,.5f,0),V(1,.5f,1),.035f);float ax=fabsf(p.x),az=fabsf(p.z);int xf=ax>az;float t=((xf?p.z:p.x)+1)*n*.5f;
 int idx=(int)floorf(t)+n*(xf?(p.x>0?1:2):(p.z>0?3:4));float dt=fabsf(t-floorf(t+.5f))*2.f/n;
 d=mx(d,-mx(dt-.1f/n,.965f-mx(ax,az)));
 float r=sinf(idx*91.7f)*437.5f;r-=floorf(r);U(h,d,r<.45f?M_STONE:r<.75f?M_SAND:M_ROCK);}
static void pyramid(v3 p,H*h){ /* smooth casing: half base 1, height 1.27 */
 const float ph=1.27f,k=.6186f;float d=mx((mx(fabsf(p.x),fabsf(p.z))*ph+p.y-ph)*k,-p.y);U(h,d,p.y>1.16f?M_GOLD:M_MARBLE);}
static void sphinx(v3 p,H*h){ /* faces +z, about 7 long and 3.7 high */
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,.08,0),V(1.55,.12,3.9),.04f),M_STONE);
 float b=ell(p,V(0,1.05,-.9),V(1.0,.98,2.2));b=smin(b,ell(a,V(.72,.85,-2.35),V(.6,.85,.95)),.25f);b=smin(b,ell(p,V(0,1.4,.55),V(.95,1.2,.85)),.4f);
 b=smin(b,cap(a,V(.6,.45,.6),V(.6,.4,3.0),.36f,.3f),.2f);b=smin(b,box(a,V(.6,.36,3.05),V(.34,.22,.45),.16f),.1f);
 b=smax(b,-box(a,V(.6,.36,3.5),V(.02,.3,.3),.01f),.02f);b=smax(b,-box(a,V(.78,.36,3.5),V(.018,.3,.25),.01f),.02f);
 b=smin(b,cap(a,V(.95,.55,-2.0),V(1.05,.3,-1.0),.3f,.24f),.1f);
 b+=sinf(p.y*14+sinf(p.z*3)*.6f)*.014f;U(h,b,M_SAND);
 U(h,cap(p,V(0,2.0,.75),V(0,2.75,.95),.48f,.42f),M_SAND);
 /* head cloth */
 float hw=.62f+clampf(3.45f-p.y,0,1.4f)*.46f;float nm=mx(mx(a.x-hw,fabsf(p.z-.72f)-.3f),mx(p.y-3.5f,2.05f-p.y));
 nm=smin(nm,ell(p,V(0,3.38,.92),V(.68,.5,.56)),.15f);nm=mx(nm,-ell(p,V(0,2.95,1.5),V(.53,.64,.52)));
 nm=smin(nm,cap(a,V(.66,2.65,1.0),V(.5,1.85,1.22),.19f,.15f),.08f);
 U(h,nm,sinf(p.y*27)>0?M_SAND:M_STONE);
 float f=ell(p,V(0,2.98,1.08),V(.52,.66,.46));f=smax(f,-ell(a,V(.21,3.07,1.54),V(.15,.085,.12)),.05f);
 f=smin(f,cap(a,V(.04,3.24,1.5),V(.36,3.19,1.4),.055f,.035f),.05f);f=smin(f,ell(a,V(.2,3.07,1.43),V(.1,.05,.06)),.01f);
 f=smin(f,ell(p,V(0,2.9,1.52),V(.11,.1,.09)),.05f); /* broken nose */
 f=smax(f,-cap(a,V(0,2.68,1.54),V(.2,2.7,1.46),.022f,.015f),.02f);f=smin(f,cap(a,V(0,2.74,1.5),V(.17,2.72,1.45),.028f,.015f),.02f);
 U(h,f,M_SAND);U(h,ell(a,V(.56,3.0,.98),V(.09,.2,.13)),M_SAND);
}
static void statue(v3 p,H*h){ /* seated ivory figure without its head, about 2.5 high */
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,.08,.15),V(.78,.1,1.0),.03f),M_WAX);U(h,box(p,V(0,.75,-.32),V(.66,.62,.5),.04f),M_WAX);
 U(h,box(p,V(0,1.55,-.76),V(.5,.55,.1),.06f),M_WAX);
 U(h,smin(cap(a,V(.24,1.5,-.25),V(.27,1.55,.55),.23f,.2f),cap(a,V(.27,1.5,.6),V(.27,.3,.72),.18f,.13f),.08f),M_WAX);
 U(h,ell(a,V(.28,.24,.86),V(.15,.11,.3)),M_WAX);U(h,box(p,V(0,1.5,.05),V(.5,.16,.4),.12f),M_WAX);
 float t=cap(p,V(0,1.5,-.35),V(0,2.2,-.38),.33f,.38f);t=smin(t,cap(a,V(0,2.2,-.38),V(.46,2.17,-.38),.2f,.19f),.14f);
 t=smax(t,-cap(p,V(0,2.35,0),V(0,1.75,.02),.02f,.02f),.03f);U(h,t,M_WAX);
 U(h,cap(a,V(.52,2.14,-.38),V(.55,1.7,-.24),.14f,.12f),M_WAX);U(h,cap(a,V(.55,1.7,-.24),V(.27,1.68,.28),.115f,.09f),M_WAX);
 U(h,ell(a,V(.25,1.69,.38),V(.1,.07,.14)),M_WAX);U(h,cap(p,V(.25,1.7,.38),V(.02,2.02,.02),.045f,.045f),M_WAX);
 U(h,cyl(p,V(0,2.4,-.38),.15f,.1f,.03f),M_WAX);
}
static void stathead(v3 p,H*h){ /* origin at the neck, flat red crown */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float f=ell(p,V(0,.34,0),V(.31,.36,.3));f=smax(f,-ell(a,V(.12,.39,.3),V(.09,.055,.08)),.03f);f=smin(f,ell(a,V(.12,.39,.24),V(.07,.04,.05)),.008f);
 f=smin(f,cap(p,V(0,.4,.28),V(0,.27,.33),.035f,.055f),.03f);f=smax(f,-cap(a,V(0,.17,.3),V(.11,.18,.27),.016f,.012f),.012f);
 U(h,f,M_WAX);U(h,cap(p,V(0,.08,0),V(0,-.04,0),.13f,.15f),M_WAX);U(h,ell(a,V(.33,.34,0),V(.06,.13,.09)),M_WAX);
 float rad=hypotf(p.x,p.z);float cr=mx(rad-(.31f+(p.y-.55f)*.16f),fabsf(p.y-.73f)-.2f)-.015f;U(h,cr,M_WAX);
 U(h,tor(p,V(0,.55,0),.3f,.035f),M_WAX);U(h,box(p,V(0,1.05,-.27),V(.12,.3,.07),.05f),M_WAX);
}
static void kilt(v3 p,H*h){ /* linen kilt, bare legs and sandals, in body coords */
 float t=clampf((-2.2f-p.y)/1.6f,0,1);float an=atan2f(p.x,p.z);float r=.8f+t*.3f+sinf(an*24)*.025f*t;
 U(h,mx(mx(hypotf(p.x,p.z*1.28f)-r,p.y+2.15f),-3.75f-p.y)*.8f,M_PANTS);
 U(h,mx(mx(hypotf(p.x,p.z*1.28f)-.86f,p.y+2.15f),-2.4f-p.y),M_GOLD);
 U(h,box(p,V(0,-3.0,.72),V(.19,.72,.07),.03f),M_GOLD);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,cap(a,V(.45,-3.5,0),V(.5,-4.15,.02),.3f,.22f),M_SKIN);U(h,cap(a,V(.5,-4.15,.02),V(.54,-4.95,0),.24f,.15f),M_SKIN);
 U(h,ell(a,V(.56,-5.07,.2),V(.24,.14,.46)),M_SKIN);U(h,box(a,V(.56,-5.22,.2),V(.27,.06,.52),.04f),M_LEATHER);
}
/* ---------------- China ---------------- */
static float archbox(v3 p,float x,float y0,float w,float h){ /* 2D arched opening in (x,y) */
 float dx=fabsf(p.x-x);float d=mx(dx-w,mx(y0-p.y,p.y-y0-h));float c=hypotf(dx,p.y-y0-h)-w;return mn(d,mx(c,y0+h-p.y));}
static void wallseg(v3 p,H*h){ /* length 2.4 along x, walkway at y 1.6, extends below ground */
 float az=fabsf(p.z),ax=fabsf(p.x);float th=.74f-clampf(p.y,0,1.6f)*.07f;
 float body=mx(mx(az-th,fabsf(p.y-.05f)-1.55f),ax-1.2f);U(h,body,p.y<.28f?M_HOUSE2:M_HOUSE);
 U(h,box(p,V(0,1.6,0),V(1.2,.07,.74),.02f),M_STONE);
 U(h,box(V(p.x,p.y,az),V(0,1.86,.62),V(1.2,.22,.09),.015f),M_HOUSE);
 float m=fabsf(p.x-floorf(p.x/.6f+.5f)*.6f);U(h,mx(box(V(m,p.y,az),V(0,2.22,.62),V(.19,.17,.1),.02f),ax-1.19f),M_HOUSE);
 U(h,mx(box(V(m,p.y,az),V(0,2.41,.62),V(.22,.035,.13),.012f),ax-1.19f),M_HOUSE2);
}
static void tower(v3 p,H*h){ /* watchtower, base to y 3.6, pavilion on top */
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));float w=1.45f-clampf(p.y,0,3.6f)*.05f;
 float body=mx(mx(a.x-w,a.z-w),fabsf(p.y-1.0f)-2.6f);
 v3 fz=V(a.x,p.y,0),fx=V(a.z,p.y,0);
 float win=mn(mx(mn(archbox(fz,0,2.35f,.17f,.38f),archbox(fz,.68f,2.35f,.17f,.38f)),-(a.z-w+.3f)),
              mx(mn(archbox(fx,0,2.35f,.17f,.38f),archbox(fx,.68f,2.35f,.17f,.38f)),-(a.x-w+.3f)));
 body=mx(body,-win);U(h,body,p.y<.35f?M_HOUSE2:M_HOUSE);
 U(h,mx(mx(a.x-w+.26f,a.z-w+.26f),fabsf(p.y-2.75f)-.6f),M_IRON);
 U(h,box(p,V(0,3.62,0),V(1.42,.11,1.42),.03f),M_MARBLE);U(h,box(p,V(0,1.95,0),V(1.38,.06,1.38),.02f),M_HOUSE2);
 {float mm=fabsf(a.x-floorf(a.x/.56f+.5f)*.56f),mz=fabsf(a.z-floorf(a.z/.56f+.5f)*.56f);
  U(h,mx(box(V(mm,p.y,a.z),V(0,3.98,1.3),V(.18,.27,.11),.02f),a.x-1.42f),M_HOUSE);
  U(h,mx(box(V(a.x,p.y,mz),V(1.3,3.98,0),V(.11,.27,.18),.02f),a.z-1.42f),M_HOUSE);}
 U(h,cyl(a,V(.74,4.32,.74),.09f,.66f,.02f),M_HOUSE3);U(h,cyl(a,V(.74,4.32,0),.075f,.66f,.02f),M_HOUSE3);U(h,cyl(a,V(0,4.32,.74),.075f,.66f,.02f),M_HOUSE3);
 U(h,box(p,V(0,4.3,0),V(.55,.62,.55),.02f),M_HOUSE3);U(h,box(p,V(0,4.95,0),V(.92,.09,.92),.02f),M_GOLD);
 float r=mx(a.x,a.z),corner=clampf((mn(a.x,a.z)-.6f)/.85f,0,1);float curl=corner*corner*.38f;
 float lo=5.0f+curl,hi=5.18f+curl+mx(0,1.45f-r)*.58f+mx(0,.55f-r)*.45f;
 U(h,mx(mx(r-1.45f,lo-p.y),p.y-hi)*.6f,M_ROOF);
 U(h,box(p,V(0,6.08,0),V(.5,.07,.09),.03f),M_GOLD);
 U(h,sph(p,V(0,6.28,0),.15f),M_GOLD);
}
static float ridge_f(float x){return 1.5f*sinf(.33f*x)+.7f*sinf(.79f*x+1.f);}
static float ridge_g(float x){return 1.1f*sinf(.29f*x+.5f);}
static void ridge(v3 p,H*h){
 float dz=p.z-ridge_g(p.x);float s=sqrtf(dz*dz+.8f)-.9f;
 float nz_=sinf(p.x*2.3f+p.z*1.7f)*sinf(p.z*2.9f-p.x*1.1f)*.22f+sinf(p.x*5.1f-p.z*4.3f)*sinf(p.z*6.1f+p.x*3.3f)*.07f;
 float top=ridge_f(p.x)-.66f*s+nz_*clampf(s*1.2f,0,1);
 float d=mx(mx((p.y-top)*.55f,-6.f-p.y),mx(fabsf(p.x)-14.f,fabsf(p.z)-7.f));
 float rk=sinf(p.x*1.3f+2.f)*sinf(p.z*1.9f)*sinf(p.y*1.7f+p.x*.6f);
 U(h,d,rk>.22f?M_ROCK:rk<-.2f?M_LEAF2:M_GRASS);}
static void peak(v3 p,H*h){ /* unit mountain: radius 1, height 1 */
 float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);float rid=fabsf(sinf(an*5+r*3))*.16f+fabsf(sinf(an*11-r*7))*.06f;
 float top=(1-r)*(1.f+.0f)+rid*clampf(r*2,0,1)*clampf((1-r)*2,0,1)+sinf(p.x*13)*sinf(p.z*11)*.025f;
 U(h,mx(mx((p.y-top)*.55f,-p.y),r-1.f),M_MOUNT);}
static void claysoldier(v3 p,H*h){ /* feet at 0, about 4.3 tall, faces +z */
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,.07,0),V(.72,.07,.5),.02f),M_ROCK);
 U(h,cap(a,V(.27,.2,.02),V(.25,1.25,0),.15f,.21f),M_SAND);U(h,ell(a,V(.29,.24,.18),V(.19,.12,.34)),M_ROCK);
 {float t=clampf((2.0f-p.y)/.9f,0,1);U(h,mx(mx(hypotf(p.x,p.z*1.35f)-(.5f+t*.2f),p.y-2.05f),1.1f-p.y)*.85f,M_SAND);}
 float tr=smin(cap(p,V(0,1.9,0),V(0,2.75,0),.45f,.5f),cap(a,V(0,2.78,0),V(.55,2.7,0),.25f,.22f),.15f);
 tr=mx(tr,fabsf(p.z)-.4f);
 if(p.z>.02f&&p.y<2.72f&&a.x<.4f){float gy=fabsf(p.y*4.6f-floorf(p.y*4.6f+.5f))/4.6f,gx=fabsf(p.x*4.4f+.5f-floorf(p.x*4.4f+1.f))/4.4f;tr=mx(tr,-mx(mn(gx,gy)-.014f,.32f-p.z));
  U(h,sph(V((gx),gy,p.z),V(.11f,.11f,.385f),.032f),M_ROCK);}
 U(h,tr,p.y<2.72f&&a.x<.43f?M_STONE:M_SAND);
 U(h,tor(p,V(0,1.92,0),.43f,.055f),M_ROCK);
 U(h,cap(a,V(.66,2.68,0),V(.75,2.1,.02),.17f,.13f),M_SAND);U(h,cap(a,V(.75,2.1,.02),V(.52,1.85,.42),.13f,.1f),M_SAND);U(h,ell(a,V(.5,1.83,.48),V(.1,.09,.13)),M_STONE);
 U(h,tor(p,V(0,3.02,0),.2f,.1f),M_STONE);
 float hd=ell(p,V(0,3.5,0),V(.36,.43,.36));hd=smax(hd,-ell(a,V(.14,3.57,.35),V(.11,.065,.09)),.03f);hd=smin(hd,ell(a,V(.14,3.565,.29),V(.075,.04,.05)),.008f);
 hd=smin(hd,cap(p,V(0,3.57,.33),V(0,3.42,.4),.035f,.062f),.03f);hd=smin(hd,cap(a,V(.04,3.66,.34),V(.24,3.65,.29),.03f,.018f),.02f);
 U(h,hd,M_SAND);U(h,cap(a,V(.02,3.32,.36),V(.19,3.27,.31),.035f,.014f),M_ROCK);U(h,cap(a,V(0,3.23,.33),V(.08,3.24,.31),.018f,.014f),M_ROCK);
 U(h,ell(a,V(.36,3.5,0),V(.06,.12,.08)),M_SAND);
 U(h,smax(ell(p,V(0,3.6,-.04),V(.39,.43,.39)),-ell(p,V(0,3.42,.24),V(.37,.43,.34)),.03f)+sinf(atan2f(p.x,p.z)*40)*.006f,M_ROCK);
 U(h,ell(p,V(.12,4.08,-.05),V(.19,.17,.19))+sinf(p.y*60)*.005f,M_ROCK);
}
static void horse(v3 p,H*h){ /* rider on a galloping horse, faces +x */
 v3 a=V(p.x,p.y,fabsf(p.z));
 float b=ell(p,V(0,1.75,0),V(1.15,.58,.45));b=smin(b,ell(p,V(-.72,1.85,0),V(.55,.6,.47)),.2f);
 b=smin(b,cap(p,V(.75,1.9,0),V(1.42,2.72,0),.4f,.23f),.2f);b=smin(b,cap(p,V(1.42,2.76,0),V(1.98,2.3,0),.24f,.13f),.1f);
 U(h,b,M_LEATHER);U(h,cap(a,V(1.45,2.92,.13),V(1.42,3.17,.17),.07f,.02f),M_LEATHER);U(h,sph(a,V(1.68,2.66,.19),.04f),M_IRON);
 U(h,cap(a,V(.72,1.55,.27),V(1.45,1.0,.3),.17f,.1f),M_LEATHER);U(h,cap(a,V(1.45,1.0,.3),V(1.72,.42,.3),.09f,.075f),M_LEATHER);U(h,ell(a,V(1.76,.33,.3),V(.14,.1,.11)),M_IRON);
 U(h,cap(a,V(-.82,1.65,.3),V(-1.45,1.05,.32),.23f,.11f),M_LEATHER);U(h,cap(a,V(-1.45,1.05,.32),V(-1.78,.35,.32),.09f,.075f),M_LEATHER);U(h,ell(a,V(-1.82,.27,.32),V(.14,.1,.11)),M_IRON);
 U(h,cap(p,V(-1.15,2.0,0),V(-2.1,1.7,0),.17f,.04f),M_IRON);U(h,cap(p,V(.72,2.35,0),V(1.38,2.98,0),.11f,.06f),M_IRON);
 U(h,box(p,V(-.05,2.32,0),V(.45,.09,.47),.05f),M_BAND);
 U(h,cap(p,V(-.1,2.45,0),V(.12,3.25,0),.3f,.33f),M_CLOTH);U(h,cap(a,V(-.05,2.45,.3),V(.42,1.95,.48),.17f,.11f),M_CLOTH);
 U(h,sph(p,V(.2,3.68,0),.27f),M_SAND);U(h,cap(p,V(.18,3.88,0),V(.14,4.18,0),.3f,.03f),M_ROCK);
 U(h,cap(a,V(.14,3.2,.3),V(.75,2.98,.2),.12f,.08f),M_CLOTH);
 U(h,cap(p,V(.82,2.3,.0),V(1.02,3.0,0),.035f,.045f),M_WOOD2);U(h,cap(p,V(1.02,3.0,0),V(.82,3.75,0),.045f,.035f),M_WOOD2);
}
static void globe(v3 p,H*h){float d=sph(p,V(0,0,0),2.f);
 float v=sinf(2.3f*p.x+1.f)*sinf(2.0f*p.y+2.f)*sinf(2.6f*p.z+.5f)+.45f*sinf(4.6f*p.x+2.1f*p.z)*sinf(4.1f*p.y+1.3f*p.x)+.28f*sinf(9*p.x+2*p.y)*sinf(8*p.y+2)*sinf(10*p.z)+.14f*sinf(17*p.x+p.z)*sinf(19*p.y)*sinf(15*p.z+p.y*3);
 U(h,d,fabsf(p.y)>1.82f?M_MARBLE:v>.14f?M_GRASS:v>.09f?M_SAND:M_SEA);}
static void bowl(v3 p,H*h){ /* rice bowl, rim at y 0 */
 float out=sph(p,V(0,0,0),1.f),in=sph(p,V(0,0,0),.9f);float d=mx(mx(out,-in),p.y);
 U(h,d,(p.y>-.2f&&p.y<-.09f)?M_BAND:M_WHITE);U(h,tor(p,V(0,0,0),.95f,.055f),M_BAND);U(h,cyl(p,V(0,-.98,0),.42f,.09f,.03f),M_WHITE);
 float rice=ell(p,V(0,-.02,0),V(.9,.55,.9));rice=mx(rice,-p.y-.3f);
 rice+=sinf(p.x*38+sinf(p.z*19)*2)*sinf(p.z*34+sinf(p.x*23)*2)*.022f;U(h,rice,M_WAX);}
static void brickm(v3 p,H*h){U(h,box(p,V(0,0,0),V(.5,.2,.25),.03f),M_HOUSE);}
static void forerobe(v3 p,H*h){U(h,cap(p,V(0,0,0),V(0,-.78,0),.24f,.41f),M_COAT);U(h,tor(p,V(0,-.84,0),.34f,.075f),M_BAND);U(h,cap(p,V(0,-.8,0),V(0,-1.02,0),.14f,.12f),M_SKIN);}
/* ---------------- Taj Mahal ---------------- */
static float parch(float t,float y,float y0,float w,float spr){float at=fabsf(t);if(y<spr)return mx(at-w,y0-y);float c=.6f*w;return hypotf(at+c,y-spr)-(w+c);}
static float rect2(float t,float y,float cy,float hw,float hh){return mx(fabsf(t)-hw,fabsf(y-cy)-hh);}
static void tajbody(v3 p,H*h){
 const float W=4.f;float a=fabsf(p.x),b=fabsf(p.z);
 float oct=mx(mx(a-W,b-W),(a+b-1.74f*W)*.7071f);
 float body=mx(oct,fabsf(p.y-2.1f)-2.1f);
 body=mn(body,mx(mx(oct-.09f,fabsf(p.y-4.22f)-.11f),-(oct+.22f)));
 float n=mx(a,b),tc=b>a?p.x:p.z; /* face coordinates */
 float pish=mx(mx(fabsf(tc)-1.78f,n-(W+.16f)),mx(fabsf(p.y-2.5f)-2.5f,(W-1.3f)-n));
 float d=mn(body,pish);
 float arch=parch(tc,p.y,.04f,1.32f,2.5f);
 d=mx(d,-mx(arch,(W-.82f)-n));
 float door=parch(tc,p.y,.04f,.52f,1.15f),win=parch(tc,p.y,2.35f,.5f,3.05f);
 d=mx(d,-mx(mn(door,win),(W-1.12f)-n));
 float ts=fabsf(tc)-2.68f;
 float bays=mn(parch(ts,p.y,.28f,.46f,1.28f),parch(ts,p.y,2.3f,.46f,3.15f));
 float nd=(a+b)*.7071f,td=(a-b)*.7071f;float cf=1.74f*W*.7071f;
 float cb=mn(parch(td,p.y,.28f,.36f,1.34f),parch(td,p.y,2.3f,.36f,3.2f));
 if(fabsf(ts)<.75f&&n>W-.7f)d=mx(d,-mx(bays,(W-.44f)-n));
 if(fabsf(td)<.6f&&nd>cf-.7f)d=mx(d,-mx(cb,(cf-.42f)-nd));
 int m=M_MARBLE;
 if(n>W+.1f){ if(fabsf(arch-.14f)<.03f&&p.y>.1f)m=M_BAND; if(fabsf(rect2(tc,p.y,2.4f,1.62f,2.42f))<.028f&&arch>.14f)m=M_BAND;
   if(arch>.2f&&p.y>3.4f&&fabsf(tc)<1.45f&&sinf(tc*17.f)*sinf(p.y*17.f)>.62f&&rect2(tc,p.y,4.3f,1.4f,.5f)<0)m=M_LEAF2; }
 else if(n>W-.06f){if(fabsf(bays-.085f)<.024f&&p.y>.1f)m=M_BAND;if(fabsf(ts)<.68f&&fabsf(fabsf(rect2(ts,p.y,1.1f,.6f,.93f)))<.018f)m=M_BAND;if(fabsf(rect2(ts,p.y,3.1f,.6f,.95f))<.018f)m=M_BAND;}
 else if(nd>cf-.05f&&fabsf(cb-.08f)<.022f&&p.y>.1f)m=M_BAND;
 if(p.y>4.0f&&p.y<4.1f)m=M_BAND;
 if(n<W-.06f&&n>W-1.4f&&arch<.01f){m=M_STONE;if(door<-.03f&&n<W-1.0f)m=(fabsf(sinf(tc*22))<.35f||fabsf(sinf(p.y*22))<.35f)?M_HOUSE2:M_IRON;if(win<-.03f&&n<W-1.0f)m=(fabsf(sinf((tc+p.y)*16))<.35f||fabsf(sinf((tc-p.y)*16))<.35f)?M_HOUSE2:M_IRON;}
 else if((n<W-.06f&&bays<.01f)||(nd<cf-.05f&&nd>cf-.6f&&cb<.01f))m=M_STONE;
 U(h,d,m);
 {float u=mn(a,b),v=mx(a,b);
  U(h,cap(V(u,p.y,v),V(1.78f,0,W+.12f),V(1.78f,5.55f,W+.12f),.085f,.085f),M_MARBLE);U(h,sph(V(u,p.y,v),V(1.78f,5.66f,W+.12f),.15f),M_MARBLE);U(h,cap(V(u,p.y,v),V(1.78f,5.72f,W+.12f),V(1.78f,6.05f,W+.12f),.045f,.012f),M_GOLD);
  U(h,cap(V(u,p.y,v),V(.74f*W,0,W),V(.74f*W,5.0f,W),.075f,.075f),M_MARBLE);U(h,sph(V(u,p.y,v),V(.74f*W,5.1f,W),.13f),M_MARBLE);U(h,cap(V(u,p.y,v),V(.74f*W,5.15f,W),V(.74f*W,5.45f,W),.04f,.01f),M_GOLD);
  U(h,mx(mx(fabsf(p.y-4.42f)-.2f,fabsf(v-(W-.03f))-.05f),mx(u-.74f*W,1.82f-u))-.0f,M_MARBLE);}
}
static float onionR(float y){static const float T_[]={1.0f,2.02f,1.45f,2.27f,2.0f,2.44f,2.55f,2.38f,3.05f,2.14f,3.55f,1.7f,4.0f,1.16f,4.4f,.66f,4.8f,.3f,5.15f,.08f};
 if(y<=T_[0])return T_[1];for(int i=0;i<9;i++)if(y<T_[i*2+2])return T_[i*2+1]+(T_[i*2+3]-T_[i*2+1])*(y-T_[i*2])/(T_[i*2+2]-T_[i*2]);return 0;}
static void tajdome(v3 p,H*h){float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);
 U(h,mx(r-2.04f,fabsf(p.y-.55f)-.55f),M_MARBLE);
 U(h,tor(p,V(0,.1f,0),2.07f,.07f),M_MARBLE);U(h,tor(p,V(0,.55f,0),2.05f,.03f),M_BAND);U(h,tor(p,V(0,1.05f,0),2.09f,.09f),M_MARBLE);
 U(h,mx((r-onionR(p.y))*.6f,mx(1.05f-p.y,p.y-5.15f)),M_MARBLE);
 U(h,tor(p,V(0,4.42f,0),.66f+fabsf(sinf(an*12))*.07f,.075f),M_MARBLE);U(h,tor(p,V(0,4.62f,0),.46f+fabsf(sinf(an*10))*.06f,.055f),M_BAND);
 U(h,cap(p,V(0,5.0f,0),V(0,6.75f,0),.055f,.025f),M_GOLD);U(h,sph(p,V(0,5.35f,0),.22f),M_GOLD);U(h,sph(p,V(0,5.76f,0),.15f),M_GOLD);U(h,sph(p,V(0,6.08f,0),.11f),M_GOLD);
 {float t=tor(V(p.x,p.z,p.y-6.55f),V(0,0,0),.2f,.045f);U(h,mx(t,p.y-6.62f),M_GOLD);}
}
static void chhatri(v3 p,H*h){float a=fabsf(p.x),b=fabsf(p.z),oct=mx(mx(a,b),(a+b)*.7071f),r=hypotf(p.x,p.z);
 U(h,mx(oct-1.0f,fabsf(p.y-.13f)-.13f)-.01f,M_MARBLE);
 {float an=atan2f(p.x,p.z),k=floorf(an/.7854f+.5f)*.7854f;U(h,cap(p,V(sinf(k)*.76f,.25f,cosf(k)*.76f),V(sinf(k)*.76f,1.3f,cosf(k)*.76f),.078f,.07f),M_MARBLE);}
 U(h,mx(mx(oct-.86f,.66f-oct),fabsf(p.y-1.36f)-.13f),M_MARBLE);
 U(h,mx(oct-1.12f,fabsf(p.y-(1.62f-mx(oct-.7f,0)*.38f))-.045f)*.8f,M_STONE);
 U(h,mx(r-.66f,fabsf(p.y-1.77f)-.1f),M_MARBLE);
 U(h,ell(p,V(0,2.12f,0),V(.76f,.56f,.76f)),M_MARBLE);U(h,cap(p,V(0,2.45f,0),V(0,2.82f,0),.3f,.04f),M_MARBLE);
 U(h,cap(p,V(0,2.8f,0),V(0,3.25f,0),.04f,.012f),M_GOLD);U(h,sph(p,V(0,2.98f,0),.085f),M_GOLD);
}
static void minaret(v3 p,H*h){float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);
 float rr=.53f-.018f*p.y;int m=M_MARBLE;if(fmodf(p.y+.02f,.46f)<.035f)m=M_STONE;
 U(h,mx(r-rr,fabsf(p.y-4.2f)-4.2f),m);
 for(int i=1;i<=3;i++){float y=2.8f*i,R=.53f-.018f*y;
  U(h,mx(r-(R+mx(0,.34f-(y-p.y)*.55f)),fabsf(p.y-(y-.3f))-.3f)*.8f,(fabsf(sinf(an*10))<.4f)?M_STONE:M_MARBLE);
  U(h,mx(r-(R+.4f),fabsf(p.y-y)-.07f)-.01f,M_MARBLE);U(h,tor(p,V(0,y+.42f,0),R+.34f,.035f),M_MARBLE);
  float k=floorf(an/.3927f+.5f)*.3927f;U(h,cap(p,V(sinf(k)*(R+.34f),y,cosf(k)*(R+.34f)),V(sinf(k)*(R+.34f),y+.42f,cosf(k)*(R+.34f)),.03f,.03f),M_MARBLE);}
}
static void plinth(v3 p,H*h){float a=fabsf(p.x),b=fabsf(p.z),n=mx(a,b),tc=b>a?p.x:p.z;
 float d=mx(mx(a-7.4f,b-7.4f),fabsf(p.y-.55f)-.55f);
 float m_=tc-floorf(tc/.92f+.5f)*.92f;float ni=parch(m_,p.y,.16f,.27f,.55f);
 d=mx(d,-mx(mx(ni,7.28f-n),fabsf(tc)-7.0f));
 d=mn(d,mx(mx(a-7.5f,b-7.5f),fabsf(p.y-1.04f)-.07f));
 U(h,d,(n<7.38f&&p.y<1.0f&&ni<.02f)?M_STONE:(n>7.38f&&fabsf(ni-.07f)<.022f&&fabsf(tc)<7.f)?M_BAND:M_MARBLE);}
static void cypress(v3 p,H*h){float r=hypotf(p.x,p.z),k=clampf((p.y-.22f)/2.95f,0,1);
 float R=.46f*powf(mx(sinf(3.14159f*(k*.93f+.035f)),0),.7f)*(1-.45f*k)*1.25f;
 float nz_=sinf(p.x*17+p.y*9)*sinf(p.y*21-p.z*13)*sinf(p.z*19+p.x*7)*.045f;
 U(h,mx((r-R-nz_)*.7f,mx(.22f-p.y,p.y-3.17f)),M_LEAF2);U(h,cap(p,V(0,0,0),V(0,.4f,0),.08f,.07f),M_TRUNK);}
static void bush(v3 p,H*h){
 static const float C[]={0,.28f,0,.34f, .3f,.2f,.12f,.24f, -.3f,.19f,-.05f,.25f, .05f,.2f,.28f,.22f, -.08f,.22f,-.28f,.22f};
 float d=60;for(int i=0;i<5;i++)d=smin(d,sph(p,V(C[i*4],C[i*4+1],C[i*4+2]),C[i*4+3]),.08f);
 U(h,d+sinf(p.x*31)*sinf(p.y*29)*sinf(p.z*33)*.03f,M_LEAF);
 for(int i=0;i<16;i++){float u=(i+.5f)/16.f,an=i*2.4f,el=.15f+u*.75f;U(h,sph(p,V(sinf(an)*.44f*(1-el*.6f),.2f+el*.45f,cosf(an)*.42f*(1-el*.6f)),.05f),i%3==0?M_BAND:i%3==1?M_GOLD:M_COAT);}}
static void fortwall(v3 p,H*h){float z=fabsf(p.z);
 float d=mx(mx(fabsf(p.x)-2.f,z-.42f),fabsf(p.y-1.5f)-1.5f);
 float m_=p.x-floorf(p.x/1.33f+.5f)*1.33f;float ni=parch(m_,p.y,.7f,.38f,1.75f);
 d=mx(d,-mx(mx(ni,.3f-z),fabsf(p.x)-1.9f));U(h,d,(z<.4f&&ni<.02f&&p.y<2.6f)?M_HOUSE3:M_HOUSE);
 U(h,box(p,V(0,3.02f,0),V(2.0f,.09f,.52f),.02f),M_HOUSE2);U(h,box(p,V(0,.16f,0),V(2.0f,.16f,.52f),.02f),M_HOUSE2);
 {float mm=p.x-floorf(p.x/.66f+.5f)*.66f;U(h,mx(mn(box(V(mm,p.y,p.z),V(0,3.27f,.24f),V(.22f,.2f,.11f),.01f),ell(V(mm,p.y,p.z),V(0,3.47f,.24f),V(.22f,.2f,.12f))),fabsf(p.x)-1.99f),M_HOUSE2);}}
static void jharokha(v3 p,H*h){ /* wall at z 0 seen from inside, three arches */
 float ax=fabsf(p.x);float wall=mx(mx(ax-7.f,fabsf(p.z)-.2f),mx(-p.y,p.y-8.f));
 float c=parch(p.x,p.y,0,1.35f,3.1f),sd=parch(ax-2.55f,p.y,0,.8f,2.7f);float op=mn(c,sd);
 wall=mx(wall,-op);
 U(h,wall,(p.z>.14f&&(fabsf(op-.14f)<.035f||fabsf(op-.32f)<.018f))?M_BAND:(p.z>.14f&&(fabsf(p.y-5.75f)<.05f||fabsf(p.y-6.35f)<.03f))?M_STONE:M_MARBLE);
 U(h,cyl(V(ax,p.y,p.z),V(1.57f,1.55f,.12f),.17f,1.5f,.03f),M_MARBLE);U(h,sph(V(ax,p.y,p.z),V(1.57f,3.12f,.12f),.24f),M_MARBLE);U(h,box(V(ax,p.y,p.z),V(1.57f,.12f,.12f),V(.28f,.14f,.28f),.03f),M_STONE);
 {float rail=mx(mx(fabsf(p.z-.05f)-.07f,p.y-1.05f),mx(-p.y,ax-3.4f));float qx=p.x*5.2f+p.y*5.2f,qy=p.x*5.2f-p.y*5.2f;float hole=mx(fabsf(qx-floorf(qx)-.5f),fabsf(qy-floorf(qy)-.5f))-.3f;
  U(h,mx(rail,-mx(mx(hole/7.4f,p.y-.9f),.14f-p.y)),M_STONE);U(h,box(p,V(0,1.07f,.05f),V(3.4f,.075f,.16f),.02f),M_MARBLE);}
 U(h,box(p,V(0,5.35f,.35f),V(3.8f,.1f,.45f),.03f),M_STONE);}
static void cenotaph(v3 p,H*h){
 U(h,box(p,V(0,.16f,0),V(1.6f,.16f,.95f),.02f),M_MARBLE);U(h,box(p,V(0,.55f,0),V(1.3f,.24f,.7f),.04f),M_MARBLE);U(h,box(p,V(0,1.02f,0),V(1.05f,.25f,.46f),.1f),M_MARBLE);
 {int m=M_BAND;U(h,box(p,V(0,.81f,0),V(1.31f,.025f,.71f),.01f),m);U(h,box(p,V(0,.33f,0),V(1.61f,.022f,.96f),.008f),m);}
 for(int i=-3;i<=3;i++){float x=i*.34f;U(h,sph(p,V(x,.56f,.71f),.065f),(i&1)?M_COAT:M_GOLD);for(int k=0;k<4;k++)U(h,sph(p,V(x+cosf(k*1.57f+.78f)*.1f,.56f+sinf(k*1.57f+.78f)*.1f,.705f),.038f),M_LEAF2);}}
/* ---------------- animals ---------------- */
static void elebody(v3 p,H*h){v3 a=V(p.x,p.y,fabsf(p.z));
 float b=ell(p,V(-.1f,2.35f,0),V(1.6f,1.12f,.95f));b=smin(b,ell(p,V(-.85f,2.25f,0),V(.95f,1.05f,.92f)),.25f);
 b=smin(b,sph(p,V(1.55f,2.85f,0),.74f),.3f);b=smin(b,ell(a,V(1.65f,3.28f,.22f),V(.45f,.4f,.36f)),.2f);
 b+=sinf(p.x*23+sinf(p.y*11))*sinf(p.y*19)*sinf(p.z*17)*.008f;U(h,b,M_STONE);
 U(h,sph(a,V(2.1f,3.0f,.43f),.075f),M_IRON);U(h,cap(a,V(2.0f,2.4f,.36f),V(2.6f,1.95f,.46f),.1f,.065f),M_WHITE);U(h,cap(a,V(2.6f,1.95f,.46f),V(3.0f,2.05f,.5f),.065f,.02f),M_WHITE);
 U(h,cap(p,V(-1.72f,2.6f,0),V(-2.0f,1.4f,0),.09f,.04f),M_STONE);U(h,sph(p,V(-2.02f,1.3f,0),.1f),M_IRON);
 {float sad=mx(mx(b-.07f,fabsf(p.x+.15f)-.85f),1.85f-p.y);int m=(fabsf(fabsf(p.x+.15f)-.75f)<.07f||p.y<2.0f)?M_GOLD:(sinf(p.x*14)*sinf(p.y*14)>.6f?M_GOLD:M_CLOTH);U(h,sad,m);}
 U(h,mx(b-.06f,mx(fabsf(p.x-1.75f)-.09f,3.0f-p.y)),M_GOLD);}
static void eleleg(v3 p,H*h){U(h,cap(p,V(0,.1f,0),V(0,-1.5f,0),.42f,.3f),M_STONE);U(h,cyl(p,V(0,-1.62f,0),.35f,.16f,.08f),M_STONE);
 for(int i=-1;i<=1;i++)U(h,sph(p,V(.31f,-1.7f,i*.17f),.085f),M_WHITE);}
static void eletrunk(v3 p,H*h){float d=cap(p,V(0,0,0),V(.34f,-.55f,0),.36f,.27f);d=smin(d,cap(p,V(.34f,-.55f,0),V(.48f,-1.2f,0),.27f,.2f),.06f);
 d=smin(d,cap(p,V(.48f,-1.2f,0),V(.42f,-1.75f,0),.2f,.15f),.05f);d=smin(d,cap(p,V(.42f,-1.75f,0),V(.68f,-1.98f,0),.15f,.11f),.05f);
 U(h,d+sinf(p.y*34)*.008f,M_STONE);}
static void eleear(v3 p,H*h){U(h,ell(p,V(-.28f,-.32f,0),V(.55f,.74f,.09f)),M_STONE);U(h,ell(p,V(-.28f,-.34f,.05f),V(.4f,.58f,.07f)),M_HOUSE2);}
static void birdbody(v3 p,H*h){U(h,smin(ell(p,V(0,0,0),V(.34f,.13f,.13f)),sph(p,V(.34f,.07f,0),.1f),.08f),M_WHITE);
 U(h,cap(p,V(.42f,.07f,0),V(.56f,.05f,0),.04f,.008f),M_GOLD);U(h,cap(p,V(-.25f,0,0),V(-.55f,.04f,0),.08f,.02f),M_WHITE);U(h,sph(V(p.x,p.y,fabsf(p.z)),V(.39f,.1f,.075f),.028f),M_IRON);}
static void birdwing(v3 p,H*h){float x=p.x+.16f*p.z;U(h,ell(V(x,p.y,p.z),V(0,0,.46f),V(.19f,.028f,.52f)),M_WHITE);U(h,ell(V(x,p.y,p.z),V(-.09f,.004f,.82f),V(.09f,.02f,.2f)),M_STONE);}
/* ---------------- walking legs ---------------- */
static void thigh(v3 p,H*h){U(h,cap(p,V(0,.05f,0),V(0,-1.32f,0),.42f,.3f),M_PANTS);}
static void shin(v3 p,H*h){U(h,cap(p,V(0,0,0),V(0,-.92f,0),.31f,.21f),M_PANTS);U(h,cap(p,V(0,-.88f,0),V(0,-1.16f,.02f),.2f,.19f),M_SKIN);
 U(h,ell(p,V(0,-1.28f,.18f),V(.27f,.17f,.48f)),M_BOOT);U(h,tor(p,V(0,-1.14f,0),.21f,.05f),M_LEATHER);}
static void petal(v3 p,H*h){U(h,ell(p,V(0,0,0),V(.5,.24,.14)),M_COAT);}
/* ================= the Mona Lisa story ================= */
static void goldframe(v3 p,H*h){v3 a=V(fabsf(p.x),fabsf(p.y),p.z);
 float dx=a.x-.53f,dy=a.y-.77f;float e=mx(dx,dy); /* distance out from the opening */
 if(e>-.05f&&e<.33f){float t=clampf(e/.28f,0,1);
  float prof=.035f+.05f*sinf(t*3.14159f)+.028f*powf(fabsf(sinf(t*9.42f)),.5f)*(t>.18f&&t<.86f?1:.35f);
  float d=mx(mx(-e,e-.28f),mx(p.z-prof,-.05f-p.z));U(h,d*.8f,M_GOLD);
  float al=dx>dy?p.y:p.x;float leaf=mx(mx(fabsf(e-.14f)-.045f,fabsf(p.z-prof-.004f)-.014f*(.5f+.5f*sinf(al*52))),0);
  U(h,leaf+.004f*sinf(al*104),M_GOLD);
  U(h,sph(V(dx-dy,e-.025f,p.z-.06f),V(0,0,0),0.f)+10,M_GOLD);}
 {float al=a.x>.53f*a.y/.77f?0:1;(void)al;}
 for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){U(h,sph(p,V(i*.74f,j*.98f,.07f),.075f),M_GOLD);U(h,tor(V(p.x,p.z,p.y),V(i*.74f,.075f,j*.98f),.09f,.018f),M_GOLD);}
 for(int j=-1;j<=1;j+=2){U(h,ell(p,V(0,j*.99f,.08f),V(.17f,.07f,.05f)),M_GOLD);U(h,ell(p,V(j*.75f,0,.08f),V(.07f,.17f,.05f)),M_GOLD);}}
static float winarch(float x,float y,float y0,float w,float ht){float spr=y0+ht-w;if(y<spr)return mx(fabsf(x)-w,y0-y);return hypotf(x,y-spr)-w;}
static void facade(v3 p,H*h,float half,int tall){
 float top=tall?8.0f:6.2f;
 float wall=box(p,V(0,top*.5f,-.5f),V(half,top*.5f,.5f),.02f);
 float xx=half>2.5f?fmodf(p.x+half,2.0f)-1.0f:fmodf(p.x+half,2.0f)-1.0f;
 float o1=winarch(xx,p.y,.25f,.55f,2.3f),o2=winarch(xx,p.y,3.45f,.46f,2.25f);
 float o3=tall?mx(fabsf(xx)-.36f,fabsf(p.y-7.05f)-.5f):9;
 float ow=mn(mn(o1,o2),o3);
 wall=mx(wall,-mx(ow,-p.z-.22f));
 int m=M_HOUSE; if(p.y<3.0f&&fmodf(p.y+.02f,.42f)<.05f&&p.z>-.03f&&ow>.12f){wall+=.012f;m=M_HOUSE2;}
 U(h,wall,m);
 U(h,mx(ow,fabsf(p.z+.24f)-.03f),M_WINDOW);
 /* glazing bars */
 if(ow<0.02f){float bar=mn(fabsf(xx)-.022f,fabsf(fmodf(p.y+.1f,.62f)-.31f)-.018f);U(h,mx(mx(bar,ow),fabsf(p.z+.2f)-.025f),M_FRAME);}
 /* stone surrounds */
 U(h,mx(mx(fabsf(ow-.07f)-.07f,fabsf(p.z-.01f)-.06f),mn(mx(.3f-p.y,0)+0,mx(half-fabsf(p.x),0)*0+(.25f-p.y))),M_STONE);
 float px=fabsf(xx)-1.0f;
 U(h,mx(mx(fabsf(px)-.13f,fabsf(p.z-.06f)-.09f),mx(3.15f-p.y,p.y-top+.1f)),M_STONE);
 U(h,box(p,V(0,3.08f,.08f),V(half,.13f,.16f),.03f),M_STONE);
 U(h,box(p,V(0,top,.12f),V(half,.16f,.3f),.04f),M_STONE);
 U(h,box(p,V(0,top-.25f,.06f),V(half,.06f,.14f),.02f),M_STONE);
 float bal=mx(mx(hypotf(fmodf(p.x+half,.24f)-.12f,p.z-.12f)-.045f,fabsf(p.y-3.42f)-.26f),fabsf(p.x)-half);
 U(h,mx(bal,fabsf(xx)-.6f),M_STONE);U(h,mx(box(p,V(0,3.7f,.12f),V(half,.045f,.07f),.01f),fabsf(xx)-.62f),M_STONE);
}
static void louvrebay(v3 p,H*h){facade(p,h,2.0f,0);
 float t=clampf((p.y-6.35f)/2.0f,0,1);float zf=.05f-t*t*.9f-.18f*t;
 U(h,mx(mx(p.z-zf,-1.0f-p.z),mx(fabsf(p.x)-2.0f,mx(6.3f-p.y,p.y-8.35f)))*.8f,M_ROOF);
 U(h,box(p,V(0,8.38f,-.85f),V(2.0f,.07f,.1f),.02f),M_FRAME);
 for(int i=-1;i<=1;i+=2){v3 q=V(p.x-i*1.0f,p.y,p.z);
  U(h,box(q,V(0,6.95f,-.22f),V(.34f,.48f,.3f),.03f),M_HOUSE);U(h,mx(winarch(q.x,q.y,6.6f,.21f,.68f),fabsf(q.z-.09f)-.025f),M_WINDOW);
  U(h,mx(fabsf(hypotf(q.x,q.y-7.38f)-.36f)-.06f,mx(fabsf(q.z+.14f)-.24f,7.36f-q.y)),M_STONE);}}
static void louvrepav(v3 p,H*h){facade(p,h,3.0f,1);
 float t=clampf((p.y-8.1f)/3.0f,0,1);float w=3.0f*(1-.62f*t*t)-.12f*t,dp=1.35f*(1-.55f*t*t);
 U(h,mx(mx(fabsf(p.x)-w,fabsf(p.z+.8f)-dp),mx(8.1f-p.y,p.y-11.1f))*.75f,M_ROOF);
 U(h,box(p,V(0,11.15f,-.8f),V(1.15f,.1f,.62f),.03f),M_FRAME);
 U(h,cap(p,V(0,11.2f,-.8f),V(0,12.4f,-.8f),.07f,.025f),M_GOLD);U(h,sph(p,V(0,11.55f,-.8f),.17f),M_GOLD);
 U(h,mx(hypotf(p.x,p.y-9.2f)-.44f,fabsf(p.z-.46f)-.12f),M_STONE);U(h,mx(hypotf(p.x,p.y-9.2f)-.32f,fabsf(p.z-.57f)-.04f),M_WHITE);
 U(h,cap(p,V(0,9.2f,.63f),V(0,9.43f,.63f),.02f,.015f),M_IRON);U(h,cap(p,V(0,9.2f,.63f),V(.16f,9.2f,.63f),.022f,.015f),M_IRON);}
static float eiffw(float y){return 2.5f*expf(-y/2.9f)+.07f;}
static void eiffel(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 if(p.y<8.6f){float w=eiffw(clampf(p.y,0,8.5f));float th=.2f*expf(-p.y/5.f)+.03f;
  float leg=mx(mx(fabsf(a.x-w)-th,fabsf(a.z-w)-th),mx(-p.y,p.y-8.6f));U(h,leg*.7f,M_IRON);
  float face=mn(mx(fabsf(a.z-w)-.025f,a.x-w),mx(fabsf(a.x-w)-.025f,a.z-w));
  float u=a.z>a.x?p.x:p.z;float d1=fabsf(fmodf(u+p.y+20,.5f)-.25f)-.028f,d2=fabsf(fmodf(u-p.y+20,.5f)-.25f)-.028f;
  if(p.y>2.2f)U(h,mx(mx(face,mn(d1,d2)),mx(2.2f-p.y,p.y-8.5f))*.8f,M_IRON);
  if(p.y<2.2f){float c=hypotf(u,p.y+.05f);U(h,mx(mx(mn(mx(fabsf(a.z-w)-.05f,a.x-w),mx(fabsf(a.x-w)-.05f,a.z-w)),fabsf(c-1.62f)-.09f),-p.y)*.8f,M_IRON);}}
 U(h,box(p,V(0,2.25f,0),V(eiffw(2.25f)+.28f,.13f,eiffw(2.25f)+.28f),.03f),M_IRON);
 U(h,box(p,V(0,4.3f,0),V(eiffw(4.3f)+.22f,.1f,eiffw(4.3f)+.22f),.03f),M_IRON);
 U(h,box(p,V(0,8.65f,0),V(.3f,.14f,.3f),.04f),M_IRON);U(h,cap(p,V(0,8.7f,0),V(0,10.2f,0),.09f,.02f),M_IRON);}
static void ironhook(v3 p,H*h){U(h,mx(tor(V(p.x,p.z,p.y),V(0,0,0),.11f,.028f),p.y-.02f),M_IRON);U(h,cap(p,V(-.11f,0,0),V(-.11f,.2f,-.03f),.028f,.028f),M_IRON);
 U(h,sph(p,V(-.11f,.23f,-.04f),.06f),M_IRON);U(h,sph(p,V(.11f,0,0),.035f),M_IRON);}
static void glasses(v3 p,H*h){p.y+=.35f;v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,tor(V(a.x,a.z,a.y),V(.3f,.9f,1.17f),.2f,.022f),M_IRON);U(h,cap(a,V(.1f,1.22f,.91f),V(0,1.24f,.93f),.018f,.018f),M_IRON);
 U(h,cap(a,V(.5f,1.19f,.9f),V(.78f,1.19f,.55f),.018f,.018f),M_IRON);U(h,cap(a,V(.78f,1.19f,.55f),V(.82f,1.14f,.05f),.018f,.018f),M_IRON);}
static void coattail(v3 p,H*h){float t=clampf((-2.5f-p.y)/1.7f,0,1);float an=atan2f(p.x,p.z);
 float r=.86f+t*.3f+sinf(an*9)*.035f*t;float q=hypotf(p.x,p.z*1.45f);
 U(h,mx(mx(mx(q-r,r-.1f-q),p.y+2.35f),-4.2f-p.y)*.75f,M_CLOTH);
 U(h,mx(mx(fabsf(p.x)-.018f,mx(p.y+2.4f,-4.15f-p.y)),fabsf(p.z-r/1.45f)-.03f),M_STONE);}
static void easel(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,cap(a,V(.95f,0,.25f),V(.12f,4.1f,0),.075f,.06f),M_WOOD);U(h,cap(p,V(0,0,-1.3f),V(0,3.9f,-.03f),.07f,.055f),M_WOOD);
 U(h,box(p,V(0,1.45f,.2f),V(.86f,.07f,.15f),.02f),M_WOOD);U(h,box(p,V(0,3.1f,.08f),V(.4f,.05f,.06f),.02f),M_WOOD);}
static void stairs(v3 p,H*h){ /* climbs toward -x; step 0 starts at x=3 */
 for(int i=0;i<12;i++){float x=3.0f-i*.55f,top=(i+1)*.36f;
  U(h,box(p,V(x-.275f,top*.5f,0),V(.29f,top*.5f,1.2f),.015f),M_STONE);U(h,box(p,V(x-.25f,top-.035f,0),V(.32f,.045f,1.24f),.02f),M_WOOD);
  U(h,cap(p,V(x-.27f,top,1.12f),V(x-.27f,top+1.25f,1.12f),.035f,.035f),M_IRON);}
 U(h,cap(p,V(2.73f,1.61f,1.12f),V(-3.3f,5.56f,1.12f),.07f,.07f),M_WOOD2);U(h,sph(p,V(2.75f,1.66f,1.12f),.12f),M_GOLD);}
static void doorleaf(v3 p,H*h){float d=box(p,V(1.0f,2.2f,0),V(.99f,2.19f,.09f),.02f);
 for(int i=0;i<3;i++){float cy=.78f+i*1.38f;float pn=mx(fabsf(p.x-1.0f)-.66f,fabsf(p.y-cy)-.52f);d=mx(d,-mx(pn,.05f-fabsf(p.z)));U(h,mx(pn+.13f,fabsf(p.z)-.085f),M_WOOD);}
 U(h,d,M_WOOD2);for(int i=0;i<2;i++){U(h,box(p,V(.22f,.65f+i*3.0f,.1f),V(.22f,.07f,.025f),.01f),M_IRON);}
 U(h,box(p,V(1.72f,2.05f,.1f),V(.14f,.34f,.02f),.01f),M_IRON);U(h,mx(hypotf(p.x-1.72f,p.y-1.92f)-.035f,fabsf(p.z-.12f)-.015f),M_MOUTH);}
static void doorknob(v3 p,H*h){U(h,sph(p,V(0,0,.17f),.13f),M_GOLD);U(h,cap(p,V(0,0,-.02f),V(0,0,.12f),.05f,.05f),M_GOLD);U(h,cyl(V(p.x,p.z,p.y),V(0,.01f,0),.12f,.02f,.01f),M_GOLD);}
static void doorframe(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(a,V(1.2f,2.3f,0),V(.2f,2.3f,.22f),.04f),M_STONE);U(h,box(p,V(0,4.66f,0),V(1.55f,.24f,.3f),.05f),M_STONE);
 U(h,box(p,V(0,4.98f,0),V(1.7f,.09f,.36f),.03f),M_STONE);}
static void trunkbox(v3 p,H*h){float o=box(p,V(0,.45f,0),V(1.1f,.45f,.68f),.07f);o=mx(o,-box(p,V(0,.72f,0),V(1.0f,.6f,.58f),.03f));U(h,o,M_LEATHER);
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,mx(mx(fabsf(a.x-.62f)-.09f,o-.022f),p.y-.88f),M_WOOD2);
 U(h,sph(a,V(1.08f,.86f,.66f),.09f),M_GOLD);U(h,sph(a,V(1.08f,.05f,.66f),.09f),M_GOLD);
 U(h,box(p,V(0,.7f,.69f),V(.15f,.15f,.03f),.015f),M_GOLD);U(h,cap(a,V(1.13f,.55f,0),V(1.13f,.55f,.22f),.035f,.035f),M_IRON);}
static void trunklid(v3 p,H*h){ /* hinge along x at the back edge: origin */
 float o=box(p,V(0,.16f,.68f),V(1.1f,.17f,.68f),.08f);o=mx(o,-box(p,V(0,.02f,.68f),V(1.0f,.2f,.58f),.03f));U(h,o,M_LEATHER);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,mx(fabsf(a.x-.62f)-.09f,o-.022f),M_WOOD2);U(h,box(p,V(0,.06f,1.37f),V(.11f,.09f,.03f),.01f),M_GOLD);}
static void bedm(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(2.0f,0,.9f),V(2.0f,1.5f,.9f),.07f,.07f),M_IRON);U(h,sph(a,V(2.0f,1.57f,.9f),.12f),M_GOLD);
 for(int i=-2;i<=2;i++)U(h,mx(cap(V(a.x,p.y,p.z),V(2.0f,.6f,i*.32f),V(2.0f,1.35f,i*.32f),.028f,.028f),0*p.x),M_IRON);
 U(h,cap(V(a.x,p.y,p.z),V(2.0f,1.38f,-.9f),V(2.0f,1.38f,.9f),.05f,.05f),M_IRON);
 U(h,box(p,V(0,.55f,0),V(2.0f,.08f,.92f),.03f),M_IRON);
 U(h,box(p,V(0,.82f,0),V(1.92f,.22f,.86f),.15f),M_WHITE);
 U(h,box(p,V(.45f,.9f,0),V(1.45f,.19f,.93f),.13f)+sinf(p.x*7+p.z*3)*sinf(p.z*6)*.012f,M_CLOTH);
 U(h,ell(p,V(-1.45f,1.12f,0),V(.42f,.2f,.62f)),M_WHITE);}
static void loco(v3 p,H*h){ /* faces +x */
 v3 b=V(p.x,p.y,p.z);
 U(h,mx(hypotf(b.y-1.75f,b.z)-.78f,fabsf(b.x-.55f)-1.75f),M_IRON);
 for(int i=0;i<4;i++)U(h,tor(V(b.y,b.x,b.z),V(1.75f,-.9f+i*.95f,0),.79f,.045f),M_GOLD);
 U(h,mx(hypotf(b.y-1.75f,b.z)-.84f,fabsf(b.x-2.3f)-.14f),M_BAND);U(h,mx(hypotf(b.y-1.75f,b.z)-.4f,fabsf(b.x-2.47f)-.05f),M_GOLD);
 U(h,cap(p,V(1.75f,2.4f,0),V(1.75f,3.35f,0),.22f,.3f),M_IRON);U(h,cyl(p,V(1.75f,3.45f,0),.4f,.1f,.04f),M_BAND);
 U(h,cap(p,V(.55f,2.45f,0),V(.55f,2.75f,0),.33f,.27f),M_GOLD);U(h,sph(p,V(2.35f,2.6f,0),.19f),M_LAMP);
 float cab=box(p,V(-1.9f,2.25f,0),V(.75f,1.05f,.9f),.05f);cab=mx(cab,-box(p,V(-1.82f,2.65f,0),V(.45f,.4f,1.1f),.08f));U(h,cab,M_BAND);
 U(h,box(p,V(-1.95f,3.4f,0),V(.95f,.11f,1.02f),.07f),M_IRON);
 U(h,box(p,V(0,.95f,0),V(2.65f,.14f,.86f),.04f),M_BAND);
 for(int i=-3;i<=3;i++)U(h,cap(p,V(2.6f,.95f,i*.25f),V(3.35f,.22f,i*.09f),.055f,.055f),M_GOLD);
}
static void wagon(v3 p,H*h){float d=box(p,V(0,2.2f,0),V(2.5f,1.15f,.9f),.08f);
 float xx=fmodf(p.x+2.5f,1.0f)-.5f;float win=mx(mx(fabsf(xx)-.3f,fabsf(p.y-2.55f)-.42f),fabsf(p.x)-2.2f);
 d=mx(d,-mx(win,.82f-fabsf(p.z)));U(h,d,M_CUFF);U(h,mx(win,fabsf(fabsf(p.z)-.82f)-.02f),M_LAMP);
 U(h,mx(mx(fabsf(win-.045f)-.045f,fabsf(fabsf(p.z)-.9f)-.025f),0*p.x),M_GOLD);
 U(h,box(p,V(0,1.85f,0),V(2.52f,.05f,.93f),.02f),M_GOLD);
 U(h,mx(hypotf((p.y-3.25f)*2.3f,p.z)-.98f,mx(fabsf(p.x)-2.58f,3.22f-p.y))*.45f,M_IRON);
 U(h,box(p,V(0,.95f,0),V(2.55f,.12f,.82f),.03f),M_IRON);U(h,box(p,V(2.7f,1.0f,0),V(.22f,.07f,.1f),.02f),M_IRON);}
static void trainwheel(v3 p,H*h){v3 q=V(p.x,p.z,p.y);U(h,tor(q,V(0,0,0),.52f,.09f),M_IRON);U(h,cyl(q,V(0,0,0),.14f,.09f,.03f),M_GOLD);
 float an=atan2f(p.y,p.x),r=hypotf(p.x,p.y);float st=fmodf(an+6.2832f,.7854f)-.3927f;U(h,mx(mx(fabsf(st)*r-.035f,r-.5f),fabsf(p.z)-.035f),M_BAND);}
static void duomo(v3 p,H*h){float an=atan2f(p.z,p.x),r=hypotf(p.x,p.z);float st=fmodf(an+6.2832f+.3927f,.7854f)-.3927f;float ro=r*cosf(st);
 U(h,mx(ro-2.25f,mx(-p.y,p.y-2.2f)),M_MARBLE);
 U(h,mx(ro-2.36f,fabsf(p.y-2.2f)-.11f),M_STONE);U(h,mx(ro-2.33f,fabsf(p.y-.9f)-.07f),M_STONE);
 U(h,mx(hypotf(r*sinf(st),p.y-1.55f)-.3f,fabsf(ro-2.26f)-.06f),M_WINDOW);
 float t=(p.y-2.2f)/2.9f;if(t>-.1f&&t<1.1f){float tt=clampf(t,0,1);float R=2.18f*sqrtf(mx(1-tt*tt*.93f,0));
  U(h,mx(ro-R,mx(2.2f-p.y,p.y-5.1f))*.6f,M_BAND);
  U(h,mx(mx(r-R/cosf(st)-.04f,fabsf(fabsf(st)-.3927f)*r-.07f),mx(2.2f-p.y,p.y-5.1f))*.6f,M_WHITE);}
 U(h,cyl(p,V(0,5.2f,0),.68f,.13f,.03f),M_MARBLE);U(h,mx(ro-.4f,fabsf(p.y-5.75f)-.42f),M_MARBLE);
 U(h,mx(hypotf(r*sinf(st),p.y-5.75f)-.1f,fabsf(ro-.41f)-.03f),M_WINDOW);
 U(h,cap(p,V(0,6.15f,0),V(0,6.85f,0),.45f,.05f),M_MARBLE);U(h,sph(p,V(0,7.05f,0),.22f),M_GOLD);U(h,cap(p,V(0,7.25f,0),V(0,7.62f,0),.035f,.035f),M_GOLD);U(h,cap(p,V(-.13f,7.47f,0),V(.13f,7.47f,0),.033f,.033f),M_GOLD);}
static void campanile(v3 p,H*h){float d=box(p,V(0,3.7f,0),V(.72f,3.7f,.72f),.03f);v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 float u=a.x>a.z?p.z:p.x;float win=9;for(int i=1;i<4;i++)win=mn(win,winarch(fabsf(u)-.22f,p.y,i*1.75f+.2f,.14f,1.0f));
 int m=M_MARBLE;if(fmodf(p.y,.58f)<.09f)m=M_STONE;
 U(h,d,m);U(h,mx(win,fabsf(mx(a.x,a.z)-.73f)-.02f),M_WINDOW);
 for(int i=1;i<=4;i++)U(h,box(p,V(0,i*1.75f,0),V(.83f,.09f,.83f),.02f),M_MARBLE);
 U(h,box(p,V(0,7.5f,0),V(.9f,.12f,.9f),.03f),M_STONE);}
static void stanchion(v3 p,H*h){U(h,cyl(p,V(0,.06f,0),.32f,.06f,.03f),M_GOLD);U(h,cap(p,V(0,.1f,0),V(0,1.5f,0),.06f,.05f),M_GOLD);U(h,sph(p,V(0,1.62f,0),.14f),M_GOLD);}
static void magnifier(v3 p,H*h){v3 q=V(p.x,p.z,p.y);U(h,tor(q,V(0,0,0),.42f,.055f),M_GOLD);U(h,cap(p,V(0,-.45f,0),V(0,-.62f,0),.07f,.07f),M_GOLD);
 U(h,cap(p,V(0,-.62f,0),V(0,-1.25f,0),.085f,.11f),M_WOOD2);}
static void screwdriver(v3 p,H*h){U(h,cap(p,V(0,0,0),V(0,.34f,0),.08f,.07f),M_WOOD);U(h,tor(p,V(0,.35f,0),.05f,.025f),M_GOLD);U(h,cap(p,V(0,.35f,0),V(0,.85f,0),.028f,.022f),M_IRON);}

/* ---- 13 minutes: clockwork, the pillar, the plane ---- */
static void gearw(v3 p,H*h,int N){float r=hypotf(p.x,p.y),th=atan2f(p.y,p.x);float R=1.f;
 float tooth=clampf(cosf(th*N)*2.4f,-1,1)*(3.6f/N)*.5f;float d=(r-(R+tooth))*.75f;
 float a=th+6.2831853f/10;a-=floorf(a/(6.2831853f/5))*(6.2831853f/5);a-=6.2831853f/10;
 float win=mx(mx(.3f-r,r-.76f),.085f-fabsf(a)*r);d=mx(d,-win);d=mx(d,fabsf(p.z)-.075f);U(h,d,M_GOLD);
 U(h,mx(r-.2f,fabsf(p.z)-.14f)-.012f,M_GOLD);U(h,mx(fabsf(r-.84f)-.035f,fabsf(p.z)-.1f),M_GOLD);
 U(h,mx(r-.075f,fabsf(p.z)-.22f),M_IRON);}
static void dialm(v3 p,H*h){float r=hypotf(p.x,p.y);U(h,mx(r-1.f,fabsf(p.z)-.07f)-.01f,M_WHITE);
 U(h,hypotf(r-1.04f,p.z-.05f)-.085f,M_GOLD);U(h,hypotf(r-.9f,p.z-.07f)-.012f,M_IRON);
 float a=atan2f(p.x,p.y);float st=6.2831853f/12;int k=(int)floorf(a/st+.5f);float c=cosf(k*st),sn=sinf(k*st);
 v3 q=V(p.x*c-p.y*sn,p.x*sn+p.y*c,p.z);float big=(k%3)==0;
 U(h,box(q,V(0,big?.72f:.77f,.08f),V(big?.045f:.022f,big?.13f:.08f,.025f),.008f),M_IRON);
 float st2=6.2831853f/60;int m=(int)floorf(a/st2+.5f);float c2=cosf(m*st2),s2=sinf(m*st2);v3 w=V(p.x*c2-p.y*s2,p.x*s2+p.y*c2,p.z);
 U(h,box(w,V(0,.855f,.075f),V(.008f,.03f,.016f),.004f),M_IRON);
 U(h,mx(r-.07f,fabsf(p.z-.1f)-.06f)-.008f,M_GOLD);}
static void pillarm(v3 p,H*h,int cut){
 float core=box(p,V(0,4.1f,0),V(1.0f,4.1f,1.0f),.1f);
 float gr=fabsf(fmodf(p.y+.45f,1.15f)-.575f)-.545f;core=mx(core,mn(gr,.99f-mx(fabsf(p.x),fabsf(p.z))));
 H w={60,0};U(&w,core,p.y<3.55f?M_WOOD:M_STONE);
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(&w,box(a,V(0,.3f,0),V(1.2f,.3f,1.2f),.06f),M_WOOD2);U(&w,box(a,V(0,3.55f,0),V(1.1f,.1f,1.1f),.05f),M_WOOD2);
 U(&w,box(a,V(0,8.05f,0),V(1.18f,.16f,1.18f),.05f),M_STONE);U(&w,box(a,V(0,8.38f,0),V(1.34f,.17f,1.34f),.05f),M_STONE);
 /* raised panels of the wooden cladding */
 U(&w,box(V(a.x,p.y,a.z),V(0,1.95f,1.0f),V(.68f,1.05f,.06f),.05f),M_WOOD2);U(&w,box(V(a.x,p.y,a.z),V(1.0f,1.95f,0),V(.06f,1.05f,.68f),.05f),M_WOOD2);
 if(cut){float hole=box(p,V(0,2.05f,.75f),V(.8f,.98f,.95f),.06f);float nz_=sinf(p.x*23)*sinf(p.y*19)*sinf(p.z*29)*.025f;hole+=nz_;
   w.d=mx(w.d,-hole);if(hole<.1f&&p.z<1.02f)w.m=M_HOUSE;}
 U(h,w.d,w.m);}
static void lecternm(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,1.25f,0),V(.62f,1.25f,.42f),.06f),M_WOOD);U(h,box(a,V(.34f,1.2f,.42f),V(.18f,.9f,.04f),.03f),M_WOOD2);
 float c=cosf(.35f),s=sinf(.35f);v3 q=V(p.x,(p.y-2.62f)*c+p.z*s,-(p.y-2.62f)*s+p.z*c);U(h,box(q,V(0,0,0),V(.82f,.09f,.55f),.04f),M_WOOD2);
 U(h,box(p,V(0,.1f,0),V(.78f,.1f,.56f),.04f),M_WOOD2);
 U(h,cap(a,V(.3f,2.7f,.1f),V(.2f,3.35f,-.28f),.028f,.028f),M_IRON);U(h,ell(a,V(.2f,3.45f,-.3f),V(.11f,.16f,.11f)),M_IRON);U(h,tor(a,V(.2f,3.45f,-.3f),.11f,.02f),M_GOLD);}
static void ju52m(v3 p,H*h){ /* three engined airliner, nose to +x */
 float x=p.x,t=clampf((-x-.3f)/3.6f,0,1);v3 q=V(p.x,(p.y-t*.34f)/(1-.62f*t),p.z/(1-.7f*t));
 float fus=box(q,V(-.45f,0,0),V(3.35f,.56f,.5f),.34f)*.7f;fus=smin(fus,ell(p,V(2.85f,-.04f,0),V(.62f,.46f,.44f)),.18f);
 fus+=sinf(p.y*46)*.004f;U(h,fus,M_STONE);
 float az=fabsf(p.z);float sweep=az*.16f;float wg=mx(ell(V(p.x+sweep,p.y,p.z),V(.55f,-.34f,0),V(.95f-az*.07f,.13f,5.0f)),az-4.75f);
 wg+=sinf(p.x*42)*.0035f;U(h,wg,M_STONE);
 U(h,ell(p,V(-3.55f,.42f,0),V(.6f,.09f,1.75f)),M_STONE);U(h,smax(ell(p,V(-3.6f,.95f,0),V(.52f,.95f,.08f)),.42f-p.y,.05f),M_STONE);
 U(h,cap(p,V(3.3f,-.04f,0),V(3.72f,-.04f,0),.36f,.3f),M_IRON);U(h,sph(p,V(3.82f,-.04f,0),.11f),M_GOLD);
 v3 a=V(p.x,p.y,az);U(h,cap(a,V(.7f,-.42f,1.75f),V(1.55f,-.42f,1.75f),.3f,.25f),M_IRON);U(h,cap(a,V(.3f,-.42f,1.75f),V(.9f,-.42f,1.75f),.2f,.28f),M_STONE);
 U(h,cap(a,V(.75f,-.45f,1.15f),V(.95f,-1.3f,1.15f),.06f,.06f),M_IRON);
 v3 w=V(a.x-.95f,a.y+1.35f,a.z-1.15f);U(h,mx(hypotf(w.x,w.y)-.4f,fabsf(w.z)-.1f)-.03f,M_IRON);U(h,mx(hypotf(w.x,w.y)-.16f,fabsf(w.z)-.15f),M_STONE);
 for(int i=0;i<7;i++){U(h,box(a,V(1.6f-i*.52f,.16f,.5f),V(.13f,.14f,.035f),.04f),M_WINDOW);}
 U(h,box(a,V(2.45f,.3f,.34f),V(.22f,.12f,.14f),.05f),M_WINDOW);}
static void apropm(v3 p,H*h){ /* blades in yz, spins about x */
 float r=hypotf(p.y,p.z),th=atan2f(p.z,p.y);float st=6.2831853f/3;th-=floorf(th/st+.5f)*st;v3 q=V(p.x,r*cosf(th),r*sinf(th));
 U(h,ell(q,V(0,.55f,0),V(.035f,.58f,.11f)),M_IRON);U(h,sph(p,V(.04f,0,0),.14f),M_GOLD);}
static void mugm(v3 p,H*h){float r=hypotf(p.x,p.z);U(h,mx(r-.2f,fabsf(p.y-.25f)-.25f)-.012f,M_GOLD);
 for(int i=0;i<3;i++)U(h,tor(p,V(0,.07f+i*.18f,0),.208f,.014f),M_WHITE);
 U(h,ell(p,V(0,.52f,0),V(.22f,.1f,.22f)),M_CLOUD);U(h,sph(p,V(.08f,.58f,.05f),.09f),M_CLOUD);
 v3 q=V(p.x-.24f,p.y-.27f,p.z);U(h,hypotf(hypotf(q.x,q.y)-.13f,q.z)-.035f,M_WHITE);}
static void firem(v3 p,H*h){float n=sinf(p.x*7.1f+p.y*3)*sinf(p.y*8.3f+p.z*2)*sinf(p.z*6.7f+p.x*4);float d=len(p)-.82f-n*.24f;
 d=smin(d,sph(p,V(.6f,.35f,.1f),.38f),.15f);d=smin(d,sph(p,V(-.55f,.4f,-.15f),.42f),.15f);d=smin(d,sph(p,V(.1f,-.55f,.35f),.36f),.15f);d=smin(d,sph(p,V(-.15f,.75f,.3f),.3f),.12f);U(h,d*.8f,M_LAMP);}
static void ringm(v3 p,H*h){U(h,tor(p,V(0,0,0),1.f,.028f),M_LAMP);}
static void chunkm(v3 p,H*h){float d=box(p,V(0,0,0),V(.42f,.34f,.36f),.05f);
 d=mx(d,dot(p,nrm(V(.6f,.7f,.3f)))-.34f);d=mx(d,dot(p,nrm(V(-.8f,.2f,.55f)))-.36f);d=mx(d,dot(p,nrm(V(.1f,-.6f,-.8f)))-.33f);d=mx(d,dot(p,nrm(V(-.3f,.8f,-.5f)))-.3f);
 U(h,d+sinf(p.x*19)*sinf(p.y*23)*sinf(p.z*17)*.018f,M_STONE);}
static void cuckoom(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,0,0),V(.55f,.6f,.2f),.04f),M_WOOD);
 float roof=mx(mx(fabsf(dot(V(a.x,p.y-1.02f,0),nrm(V(.55f,.8f,0))))-.09f,a.x-.82f),fabsf(p.z-.04f)-.28f);roof=mx(roof,.42f-p.y);U(h,roof,M_WOOD2);
 U(h,mx(mx(a.x-.55f+(p.y-.6f)*.9f,fabsf(p.z)-.17f),fabsf(p.y-.75f)-.16f),M_WOOD);
 float r=hypotf(p.x,p.y+.06f);U(h,mx(r-.34f,fabsf(p.z-.22f)-.04f),M_WHITE);U(h,hypotf(r-.36f,p.z-.24f)-.04f,M_GOLD);
 U(h,cap(p,V(0,-.06f,.28f),V(.02f,.18f,.28f),.022f,.012f),M_IRON);U(h,cap(p,V(0,-.06f,.28f),V(.15f,-.1f,.28f),.022f,.012f),M_IRON);
 U(h,sph(p,V(0,.8f,.2f),.1f),M_GOLD);for(int i=-1;i<=1;i++)U(h,ell(p,V(i*.3f,-.72f,.12f),V(.09f,.14f,.09f)),M_WOOD2);}

/* ---------------- Alcatraz ---------------- */
static float fbm2(float x,float z){return sinf(x*1.3f+sinf(z*1.7f))*sinf(z*1.1f+x*.4f)*.6f+sinf(x*3.1f-z*2.3f)*sinf(z*2.9f+x*1.6f)*.3f+sinf(x*7.3f+z*5.1f)*.1f;}
static void islem(v3 p,H*h){float n=fbm2(p.x*.75f,p.z*.75f)+.45f*fbm2(p.x*2.2f+4,p.z*2.2f);
 float d=ell(p,V(0,-.6f,0),V(11.5f,2.9f,5.6f));d=smin(d,ell(p,V(-7.5f,-.5f,1.2f),V(5.5f,2.1f,3.6f)),.8f);d=smin(d,ell(p,V(6.5f,.0f,-.5f),V(6.5f,2.6f,4.2f)),.8f);
 d+=n*.55f;d=mx(d,p.y-2.2f-.18f*n);U(h,d*.7f,p.y>1.85f+.2f*n?M_GRASS:M_ROCK);
 for(int i=0;i<9;i++){float x=-10+i*2.45f,z=4.2f+sinf(i*2.7f)*1.1f-fabsf(x)*.08f;U(h,ell(p,V(x,-.1f,z),V(.7f+.3f*sinf(i*5.f),.55f+.3f*sinf(i*3.f),.6f))+n*.12f,M_ROCK);}}
static void cellhousem(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 float body=box(p,V(0,1.5f,0),V(5.6f,1.5f,1.6f),.03f);
 /* window grid cut into the long faces and ends */
 float wx=fabsf(fmodf(p.x+20.f,.72f)-.36f),wy=fabsf(fmodf(p.y+.14f,1.05f)-.6f);
 float win=mx(mx(wx-.17f,wy-.34f),mx(a.x-5.25f,1.5f-a.z));float winb=mx(mx(wx-.17f,wy-.34f),mx(a.x-5.25f,1.45f-a.z));
 body=mx(body,-win);U(h,body,M_STONE);U(h,mx(winb,a.z-1.56f),M_WINDOW);
 U(h,mx(mx(wx-.015f,a.y-2.75f),fabsf(a.z-1.57f)-.02f),M_IRON);
 U(h,box(p,V(0,3.08f,0),V(5.8f,.1f,1.75f),.03f),M_STONE);U(h,box(a,V(0,3.3f,1.66f),V(5.75f,.16f,.07f),.02f),M_STONE);U(h,box(a,V(5.7f,3.3f,0),V(.07f,.16f,1.7f),.02f),M_STONE);
 U(h,box(p,V(-1.2f,3.55f,0),V(2.4f,.42f,.9f),.04f),M_STONE);U(h,box(p,V(-1.2f,4.02f,0),V(2.55f,.08f,1.0f),.02f),M_ROOF);
 for(int i=0;i<6;i++)U(h,box(p,V(-3.0f+i*.72f,3.58f,.91f),V(.13f,.2f,.03f),.01f),M_WINDOW);
 U(h,box(p,V(3.6f,3.5f,.2f),V(.55f,.35f,.55f),.04f),M_STONE);
 for(int i=0;i<12;i++)U(h,box(V(p.x,p.y,fabsf(p.z)),V(-5.55f+i*1.01f,1.55f,1.62f),V(.07f,1.55f,.07f),.02f),M_STONE);}
static void lighthousem(v3 p,H*h){float r=hypotf(p.x,p.z),t=clampf(p.y/5.4f,0,1),R=.62f-.22f*t;
 U(h,mx(r-R,fabsf(p.y-2.7f)-2.7f)-.015f,M_WHITE);for(int i=0;i<4;i++)U(h,box(p,V(0,.9f+i*1.15f,R-.01f-(i*.03f)),V(.08f,.17f,.08f),.02f),M_WINDOW);
 U(h,cyl(p,V(0,5.45f,0),.68f,.07f,.02f),M_IRON);U(h,tor(p,V(0,5.85f,0),.64f,.025f),M_IRON);
 for(int i=0;i<12;i++){float a=i*.5236f;U(h,cap(p,V(cosf(a)*.64f,5.5f,sinf(a)*.64f),V(cosf(a)*.64f,5.85f,sinf(a)*.64f),.022f,.022f),M_IRON);}
 U(h,cyl(p,V(0,5.95f,0),.34f,.4f,.02f),M_LAMP);
 for(int i=0;i<8;i++){float a=i*.7854f;U(h,cap(p,V(cosf(a)*.36f,5.55f,sinf(a)*.36f),V(cosf(a)*.36f,6.35f,sinf(a)*.36f),.028f,.028f),M_IRON);}
 U(h,cap(p,V(0,6.42f,0),V(0,6.75f,0),.46f,.04f),M_ROOF);U(h,sph(p,V(0,6.86f,0),.07f),M_IRON);}
static void watertowerm(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(.85f,0,.85f),V(.55f,3.0f,.55f),.07f,.06f),M_IRON);
 U(h,cap(p,V(-.78f,.6f,.78f),V(.66f,2.1f,.66f),.03f,.03f),M_IRON);U(h,cap(p,V(.78f,.6f,.78f),V(-.66f,2.1f,.66f),.03f,.03f),M_IRON);
 U(h,cyl(p,V(0,3.75f,0),.95f,.7f,.08f),M_WOOD);for(int i=0;i<3;i++)U(h,tor(p,V(0,3.3f+i*.45f,0),.955f,.028f),M_IRON);
 U(h,cap(p,V(0,4.45f,0),V(0,4.95f,0),.98f,.03f),M_ROOF);}
static void bridgem(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,box(a,V(1.15f,5.0f,0),V(.28f,5.0f,.32f),.04f),M_ROOF);
 for(int i=0;i<4;i++)U(h,box(p,V(0,3.4f+i*1.95f,0),V(1.2f,.2f,.2f),.03f),M_ROOF);U(h,box(p,V(0,10.05f,0),V(1.5f,.22f,.36f),.03f),M_ROOF);U(h,box(p,V(0,.2f,0),V(1.8f,.35f,.7f),.05f),M_STONE);}
static void tubem(v3 p,H*h){U(h,cyl(p,V(0,0,0),.5f,.5f,.06f),M_IRON);}
static void cellfrontm(v3 p,H*h){
 float bars=mx(hypotf(fabsf(fmodf(p.x+2.0f+.21f,.42f)-.21f),p.z)-.052f,mx(fabsf(p.x)-1.95f,fabsf(p.y-3.0f)-2.95f));U(h,bars,M_IRON);
 U(h,box(p,V(0,.08f,0),V(2.05f,.09f,.11f),.02f),M_IRON);U(h,box(p,V(0,5.95f,0),V(2.05f,.1f,.11f),.02f),M_IRON);
 U(h,box(p,V(0,3.55f,0),V(2.0f,.07f,.075f),.02f),M_IRON);U(h,box(p,V(0,1.6f,0),V(2.0f,.055f,.065f),.02f),M_IRON);
 U(h,box(V(fabsf(p.x),p.y,p.z),V(2.02f,3.0f,0),V(.09f,3.0f,.1f),.02f),M_IRON);U(h,box(p,V(.62f,2.55f,.03f),V(.2f,.3f,.09f),.03f),M_IRON);}
static void spoonm(v3 p,H*h){float bowl=ell(p,V(0,.42f,0),V(.17f,.25f,.07f));bowl=mx(bowl,-ell(p,V(0,.42f,.075f),V(.14f,.21f,.07f)));U(h,bowl,M_IRON);
 U(h,cap(p,V(0,.22f,-.02f),V(0,-.15f,0),.03f,.038f),M_IRON);U(h,cap(p,V(0,-.15f,0),V(0,-.55f,0),.04f,.065f),M_IRON);}
static void ventm(v3 p,H*h){float d=box(p,V(0,0,0),V(.62f,.45f,.035f),.012f);
 float hx=fabsf(fmodf(p.x+10.f,.17f)-.085f),hy=fabsf(fmodf(p.y+10.f,.17f)-.085f);float hole=mx(mx(hx-.052f,hy-.052f),mx(fabsf(p.x)-.52f,fabsf(p.y)-.36f));U(h,mx(d,-hole),M_IRON);
 for(int i=0;i<4;i++)U(h,sph(p,V((i&1?.56f:-.56f),(i&2?.39f:-.39f),.035f),.028f),M_STONE);}
static void bellowsm(v3 p,H*h){float fold=fabsf(fmodf(p.x+10.f,.2f)-.1f)/.1f;float R=.34f+.14f*fold;
 float d=mx(mx(fabsf(p.y),fabsf(p.z))*.55f+hypotf(p.y,p.z)*.45f-R,fabsf(p.x)-.5f);U(h,d*.6f,((int)floorf((p.x+10.f)*10.f)&1)?M_CLOTH:M_CLOTH2);}
static void concendm(v3 p,H*h){float r=hypotf(p.y,p.z),an=atan2f(p.z,p.y);float hx=r*cosf(fabsf(fmodf(an+6.2832f,1.0472f)-.5236f));
 U(h,mx(hx-.52f,fabsf(p.x)-.09f)-.015f,M_WOOD);U(h,mx(fabsf(hx-.44f)-.018f,fabsf(p.x-.1f)-.012f),M_GOLD);
 for(int i=0;i<7;i++){float a=i*.8976f,rr=i<6?.24f:0;U(h,sph(p,V(.12f,cosf(a)*rr,sinf(a)*rr),.055f),M_WHITE);}}
static void raftm(v3 p,H*h){v3 q=V(mx(fabsf(p.x)-1.75f,0),p.y,p.z);float rr=hypotf(q.x,q.z)-1.05f;float d=hypotf(rr,p.y)-.46f;
 if(p.y<.35f){} float seam=fabsf(fmodf(p.x+10.f,.86f)-.43f);d+=(seam<.035f?.03f:0)+sinf(p.x*9)*sinf(p.z*11)*sinf(p.y*13)*.012f;
 U(h,d*.8f,((int)floorf((p.x+10.f)/.86f)&1)?M_CLOTH:M_CANVAS);
 U(h,box(p,V(0,-.3f,0),V(2.5f,.07f,.85f),.05f),M_CLOTH2);
 for(int i=0;i<10;i++){float x=-2.25f+i*.5f;U(h,tor(V(p.y,fabsf(p.z),p.x),V(.42f,1.05f,x),.07f,.018f),M_ROPE);}}
static void raincoatm(v3 p,H*h){float w=.34f+.16f*clampf(-p.y/1.0f+.3f,0,1);float d=box(V(p.x*(.45f/w),p.y,p.z),V(0,-.12f,0),V(.45f,.78f,.085f),.07f);
 v3 a=V(fabsf(p.x),p.y,p.z);d=smin(d,cap(a,V(.34f,.5f,0),V(.78f,-.3f,0),.13f,.1f),.08f);
 d=mx(d,-ell(p,V(0,.72f,0),V(.14f,.12f,.3f)));d+=sinf(p.x*17+p.y*5)*sinf(p.y*9)*.008f;U(h,d,M_CLOTH);
 U(h,cap(a,V(.03f,.34f,.09f),V(.26f,.66f,.07f),.06f,.045f),M_CLOTH2);for(int i=0;i<4;i++)U(h,sph(p,V(.06f,.25f-i*.27f,.095f),.035f),M_IRON);
 U(h,cap(p,V(0,.3f,.085f),V(0,-.85f,.085f),.012f,.012f),M_CLOTH2);}
static void paddlem(v3 p,H*h){U(h,cap(p,V(0,.3f,0),V(0,1.7f,0),.055f,.05f),M_WOOD);U(h,cap(p,V(-.13f,1.73f,0),V(.13f,1.73f,0),.055f,.055f),M_WOOD);
 U(h,box(p,V(0,-.08f,0),V(.24f,.45f,.035f),.03f),M_WOOD2);}
static void vestm(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);float d=box(a,V(.34f,-.2f,0),V(.26f,.6f,.17f),.14f);d=smin(d,cap(a,V(.3f,.38f,0),V(.12f,.66f,-.04f),.15f,.13f),.08f);d=smin(d,cap(p,V(-.14f,.68f,-.08f),V(.14f,.68f,-.08f),.13f,.13f),.08f);
 float seam=fabsf(fmodf(p.y+10.f,.4f)-.2f);d+=(seam<.022f?.025f:0);U(h,d,M_CANVAS);
 U(h,box(p,V(0,-.28f,.19f),V(.62f,.045f,.012f),.008f),M_ROPE);U(h,box(p,V(0,.12f,.19f),V(.62f,.045f,.012f),.008f),M_ROPE);}
static void chimneym(v3 p,H*h){float t=clampf(p.y/7.f,0,1),R=.62f-.16f*t;float r=hypotf(p.x,p.z);float d=mx(r-R,fabsf(p.y-3.5f)-3.5f);d=mx(d,-mx(r-R+.14f,6.0f-p.y));U(h,d,M_HOUSE);
 U(h,tor(p,V(0,6.95f,0),R-.03f,.09f),M_STONE);U(h,tor(p,V(0,6.55f,0),R+.02f,.05f),M_STONE);U(h,box(p,V(0,.3f,0),V(.8f,.3f,.8f),.05f),M_STONE);}
static void pastem(v3 p,H*h){float t=clampf((p.x+.5f),0,1);float d=ell(V(p.x,p.y/(.35f+.65f*(1-t)*.0f+1e-3f),p.z),V(0,0,0),V(.001f,.001f,.001f));(void)d;
 float ry=.05f+.15f*t,rz=.22f-.06f*t;float q=hypotf(p.y/ry,p.z/rz);float b=mx((q-1)*ry,fabsf(p.x)-.5f);U(h,b*.7f,M_WHITE);U(h,mx(b-.006f,fabsf(p.x-.02f)-.22f),M_BAND);
 U(h,box(p,V(-.52f,0,0),V(.04f,.045f,.23f),.012f),M_WHITE);U(h,mx(hypotf(p.y,p.z)-.085f,fabsf(p.x-.6f)-.085f)-.01f,M_BAND);}
static void rollm(v3 p,H*h){float r=hypotf(p.x,p.z);float d=mx(r-.34f,fabsf(p.y)-.3f)-.015f;d=mx(d,.12f-r);d+=(fabsf(fmodf(r+10.f,.045f)-.022f)<.006f&&fabsf(p.y)>.29f)?.006f:0;U(h,d,M_PAPER);
 U(h,mx(fabsf(r-.125f)-.02f,fabsf(p.y)-.31f),M_LEATHER);U(h,box(p,V(.15f,-.1f,.355f),V(.19f,.19f,.006f),.004f),M_PAPER);}
static void orbm(v3 p,H*h){U(h,sph(p,V(0,0,0),1.f),M_LAMP);}
static void blobm(v3 p,H*h){U(h,sph(p,V(0,0,0),1.f),M_CLOTH);}
/* ---------------- Jack the baboon and his railway (2026-12-28) ---------------- */
static inline float furn(v3 p,float a){return (sinf(p.x*29+sinf(p.y*17)*2.2f)*sinf(p.y*23+p.z*11)*sinf(p.z*31+p.x*5)+.5f*sinf(p.x*61)*sinf(p.y*53+p.z*7)*sinf(p.z*57))*a;}
static void bheadm(v3 p,H*h){ /* origin at neck, faces +z, about 1.6 high */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float cr=ell(p,V(0,.78,-.08),V(.6,.58,.6));
 float ruff=ell(a,V(.34,.52,-.14),V(.46,.52,.42));cr=smin(cr,ruff,.25f);
 cr=smin(cr,cap(p,V(0,.1,-.08),V(0,.55,-.08),.34f,.42f),.2f);
 cr=smin(cr,cap(a,V(.06,1.28,-.1),V(.2,1.42,-.34),.14f,.03f),.14f);
 cr+=furn(p,.011f);
 float eyeh=ell(a,V(.205,.86,.52),V(.16,.125,.2));cr=smax(cr,-eyeh,.05f);
 U(h,cr,M_FUR);
 /* bare face: orbits, long muzzle, brow ridge */
 float face=ell(p,V(0,.74,.34),V(.38,.34,.24));
 float muz=cap(p,V(0,.6,.42),V(0,.34,.98),.24f,.17f);
 muz=smin(muz,ell(a,V(.1,.5,.72),V(.15,.12,.3)),.1f);
 face=smin(face,muz,.14f);
 face=smax(face,-eyeh,.04f);
 face=smin(face,cap(a,V(.03,1.02,.6),V(.36,.97,.46),.085f,.06f),.07f);
 face=smin(face,cap(p,V(0,.98,.6),V(0,.6,.86),.06f,.075f),.08f);
 face=smax(face,-sph(a,V(.065,.4,1.14),.042f),.02f);
 face=smax(face,-cap(a,V(0,.27,1.1),V(.2,.37,.76),.014f,.012f),.02f);
 U(h,face,M_SKIN);
 U(h,sph(a,V(.065,.4,1.105),.03f),M_IRON);
 /* ears */
 float ear=ell(a,V(.66,.86,-.1),V(.11,.2,.17));ear=smax(ear,-ell(a,V(.71,.86,-.03),V(.08,.13,.11)),.02f);U(h,ear,M_SKIN);
 U(h,ell(a,V(.665,.86,-.06),V(.05,.11,.09)),M_LIP);
}
static void bjawm(v3 p,H*h){ /* lower jaw, hinge at the origin, extends +z */
 float j=cap(p,V(0,0,0),V(0,-.03,.58),.16f,.09f);j=smin(j,ell(p,V(0,-.02,.18),V(.24,.12,.24)),.1f);j=smax(j,p.y-.035f,.02f);U(h,j,M_SKIN);
 U(h,ell(p,V(0,.03,.34),V(.09,.02,.2)),M_TONGUE);v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,cap(a,V(.085,.02,.52),V(.082,.11,.53),.028f,.006f),M_TEETH);for(int i=0;i<3;i++)U(h,sph(a,V(.02f+i*.028f,.038f,.6f-i*.012f),.016f),M_TEETH);
}
static void btorsom(v3 p,H*h){ /* origin at the neck base, hips at y -2 */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float c=ell(p,V(0,-.58,-.04),V(.72,.66,.54));
 c=smin(c,ell(p,V(0,-1.35,.0),V(.5,.68,.42)),.3f);
 c=smin(c,ell(p,V(0,-1.84,-.02),V(.54,.36,.46)),.24f);
 c=smin(c,sph(a,V(.6,-.42,-.06),.27f),.2f);
 c=smin(c,cap(p,V(0,.05,-.1),V(0,-.5,-.18),.34f,.5f),.2f);
 c+=furn(p,.013f);
 U(h,c,M_FUR);
}
static void bupm(v3 p,H*h){float d=cap(p,V(0,.02,0),V(0,-1.12,0),.25f,.16f);d=smin(d,sph(p,V(0,-.04,0),.28f),.1f);d+=furn(p,.01f);U(h,d,M_FUR);}
static void bforem(v3 p,H*h){float d=cap(p,V(0,.02,0),V(0,-.94,0),.185f,.115f);d=smin(d,sph(p,V(0,-.18,0),.2f),.1f);d+=furn(p,.009f);U(h,d,M_FUR);
 U(h,cap(p,V(0,-.9,0),V(0,-1.02,0),.108f,.1f),M_SKIN);}
static void bthighm(v3 p,H*h){float d=cap(p,V(0,0,0),V(0,-.9,0),.34f,.2f);d=smin(d,sph(p,V(0,-.06,-.04),.36f),.12f);d+=furn(p,.01f);U(h,d,M_FUR);}
static void bshinm(v3 p,H*h){float d=cap(p,V(0,0,0),V(0,-.86,0),.2f,.1f);d+=furn(p,.008f);U(h,d,M_FUR);
 float f=ell(p,V(0,-.94,.16),V(.16,.1,.32));for(int i=-1;i<=1;i++)f=smin(f,cap(p,V(i*.08f,-.96f,.3f),V(i*.11f,-.99f,.56f),.05f,.035f),.04f);U(h,f,M_SKIN);}
static void btailm(v3 p,H*h){ /* root at origin, goes back (-z), up, then drops */
 float d=cap(p,V(0,0,0),V(0,.42,-.55),.16f,.13f);d=smin(d,cap(p,V(0,.42,-.55),V(0,.34,-1.05),.13f,.1f),.08f);
 d=smin(d,cap(p,V(0,.34,-1.05),V(0,-.35,-1.38),.1f,.075f),.08f);d=smin(d,cap(p,V(0,-.35,-1.38),V(0,-1.0,-1.45),.075f,.1f),.06f);d+=furn(p,.008f);U(h,d,M_FUR);}
static void trackm(v3 p,H*h){ /* 4 long along x, rail top at y .3 */
 v3 a=V(p.x,p.y,fabsf(p.z));
 for(int i=0;i<5;i++)U(h,box(a,V(-1.6f+i*.8f,.05f,0),V(.17f,.06f,1.05f),.02f),M_WOOD2);
 U(h,box(a,V(0,.25f,.66f),V(2.04f,.045f,.07f),.015f),M_IRON);U(h,box(a,V(0,.16f,.66f),V(2.04f,.07f,.025f),.008f),M_IRON);U(h,box(a,V(0,.11f,.66f),V(2.04f,.025f,.09f),.008f),M_IRON);}
static void leverm(v3 p,H*h){ /* pivot at origin, handle top at y 2.7 */
 U(h,box(p,V(0,1.1f,0),V(.07f,1.2f,.045f),.02f),M_IRON);U(h,cap(p,V(0,2.05f,0),V(0,2.75f,0),.085f,.105f),M_BAND);U(h,sph(p,V(0,2.82f,0),.14f),M_GOLD);
 U(h,cap(p,V(0,1.55f,.12f),V(0,2.25f,.16f),.03f,.03f),M_IRON);U(h,tor(p,V(0,1.5f,0),.1f,.035f),M_GOLD);U(h,cyl(V(p.x,p.z,p.y),V(0,0,0),.16f,.11f,.03f),M_GOLD);}
static void leverbasem(v3 p,H*h){ /* frame for five levers spaced .72 */
 U(h,box(p,V(0,-.1f,0),V(1.95f,.17f,.55f),.04f),M_WOOD);
 v3 a=V(p.x,p.y,fabsf(p.z));U(h,box(a,V(0,.14f,.3f),V(1.9f,.1f,.07f),.02f),M_IRON);
 for(int i=0;i<6;i++)U(h,box(a,V(-1.8f+i*.72f,.14f,0),V(.05f,.1f,.32f),.015f),M_IRON);
 for(int i=0;i<10;i++)U(h,sph(a,V(-1.8f+i*.4f,.25f,.3f),.035f),M_GOLD);}
static void sigpostm(v3 p,H*h){ /* base y 0, about 8 high */
 U(h,cap(p,V(0,0,0),V(0,7.6f,0),.17f,.11f),M_WHITE);U(h,cyl(p,V(0,.3f,0),.34f,.3f,.06f),M_IRON);
 for(int i=0;i<3;i++)U(h,tor(p,V(0,1.4f+i*1.3f,0),.165f-i*.012f,.04f),M_BAND);
 U(h,cap(p,V(0,7.6f,0),V(0,8.05f,0),.13f,.02f),M_BAND);U(h,sph(p,V(0,8.15f,0),.11f),M_GOLD);
 for(int s=-1;s<=1;s+=2)U(h,cap(p,V(s*.18f,.3f,-.34f),V(s*.18f,6.6f,-.34f),.028f,.028f),M_IRON);
 for(int i=0;i<19;i++)U(h,cap(p,V(-.18f,.5f+i*.32f,-.34f),V(.18f,.5f+i*.32f,-.34f),.022f,.022f),M_IRON);
 U(h,box(p,V(-.24f,6.5f,0),V(.16f,.24f,.16f),.05f),M_IRON);}
static void sigarmm(v3 p,H*h){ /* pivot at origin, arm toward +x */
 float d=box(p,V(1.15f,0,0),V(1.3f,.24f,.06f),.04f);U(h,d,M_BAND);U(h,box(p,V(1.85f,0,0),V(.14f,.255f,.072f),.01f),M_WHITE);
 U(h,cyl(V(p.x,p.z,p.y),V(0,0,0),.2f,.12f,.03f),M_GOLD);v3 q=V(p.x+.42f,p.z,p.y);U(h,tor(q,V(0,0,0),.2f,.05f),M_IRON);U(h,cyl(q,V(0,0,0),.18f,.025f,.01f),M_LAMP);
 U(h,cap(p,V(0,0,0),V(-.3f,0,0),.06f,.06f),M_IRON);}
static void cabinm(v3 p,H*h){ /* signal cabin seen from inside the yard: back wall, posts, roof; floor top y 0 */
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,-.14f,0),V(2.9f,.14f,1.6f),.04f),M_WOOD);
 float wall=box(p,V(0,2.2f,-1.5f),V(2.8f,2.2f,.09f),.03f);wall=mx(wall,-box(p,V(0,2.75f,-1.5f),V(2.42f,1.0f,.4f),.04f));
 wall+=(fabsf(fmodf(p.x+10,.42f)-.21f)<.018f?.018f:0);U(h,wall,M_HOUSE);
 U(h,box(a,V(1.22f,2.75f,-1.5f),V(.04f,1.0f,.05f),.01f),M_FRAME);U(h,box(p,V(0,3.32f,-1.5f),V(2.42f,.03f,.05f),.01f),M_FRAME);
 U(h,mx(box(p,V(0,2.75f,-1.44f),V(2.54f,1.12f,.07f),.02f),-box(p,V(0,2.75f,-1.44f),V(2.42f,1.0f,.3f),.02f)),M_FRAME);
 U(h,box(a,V(2.78f,2.2f,1.45f),V(.13f,2.25f,.13f),.03f),M_WOOD2);U(h,box(a,V(2.78f,2.2f,-1.45f),V(.14f,2.25f,.14f),.03f),M_WOOD2);
 U(h,box(p,V(0,4.45f,0),V(3.0f,.16f,1.75f),.05f),M_WOOD2);
 float roof=mx(mx(p.y-4.6f-(3.4f-fabsf(p.x))*.42f,4.55f-p.y),mx(fabsf(p.x)-3.4f,fabsf(p.z)-2.0f));
 U(h,roof+(fabsf(fmodf(p.x+10,.34f)-.17f)<.03f?.02f:0),M_ROOF);}
static void trolleym(v3 p,H*h){ /* deck top y .75, pushed from -x */
 U(h,box(p,V(0,.62f,0),V(1.25f,.11f,.72f),.04f),M_WOOD);v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,box(a,V(1.24f,.62f,0),V(.04f,.13f,.74f),.01f),M_IRON);U(h,box(a,V(0,.5f,.55f),V(1.05f,.06f,.06f),.02f),M_IRON);
 v3 q=V(a.x-.8f,p.z,p.y-.36f);U(h,tor(V(q.x,a.z-.66f,q.z),V(0,0,0),.29f,.07f),M_IRON);U(h,cyl(V(a.x-.8f,a.z-.66f,p.y-.36f),V(0,0,0),.1f,.09f,.03f),M_GOLD);
 for(int s=-1;s<=1;s+=2)U(h,cap(p,V(-1.15f,.7f,s*.55f),V(-1.62f,2.15f,s*.55f),.055f,.055f),M_IRON);
 U(h,cap(p,V(-1.62f,2.15f,-.66f),V(-1.62f,2.15f,.66f),.075f,.075f),M_WOOD2);}
static void peglegm(v3 p,H*h){ /* trouser end and wooden leg, from the knee (origin) toward +z */
 U(h,cap(p,V(0,0,-.05f),V(0,0,.25f),.3f,.27f),M_PANTS);U(h,tor(V(p.x,p.z,p.y),V(0,.25f,0),.24f,.055f),M_LEATHER);
 float d=cap(p,V(0,0,.25f),V(0,0,1.55f),.17f,.085f);U(h,d,M_WOOD);U(h,cap(p,V(0,0,1.55f),V(0,0,1.66f),.11f,.11f),M_IRON);}
static void acaciam(v3 p,H*h){ /* flat-topped thorn tree, about 6 high */
 float t=cap(p,V(0,0,0),V(.15f,2.6f,0),.3f,.18f);t=smin(t,cap(p,V(.15f,2.6f,0),V(-1.2f,4.4f,.3f),.15f,.07f),.1f);t=smin(t,cap(p,V(.15f,2.6f,0),V(1.5f,4.6f,-.2f),.15f,.07f),.1f);t=smin(t,cap(p,V(.1f,2.2f,0),V(.2f,4.9f,.4f),.1f,.05f),.1f);U(h,t,M_TRUNK);
 float c=ell(p,V(-1.3f,4.75f,.3f),V(1.5f,.45f,1.2f));c=smin(c,ell(p,V(1.55f,4.95f,-.2f),V(1.6f,.5f,1.3f)),.3f);c=smin(c,ell(p,V(.2f,5.3f,.3f),V(1.7f,.55f,1.4f)),.3f);
 c+=(sinf(p.x*9+sinf(p.z*5))*sinf(p.y*11)*sinf(p.z*10))*.13f;U(h,c*.8f,M_LEAF2);}
static void oxm(v3 p,H*h){ /* ox, faces +x */
 v3 a=V(p.x,p.y,fabsf(p.z));
 float b=ell(p,V(-.15,1.45,0),V(1.35f,.68f,.6f));b=smin(b,ell(p,V(.6f,1.7f,0),V(.6f,.6f,.52f)),.3f);
 b=smin(b,cap(a,V(.72f,1.2f,.32f),V(.76f,.14f,.34f),.22f,.11f),.1f);b=smin(b,cap(a,V(-1.05f,1.25f,.32f),V(-1.16f,.14f,.34f),.22f,.11f),.1f);
 b=smin(b,cap(p,V(.9f,1.75f,0),V(1.6f,1.7f,0),.42f,.27f),.2f);b=smin(b,cap(p,V(1.65f,1.72f,0),V(2.0f,1.28f,0),.28f,.17f),.1f);
 b=smin(b,cap(p,V(-1.45f,1.75f,0),V(-1.72f,.75f,0),.07f,.04f),.04f);U(h,b,M_LEATHER);
 U(h,cap(a,V(1.62f,1.95f,.2f),V(1.7f,2.1f,.62f),.09f,.06f),M_WAX);U(h,cap(a,V(1.7f,2.1f,.62f),V(1.95f,2.42f,.82f),.06f,.012f),M_WAX);
 U(h,ell(a,V(1.55f,1.8f,.36f),V(.09f,.1f,.2f)),M_LEATHER);U(h,ell(p,V(2.02f,1.25f,0),V(.17f,.14f,.19f)),M_LIP);
 U(h,sph(a,V(1.86f,1.72f,.2f),.07f),M_WHITE);U(h,sph(a,V(1.9f,1.72f,.25f),.042f),M_IRON);
 U(h,cap(a,V(.76f,.18f,.34f),V(.78f,.06f,.35f),.13f,.15f),M_IRON);U(h,cap(a,V(-1.16f,.18f,.34f),V(-1.14f,.06f,.35f),.13f,.15f),M_IRON);}
static void carriagem(v3 p,H*h){ /* ox wagon with a canvas hood, along x */
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,box(p,V(0,1.25f,0),V(1.9f,.3f,.75f),.05f),M_WOOD);U(h,box(a,V(0,1.62f,.76f),V(1.95f,.09f,.04f),.01f),M_BAND);
 float hood=mx(mx(hypotf(p.y-1.7f,p.z)-.92f,-(hypotf(p.y-1.7f,p.z)-.82f)),mx(fabsf(p.x)-1.6f,1.62f-p.y));
 hood+=(fabsf(fmodf(p.x+10,.8f)-.4f)<.05f?-.022f:0);U(h,hood*.8f,M_CANVAS);
 v3 q=V(a.x-1.25f,p.y-.68f,a.z-.88f);U(h,tor(V(q.x,q.z,q.y),V(0,0,0),.6f,.08f),M_WOOD2);U(h,cyl(V(q.x,q.z,q.y),V(0,0,0),.14f,.1f,.03f),M_IRON);
 for(int i=0;i<4;i++){float an=i*.785f;U(h,cap(q,V(cosf(an)*.6f,sinf(an)*.6f,0),V(-cosf(an)*.6f,-sinf(an)*.6f,0),.04f,.04f),M_WOOD);}
 U(h,cap(p,V(1.9f,1.15f,0),V(3.3f,1.05f,0),.06f,.05f),M_WOOD2);}
static void bottlem(v3 p,H*h){float r=hypotf(p.x,p.z);U(h,mx(r-.24f,fabsf(p.y-.4f)-.4f)-.02f,M_GLASS);U(h,cap(p,V(0,.78f,0),V(0,1.05f,0),.22f,.09f),M_GLASS);U(h,cap(p,V(0,1.05f,0),V(0,1.4f,0),.085f,.08f),M_GLASS);
 U(h,cyl(p,V(0,1.45f,0),.095f,.05f,.02f),M_GOLD);U(h,mx(r-.268f,fabsf(p.y-.42f)-.2f),M_PAPER);}
static void hipsm(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z);U(h,ell(p,V(0,-2.82f,-.03f),V(.97f,.6f,.66f)),M_PANTS);U(h,cap(a,V(.45f,-2.7f,-.05f),V(.46f,-3.2f,-.03f),.43f,.36f),M_PANTS);U(h,tor(V(p.x,p.y,p.z*1.45f),V(0,-2.42f,0),.84f,.085f),M_LEATHER);}
static void flagpolem(v3 p,H*h){U(h,cap(p,V(0,0,0),V(0,3.6f,0),.06f,.045f),M_WOOD2);U(h,sph(p,V(0,3.68f,0),.1f),M_GOLD);}
/* ---------------- a black pug and small props ---------------- */
static void linerm(v3 p,H*h){ /* winged eyeliner and a tiny nose stud, head coords */
 p.y+=.35f;v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,cap(a,V(.40f,1.17f,.815f),V(.51f,1.215f,.775f),.022f,.022f),M_IRON);
 U(h,cap(a,V(.51f,1.215f,.775f),V(.66f,1.345f,.665f),.022f,.006f),M_IRON);
 U(h,cap(a,V(.45f,1.13f,.79f),V(.56f,1.245f,.735f),.012f,.008f),M_IRON);
 U(h,sph(p,V(-.082f,.925f,.945f),.02f),M_WHITE);}
static void phonem(v3 p,H*h){ /* a pink phone, camera side +z */
 U(h,box(p,V(0,0,0),V(.46f,.92f,.065f),.06f),M_CLOTH2);
 U(h,box(p,V(.17f,.57f,.072f),V(.23f,.25f,.022f),.02f),M_LIP);
 U(h,sph(p,V(.25f,.68f,.07f),.085f),M_IRON);U(h,sph(p,V(.09f,.47f,.07f),.085f),M_IRON);U(h,sph(p,V(.04f,.71f,.085f),.028f),M_WHITE);}
static void flowerm(v3 p,H*h){ /* a flower: stem base at 0, bloom faces +z */
 U(h,cap(p,V(0,0,0),V(0,.95f,0),.04f,.035f),M_LEAF);
 U(h,ell(p,V(.14f,.38f,0),V(.17f,.07f,.05f)),M_LEAF);U(h,ell(p,V(-.14f,.55f,0),V(.17f,.07f,.05f)),M_LEAF);
 for(int i=0;i<6;i++){float an=i*1.0472f;U(h,ell(p,V(cosf(an)*.21f,1.05f+sinf(an)*.21f,.02f),V(.17f,.17f,.075f)),M_BAND);}
 U(h,ell(p,V(0,1.05f,.08f),V(.13f,.13f,.09f)),M_GOLD);}
static void heart3m(v3 p,H*h){v3 a=V(fabsf(p.x),p.y,p.z*1.7f);
 U(h,cap(a,V(.3f,.22f,0),V(0,-.45f,0),.4f,.06f)*.65f,M_BAND);}
static void pugbodym(v3 p,H*h){ /* faces +z, stands on y 0 with pugleg at the hips */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float b=ell(p,V(0,.92f,-.28f),V(.68f,.6f,.9f));b=smin(b,ell(p,V(0,1.05f,.34f),V(.7f,.68f,.56f)),.28f);
 b=smin(b,cap(p,V(0,1.2f,.36f),V(0,1.55f,.55f),.46f,.38f),.2f);b=smin(b,sph(a,V(.4f,.9f,-.7f),.34f),.16f);
 b+=sinf(p.x*31+sinf(p.y*13)*2)*sinf(p.y*29)*sinf(p.z*27)*.005f;U(h,b,M_COAT);
 {v3 c=V(p.x,(p.y-1.5f)*.83f-(p.z-.5f)*.55f,(p.y-1.5f)*.55f+(p.z-.5f)*.83f);U(h,tor(c,V(0,0,0),.43f,.075f),M_BAND);}
 U(h,sph(p,V(0,1.13f,.93f),.11f),M_GOLD);
 U(h,tor(V(p.y,p.x-p.z*.0f,p.z),V(1.5f,.05f,-1.02f),.2f,.11f),M_COAT);
 U(h,cap(p,V(0,1.25f,-.95f),V(0,1.4f,-1.1f),.14f,.11f),M_COAT);}
static void puglegm(v3 p,H*h){ /* hip at the origin, paw 0.72 below */
 U(h,smin(cap(p,V(0,.02f,0),V(0,-.56f,.02f),.23f,.16f),ell(p,V(0,-.6f,.09f),V(.19f,.12f,.25f)),.1f),M_COAT);
 for(int i=-1;i<=1;i++)U(h,sph(p,V(i*.085f,-.63f,.3f),.05f),M_COAT);}
static void pugheadm(v3 p,H*h){ /* neck at the origin, faces +z */
 v3 a=V(fabsf(p.x),p.y,p.z);
 float s=ell(p,V(0,.48f,.06f),V(.76f,.64f,.62f));s=smin(s,sph(a,V(.34f,.24f,.34f),.33f),.16f);
 s=smax(s,-cap(a,V(.0f,.82f,.7f),V(.3f,.9f,.62f),.022f,.022f),.03f);
 s=smax(s,-cap(a,V(.0f,.96f,.62f),V(.22f,1.02f,.55f),.018f,.018f),.025f);
 s=smax(s,-ell(a,V(.3f,.55f,.68f),V(.2f,.19f,.14f)),.04f);
 s+=sinf(p.x*33+sinf(p.y*13)*2)*sinf(p.y*31)*sinf(p.z*29)*.004f;U(h,s,M_COAT);
 {float m=smin(ell(p,V(0,.2f,.62f),V(.36f,.23f,.24f)),sph(a,V(.17f,.2f,.68f),.2f),.08f);
  m=smax(m,-cap(p,V(0,.3f,.9f),V(0,.1f,.9f),.014f,.014f),.02f);U(h,m,M_LEATHER);}
 U(h,ell(p,V(0,.37f,.85f),V(.155f,.105f,.11f)),M_BOOT);
 U(h,sph(a,V(.07f,.36f,.945f),.032f),M_IRON);
 U(h,sph(a,V(.3f,.55f,.56f),.185f),M_WHITE);U(h,sph(a,V(.285f,.545f,.655f),.125f),M_IRON);
 U(h,sph(a,V(.34f,.605f,.765f),.038f),M_WHITE);U(h,sph(a,V(.25f,.5f,.775f),.017f),M_WHITE);
 {float e=cap(a,V(.48f,.98f,.02f),V(.84f,.82f,.12f),.17f,.14f);e=smin(e,cap(a,V(.84f,.82f,.12f),V(.82f,.44f,.28f),.14f,.035f),.06f);U(h,e,M_LEATHER);}}
static void pugtonguem(v3 p,H*h){U(h,smax(ell(p,V(0,-.01f,.8f),V(.12f,.14f,.055f)),-cap(p,V(0,.1f,.86f),V(0,-.08f,.87f),.008f,.008f),.015f),M_TONGUE);}

/* ================= Cottingley fairies and Samoa ================= */
static float ell2(float x,float y,float cx,float cy,float rx,float ry,float an){float c=cosf(an),s=sinf(an),dx=x-cx,dy=y-cy;float u=(dx*c+dy*s)/rx,v=(-dx*s+dy*c)/ry;return (hypotf(u,v)-1)*mn(rx,ry);}
static void fwingm(v3 p,H*h){ /* a right fairy wing in the xy plane, root at the origin */
 float up=ell2(p.x,p.y,.78f,.52f,.92f,.42f,.58f),lo=ell2(p.x,p.y,.58f,-.32f,.6f,.28f,-.52f);float d=mn(up,lo);
 float slab=fabsf(p.z)-.028f;
 U(h,mx(d,slab),M_LAMP);
 U(h,mx(fabsf(d+.012f)-.034f,fabsf(p.z)-.042f),M_GOLD);
 {float vein=mn(mn(cap(p,V(0,0,0),V(1.3f,.9f,0),.018f,.008f),cap(p,V(.1f,.05f,0),V(1.45f,.55f,0),.014f,.006f)),cap(p,V(0,0,0),V(.95f,-.55f,0),.016f,.007f));U(h,vein,M_GOLD);}}
static void cutfairym(v3 p,H*h){ /* a flat cardboard fairy, feet at y 0, about 2.3 tall */
 float x=p.x,y=p.y;
 static const float DR[]={-.12f,1.42f,.12f,1.42f,.24f,1.05f,.56f,.5f,.3f,.58f,.16f,.44f,-.02f,.6f,-.22f,.46f,-.34f,.62f,-.58f,.55f,-.24f,1.05f};
 float dress=poly(x,y,DR,11);
 float head=hypotf(x-.02f,y-1.72f)-.21f;
 float hairs=mn(ell2(x,y,-.06f,1.82f,.25f,.2f,.3f),ell2(x,y,-.3f,1.62f,.34f,.11f,.7f));
 float arms=mn(mn(cap(V(x,y,0),V(-.1f,1.36f,0),V(-.55f,1.58f,0),.06f,.045f),cap(V(x,y,0),V(-.55f,1.58f,0),V(-.78f,1.92f,0),.045f,.035f)),
   mn(cap(V(x,y,0),V(.1f,1.36f,0),V(.55f,1.2f,0),.06f,.045f),cap(V(x,y,0),V(.55f,1.2f,0),V(.86f,1.42f,0),.045f,.035f)));
 float legs_=mn(mn(cap(V(x,y,0),V(-.12f,.62f,0),V(-.2f,.04f,0),.07f,.035f),cap(V(x,y,0),V(.12f,.62f,0),V(.34f,.26f,0),.07f,.05f)),cap(V(x,y,0),V(.34f,.26f,0),V(.66f,.3f,0),.05f,.025f));
 float wing=mn(mn(ell2(x,y,.6f,1.66f,.56f,.24f,.55f),ell2(x,y,.54f,1.12f,.36f,.17f,-.45f)),mn(ell2(x,y,-.62f,1.22f,.46f,.19f,-.5f),ell2(x,y,-.5f,.88f,.28f,.13f,.45f)));
 float all=mn(mn(dress,head),mn(mn(hairs,arms),mn(legs_,wing)));
 U(h,mx(all,fabsf(p.z)-.03f),M_PAPER);
 U(h,mx(mn(hairs,fabsf(wing)-.018f),fabsf(p.z)-.042f),M_LEATHER);
 U(h,mx(mn(mn(fabsf(dress+.02f)-.014f,cap(V(x,y,0),V(-.06f,1.3f,0),V(-.3f,.64f,0),.012f,.012f)),cap(V(x,y,0),V(.08f,1.3f,0),V(.26f,.64f,0),.012f,.012f)),fabsf(p.z)-.042f),M_LEATHER);
 U(h,sph(p,V(.09f,1.74f,.04f),.028f),M_IRON);}
static void boxcamm(v3 p,H*h){ /* 1917 box camera, lens toward +z, centre at origin */
 U(h,box(p,V(0,0,0),V(.62f,.52f,.66f),.07f),M_IRON);
 U(h,box(p,V(0,0,.67f),V(.52f,.42f,.03f),.02f),M_LEATHER);
 {v3 q=V(p.x,p.z,p.y);U(h,cyl(q,V(0,.76f,0),.26f,.09f,.03f),M_GOLD);U(h,cyl(q,V(0,.86f,0),.17f,.06f,.02f),M_IRON);U(h,sph(p,V(0,0,.9f),.1f),M_GEM);}
 U(h,box(p,V(.34f,.28f,.7f),V(.09f,.08f,.03f),.02f),M_GLASS);
 U(h,cap(p,V(-.34f,.52f,0),V(-.24f,.72f,0),.05f,.05f),M_LEATHER);U(h,cap(p,V(-.24f,.72f,0),V(.24f,.72f,0),.055f,.055f),M_LEATHER);U(h,cap(p,V(.24f,.72f,0),V(.34f,.52f,0),.05f,.05f),M_LEATHER);
 U(h,sph(p,V(.64f,.1f,.2f),.1f),M_GOLD);}
static void shroomm(v3 p,H*h){ /* toadstool, base at y 0, about 1.2 tall */
 U(h,cap(p,V(0,0,0),V(0,.75f,0),.2f,.13f),M_WAX);
 float c=mx(ell(p,V(0,.74f,0),V(.62f,.48f,.62f)),.72f-p.y);U(h,c-.015f,M_BAND);
 static const float D[][3]={{0,1.21f,0},{.34f,1.07f,.24f},{-.38f,1.05f,.18f},{.08f,1.0f,.5f},{-.2f,1.05f,-.4f},{.42f,.96f,-.22f},{-.1f,.89f,.56f},{.52f,.87f,.12f},{-.53f,.87f,-.1f}};
 for(int i=0;i<9;i++)U(h,sph(p,V(D[i][0],D[i][1],D[i][2]),.075f),M_WHITE);}
static void falem(v3 p,H*h){ /* Samoan open house: stone floor, ring of posts, high thatched dome */
 float r=hypotf(p.x,p.z),an=atan2f(p.z,p.x);
 U(h,mx(r-2.45f,fabsf(p.y-.18f)-.18f)-.03f,M_STONE);
 {float st=fmodf(an+6.2832f,.628318f)-.314159f;U(h,mx(mx(hypotf(r*sinf(st),r*cosf(st)-2.0f)-.09f,-p.y+.3f),p.y-2.05f),M_WOOD);}
 U(h,mx(r-2.3f,fabsf(p.y-2.02f)-.09f),M_WOOD2);
 {float d=mx(ell(p,V(0,2.05f,0),V(2.6f,1.85f,2.6f)),2.05f-p.y);d+=sinf(p.y*17)*.02f+sinf(an*46)*.012f;U(h,d*.8f,M_ROPE);}
 U(h,cap(p,V(0,3.82f,0),V(0,4.2f,0),.12f,.03f),M_WOOD2);}
#include "buzludzha.h"
#include "chernobyl.h"
#include "newyear.h"
#include "niagara.h"
static H part_map(const Part*q,v3 p){H h={60,0};switch(q->fn){
 case 237:catm(p,&h);break;case 238:ratm(p,&h);break;case 239:mittenm(p,&h);break;case 240:warmpanm(p,&h);break;case 241:timestowerm(p,&h);break;
 case 242:cliffm(p,&h);break;case 243:steamerm(p,&h);break;case 244:stovem(p,&h);break;case 245:fpanm(p,&h);break;case 246:omelm(p,&h);break;case 247:chefhatm(p,&h);break;case 248:blindm(p,&h);break;case 249:sackm(p,&h);break;case 250:barrowm(p,&h);break;case 251:bootm(p,&h);break;case 252:dbodym(p,&h);break;case 253:dheadm(p,&h);break;case 254:dflegm(p,&h);break;case 255:dhlegm(p,&h);break;case 256:dtailm(p,&h);break;case 257:lizziem(p,&h);break;case 258:gaspumpm(p,&h);break;case 259:doghousem(p,&h);break;case 260:bigkeym(p,&h);break;
 case 0:head(p,&h,q->a,q->b);break;case 1:eyeball(p,&h);break;case 2:lid_up(p,&h,q->a);break;case 3:lid_down(p,&h);break;case 4:brow(p,&h,q->a);break;
 case 5:hair(p,&h,q->a);break;case 6:facial(p,&h,q->a);break;case 7:hat(p,&h,q->a);break;case 8:torso(p,&h,q->a);break;case 9:neck(p,&h);break;
 case 10:legs(p,&h);break;case 11:skirt(p,&h);break;case 12:upper(p,&h);break;case 13:upper_puff(p,&h);break;case 14:fore(p,&h,q->a);break;case 15:hand(p,&h,q->a);break;
 case 16:coin(p,&h);break;case 17:pouch(p,&h);break;case 18:suitcase(p,&h);break;case 19:scepter(p,&h);break;case 20:lantern(p,&h);break;case 21:candle(p,&h);break;
 case 22:crate(p,&h);break;case 23:barrel(p,&h);break;case 24:ship(p,&h);break;case 25:palm(p,&h);break;case 26:rock(p,&h);break;case 27:tent(p,&h);break;
 case 28:lamppost(p,&h);break;case 29:house(p,&h,q->a);break;case 30:column(p,&h);break;case 31:counter(p,&h);break;case 32:dome(p,&h);break;case 33:cloud(p,&h);break;case 34:roller(p,&h);break;case 35:plank(p,&h);break;case 36:pframe(p,&h);break;case 37:flame(p,&h);break;case 38:truck(p,&h);break;case 39:rowboat(p,&h);break;case 40:fish(p,&h);break;case 41:pine(p,&h);break;case 42:palace(p,&h);break;case 43:bulb(p,&h);break;case 44:ball(p,&h);break;case 45:chandelier(p,&h);break;
 case 46:course(p,&h,q->a);break;case 47:pyramid(p,&h);break;case 48:sphinx(p,&h);break;case 49:statue(p,&h);break;case 50:stathead(p,&h);break;case 51:kilt(p,&h);break;
 case 52:wallseg(p,&h);break;case 53:tower(p,&h);break;case 54:ridge(p,&h);break;case 55:peak(p,&h);break;case 56:claysoldier(p,&h);break;case 57:horse(p,&h);break;case 58:globe(p,&h);break;case 59:bowl(p,&h);break;case 60:brickm(p,&h);break;case 61:forerobe(p,&h);break;
 case 62:tajbody(p,&h);break;case 63:tajdome(p,&h);break;case 64:chhatri(p,&h);break;case 65:minaret(p,&h);break;case 66:plinth(p,&h);break;case 67:cypress(p,&h);break;case 68:bush(p,&h);break;case 69:fortwall(p,&h);break;case 70:jharokha(p,&h);break;case 71:cenotaph(p,&h);break;
 case 72:elebody(p,&h);break;case 73:eleleg(p,&h);break;case 74:eletrunk(p,&h);break;case 75:eleear(p,&h);break;case 76:birdbody(p,&h);break;case 77:birdwing(p,&h);break;case 78:thigh(p,&h);break;case 79:shin(p,&h);break;case 80:petal(p,&h);break;
 case 81:goldframe(p,&h);break;case 82:louvrebay(p,&h);break;case 83:louvrepav(p,&h);break;case 84:eiffel(p,&h);break;case 85:ironhook(p,&h);break;case 86:glasses(p,&h);break;case 87:coattail(p,&h);break;case 88:easel(p,&h);break;case 89:stairs(p,&h);break;case 90:doorleaf(p,&h);break;case 91:doorknob(p,&h);break;case 92:doorframe(p,&h);break;case 93:trunkbox(p,&h);break;case 94:trunklid(p,&h);break;case 95:bedm(p,&h);break;case 96:loco(p,&h);break;case 97:wagon(p,&h);break;case 98:trainwheel(p,&h);break;case 99:duomo(p,&h);break;case 100:campanile(p,&h);break;case 101:stanchion(p,&h);break;case 102:magnifier(p,&h);break;case 103:screwdriver(p,&h);break;case 104:gearw(p,&h,q->a);break;case 105:dialm(p,&h);break;case 106:pillarm(p,&h,q->a);break;case 107:lecternm(p,&h);break;case 108:ju52m(p,&h);break;case 109:apropm(p,&h);break;case 110:mugm(p,&h);break;case 111:firem(p,&h);break;case 112:ringm(p,&h);break;case 113:chunkm(p,&h);break;case 114:cuckoom(p,&h);break;case 115:islem(p,&h);break;case 116:cellhousem(p,&h);break;case 117:lighthousem(p,&h);break;case 118:watertowerm(p,&h);break;case 119:bridgem(p,&h);break;case 120:tubem(p,&h);break;case 121:cellfrontm(p,&h);break;case 122:spoonm(p,&h);break;case 123:ventm(p,&h);break;case 124:bellowsm(p,&h);break;case 125:concendm(p,&h);break;case 126:raftm(p,&h);break;case 127:raincoatm(p,&h);break;case 128:paddlem(p,&h);break;case 129:vestm(p,&h);break;case 130:chimneym(p,&h);break;case 131:pastem(p,&h);break;case 132:rollm(p,&h);break;case 133:orbm(p,&h);break;case 134:blobm(p,&h);break;case 135:moonballm(p,&h);break;case 136:batwingm(p,&h);break;case 137:beaverm(p,&h);break;case 138:ugoatm(p,&h);break;case 139:bisonm(p,&h);break;case 140:crystalm(p,&h);break;case 141:lensm(p,&h);break;case 142:scopem(p,&h);break;case 143:furtorsom(p,&h);break;case 144:bheadm(p,&h);break;case 145:bjawm(p,&h);break;case 146:btorsom(p,&h);break;case 147:bupm(p,&h);break;case 148:bforem(p,&h);break;case 149:bthighm(p,&h);break;case 150:bshinm(p,&h);break;case 151:btailm(p,&h);break;case 152:trackm(p,&h);break;case 153:leverm(p,&h);break;case 154:leverbasem(p,&h);break;case 155:sigpostm(p,&h);break;case 156:sigarmm(p,&h);break;case 157:cabinm(p,&h);break;case 158:trolleym(p,&h);break;case 159:peglegm(p,&h);break;case 160:acaciam(p,&h);break;case 161:oxm(p,&h);break;case 162:carriagem(p,&h);break;case 163:bottlem(p,&h);break;case 164:flagpolem(p,&h);break;case 165:hipsm(p,&h);break;case 166:linerm(p,&h);break;case 167:phonem(p,&h);break;case 168:flowerm(p,&h);break;case 169:heart3m(p,&h);break;case 170:pugbodym(p,&h);break;case 171:puglegm(p,&h);break;case 172:pugheadm(p,&h);break;case 173:pugtonguem(p,&h);break;case 174:fwingm(p,&h);break;case 175:cutfairym(p,&h);break;case 176:boxcamm(p,&h);break;case 177:shroomm(p,&h);break;case 178:falem(p,&h);break;
 case 179:bz_body(p,&h);break;case 180:bz_roofw(p,&h);break;case 181:bz_cap(p,&h);break;case 182:bz_ribw(p,&h);break;case 183:bz_entry(p,&h);break;case 184:bz_stairs(p,&h);break;case 185:bz_tower(p,&h);break;case 186:bz_star(p,&h);break;case 187:bz_shard(p,&h);break;case 188:bz_slab(p,&h);break;case 189:bz_rifle(p,&h);break;case 190:bz_man(p,&h);break;case 191:bz_manup(p,&h);break;case 192:bz_worker(p,&h);break;case 193:bz_workerup(p,&h);break;case 194:bz_rebel(p,&h);break;case 195:bz_soldier(p,&h);break;case 196:bz_chute(p,&h);break;case 197:bz_crane(p,&h);break;case 198:bz_scaffold(p,&h);break;case 199:bz_detonator(p,&h);break;case 200:bz_plunger(p,&h);break;case 201:bz_dynamite(p,&h);break;case 202:bz_envelope(p,&h);break;
 case 203:cn_console(p,&h);break;case 204:cn_panel(p,&h);break;case 205:cn_button(p,&h);break;case 206:cn_guard(p,&h);break;case 207:cn_lid(p,&h);break;case 208:cn_shield(p,&h);break;case 209:cn_core(p,&h);break;case 210:cn_rod(p,&h);break;case 211:cn_graphite(p,&h);break;case 212:cn_chimney(p,&h);break;case 213:cn_block(p,&h);break;case 214:cn_blockx(p,&h);break;case 215:cn_turbine(p,&h);break;case 216:cn_apart(p,&h);break;case 217:cn_ferris(p,&h);break;case 218:cn_ferrisleg(p,&h);break;case 219:cn_cabin(p,&h);break;case 220:cn_bus(p,&h);break;case 221:cn_firetruck(p,&h);break;case 222:cn_valve(p,&h);break;case 223:cn_pipe(p,&h);break;case 224:cn_elephant(p,&h);break;case 225:cn_geiger(p,&h);break;case 226:cn_shovel(p,&h);break;case 227:cn_apron(p,&h);break;case 228:cn_tank(p,&h);break;case 229:cn_case(p,&h);break;case 230:cn_sarc(p,&h);break;case 231:cn_arch(p,&h);break;case 232:cn_archhole(p,&h);break;case 233:cn_pine(p,&h);break;case 234:cn_tree(p,&h);break;case 235:cn_wolf(p,&h);break;case 236:cn_horse(p,&h);break;}
 return h;}
static int make_parts(Part*P){int n=0;
 #define ADD(nm,f,a_,b_,x0,y0,z0,x1,y1,z1,v) do{Part*q=&P[n++];snprintf(q->name,32,nm);q->fn=f;q->a=a_;q->b=b_;q->lo[0]=x0;q->lo[1]=y0;q->lo[2]=z0;q->hi[0]=x1;q->hi[1]=y1;q->hi[2]=z1;q->vs=v;}while(0)
 const char*sh[4]={"m","f","o","c"};
 for(int s=0;s<4;s++)for(int m=0;m<8;m++){ADD("x",0,s,m,-.95f,-.25f,-.85f,.95f,1.75f,1.15f,.0135f);snprintf(P[n-1].name,32,"head_%s%d",sh[s],m);}
 ADD("eye",1,0,0,-.2f,-.2f,-.2f,.2f,.2f,.2f,.008f);
 ADD("lidu",2,0,0,-.24f,-.04f,-.22f,.24f,.22f,.24f,.006f);ADD("lidu_f",2,1,0,-.24f,-.04f,-.22f,.24f,.22f,.24f,.006f);ADD("lidd",3,0,0,-.22f,-.22f,-.22f,.22f,.03f,.22f,.006f);
 ADD("brow",4,0,0,-.3f,-.13f,-.19f,.3f,.13f,.08f,.008f);ADD("brow_thin",4,1,0,-.3f,-.13f,-.19f,.3f,.13f,.08f,.007f);ADD("brow_thick",4,2,0,-.3f,-.15f,-.2f,.3f,.15f,.1f,.009f);
 for(int k=0;k<8;k++){ADD("x",5,k,0,-1.15f,-.3f,-1.2f,1.15f,2.15f,.95f,.016f);snprintf(P[n-1].name,32,"hair%d",k);}
 ADD("hair8",5,8,0,-1.15f,-2.3f,-1.2f,1.15f,2.3f,1.05f,.018f);
 ADD("torso_hoodie",8,13,0,-1.75f,-3.35f,-1.2f,1.75f,.4f,.95f,.0165f);ADD("torso_tee",8,14,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.0165f);
 ADD("fore_hood",14,3,0,-.32f,-1.18f,-.32f,.32f,.27f,.32f,.012f);ADD("fore_bare",14,4,0,-.32f,-1.18f,-.32f,.32f,.27f,.32f,.012f);
 ADD("liner",166,0,0,-.75f,.45f,.55f,.75f,1.1f,1.0f,.006f);ADD("phone",167,0,0,-.5f,-.95f,-.09f,.5f,.95f,.17f,.01f);
 ADD("flower",168,0,0,-.42f,-.05f,-.12f,.42f,1.48f,.2f,.01f);ADD("heart3d",169,0,0,-.75f,-.55f,-.28f,.75f,.68f,.28f,.016f);
 ADD("pugbody",170,0,0,-.85f,.2f,-1.35f,.85f,2.05f,1.15f,.018f);ADD("pugleg",171,0,0,-.26f,-.75f,-.26f,.26f,.27f,.38f,.012f);
 ADD("pughead",172,0,0,-1.05f,-.15f,-.62f,1.05f,1.18f,1.02f,.012f);ADD("pugtongue",173,0,0,-.15f,-.17f,.72f,.15f,.16f,.88f,.007f);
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
 ADD("torso_suit",8,5,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.0165f);ADD("furcap",7,6,0,-1.0f,1.4f,-1.1f,1.0f,2.3f,.95f,.012f);
 ADD("nemes",7,7,0,-1.4f,-.9f,-1.1f,1.4f,2.1f,1.05f,.013f);
 ADD("torso_bare",8,7,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.02f);
 ADD("torso_egypt",8,6,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.0165f);ADD("kilt",51,0,0,-1.2f,-5.35f,-1.0f,1.2f,-2.05f,.95f,.022f);
 ADD("course8",46,8,0,-1.04f,-.03f,-1.04f,1.04f,1.03f,1.04f,.016f);ADD("course14",46,14,0,-1.04f,-.03f,-1.04f,1.04f,1.03f,1.04f,.015f);
 ADD("pyramid",47,0,0,-1.04f,-.04f,-1.04f,1.04f,1.31f,1.04f,.014f);ADD("sphinx",48,0,0,-1.65f,-.1f,-3.95f,1.65f,3.95f,3.95f,.032f);
 ADD("statue",49,0,0,-.84f,-.05f,-.9f,.84f,2.55f,1.2f,.014f);ADD("stathead",50,0,0,-.45f,-.12f,-.42f,.45f,1.42f,.42f,.008f);
 ADD("mian",7,8,0,-.95f,.9f,-1.2f,.95f,2.1f,1.2f,.012f);ADD("straw",7,9,0,-1.4f,1.2f,-1.45f,1.4f,2.3f,1.35f,.016f);
 ADD("torso_robe",8,8,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.015f);
 ADD("wall",52,0,0,-1.23f,-1.55f,-.8f,1.23f,2.5f,.8f,.028f);ADD("tower",53,0,0,-1.55f,-1.65f,-1.55f,1.55f,6.5f,1.55f,.034f);
 ADD("ridge",54,0,0,-14.1f,-6.1f,-7.1f,14.1f,3.0f,7.1f,.09f);ADD("peak",55,0,0,-1.03f,-.03f,-1.03f,1.03f,1.12f,1.03f,.016f);
 ADD("clay",56,0,0,-.95f,-.03f,-.6f,.95f,4.35f,.75f,.022f);ADD("horse",57,0,0,-2.2f,.1f,-.65f,2.2f,4.25f,.65f,.03f);
 ADD("globe",58,0,0,-2.05f,-2.05f,-2.05f,2.05f,2.05f,2.05f,.025f);ADD("bowl",59,0,0,-1.05f,-1.1f,-1.05f,1.05f,.6f,1.05f,.011f);
 ADD("brick",60,0,0,-.53f,-.23f,-.28f,.53f,.23f,.28f,.015f);ADD("fore_robe",61,0,0,-.45f,-1.16f,-.45f,.45f,.27f,.45f,.012f);
 ADD("turban",7,10,0,-1.0f,1.2f,-1.05f,1.0f,2.3f,1.0f,.014f);ADD("turban_royal",7,11,0,-1.0f,1.2f,-1.05f,1.0f,2.75f,1.1f,.012f);ADD("veil",7,12,0,-1.15f,-1.15f,-1.6f,1.15f,1.95f,1.05f,.013f);
 ADD("beard_neat",6,3,0,-.82f,-.3f,.1f,.82f,.8f,1.05f,.011f);ADD("torso_jama",8,9,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.014f);
 ADD("taj_body",62,0,0,-4.35f,-.03f,-4.35f,4.35f,6.15f,4.35f,.0285f);ADD("taj_dome",63,0,0,-2.55f,-.03f,-2.55f,2.55f,6.85f,2.55f,.028f);
 ADD("chhatri",64,0,0,-1.18f,-.03f,-1.18f,1.18f,3.3f,1.18f,.021f);ADD("minaret",65,0,0,-1.0f,-.03f,-1.0f,1.0f,8.95f,1.0f,.028f);
 ADD("plinth",66,0,0,-7.55f,-.03f,-7.55f,7.55f,1.16f,7.55f,.05f);ADD("cypress",67,0,0,-.62f,-.03f,-.62f,.62f,3.25f,.62f,.024f);
 ADD("bush",68,0,0,-.66f,-.05f,-.66f,.66f,.8f,.66f,.018f);ADD("fortwall",69,0,0,-2.03f,-.03f,-.56f,2.03f,3.72f,.56f,.024f);
 ADD("jharokha",70,0,0,-7.05f,-.03f,-.35f,7.05f,8.05f,.85f,.03f);ADD("cenotaph",71,0,0,-1.65f,-.03f,-1.0f,1.65f,1.32f,1.0f,.016f);
 ADD("ele_body",72,0,0,-2.2f,.85f,-1.1f,3.15f,3.8f,1.1f,.028f);ADD("ele_leg",73,0,0,-.47f,-1.82f,-.47f,.47f,.55f,.47f,.018f);
 ADD("ele_trunk",74,0,0,-.42f,-2.15f,-.42f,.85f,.4f,.42f,.016f);ADD("ele_ear",75,0,0,-.88f,-1.12f,-.14f,.32f,.47f,.15f,.014f);
 ADD("bird_body",76,0,0,-.6f,-.17f,-.17f,.6f,.21f,.17f,.009f);ADD("bird_wing",77,0,0,-.42f,-.05f,-.08f,.24f,.05f,1.1f,.008f);
 ADD("thigh",78,0,0,-.45f,-1.66f,-.45f,.45f,.5f,.45f,.018f);ADD("shin",79,0,0,-.35f,-1.48f,-.35f,.35f,.34f,.7f,.014f);
 ADD("petal",80,0,0,-.53f,-.27f,-.17f,.53f,.27f,.17f,.016f);
 ADD("goldframe",81,0,0,-.9f,-1.14f,-.07f,.9f,1.14f,.17f,.0095f);ADD("louvre_bay",82,0,0,-2.03f,-.03f,-1.04f,2.03f,8.48f,.45f,.028f);
 ADD("louvre_pav",83,0,0,-3.05f,-.03f,-2.2f,3.05f,12.45f,.68f,.038f);ADD("eiffel",84,0,0,-2.9f,-.03f,-2.9f,2.9f,10.25f,2.9f,.034f);
 ADD("hook_iron",85,0,0,-.18f,-.15f,-.11f,.16f,.3f,.05f,.008f);ADD("glasses",86,0,0,-.88f,.55f,.0f,.88f,1.1f,.97f,.0085f);
 ADD("coat_tail",87,0,0,-1.25f,-4.24f,-.9f,1.25f,-2.3f,.9f,.018f);ADD("easel",88,0,0,-1.05f,-.08f,-1.4f,1.05f,4.18f,.38f,.022f);
 ADD("stairs",89,0,0,-3.65f,-.03f,-1.28f,3.05f,5.75f,1.28f,.028f);ADD("door_leaf",90,0,0,-.03f,-.03f,-.14f,2.03f,4.43f,.14f,.016f);
 ADD("knob",91,0,0,-.16f,-.16f,-.04f,.16f,.16f,.32f,.008f);ADD("door_frame",92,0,0,-1.75f,-.03f,-.4f,1.75f,5.1f,.4f,.026f);
 ADD("trunk_box",93,0,0,-1.2f,-.06f,-.76f,1.2f,.97f,.76f,.016f);ADD("trunk_lid",94,0,0,-1.14f,-.04f,-.04f,1.14f,.36f,1.42f,.016f);
 ADD("bed",95,0,0,-2.14f,-.08f,-1.04f,2.14f,1.72f,1.04f,.024f);ADD("loco",96,0,0,-2.95f,.1f,-1.08f,3.42f,3.62f,1.08f,.03f);
 ADD("wagon",97,0,0,-2.65f,.78f,-1.0f,2.95f,3.7f,1.0f,.028f);ADD("wheel",98,0,0,-.63f,-.63f,-.11f,.63f,.63f,.11f,.012f);
 ADD("duomo",99,0,0,-2.5f,-.03f,-2.5f,2.5f,7.7f,2.5f,.032f);ADD("campanile",100,0,0,-.94f,-.03f,-.94f,.94f,7.66f,.94f,.028f);
 ADD("stanchion",101,0,0,-.35f,-.03f,-.35f,.35f,1.8f,.35f,.012f);ADD("magnifier",102,0,0,-.5f,-1.34f,-.1f,.5f,.5f,.1f,.009f);
 ADD("screwdriver",103,0,0,-.1f,-.1f,-.1f,.1f,.9f,.1f,.007f);
 ADD("gear_big",104,28,0,-1.15f,-1.15f,-.25f,1.15f,1.15f,.25f,.011f);ADD("gear_small",104,14,0,-1.2f,-1.2f,-.25f,1.2f,1.2f,.25f,.012f);
 ADD("dial",105,0,0,-1.14f,-1.14f,-.1f,1.14f,1.14f,.18f,.0085f);ADD("pillar",106,0,0,-1.4f,-.03f,-1.4f,1.4f,8.6f,1.4f,.026f);
 ADD("pillar_cut",106,1,0,-1.4f,-.03f,-1.4f,1.4f,8.6f,1.4f,.024f);ADD("lectern",107,0,0,-.9f,-.03f,-.65f,.9f,3.65f,.65f,.017f);
 ADD("ju52",108,0,0,-4.25f,-1.8f,-4.85f,4.0f,1.95f,4.85f,.038f);ADD("aprop",109,0,0,-.18f,-1.2f,-1.2f,.22f,1.2f,1.2f,.012f);
 ADD("mug",110,0,0,-.25f,-.03f,-.25f,.42f,.7f,.25f,.0085f);ADD("fire",111,0,0,-1.2f,-1.2f,-1.2f,1.2f,1.2f,1.2f,.028f);
 ADD("ring",112,0,0,-1.05f,-.05f,-1.05f,1.05f,.05f,1.05f,.0095f);ADD("chunk",113,0,0,-.5f,-.42f,-.44f,.5f,.42f,.44f,.012f);
 ADD("cuckoo",114,0,0,-.9f,-.9f,-.24f,.9f,1.25f,.36f,.012f);
 ADD("torso_smock",8,10,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.015f);ADD("torso_police",8,11,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.015f);
 ADD("torso_stripes",8,12,0,-1.75f,-3.35f,-.9f,1.75f,.35f,.95f,.0135f);
 ADD("bicorne",7,16,0,-1.42f,1.5f,-.8f,1.42f,2.7f,.7f,.014f);
 ADD("kepi",7,13,0,-.85f,1.55f,-.9f,.85f,2.34f,1.02f,.011f);ADD("bowler",7,14,0,-1.14f,1.62f,-1.14f,1.14f,2.54f,1.1f,.013f);ADD("beret",7,15,0,-1.1f,1.62f,-1.12f,1.2f,2.38f,1.0f,.013f);
 ADD("chandelier",45,0,0,-2.0f,-2.1f,-2.0f,2.0f,2.6f,2.0f,.022f);
 ADD("palace",42,0,0,-9.0f,-.1f,-2.85f,9.0f,7.05f,1.95f,.042f);ADD("bulb",43,0,0,-.62f,-1.15f,-.62f,.62f,.78f,.62f,.016f);ADD("ball",44,0,0,-1.1f,-1.1f,-1.1f,1.1f,1.35f,1.1f,.04f);
 ADD("isle",115,0,0,-13.6f,-1.9f,-6.6f,13.6f,2.9f,6.6f,.11f);ADD("cellhouse",116,0,0,-5.9f,-.05f,-1.85f,5.9f,4.2f,1.85f,.043f);
 ADD("lighthouse",117,0,0,-.75f,-.05f,-.75f,.75f,6.98f,.75f,.024f);ADD("watertower",118,0,0,-1.1f,-.1f,-1.1f,1.1f,5.0f,1.1f,.028f);
 ADD("bridge_tower",119,0,0,-1.9f,-.2f,-.8f,1.9f,10.35f,.8f,.055f);ADD("tube",120,0,0,-.55f,-.55f,-.55f,.55f,.55f,.55f,.022f);
 ADD("cellfront",121,0,0,-2.2f,-.05f,-.16f,2.2f,6.1f,.16f,.019f);ADD("spoon",122,0,0,-.22f,-.64f,-.11f,.22f,.72f,.11f,.0075f);
 ADD("vent",123,0,0,-.66f,-.49f,-.07f,.66f,.49f,.09f,.0095f);ADD("bellows",124,0,0,-.53f,-.52f,-.52f,.53f,.52f,.52f,.014f);
 ADD("conc_end",125,0,0,-.14f,-.62f,-.62f,.2f,.62f,.62f,.011f);ADD("raft",126,0,0,-3.4f,-.55f,-1.6f,3.4f,.6f,1.6f,.03f);
 ADD("raincoat",127,0,0,-.95f,-1.0f,-.17f,.95f,.78f,.19f,.012f);ADD("paddle",128,0,0,-.28f,-.57f,-.08f,.28f,1.8f,.08f,.011f);
 ADD("vest",129,0,0,-.68f,-.85f,-.28f,.68f,.86f,.24f,.015f);ADD("chimney",130,0,0,-.85f,-.05f,-.85f,.85f,7.1f,.85f,.04f);
 ADD("paste",131,0,0,-.6f,-.24f,-.27f,.72f,.24f,.27f,.0075f);ADD("roll",132,0,0,-.38f,-.34f,-.38f,.38f,.34f,.38f,.0095f);ADD("orb",133,0,0,-1.05f,-1.05f,-1.05f,1.05f,1.05f,1.05f,.09f);ADD("blob",134,0,0,-1.05f,-1.05f,-1.05f,1.05f,1.05f,1.05f,.07f);
 ADD("moonball",135,0,0,-2.15f,-2.15f,-2.15f,2.15f,2.15f,2.15f,.022f);ADD("batwing",136,0,0,-.15f,-1.2f,-.25f,3.2f,1.42f,.12f,.014f);
 ADD("beaver",137,0,0,-1.1f,-.05f,-2.3f,1.1f,3.55f,1.15f,.02f);ADD("ugoat",138,0,0,-1.5f,-.05f,-.7f,2.3f,3.95f,.7f,.02f);
 ADD("bison",139,0,0,-2.0f,-.05f,-.85f,2.3f,2.95f,.85f,.025f);ADD("crystal",140,0,0,-.5f,-.05f,-.5f,.5f,3.06f,.5f,.018f);
 ADD("lens",141,0,0,-1.14f,-1.14f,-.18f,1.14f,1.14f,.18f,.012f);ADD("furtorso",143,0,0,-1.45f,-3.3f,-.85f,1.45f,.2f,.9f,.017f);
 ADD("scope",142,0,0,-.85f,-.85f,-3.2f,.85f,1.15f,2.7f,.022f);
 ADD("bhead",144,0,0,-0.95f,-0.05f,-0.85f,0.95f,1.6f,1.3f,0.013f);
 ADD("bjaw",145,0,0,-0.3f,-0.2f,-0.2f,0.3f,0.16f,0.72f,0.008f);
 ADD("btorso",146,0,0,-1.0f,-2.3f,-0.75f,1.0f,0.45f,0.7f,0.016f);
 ADD("bup",147,0,0,-0.36f,-1.34f,-0.36f,0.36f,0.34f,0.36f,0.015f);
 ADD("bfore",148,0,0,-0.26f,-1.14f,-0.26f,0.26f,0.22f,0.26f,0.012f);
 ADD("bthigh",149,0,0,-0.46f,-1.15f,-0.46f,0.46f,0.36f,0.42f,0.018f);
 ADD("bshin",150,0,0,-0.3f,-1.08f,-0.3f,0.3f,0.24f,0.66f,0.012f);
 ADD("btail",151,0,0,-0.24f,-1.2f,-1.62f,0.24f,0.62f,0.2f,0.016f);
 ADD("track",152,0,0,-2.1f,-0.04f,-1.1f,2.1f,0.33f,1.1f,0.022f);
 ADD("lever",153,0,0,-0.2f,-0.18f,-0.2f,0.2f,3.0f,0.22f,0.012f);
 ADD("leverbase",154,0,0,-2.0f,-0.3f,-0.6f,2.0f,0.3f,0.6f,0.018f);
 ADD("sigpost",155,0,0,-0.45f,-0.05f,-0.45f,0.45f,8.3f,0.4f,0.022f);
 ADD("sigarm",156,0,0,-0.7f,-0.3f,-0.16f,2.5f,0.3f,0.16f,0.012f);
 ADD("cabin",157,0,0,-3.45f,-0.32f,-2.05f,3.45f,6.1f,2.05f,0.032f);
 ADD("trolley",158,0,0,-1.75f,0.0f,-0.85f,1.36f,2.26f,0.85f,0.018f);
 ADD("pegleg",159,0,0,-0.34f,-0.34f,-0.4f,0.34f,0.34f,1.8f,0.012f);
 ADD("acacia",160,0,0,-2.95f,-0.1f,-1.7f,3.25f,5.95f,1.8f,0.045f);
 ADD("ox",161,0,0,-1.85f,-0.05f,-0.9f,2.3f,2.55f,0.9f,0.022f);
 ADD("carriage",162,0,0,-2.05f,-0.02f,-1.05f,3.4f,2.75f,1.05f,0.025f);
 ADD("bottle",163,0,0,-0.3f,-0.05f,-0.3f,0.3f,1.54f,0.3f,0.01f);
 ADD("flagpole",164,0,0,-0.12f,-0.08f,-0.12f,0.12f,3.8f,0.12f,0.012f);
 ADD("hips",165,0,0,-1.15f,-3.65f,-.75f,1.15f,-2.2f,.72f,.018f);
 ADD("plumehat",7,17,0,-1.4f,1.6f,-1.1f,1.15f,3.75f,1.1f,.013f);
 ADD("fwing",174,0,0,-.1f,-.75f,-.08f,1.75f,1.35f,.08f,.011f);ADD("cutfairy",175,0,0,-1.2f,-.08f,-.08f,1.3f,2.2f,.1f,.011f);
 ADD("boxcam",176,0,0,-.76f,-.6f,-.74f,.8f,.84f,1.02f,.012f);ADD("shroom",177,0,0,-.68f,-.08f,-.68f,.68f,1.34f,.68f,.014f);
 ADD("fale",178,0,0,-2.66f,-.08f,-2.66f,2.66f,4.3f,2.66f,.033f);
  ADD("bz_body",179,0,0,-6.300f,-0.050f,-6.300f,6.300f,2.550f,6.300f,0.038f);
 ADD("bz_roofw",180,0,0,-1.300f,2.300f,0.900f,1.300f,3.980f,6.150f,0.022f);
 ADD("bz_cap",181,0,0,-1.350f,3.650f,-1.350f,1.350f,4.180f,1.350f,0.028f);
 ADD("bz_ribw",182,0,0,-1.300f,2.300f,0.900f,1.300f,3.900f,6.150f,0.022f);
 ADD("bz_entry",183,0,0,-3.500f,-0.050f,2.950f,3.500f,1.900f,5.350f,0.024f);
 ADD("bz_stairs",184,0,0,-2.450f,-0.100f,4.750f,2.450f,0.400f,7.050f,0.022f);
 ADD("bz_tower",185,0,0,-1.600f,-0.050f,-1.150f,1.600f,14.100f,1.150f,0.036f);
 ADD("bz_star",186,0,0,-1.050f,-0.900f,-0.220f,1.050f,1.080f,0.220f,0.012f);
 ADD("bz_shard",187,0,0,-0.600f,-0.650f,-0.120f,0.700f,0.720f,0.120f,0.012f);
 ADD("bz_slab",188,0,0,-0.530f,-0.530f,-0.530f,0.530f,0.530f,0.530f,0.03f);
 ADD("bz_rifle",189,0,0,-1.650f,-0.650f,-0.150f,2.050f,0.280f,0.150f,0.014f);
 ADD("bz_man",190,0,0,-0.500f,-0.020f,-0.300f,0.500f,1.850f,0.300f,0.022f);
 ADD("bz_manup",191,0,0,-0.780f,-0.020f,-0.300f,0.780f,2.180f,0.300f,0.022f);
 ADD("bz_worker",192,0,0,-0.500f,-0.020f,-0.300f,0.500f,1.920f,0.300f,0.022f);
 ADD("bz_workerup",193,0,0,-0.780f,-0.020f,-0.300f,0.780f,2.180f,0.300f,0.022f);
 ADD("bz_rebel",194,0,0,-0.500f,-0.020f,-0.300f,0.500f,1.950f,0.300f,0.022f);
 ADD("bz_soldier",195,0,0,-0.500f,-0.020f,-0.300f,0.500f,1.950f,0.300f,0.022f);
 ADD("bz_chute",196,0,0,-1.650f,-1.000f,-1.650f,1.650f,4.220f,1.650f,0.022f);
 ADD("bz_crane",197,0,0,-2.350f,-0.030f,-0.820f,7.150f,10.750f,0.820f,0.036f);
 ADD("bz_scaffold",198,0,0,-1.080f,-0.050f,-0.480f,1.080f,1.680f,0.480f,0.018f);
 ADD("bz_detonator",199,0,0,-0.620f,-0.020f,-0.460f,0.620f,1.120f,0.460f,0.02f);
 ADD("bz_plunger",200,0,0,-0.520f,-0.060f,-0.120f,0.520f,1.020f,0.120f,0.012f);
 ADD("bz_dynamite",201,0,0,-0.560f,-0.020f,-0.220f,0.560f,1.080f,0.300f,0.012f);
 ADD("bz_envelope",202,0,0,-0.840f,-0.540f,-0.080f,0.840f,0.540f,0.100f,0.01f);
 ADD("kalpak",7,18,0,-.95f,1.4f,-1.0f,.95f,2.8f,1.0f,.012f);ADD("hardhat",7,19,0,-1.1f,1.55f,-1.1f,1.1f,2.55f,1.1f,.013f);ADD("fez",7,20,0,-.85f,1.6f,-.85f,.85f,2.72f,.8f,.012f);
 ADD("cn_console",203,0,0,-2.200f,-0.050f,-0.950f,2.200f,2.000f,0.950f,0.022f);
 ADD("cn_panel",204,0,0,-1.300f,-0.050f,-0.350f,1.300f,5.100f,0.350f,0.018f);
 ADD("cn_button",205,0,0,-1.450f,-0.030f,-1.450f,1.450f,1.400f,1.450f,0.020f);
 ADD("cn_guard",206,0,0,-1.150f,-0.680f,-1.150f,1.150f,0.100f,1.150f,0.016f);
 ADD("cn_lid",207,0,0,-5.150f,-0.650f,-5.150f,5.150f,0.060f,5.150f,0.037f);
 ADD("cn_shield",208,0,0,-4.500f,-2.900f,-4.500f,4.500f,2.000f,4.500f,0.038f);
 ADD("cn_core",209,0,0,-3.950f,-0.650f,-3.800f,3.950f,5.100f,0.100f,0.044f);
 ADD("cn_rod",210,0,0,-0.220f,-1.660f,-0.220f,0.220f,5.060f,0.220f,0.016f);
 ADD("cn_graphite",211,0,0,-0.400f,-0.600f,-0.400f,0.400f,0.600f,0.400f,0.018f);
 ADD("cn_chimney",212,0,0,-1.650f,-0.100f,-1.650f,1.650f,16.150f,1.650f,0.034f);
 ADD("cn_block",213,0,0,-3.750f,-0.050f,-2.750f,3.750f,6.750f,2.750f,0.044f);
 ADD("cn_blockx",214,0,0,-4.000f,-0.050f,-3.100f,4.000f,7.000f,3.100f,0.038f);
 ADD("cn_turbine",215,0,0,-9.150f,-0.050f,-1.850f,9.150f,3.550f,1.850f,0.040f);
 ADD("cn_apart",216,0,0,-3.350f,-0.050f,-1.050f,3.350f,9.050f,1.200f,0.031f);
 ADD("cn_ferris",217,0,0,-5.150f,-5.150f,-0.620f,5.150f,5.150f,0.620f,0.028f);
 ADD("cn_ferrisleg",218,0,0,-3.300f,-6.550f,-1.550f,3.300f,0.250f,1.550f,0.040f);
 ADD("cn_cabin",219,0,0,-0.660f,-1.450f,-0.660f,0.660f,0.060f,0.660f,0.016f);
 ADD("cn_bus",220,0,0,-2.700f,-0.030f,-1.000f,2.700f,2.000f,1.000f,0.022f);
 ADD("cn_firetruck",221,0,0,-2.550f,-0.030f,-1.050f,2.600f,2.350f,1.050f,0.022f);
 ADD("cn_valve",222,0,0,-1.150f,-1.150f,-0.750f,1.150f,1.150f,0.250f,0.020f);
 ADD("cn_pipe",223,0,0,-1.080f,-0.450f,-0.450f,1.080f,0.450f,0.450f,0.018f);
 ADD("cn_elephant",224,0,0,-2.400f,-0.020f,-1.600f,2.300f,3.550f,1.650f,0.030f);
 ADD("cn_geiger",225,0,0,-0.620f,-0.450f,-0.260f,0.620f,0.520f,0.300f,0.012f);
 ADD("cn_shovel",226,0,0,-0.420f,-2.500f,-0.100f,0.420f,0.740f,0.160f,0.014f);
 ADD("cn_apron",227,0,0,-0.800f,-2.700f,0.200f,0.800f,-0.200f,0.800f,0.014f);
 ADD("cn_tank",228,0,0,-0.600f,-2.350f,-1.360f,0.600f,0.050f,0.720f,0.018f);
 ADD("cn_case",229,0,0,-0.800f,-0.020f,-0.300f,0.800f,1.380f,0.300f,0.016f);
 ADD("cn_sarc",230,0,0,-4.000f,-0.050f,-3.000f,4.000f,7.300f,3.200f,0.040f);
 ADD("cn_arch",231,0,0,-6.550f,-0.050f,-5.250f,6.550f,7.250f,5.250f,0.042f);
 ADD("cn_archhole",232,0,0,-6.550f,-0.050f,-5.250f,6.550f,7.250f,5.250f,0.042f);
 ADD("cn_pine",233,0,0,-1.650f,-0.050f,-1.650f,1.650f,6.600f,1.650f,0.030f);
 ADD("cn_tree",234,0,0,-1.950f,-0.050f,-1.550f,2.000f,5.550f,1.550f,0.032f);
 ADD("cn_wolf",235,0,0,-1.550f,-0.020f,-0.450f,1.620f,2.100f,0.450f,0.016f);
 ADD("cn_horse",236,0,0,-1.550f,-0.020f,-0.550f,1.820f,3.000f,0.550f,0.022f);
 ADD("cn_helmet",7,21,0,-1.1f,1.55f,-1.1f,1.1f,2.75f,1.1f,.013f);ADD("cn_cap",7,22,0,-.9f,1.6f,-.95f,.9f,2.6f,.9f,.012f);
 ADD("cn_resp",6,4,0,-.85f,.3f,0.0f,.85f,1.2f,1.25f,.012f);ADD("cn_mask",6,5,0,-.95f,.1f,-.1f,.95f,1.55f,1.15f,.012f);
 ADD("cat",237,0,0,-.8f,-.08f,-.95f,.92f,2.0f,.9f,.012f);ADD("rat",238,0,0,-.45f,-.05f,-1.4f,.45f,.75f,.8f,.009f);
 ADD("mitten",239,0,0,-.4f,-.05f,-.26f,.66f,1.22f,.26f,.011f);ADD("warmpan",240,0,0,-.68f,-.22f,-.68f,2.78f,.48f,.68f,.014f);
 ADD("timestower",241,0,0,-1.6f,-.05f,-1.2f,1.6f,15.8f,1.2f,.036f);
 ADD("cliff",242,0,0,-5.300f,-0.100f,-2.200f,5.300f,13.200f,2.200f,0.07f);
 ADD("steamer",243,0,0,-3.600f,-0.300f,-1.600f,3.600f,3.400f,1.600f,0.028f);
 ADD("stove",244,0,0,-0.650f,-0.050f,-0.500f,0.650f,1.850f,0.500f,0.012f);
 ADD("fpan",245,0,0,-0.650f,-0.080f,-0.650f,1.900f,0.340f,0.650f,0.011f);
 ADD("omel",246,0,0,-0.450f,-0.140f,-0.350f,0.450f,0.160f,0.350f,0.007f);
 ADD("chefhat",247,0,0,-1.050f,1.400f,-1.050f,1.050f,3.000f,1.000f,0.016f);
 ADD("blind",248,0,0,-0.900f,0.200f,-1.150f,0.900f,1.050f,0.970f,0.011f);
 ADD("sack",249,0,0,-1.650f,-4.750f,-1.300f,1.650f,-0.200f,1.300f,0.022f);
 ADD("barrow",250,0,0,-0.720f,-0.030f,-1.800f,0.720f,1.450f,1.680f,0.016f);
 ADD("boot",251,0,0,-0.300f,-0.350f,-0.300f,0.300f,0.420f,0.700f,0.011f);
 ADD("dbody",252,0,0,-0.650f,-0.750f,-1.250f,0.650f,1.050f,1.350f,0.016f);
 ADD("dhead",253,0,0,-0.520f,-0.300f,-0.450f,0.520f,0.850f,1.050f,0.0095f);
 ADD("dfleg",254,0,0,-0.250f,-1.360f,-0.250f,0.250f,0.250f,0.270f,0.01f);
 ADD("dhleg",255,0,0,-0.320f,-1.360f,-0.350f,0.320f,0.320f,0.450f,0.011f);
 ADD("dtail",256,0,0,-0.350f,-0.650f,-1.200f,0.350f,0.280f,0.250f,0.013f);
 ADD("lizzie",257,0,0,-2.400f,-0.050f,-1.300f,2.400f,3.450f,1.300f,0.026f);
 ADD("gaspump",258,0,0,-0.600f,-0.030f,-0.550f,0.750f,4.400f,0.550f,0.017f);
 ADD("doghouse",259,0,0,-1.650f,-0.030f,-1.250f,1.650f,2.850f,1.450f,0.017f);
 ADD("bigkey",260,0,0,-1.200f,-0.450f,-0.150f,1.050f,0.450f,0.150f,0.01f);
 return n;}
