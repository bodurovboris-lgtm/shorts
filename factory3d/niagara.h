/* Niagara tightrope walker and Bobbie the dog (2027-01-01) */
/* layered gorge wall: base y 0, about 10 wide, 12 high */
static void cliffm(v3 p,H*h){
 float d=box(p,V(0,6.0f,0),V(4.4f,6.0f,1.3f),.7f);
 float strata=sinf(p.y*3.4f+sinf(p.x*.9f)*1.3f+sinf(p.z*1.4f));
 d+=.16f*strata+.34f*sinf(p.x*1.7f+p.y*.35f)*sinf(p.z*2.1f+p.x*.8f)+.12f*sinf(p.x*4.6f+p.y*2.3f)*sinf(p.y*5.1f-p.x*3.2f+p.z*4);
 d*=.6f;
 if(p.y>11.3f)U(h,d,M_GRASS);else U(h,d,M_ROCK);
 for(int i=0;i<9;i++){float x=-4.0f+i*1.0f;U(h,sph(p,V(x,11.9f+.25f*sinf(i*2.1f),.4f*sinf(i*3.7f)),.72f+.2f*sinf(i*5.0f))+.07f*sinf(p.x*9)*sinf(p.y*11)*sinf(p.z*10),M_LEAF);}
}
/* a small 1850s paddle steamer: origin at the waterline, bow toward +x, about 7 long */
static void steamerm(v3 p,H*h){
 v3 q=V(p.x,p.y,p.z*(1.f+mx(0,p.x-1.6f)*.55f));
 float hull=box(q,V(0,.3f,0),V(3.3f,.5f,1.05f),.4f);hull=mx(hull,-(p.y+.25f))*.7f;U(h,hull,M_WHITE);
 U(h,mx(box(q,V(0,.02f,0),V(3.36f,.2f,1.11f),.18f),-(p.y+.25f))*.7f,M_BAND);
 U(h,box(p,V(0,.86f,0),V(2.7f,.07f,1.08f),.03f),M_WOOD);
 U(h,box(p,V(-.8f,1.35f,0),V(1.2f,.45f,.68f),.08f),M_WHITE);
 for(int i=0;i<4;i++){v3 a=V(p.x,p.y,fabsf(p.z));U(h,box(a,V(-1.6f+i*.52f,1.42f,.69f),V(.16f,.2f,.03f),.02f),M_WINDOW);}
 U(h,box(p,V(-.8f,1.86f,0),V(1.4f,.07f,.82f),.04f),M_BAND);
 U(h,cyl(p,V(.65f,2.0f,0),.27f,1.15f,.04f),M_IRON);U(h,cyl(p,V(.65f,2.9f,0),.3f,.12f,.03f),M_GOLD);U(h,cyl(p,V(.65f,3.2f,0),.34f,.09f,.03f),M_IRON);
 {v3 a=V(p.x,p.y,fabsf(p.z));float r=hypotf(a.x-.2f,a.y-.55f);float w=mx(mx(r-.92f,fabsf(a.z-1.18f)-.17f),-(a.y-.55f));U(h,w-.02f,M_WHITE);
  U(h,mx(mx(r-.62f,fabsf(a.z-1.36f)-.03f),-(a.y-.5f)),M_BAND);}
 for(int i=0;i<9;i++){v3 a=V(p.x,p.y,fabsf(p.z));U(h,cap(a,V(-2.6f+i*.65f,.9f,1.02f),V(-2.6f+i*.65f,1.35f,1.02f),.028f,.028f),M_IRON);}
 {v3 a=V(p.x,p.y,fabsf(p.z));U(h,cap(a,V(-2.6f,1.36f,1.02f),V(2.6f,1.36f,1.02f),.035f,.035f),M_WOOD2);}
}
/* a little cast-iron stove, base y 0, about 1.4 high, door toward +z */
static void stovem(v3 p,H*h){ v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(.34f,0,.24f),V(.3f,.34f,.2f),.05f,.07f),M_IRON);
 U(h,box(p,V(0,.62f,0),V(.46f,.34f,.34f),.08f),M_IRON);U(h,box(p,V(0,.99f,0),V(.54f,.05f,.4f),.02f),M_IRON);
 U(h,box(p,V(0,.6f,.35f),V(.27f,.2f,.02f),.02f),M_ROOF);
 for(int i=-2;i<=2;i++)U(h,box(p,V(i*.09f,.57f,.375f),V(.026f,.11f,.012f),.008f),M_LAMP);
 U(h,cyl(p,V(-.3f,1.35f,-.18f),.11f,.38f,.02f),M_IRON);U(h,cyl(p,V(-.3f,1.74f,-.18f),.15f,.04f,.02f),M_IRON);
}
/* frying pan: centre at the origin, handle toward +x */
static void fpanm(v3 p,H*h){
 float o=cyl(p,V(0,.05f,0),.56f,.09f,.04f);o=mx(o,-cyl(p,V(0,.12f,0),.49f,.09f,.03f));U(h,o,M_IRON);
 U(h,cap(p,V(.52f,.08f,0),V(1.75f,.2f,0),.062f,.075f),M_IRON);U(h,cap(p,V(1.15f,.14f,0),V(1.75f,.2f,0),.085f,.095f),M_WOOD2);
}
static void omelm(v3 p,H*h){
 float d=ell(p,V(0,0,0),V(.4f,.11f,.3f));d+=.012f*sinf(p.x*23)*sinf(p.z*29);U(h,d,M_WAX);
 for(int i=0;i<7;i++){float an=i*2.39f,r=.08f+.035f*i;U(h,ell(p,V(cosf(an)*r,.085f-.01f*i,sinf(an)*r*.7f),V(.045f,.022f,.045f)),i%3==0?M_LEAF:M_GOLD);}
}
/* a chef's toque in head coordinates */
static void chefhatm(v3 p,H*h){
 U(h,cyl(p,V(0,1.72f,-.02f),.68f,.24f,.05f),M_WHITE);
 float d=ell(p,V(0,2.22f,-.04f),V(.62f,.4f,.62f));
 for(int i=0;i<6;i++){float an=i*1.047f;d=smin(d,sph(p,V(cosf(an)*.48f,2.34f,sinf(an)*.48f-.04f),.34f),.09f);}
 d=smin(d,sph(p,V(0,2.52f,-.04f),.4f),.12f);U(h,d,M_WHITE);
}
/* blindfold band round the eyes, head coordinates */
static void blindm(v3 p,H*h){
 float e=(hypotf(p.x/.80f,p.z/.87f)-1.f)*.8f;float d=mx(fabsf(e)-.035f,fabsf(p.y-.84f)-.15f);U(h,d*.8f,M_BAND);
 U(h,cap(p,V(0,.86f,-.86f),V(.3f,.4f,-1.0f),.08f,.05f),M_BAND);U(h,cap(p,V(0,.86f,-.86f),V(-.22f,.34f,-1.02f),.08f,.05f),M_BAND);
}
/* a burlap sack tied at the neck, in character coordinates */
static void sackm(v3 p,H*h){
 float d=ell(p,V(0,-2.75f,0),V(1.5f,2.35f,1.12f));d=smin(d,cap(p,V(0,-.45f,0),V(0,-1.5f,0),.55f,1.15f),.35f);d=mx(d,-4.65f-p.y);
 d+=.045f*sinf(p.x*5+sinf(p.y*3)*2)*sinf(p.y*4.3f+p.z*3);d*=.8f;U(h,d,M_CANVAS);
 U(h,tor(p,V(0,-.52f,0),.6f,.09f),M_ROPE);
 U(h,box(p,V(.55f,-3.3f,1.05f),V(.3f,.32f,.07f),.03f),M_CLOTH);
}
/* wheelbarrow: wheel forward (+z), handles back */
static void barrowm(v3 p,H*h){ v3 a=V(fabsf(p.x),p.y,p.z);
 float r=hypotf(p.y-.46f,p.z-1.15f);U(h,mx(fabsf(r-.4f)-.07f,fabsf(p.x)-.07f)-.01f,M_IRON);
 U(h,mx(r-.1f,fabsf(p.x)-.16f),M_IRON);
 for(int i=0;i<4;i++){float an=i*.785f;v3 d=V(0,sinf(an)*.36f,cosf(an)*.36f);U(h,cap(p,V(0,.46f-d.y,1.15f-d.z),V(0,.46f+d.y,1.15f+d.z),.032f,.032f),M_WOOD2);}
 {float t=box(p,V(0,1.02f,.22f),V(.56f,.3f,.68f),.06f);t=mx(t,-box(p,V(0,1.14f,.22f),V(.46f,.3f,.58f),.04f));U(h,t,M_WOOD);}
 U(h,cap(a,V(.16f,.46f,1.15f),V(.46f,.8f,.5f),.055f,.065f),M_WOOD2);
 U(h,cap(a,V(.46f,.8f,.5f),V(.56f,1.12f,-1.65f),.065f,.062f),M_WOOD2);
 U(h,cap(a,V(.47f,.8f,-.3f),V(.47f,.2f,-.42f),.06f,.05f),M_WOOD2);
}
/* one boot, ankle at the origin, toe toward +z */
static void bootm(v3 p,H*h){U(h,smin(cap(p,V(0,.16f,0),V(0,-.08f,0),.24f,.24f),ell(p,V(0,-.14f,.2f),V(.24f,.17f,.46f)),.1f),M_BOOT);}
/* ---------------- the collie ---------------- */
static inline float fluff(v3 p,float a){return sinf(p.x*31+sinf(p.y*19)*2)*sinf(p.y*27+p.z*13)*sinf(p.z*29+p.x*7)*a;}
/* body: origin in the middle, facing +z; legs hang from y -.15 */
static void dbodym(v3 p,H*h){
 float d=ell(p,V(0,.0f,.42f),V(.5f,.57f,.6f));d=smin(d,ell(p,V(0,.02f,-.62f),V(.44f,.46f,.55f)),.3f);
 d=smin(d,cap(p,V(0,.02f,.3f),V(0,.06f,-.55f),.42f,.38f),.2f);
 d=smin(d,cap(p,V(0,.18f,.66f),V(0,.72f,1.02f),.36f,.25f),.18f);
 d=smin(d,ell(p,V(0,.08f,.8f),V(.5f,.6f,.42f)),.2f);
 d+=fluff(p,.022f);d*=.85f;
 int white=(p.z>.86f-.12f*mx(0,-p.y)&&p.y<.5f+.4f*(p.z-.9f))||(p.y<-.4f&&p.z>.25f);
 U(h,d,white?M_WHITE:M_FUR);
}
/* head: origin at the top of the neck, nose toward +z */
static void dheadm(v3 p,H*h){ v3 a=V(fabsf(p.x),p.y,p.z);
 float s=ell(p,V(0,.18f,.03f),V(.35f,.33f,.38f));s=smin(s,ell(a,V(.2f,.03f,.14f),V(.2f,.2f,.24f)),.14f);
 float mz=cap(p,V(0,.1f,.28f),V(0,.02f,.84f),.2f,.11f);s=smin(s,mz,.13f);
 float jaw=cap(p,V(0,-.1f,.24f),V(0,-.17f,.66f),.13f,.07f);
 for(int i=0;i<2;i++){float sx=i?1.f:-1.f;float e=cap(p,V(sx*.2f,.38f,-.04f),V(sx*.33f,.74f,-.08f),.14f,.05f);e=smin(e,cap(p,V(sx*.33f,.74f,-.08f),V(sx*.37f,.72f,.1f),.05f,.02f),.04f);s=smin(s,e,.07f);}
 s+=fluff(p,.008f);
 int white=(p.z>.52f&&p.y<.2f)||(fabsf(p.x)<.035f+.05f*mx(0,p.z-.1f)&&p.z>.18f);
 U(h,s,white?M_WHITE:M_FUR);
 U(h,jaw,M_WHITE);
 U(h,ell(p,V(0,.06f,.93f),V(.1f,.075f,.07f)),M_IRON);
 U(h,sph(a,V(.17f,.24f,.35f),.068f),M_IRON);U(h,sph(a,V(.15f,.268f,.412f),.018f),M_TEETH);
 U(h,ell(p,V(0,-.13f,.6f),V(.075f,.028f,.2f)),M_TONGUE);
}
static void dflegm(v3 p,H*h){
 float d=smin(cap(p,V(0,.02f,0),V(0,-.62f,.03f),.21f,.12f),cap(p,V(0,-.62f,.03f),V(0,-1.18f,0),.115f,.088f),.06f);d+=fluff(p,.008f);
 U(h,d,p.y<-.8f?M_WHITE:M_FUR);U(h,ell(p,V(0,-1.24f,.07f),V(.13f,.08f,.17f)),M_WHITE);
}
static void dhlegm(v3 p,H*h){
 float d=cap(p,V(0,.02f,0),V(0,-.55f,.2f),.28f,.14f);d=smin(d,cap(p,V(0,-.55f,.2f),V(0,-.9f,-.14f),.12f,.085f),.07f);d=smin(d,cap(p,V(0,-.9f,-.14f),V(0,-1.18f,-.03f),.085f,.08f),.05f);
 d+=fluff(p,.008f);U(h,d,p.y<-.95f?M_WHITE:M_FUR);U(h,ell(p,V(0,-1.24f,.05f),V(.13f,.08f,.17f)),M_WHITE);
}
static void dtailm(v3 p,H*h){
 float d=smin(cap(p,V(0,0,0),V(0,-.18f,-.48f),.15f,.22f),cap(p,V(0,-.18f,-.48f),V(0,-.3f,-1.05f),.22f,.05f),.1f);d+=fluff(p,.03f);d*=.8f;
 U(h,d,p.z<-.86f?M_WHITE:M_FUR);
}
/* a 1920s open touring car, facing +x, origin on the ground */
static void lizziem(v3 p,H*h){ v3 a=V(p.x,p.y,fabsf(p.z));
 U(h,box(p,V(0,.86f,0),V(2.2f,.1f,.62f),.04f),M_IRON);
 U(h,box(p,V(1.45f,1.4f,0),V(.62f,.42f,.52f),.16f),M_CLOTH);
 U(h,box(p,V(2.12f,1.38f,0),V(.09f,.5f,.5f),.07f),M_GOLD);U(h,box(p,V(2.19f,1.36f,0),V(.05f,.4f,.4f),.04f),M_IRON);
 {float t=box(p,V(-.55f,1.45f,0),V(1.35f,.55f,.8f),.18f);t=mx(t,-box(p,V(-.55f,1.85f,0),V(1.2f,.55f,.68f),.12f));U(h,t,M_CLOTH);}
 U(h,box(p,V(-1.55f,1.7f,0),V(.18f,.42f,.66f),.12f),M_LEATHER);U(h,box(p,V(-.35f,1.65f,0),V(.16f,.34f,.66f),.1f),M_LEATHER);
 U(h,box(p,V(-.75f,3.3f,0),V(1.35f,.09f,.86f),.08f),M_CLOTH2);
 U(h,cap(a,V(.75f,1.7f,.74f),V(.55f,3.26f,.76f),.04f,.04f),M_IRON);U(h,cap(a,V(-1.9f,1.9f,.76f),V(-1.75f,3.26f,.78f),.04f,.04f),M_IRON);
 U(h,cap(a,V(.78f,1.85f,.74f),V(.7f,2.55f,.74f),.045f,.045f),M_GOLD);
 U(h,sph(a,V(2.15f,1.72f,.58f),.17f),M_LAMP);U(h,sph(a,V(2.06f,1.72f,.58f),.2f),M_GOLD);
 for(int i=0;i<2;i++){float x=i?1.55f:-1.45f;float r=hypotf(a.x-x,a.y-.62f);
  U(h,mx(fabsf(r-.53f)-.08f,fabsf(a.z-.98f)-.09f)-.015f,M_IRON);
  U(h,mx(r-.14f,fabsf(a.z-1.0f)-.14f),M_GOLD);
  for(int k=0;k<6;k++){float an=k*.5236f;float dx=cosf(an)*.48f,dy=sinf(an)*.48f;U(h,cap(a,V(x-dx,.62f-dy,.98f),V(x+dx,.62f+dy,.98f),.028f,.028f),M_WOOD);}
  float f=mx(mx(fabsf(r-.72f)-.055f,fabsf(a.z-.98f)-.22f),.68f-a.y);U(h,f,M_IRON);}
 U(h,box(a,V(.05f,.62f,.96f),V(.75f,.05f,.22f),.02f),M_IRON);
}
/* a 1920s petrol pump, base y 0, about 4.3 high */
static void gaspumpm(v3 p,H*h){
 U(h,cyl(p,V(0,.15f,0),.5f,.15f,.05f),M_IRON);
 U(h,cap(p,V(0,.5f,0),V(0,2.5f,0),.36f,.3f),M_ROOF);U(h,cyl(p,V(0,2.75f,0),.38f,.07f,.03f),M_GOLD);
 U(h,cyl(p,V(0,3.15f,0),.27f,.36f,.03f),M_GLASS);U(h,cyl(p,V(0,3.56f,0),.34f,.07f,.03f),M_GOLD);
 U(h,sph(p,V(0,3.98f,0),.36f),M_WHITE);U(h,tor(V(p.x,p.z,p.y),V(0,0,3.98f),.36f,.05f),M_ROOF);
 U(h,cap(p,V(.34f,2.3f,0),V(.62f,1.1f,.1f),.05f,.05f),M_IRON);U(h,cap(p,V(.62f,1.1f,.1f),V(.4f,1.9f,.2f),.05f,.05f),M_IRON);
 U(h,box(p,V(0,1.7f,.35f),V(.17f,.24f,.03f),.02f),M_WHITE);
}
/* a tiny bungalow for a dog, base y 0, front toward +z, about 3 wide */
static void doghousem(v3 p,H*h){
 U(h,box(p,V(0,.85f,-.15f),V(1.25f,.85f,.9f),.03f),M_HOUSE);
 {static const float R[]={-1.55f,1.62f,0,2.75f,1.55f,1.62f,0,2.5f};float d=mx(poly(p.x,p.y,R,4),fabsf(p.z+.05f)-1.12f);U(h,d,M_ROOF);
  static const float G[]={-1.25f,1.68f,0,2.6f,1.25f,1.68f};U(h,mx(poly(p.x,p.y,G,3),fabsf(p.z+.15f)-.9f),M_HOUSE2);}
 U(h,mx(mn(box(p,V(0,.55f,.76f),V(.4f,.55f,.03f),.01f),mx(cyl(V(p.x,p.z,p.y),V(0,.76f,1.08f),.4f,.03f,.01f),1.08f-p.y)),-p.y),M_IRON);
 {v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(.85f,1.0f,.76f),V(.26f,.28f,.03f),.01f),M_WINDOW);
  U(h,box(a,V(.85f,1.0f,.8f),V(.03f,.3f,.012f),.005f),M_WHITE);U(h,box(a,V(.85f,1.0f,.8f),V(.28f,.03f,.012f),.005f),M_WHITE);
  U(h,cap(a,V(1.28f,0,1.2f),V(1.28f,1.62f,1.2f),.08f,.08f),M_WHITE);}
 U(h,box(p,V(0,.05f,.95f),V(1.45f,.06f,.45f),.02f),M_WOOD);
 U(h,box(p,V(0,1.66f,1.0f),V(1.45f,.06f,.34f),.02f),M_ROOF);
}
/* a ceremonial city key, lying along x, bow at -x */
static void bigkeym(v3 p,H*h){
 U(h,tor(V(p.x,p.z,p.y),V(-.75f,0,0),.34f,.09f),M_GOLD);
 U(h,cap(p,V(-.4f,0,0),V(.95f,0,0),.085f,.085f),M_GOLD);U(h,sph(p,V(-.32f,0,0),.15f),M_GOLD);
 U(h,box(p,V(.74f,-.2f,0),V(.07f,.2f,.06f),.02f),M_GOLD);U(h,box(p,V(.93f,-.15f,0),V(.06f,.15f,.06f),.02f),M_GOLD);
}
