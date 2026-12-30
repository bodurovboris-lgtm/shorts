/* ---------------- Chernobyl 1986: control room, reactor, plant, Pripyat, people's gear, wildlife ---------------- */

/* ---- control room ---- */
static void cn_dial(v3 p,H*h,float x,float y,float z,float r,float ang){ /* a gauge facing +z */
 v3 c=V(p.x-x,p.y-y,p.z-z);float d=hypotf(c.x,c.y);
 U(h,mx(d-r,fabsf(c.z)-.045f),M_WHITE);U(h,hypotf(d-r,c.z-.03f)-.028f,M_IRON);
 U(h,cap(c,V(0,0,.06f),V(sinf(ang)*r*.78f,cosf(ang)*r*.78f,.06f),.012f,.006f),M_BAND);
 U(h,sph(c,V(0,0,.06f),.024f),M_IRON);
 for(int i=-3;i<=3;i++){float a=i*.38f;U(h,cap(c,V(sinf(a)*r*.7f,cosf(a)*r*.7f,.048f),V(sinf(a)*r*.86f,cosf(a)*r*.86f,.048f),.007f,.007f),M_IRON);}
}
static void cn_console(v3 p,H*h){ /* one desk, 4 wide, origin on the floor */
 if(box(p,V(0,.85f,0),V(2.15f,1.0f,.95f),0)>.3f){U(h,box(p,V(0,.85f,0),V(2.15f,1.0f,.95f),0),M_HOUSE);return;}
 U(h,box(p,V(0,.55f,-.1f),V(2.0f,.55f,.62f),.05f),M_HOUSE);
 U(h,box(p,V(0,.1f,-.05f),V(1.9f,.1f,.55f),.02f),M_IRON);
 /* sloped top, rising away from the operator (front is +z) */
 float c=cosf(.34f),s=sinf(.34f);v3 q=V(p.x,p.y-1.3f,p.z);v3 r=V(q.x,q.y*c-q.z*s,q.y*s+q.z*c);
 U(h,box(r,V(0,0,0),V(2.08f,.1f,.78f),.05f),M_HOUSE2);
 U(h,box(r,V(0,.1f,.74f),V(2.08f,.045f,.05f),.02f),M_IRON);
 for(int i=0;i<12;i++)for(int j=0;j<3;j++){float x=-1.76f+i*.32f,z=.02f+j*.22f;int k=(i*7+j*3)%9;
   int m=k==0?M_BAND:k==1?M_GOLD:k==2?M_REDGLASS:k<6?M_WHITE:M_IRON;
   if(j==2)U(h,box(r,V(x,.13f,z),V(.055f,.05f,.06f),.015f),m);else U(h,cyl(r,V(x,.13f,z),.062f,.045f,.015f),m);}
 for(int i=0;i<6;i++){float x=-1.55f+i*.62f;v3 g=V(r.x,-r.z,r.y);cn_dial(g,h,x,.45f,.13f,.21f,-.8f+i*.37f);}
}
static void cn_panel(v3 p,H*h){ /* a tall instrument cabinet 2.4 wide, 5 high, face toward +z, origin on the floor */
 if(box(p,V(0,2.5f,0),V(1.3f,2.6f,.35f),0)>.3f){U(h,box(p,V(0,2.5f,0),V(1.3f,2.6f,.35f),0),M_HOUSE);return;}
 U(h,box(p,V(0,2.5f,-.12f),V(1.18f,2.5f,.18f),.04f),M_HOUSE);
 {v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(1.19f,2.5f,.02f),V(.025f,2.5f,.09f),.01f),M_IRON);}
 for(int i=0;i<3;i++)for(int j=0;j<2;j++)cn_dial(p,h,-.68f+i*.68f,3.55f+j*.72f,.09f,.27f,-1.0f+(i*3+j*2)*.41f);
 for(int i=0;i<8;i++)for(int j=0;j<5;j++){float x=-.91f+i*.26f,y=1.55f+j*.25f;int k=(i*5+j*11)%13;
   U(h,box(p,V(x,y,.08f),V(.085f,.075f,.045f),.015f),k==0?M_BAND:k==1?M_GOLD:k<4?M_IRON:M_WHITE);}
 for(int i=0;i<6;i++){float x=-.75f+i*.3f;U(h,cyl(V(p.x,p.z,p.y),V(x,.1f,.92f),.075f,.06f,.02f),M_IRON);U(h,cap(p,V(x,.92f,.14f),V(x,1.03f+((i&1)?.06f:-.14f),.24f),.022f,.02f),M_WHITE);}
 U(h,box(p,V(0,4.82f,.08f),V(.8f,.13f,.04f),.02f),M_IRON);
}
static void cn_button(v3 p,H*h){ /* AZ-5: red mushroom on a yellow collar; lies on the y=0 plane, radius about 1.3 */
 U(h,box(p,V(0,.09f,0),V(1.35f,.09f,1.35f),.08f),M_HOUSE2);
 {v3 a=V(fabsf(p.x),p.y,fabsf(p.z));U(h,cyl(a,V(1.12f,.2f,1.12f),.085f,.05f,.02f),M_IRON);}
 U(h,cyl(p,V(0,.26f,0),.98f,.1f,.05f),M_GOLD);U(h,tor(p,V(0,.36f,0),.86f,.075f),M_GOLD);
 U(h,cyl(p,V(0,.55f,0),.4f,.26f,.05f),M_IRON);
 U(h,mx(ell(p,V(0,.86f,0),V(.72f,.46f,.72f)),.74f-p.y)-.035f,M_BAND);
}
static void cn_guard(v3 p,H*h){U(h,tor(p,V(0,0,0),1.05f,.05f),M_IRON);for(int i=0;i<4;i++){float a=i*1.5708f+.785f;U(h,cap(p,V(sinf(a)*1.05f,0,cosf(a)*1.05f),V(sinf(a)*1.05f,-.6f,cosf(a)*1.05f),.05f,.05f),M_IRON);}}

/* ---- the reactor ---- */
static void cn_lid(v3 p,H*h){ /* the floor of the reactor hall: a disc of channel caps, radius 5, top at y=0 */
 float r=hypotf(p.x,p.z);
 U(h,mx(r-5.0f,fabsf(p.y+.35f)-.22f)-.02f,M_CONC);
 U(h,tor(p,V(0,-.1f,0),4.92f,.14f),M_IRON);
 float st=.4f;float ix=floorf(p.x/st+.5f),iz=floorf(p.z/st+.5f);
 if(hypotf(ix*st,iz*st)<4.55f){int k=((int)ix*7+(int)iz*13+990)%17;int m=k==0?M_BAND:k<3?M_HOUSE2:k<5?M_HOUSE3:M_HOUSE;
   U(h,box(V(p.x-ix*st,p.y,p.z-iz*st),V(0,-.08f,0),V(.165f,.095f,.165f),.025f),m);}
 else U(h,mx(r-4.75f,fabsf(p.y+.13f)-.04f),M_CONC);
}
static void cn_shield(v3 p,H*h){ /* the thousand-tonne lid, torn loose: disc with broken channel pipes */
 float r=hypotf(p.x,p.z);
 U(h,mx(r-4.2f,fabsf(p.y)-.55f)-.06f,M_CONC);
 {float a=atan2f(p.x,p.z),st=6.2831853f/28;float aa=a-floorf(a/st+.5f)*st;v3 q=V(sinf(aa)*r,p.y,cosf(aa)*r);U(h,box(q,V(0,0,4.27f),V(.12f,.66f,.1f),.03f),M_IRON);}
 U(h,tor(p,V(0,.6f,0),3.9f,.09f),M_COPPER);U(h,tor(p,V(0,-.6f,0),3.9f,.09f),M_COPPER);
 float st=.62f;float ix=floorf(p.x/st+.5f),iz=floorf(p.z/st+.5f);
 if(hypotf(ix*st,iz*st)<3.6f){int k=((int)ix*31+(int)iz*17+999)%11;v3 q=V(p.x-ix*st,p.y,p.z-iz*st);
   float up=.62f+(k%5)*.28f,dn=.7f+((k*3)%7)*.3f;
   U(h,cap(q,V(0,.4f,0),V(((k%3)-1)*.06f,up,((k%4)-1.5f)*.04f),.07f,.06f),(k&1)?M_IRON:M_COPPER);
   U(h,cap(q,V(0,-.4f,0),V(((k%5)-2)*.05f,-dn,((k%3)-1)*.06f),.075f,.05f),(k&2)?M_IRON:M_COPPER);}
 else U(h,mx(r-3.9f,fabsf(p.y)-.62f),M_CONC);
}
static void cn_core(v3 p,H*h){ /* cutaway of the graphite stack: back half of a cylinder, origin at its base */
 float r=hypotf(p.x,p.z);
 float d=mx(mx(r-3.4f,fabsf(p.y-2.5f)-2.5f),p.z);
 float st=.62f;float ix=floorf(p.x/st+.5f),iz=floorf(p.z/st+.5f);
 float gx=fabsf(p.x-ix*st),gz=fabsf(p.z-iz*st);
 d=mx(d,-mx(.3f-gx,.02f)); d=mx(d,-mx(.3f-gz,.02f));            /* joints between the columns */
 d=mx(d,-(fabsf(fabsf(p.y-floorf(p.y/1.0f+.5f))-0.f)-.018f));    /* courses */
 d=mx(d,-(hypotf(p.x-ix*st,p.z-iz*st)-.15f));                    /* channels */
 U(h,d,M_ROCK);
 U(h,mx(mx(fabsf(r-3.62f)-.12f,fabsf(p.y-2.5f)-2.5f),p.z+.05f),M_HOUSE2);  /* steel shroud */
 U(h,box(p,V(0,-.3f,-1.7f),V(3.9f,.3f,1.9f),.06f),M_CONC);
}
static void cn_rod(v3 p,H*h){ /* control rod: absorber above y=0, graphite tip below */
 U(h,cyl(p,V(0,2.15f,0),.15f,2.15f,.05f),M_IRON);
 for(int i=0;i<6;i++)U(h,tor(p,V(0,.3f+i*.75f,0),.155f,.03f),M_GOLD);
 U(h,cyl(p,V(0,-.75f,0),.155f,.72f,.06f),M_WOOD2);
 U(h,sph(p,V(0,-1.47f,0),.15f),M_WOOD2);
 U(h,cap(p,V(0,4.3f,0),V(0,5.0f,0),.05f,.05f),M_IRON);
}
static void cn_graphite(v3 p,H*h){ /* a broken graphite block with its bore */
 float d=box(p,V(0,0,0),V(.34f,.55f,.34f),.04f);d=mx(d,-(hypotf(p.x,p.z)-.15f));
 d=mx(d,dot(p,nrm(V(.7f,.6f,.3f)))-.56f);d=mx(d,dot(p,nrm(V(-.5f,-.7f,.5f)))-.6f);
 U(h,d,M_ROCK);
}

/* ---- the plant ---- */
static void cn_chimney(v3 p,H*h){ /* the striped vent stack, 16 high, with its lattice */
 float r=hypotf(p.x,p.z);float rr=.62f-clampf(p.y/16,0,1)*.2f;
 float d=mx(r-rr,fabsf(p.y-8)-8);U(h,d,((int)floorf(p.y/1.6f))&1?M_WHITE:M_BAND);
 U(h,tor(p,V(0,16,0),.42f,.09f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(1.55f,0,1.55f),V(.75f,13.5f,.75f),.07f,.05f),M_IRON);
 for(int i=1;i<9;i++){float y=i*1.5f;float w=1.55f-y/13.5f*.8f;
   U(h,cap(a,V(w,y,0),V(w,y,w),.04f,.04f),M_IRON);U(h,cap(a,V(0,y,w),V(w,y,w),.04f,.04f),M_IRON);
   U(h,cap(a,V(w,y,w),V(w-.09f,y+1.5f,0),.025f,.025f),M_IRON);}
 for(int i=1;i<4;i++)U(h,mx(fabsf(r-rr-.22f)-.2f,fabsf(p.y-i*4.4f)-.05f),M_IRON);
}
static void cn_windows(v3 p,H*h,float x0,float x1,float y,float z,float half){ /* a strip of glazing on the front face */
 float x=clampf(p.x,x0,x1);float ix=floorf((x-x0)/.5f);float cx=x0+ix*.5f+.25f;
 U(h,box(p,V(mn(cx,x1-.2f),y,z),V(.17f,half,.04f),.01f),M_WINDOW);
}
static void cn_block(v3 p,H*h){ /* reactor building: 7 x 6 x 5, origin at ground centre */
 if(box(p,V(0,3.4f,0),V(3.8f,3.6f,2.9f),0)>.4f){U(h,box(p,V(0,3.4f,0),V(3.8f,3.6f,2.9f),0),M_CONC);return;}
 U(h,box(p,V(0,3,0),V(3.5f,3,2.5f),.05f),M_CONC);
 {float x=fmodf(p.x+35.0f,1.0f)-.5f;U(h,mx(box(V(x,p.y,p.z),V(0,3.2f,2.52f),V(.09f,2.7f,.07f),.02f),fabsf(p.x)-3.4f),M_CONC);}
 cn_windows(p,h,-3.3f,3.3f,1.0f,2.53f,.34f);cn_windows(p,h,-3.3f,3.3f,4.9f,2.53f,.22f);
 {v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(2.0f,6.35f,0),V(.8f,.35f,1.2f),.05f),M_CONC);U(h,cyl(a,V(.7f,6.3f,1.4f),.28f,.3f,.04f),M_IRON);}
 U(h,box(p,V(0,6.03f,2.42f),V(3.6f,.1f,.14f),.02f),M_HOUSE2);
}
static float cn_jag(float x,float z){return 3.3f+.9f*sinf(x*2.3f+1)*sinf(z*1.9f)+.7f*sinf(x*5.1f+z*3.3f)*.6f+fabsf(x)*.62f;}
static void cn_blockx(v3 p,H*h){ /* the same building, torn open */
 if(box(p,V(0,3.6f,0),V(3.9f,3.9f,3.0f),0)>.4f){U(h,box(p,V(0,3.6f,0),V(3.9f,3.9f,3.0f),0),M_CONC);return;}
 float d=box(p,V(0,3,0),V(3.5f,3,2.5f),.05f);
 d=mx(d,(p.y-cn_jag(p.x,p.z))*.45f);
 d=mx(d,-box(p,V(0,4.6f,0),V(2.7f,3.0f,1.9f),.1f));             /* hollowed out */
 U(h,d,M_CONC);
 {float x=fmodf(p.x+35.0f,1.0f)-.5f;U(h,mx(mx(box(V(x,p.y,p.z),V(0,3.2f,2.52f),V(.09f,2.7f,.07f),.02f),fabsf(p.x)-3.4f),(p.y-cn_jag(p.x,p.z))*.45f),M_CONC);}
 cn_windows(p,h,-3.3f,3.3f,1.0f,2.53f,.34f);
 /* bent steel sticking out of the wreck */
 for(int i=0;i<9;i++){float x=-2.8f+i*.7f;float z=((i*5)%7)*.6f-1.8f;v3 a=V(x*.7f,2.4f,z*.6f),b=V(x+sinf(i*2.3f)*.9f,4.3f+1.6f*sinf(i*1.7f)*sinf(i*1.7f),z+cosf(i*1.3f)*.8f);
   U(h,cap(p,a,b,.07f,.05f),M_IRON);U(h,cap(p,b,add(b,V(sinf(i*4.1f)*.7f,-.3f,cosf(i*3.0f)*.5f)),.05f,.03f),M_IRON);}
 U(h,box(p,V(0,.7f,0),V(2.6f,.7f,1.8f),.1f),M_ROCK);
}
static void cn_turbine(v3 p,H*h){ /* long low machine hall, 18 x 3.2 x 3.4 */
 if(box(p,V(0,1.7f,0),V(9.2f,1.9f,1.9f),0)>.4f){U(h,box(p,V(0,1.7f,0),V(9.2f,1.9f,1.9f),0),M_CONC);return;}
 U(h,box(p,V(0,1.5f,0),V(9,1.5f,1.7f),.05f),M_CONC);
 cn_windows(p,h,-8.8f,8.8f,1.9f,1.72f,.5f);
 U(h,box(p,V(0,3.08f,0),V(9.05f,.09f,1.75f),.02f),M_HOUSE2);
 {float x=fmodf(p.x+90.0f,2.0f)-1.0f;U(h,mx(box(V(x,p.y,p.z),V(0,3.3f,0),V(.35f,.2f,.5f),.05f),fabsf(p.x)-8.4f),M_IRON);}
}

/* ---- Pripyat ---- */
static void cn_apart(v3 p,H*h){ /* prefab block of flats: 6.4 wide, 8 high, origin at ground centre */
 if(box(p,V(0,4.1f,0),V(3.4f,4.3f,1.2f),0)>.35f){U(h,box(p,V(0,4.1f,0),V(3.4f,4.3f,1.2f),0),M_CONC);return;}
 float d=box(p,V(0,4,0),V(3.2f,4,.9f),.03f);U(h,d,M_HOUSE);
 float ix=floorf(clampf(p.x+3.2f,0,6.3f)/.8f),iy=floorf(clampf(p.y-.3f,0,7.6f)/.96f);
 v3 c=V(-3.2f+ix*.8f+.4f,.3f+iy*.96f+.55f,0);
 h->d=mx(h->d,-box(p,V(c.x,c.y,.9f),V(.24f,.3f,.09f),.01f));
 U(h,box(p,V(c.x,c.y,.84f),V(.22f,.28f,.02f),.005f),M_WINDOW);
 U(h,box(p,V(c.x,c.y,.855f),V(.012f,.28f,.02f),.004f),M_FRAME);
 if(((int)ix*3+(int)iy)%4==1){U(h,box(p,V(c.x,c.y-.36f,.99f),V(.36f,.05f,.14f),.01f),M_CONC);U(h,box(p,V(c.x,c.y-.22f,1.11f),V(.35f,.11f,.018f),.006f),((int)iy&1)?M_HOUSE2:M_HOUSE3);}
 {float y=fmodf(p.y+9.6f-.3f,.96f);U(h,mx(box(V(p.x,y,p.z),V(0,.0f,.9f),V(3.22f,.022f,.02f),.005f),fabsf(p.y-4)-3.9f),M_CONC);}
 U(h,box(p,V(0,8.08f,0),V(3.26f,.09f,.96f),.02f),M_CONC);
 {v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(1.6f,8.35f,0),V(.35f,.2f,.35f),.03f),M_CONC);U(h,cap(a,V(2.5f,8.1f,0),V(2.5f,9.0f,0),.02f,.02f),M_IRON);}
}
static void cn_ferris(v3 p,H*h){ /* wheel only: centred on the hub, radius 5, in the xy plane */
 float r=hypotf(p.x,p.y),a=atan2f(p.y,p.x);
 v3 q=V(p.x,p.y,fabsf(p.z));
 U(h,hypotf(r-5.0f,q.z-.34f)-.075f,M_IRON);U(h,hypotf(r-4.3f,q.z-.34f)-.045f,M_IRON);
 float st=6.2831853f/16;float aa=a-floorf(a/st+.5f)*st;v3 s=V(cosf(aa)*r,sinf(aa)*r,q.z);
 U(h,cap(s,V(.3f,0,.34f),V(5.0f,0,.34f),.035f,.035f),M_IRON);
 {float bb=a-floorf(a/st)*st-st*.5f;v3 t=V(cosf(bb)*r,sinf(bb)*r,p.z);U(h,cap(t,V(5.0f*cosf(st*.5f),0,-.34f),V(5.0f*cosf(st*.5f),0,.34f),.035f,.035f),M_IRON);}
 {v3 c=V(p.x,p.z,p.y);U(h,cyl(c,V(0,0,0),.42f,.55f,.08f),M_GOLD);}
}
static void cn_ferrisleg(v3 p,H*h){ /* the A-frames: hub at y=0, ground at y=-6.4 */
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(0,0,.75f),V(2.8f,-6.4f,1.05f),.13f,.17f),M_HOUSE2);
 U(h,cap(a,V(0,-3.4f,.9f),V(1.45f,-3.4f,.93f),.06f,.06f),M_HOUSE2);
 U(h,cap(p,V(0,0,-.8f),V(0,0,.8f),.11f,.11f),M_IRON);
 U(h,box(a,V(2.8f,-6.35f,1.05f),V(.4f,.12f,.4f),.03f),M_CONC);
}
static void cn_cabin(v3 p,H*h){ /* a yellow gondola hanging from the origin */
 U(h,cap(p,V(0,0,0),V(0,-.45f,0),.035f,.035f),M_IRON);
 U(h,mx(ell(p,V(0,-.5f,0),V(.6f,.3f,.6f)),-.5f-p.y)-.02f,M_GOLD);
 U(h,mx(hypotf(p.x,p.z)-.55f,fabsf(p.y+1.12f)-.2f)-.02f,M_GOLD);
 {float a=atan2f(p.x,p.z),st=1.5708f;float aa=a-floorf(a/st+.5f)*st;float r=hypotf(p.x,p.z);U(h,cap(V(sinf(aa)*r,p.y,cosf(aa)*r),V(.38f,-.92f,.38f),V(.38f,-.55f,.38f),.028f,.028f),M_IRON);}
 U(h,cyl(p,V(0,-1.36f,0),.45f,.05f,.02f),M_IRON);
}
static void cn_bus(v3 p,H*h){ /* a boxy 1980s bus, 5 long (x), wheels on y=0 */
 U(h,box(p,V(0,1.15f,0),V(2.5f,.78f,.85f),.22f),M_HOUSE);
 U(h,box(p,V(0,.62f,0),V(2.52f,.2f,.87f),.08f),M_HOUSE2);
 v3 a=V(p.x,p.y,fabsf(p.z));
 {float x=clampf(p.x+2.15f,0,4.1f);float ix=floorf(x/.7f);float cx=-2.15f+ix*.7f+.3f;U(h,box(a,V(cx,1.47f,.84f),V(.27f,.28f,.035f),.04f),M_GLASS);}
 U(h,box(p,V(2.49f,1.42f,0),V(.035f,.36f,.68f),.05f),M_GLASS);U(h,box(p,V(-2.49f,1.45f,0),V(.035f,.28f,.6f),.05f),M_GLASS);
 {v3 q=V(fabsf(p.x),p.z,p.y);v3 w=V(q.x,fabsf(q.y),q.z);U(h,cyl(w,V(1.65f,.8f,.38f),.38f,.13f,.06f),M_IRON);U(h,cyl(w,V(1.65f,.9f,.38f),.17f,.05f,.02f),M_WHITE);}
 {v3 q=V(p.x,p.y,fabsf(p.z));U(h,sph(q,V(2.5f,.82f,.55f),.1f),M_LAMP);}
}
static void cn_firetruck(v3 p,H*h){ /* red fire engine, cab toward +x, wheels on y=0 */
 U(h,box(p,V(1.75f,1.3f,0),V(.75f,.8f,.85f),.2f),M_BAND);
 U(h,box(p,V(2.5f,1.6f,0),V(.035f,.32f,.66f),.04f),M_GLASS);
 {v3 a=V(p.x,p.y,fabsf(p.z));U(h,box(a,V(1.8f,1.62f,.85f),V(.42f,.3f,.03f),.04f),M_GLASS);}
 U(h,box(p,V(-.8f,1.12f,0),V(1.6f,.55f,.88f),.1f),M_BAND);
 U(h,box(p,V(.0f,.62f,0),V(2.5f,.14f,.8f),.04f),M_IRON);
 {v3 a=V(p.x,p.y,fabsf(p.z));for(int i=0;i<3;i++)U(h,box(a,V(-1.8f+i*.95f,1.12f,.89f),V(.4f,.36f,.025f),.04f),M_HOUSE2);
   U(h,cap(a,V(-2.4f,1.9f,.42f),V(1.0f,1.9f,.42f),.05f,.05f),M_WHITE);}
 {float x=fmodf(p.x+24.0f,.34f)-.17f;U(h,mx(cap(V(x,p.y,p.z),V(0,1.9f,-.42f),V(0,1.9f,.42f),.03f,.03f),mx(p.x-1.0f,-2.4f-p.x)),M_WHITE);}
 {v3 q=V(p.x,p.z,p.y);v3 w=V(q.x,fabsf(q.y),q.z);for(int i=0;i<3;i++){float x=i==0?1.75f:i==1?-.75f:-1.75f;U(h,cyl(w,V(x,.84f,.45f),.45f,.14f,.07f),M_IRON);U(h,cyl(w,V(x,.95f,.45f),.2f,.05f,.02f),M_CONC);}}
 U(h,cyl(p,V(1.75f,2.2f,0),.16f,.1f,.05f),M_REDGLASS);
}

/* ---- gear worn or carried ---- */
static void cn_valve(v3 p,H*h){ /* hand wheel facing +z, radius 1 */
 v3 q=V(p.x,p.z,p.y);U(h,tor(q,V(0,0,0),1.0f,.11f),M_BAND);
 for(int i=0;i<3;i++){float a=i*1.0472f;U(h,cap(p,V(cosf(a),sinf(a),0),V(-cosf(a),-sinf(a),0),.065f,.065f),M_BAND);}
 U(h,sph(p,V(0,0,0),.22f),M_IRON);U(h,cap(p,V(0,0,0),V(0,0,-.7f),.11f,.11f),M_IRON);
}
static void cn_pipe(v3 p,H*h){ /* along x from -1 to 1, radius .3, with a flange in the middle */
 v3 q=V(p.y,p.x,p.z);U(h,cyl(q,V(0,0,0),.3f,1.02f,.03f),M_HOUSE2);
 U(h,cyl(q,V(0,0,0),.4f,.09f,.02f),M_IRON);
 {float a=atan2f(p.y,p.z),st=.785398f;float aa=a-floorf(a/st+.5f)*st;float r=hypotf(p.y,p.z);U(h,cyl(V(sinf(aa)*r,p.x,cosf(aa)*r-.34f),V(0,0,0),.045f,.13f,.01f),M_IRON);}
}
static void cn_elephant(v3 p,H*h){ /* the lava lump, about 4 wide, sitting on y=0 */
 float d=ell(p,V(0,.55f,0),V(1.65f,.95f,1.35f));
 d=smin(d,ell(p,V(-.55f,1.25f,-.3f),V(.9f,1.0f,.8f)),.35f);
 d=smin(d,ell(p,V(1.15f,.35f,.55f),V(1.05f,.55f,.85f)),.3f);
 d=smin(d,ell(p,V(-1.3f,.2f,.7f),V(.95f,.38f,.75f)),.3f);
 d=smin(d,cap(p,V(.2f,3.2f,-.9f),V(-.3f,1.6f,-.5f),.3f,.5f),.3f);
 d+=(sinf(p.y*11+sinf(p.x*3)*2)*.035f+sinf(p.x*9+p.z*4)*sinf(p.z*11)*.03f+sinf(p.x*23)*sinf(p.y*29)*sinf(p.z*21)*.012f);
 U(h,mx(d*.75f,-p.y),M_ROCK);
}
static void cn_geiger(v3 p,H*h){ /* hand-held counter, face toward +z */
 U(h,box(p,V(0,0,0),V(.55f,.38f,.2f),.08f),M_HOUSE2);
 U(h,box(p,V(-.1f,.04f,.2f),V(.3f,.2f,.02f),.02f),M_WHITE);
 U(h,cap(p,V(-.1f,-.1f,.235f),V(.09f,.17f,.235f),.012f,.006f),M_BAND);
 U(h,sph(p,V(.36f,.18f,.2f),.055f),M_REDGLASS);U(h,sph(p,V(.36f,-.05f,.2f),.05f),M_IRON);U(h,sph(p,V(.36f,-.22f,.2f),.05f),M_IRON);
 U(h,tor(V(p.x,p.y-.42f,p.z),V(0,0,0),.02f,.02f),M_IRON);
 U(h,cap(p,V(-.3f,.38f,0),V(.3f,.38f,0),.05f,.05f),M_IRON);
}
static void cn_shovel(v3 p,H*h){ /* grip at the origin, blade toward -y */
 U(h,cap(p,V(0,.6f,0),V(0,-1.7f,0),.055f,.055f),M_WOOD);U(h,cap(p,V(-.18f,.66f,0),V(.18f,.66f,0),.05f,.05f),M_WOOD);
 float d=box(p,V(0,-2.05f,.04f),V(.36f,.4f,.035f),.03f);U(h,d,M_IRON);
 U(h,cap(p,V(0,-1.65f,0),V(0,-1.85f,.04f),.09f,.1f),M_IRON);
 {v3 a=V(fabsf(p.x),p.y,p.z);U(h,cap(a,V(.35f,-1.7f,.09f),V(.33f,-2.42f,.09f),.035f,.02f),M_IRON);}
}
static void cn_apron(v3 p,H*h){ /* lead sheet tied over the chest, in torso coordinates */
 U(h,box(p,V(0,-1.55f,.64f),V(.72f,.85f,.07f),.05f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,cap(a,V(.55f,-.75f,.66f),V(.62f,-.3f,.3f),.055f,.055f),M_LEATHER);
 U(h,box(p,V(0,-2.5f,.6f),V(.55f,.14f,.07f),.04f),M_IRON);U(h,box(p,V(0,-1.6f,.73f),V(.74f,.05f,.03f),.01f),M_LEATHER);
}
static void cn_tank(v3 p,H*h){ /* air tank on the back, torso coordinates */
 U(h,cap(p,V(0,-.55f,-.95f),V(0,-1.9f,-.95f),.36f,.36f),M_GOLD);U(h,cap(p,V(0,-.2f,-.95f),V(0,-.05f,-.95f),.1f,.08f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,cap(a,V(.5f,-.35f,.35f),V(.45f,-1.9f,.62f),.06f,.06f),M_IRON);U(h,cap(a,V(.5f,-.35f,.35f),V(.2f,-.4f,-.8f),.06f,.06f),M_IRON);
}
static void cn_case(v3 p,H*h){ /* a small suitcase standing on y=0 */
 U(h,box(p,V(0,.55f,0),V(.72f,.55f,.24f),.09f),M_LEATHER);
 U(h,tor(V(p.x,p.z,p.y-1.12f),V(0,0,0),.2f,.045f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(.42f,.55f,0),V(.06f,.57f,.26f),.02f),M_WOOD2);
}

/* ---- the shelters ---- */
static void cn_sarc(v3 p,H*h){ /* the first concrete shelter: angular grey blocks, 8 x 7.4 x 6 */
 if(box(p,V(0,3.8f,0),V(4.8f,4.1f,3.6f),0)>.4f){U(h,box(p,V(0,3.8f,0),V(4.8f,4.1f,3.6f),0),M_IRON);return;}
 float d=box(p,V(0,3.0f,0),V(3.6f,3.0f,2.6f),.04f);
 d=mx(d,dot(sub(p,V(0,6.0f,0)),nrm(V(.0f,1,.55f)))-.1f);
 U(h,d,M_HOUSE2);
 for(int i=0;i<8;i++){float x=-3.15f+i*.9f;U(h,box(p,V(x,2.5f,2.72f),V(.17f,2.5f,.22f),.03f),M_HOUSE2);}
 for(int i=0;i<7;i++){float x=-3.0f+i*1.0f;U(h,cap(p,V(x,6.55f,-1.6f),V(x,4.9f,2.5f),.13f,.13f),M_IRON);}
 U(h,box(p,V(-2.0f,6.5f,-1.2f),V(1.2f,.6f,.9f),.05f),M_HOUSE);U(h,box(p,V(2.2f,6.2f,-1.0f),V(.9f,.5f,.8f),.05f),M_HOUSE);
}
static void cn_arch_(v3 p,H*h,int hole){ /* the New Safe Confinement: a vaulted shell, span 12, 7 high, 10 deep (z) */
 float ex=p.x/6.0f,ey=p.y/6.9f;float k=sqrtf(ex*ex+ey*ey);float d2=(k-1)*6.0f;
 float shell=mx(mx(fabsf(d2)-.11f,fabsf(p.z)-5.0f),-p.y);
 float zz=fmodf(p.z+50.0f,1.25f)-.625f;
 float rib=mx(mx(hypotf(d2-.19f,zz)-.085f,fabsf(p.z)-5.05f),-p.y);
 float a=atan2f(ex,ey);float st=.19635f;float aa=(a-floorf(a/st+.5f)*st)*6.4f;
 float purlin=mx(mx(hypotf(d2-.15f,aa)-.045f,fabsf(p.z)-5.0f),-p.y);
 if(hole){ /* the drone strike: a ragged opening high on the near side */
   v3 c=V(2.1f,6.3f,2.2f);float an=atan2f(p.z-c.z,p.x-c.x);float cut=len(sub(p,c))-(1.05f+.2f*sinf(an*5)+.1f*sinf(an*11));
   shell=mx(shell,-cut);purlin=mx(purlin,-(cut+.15f));
   U(h,mx(mx(fabsf(d2-.07f)-.13f,fabsf(cut-.1f)-.13f),-p.y),M_WOOD2);}
 U(h,shell,M_WHITE);U(h,mn(rib,purlin),M_CONC);
 v3 q=V(fabsf(p.x),p.y,p.z);U(h,box(q,V(6.05f,.22f,0),V(.42f,.22f,5.15f),.05f),M_HOUSE2);
}
static void cn_arch(v3 p,H*h){cn_arch_(p,h,0);}static void cn_archhole(v3 p,H*h){cn_arch_(p,h,1);}

/* ---- nature ---- */
static void cn_pine(v3 p,H*h){ /* 6 high, base at y=0 */
 U(h,cap(p,V(0,0,0),V(0,2.0f,0),.2f,.14f),M_TRUNK);
 for(int i=0;i<5;i++){float y0=1.2f+i*.95f,hh=1.5f-i*.1f,r=1.45f-i*.24f;
   float t=clampf((p.y-y0)/hh,0,1);float an=atan2f(p.x,p.z);float rr=r*(1-t)*(1+.09f*sinf(an*9+i*2));
   float d=mx((hypotf(p.x,p.z)-rr)*.75f,fabsf(p.y-y0-hh*.5f)-hh*.5f);U(h,d-.02f,i&1?M_LEAF:M_LEAF2);}
}
static void cn_tree(v3 p,H*h){ /* a broadleaf tree, 5 high */
 U(h,cap(p,V(0,0,0),V(.1f,2.4f,0),.22f,.13f),M_TRUNK);
 U(h,cap(p,V(.06f,1.6f,0),V(-.8f,3.0f,.2f),.1f,.06f),M_TRUNK);U(h,cap(p,V(.07f,1.9f,0),V(.9f,3.2f,-.2f),.1f,.06f),M_TRUNK);
 float d=ell(p,V(0,3.7f,0),V(1.35f,1.15f,1.25f));d=smin(d,sph(p,V(-1.0f,3.2f,.3f),.75f),.3f);d=smin(d,sph(p,V(1.05f,3.4f,-.2f),.8f),.3f);d=smin(d,sph(p,V(.2f,4.6f,.1f),.8f),.3f);
 d+=sinf(p.x*9)*sinf(p.y*11)*sinf(p.z*10)*.09f;U(h,d*.8f,((int)floorf(p.y*1.3f+p.x))&1?M_LEAF:M_LEAF2);
}
static void cn_wolf(v3 p,H*h){ /* standing, head toward +x, paws on y=0 */
 float d=ell(p,V(-.1f,.95f,0),V(.75f,.36f,.3f));
 d=smin(d,ell(p,V(.38f,1.05f,0),V(.4f,.42f,.33f)),.2f);
 d=smin(d,cap(p,V(.55f,1.15f,0),V(.9f,1.5f,0),.2f,.17f),.12f);
 d=smin(d,ell(p,V(.98f,1.58f,0),V(.27f,.23f,.22f)),.08f);
 d=smin(d,cap(p,V(1.1f,1.53f,0),V(1.45f,1.45f,0),.12f,.07f),.05f);
 U(h,d,M_FUR);
 v3 a=V(p.x,p.y,fabsf(p.z));
 U(h,cap(a,V(.9f,1.74f,.11f),V(.86f,2.02f,.15f),.085f,.012f),M_FUR);
 U(h,sph(p,V(1.51f,1.46f,0),.06f),M_IRON);U(h,sph(a,V(1.17f,1.66f,.13f),.035f),M_IRON);
 U(h,cap(a,V(.45f,.9f,.2f),V(.52f,.08f,.2f),.11f,.06f),M_FUR);
 U(h,cap(a,V(-.6f,.95f,.19f),V(-.78f,.5f,.19f),.16f,.09f),M_FUR);U(h,cap(a,V(-.78f,.5f,.19f),V(-.66f,.08f,.19f),.08f,.06f),M_FUR);
 U(h,cap(a,V(.52f,.07f,.2f),V(.66f,.06f,.2f),.07f,.055f),M_FUR);U(h,cap(a,V(-.66f,.07f,.19f),V(-.52f,.06f,.19f),.07f,.055f),M_FUR);
 U(h,cap(p,V(-.75f,1.05f,0),V(-1.35f,.62f,0),.12f,.15f),M_FUR);
}
static void cn_horse(v3 p,H*h){ /* a stocky wild horse, head toward +x, hooves on y=0 */
 float d=ell(p,V(-.1f,1.5f,0),V(.95f,.55f,.45f));
 d=smin(d,cap(p,V(.55f,1.65f,0),V(1.1f,2.4f,0),.32f,.2f),.15f);
 d=smin(d,cap(p,V(1.1f,2.45f,0),V(1.62f,2.02f,0),.22f,.13f),.1f);
 U(h,d,M_SAND);
 v3 a=V(p.x,p.y,fabsf(p.z));
 U(h,cap(a,V(1.05f,2.65f,.1f),V(1.02f,2.92f,.14f),.07f,.015f),M_SAND);
 U(h,cap(p,V(.55f,2.05f,0),V(1.1f,2.75f,0),.09f,.09f),M_WOOD2);
 U(h,cap(a,V(.5f,1.3f,.25f),V(.55f,.6f,.25f),.14f,.085f),M_SAND);U(h,cap(a,V(.55f,.6f,.25f),V(.55f,.12f,.25f),.08f,.065f),M_WOOD2);
 U(h,cap(a,V(-.72f,1.45f,.26f),V(-.95f,.85f,.26f),.22f,.1f),M_SAND);U(h,cap(a,V(-.95f,.85f,.26f),V(-.82f,.12f,.26f),.085f,.065f),M_WOOD2);
 U(h,sph(a,V(.55f,.09f,.25f),.1f),M_IRON);U(h,sph(a,V(-.82f,.09f,.26f),.1f),M_IRON);
 U(h,cap(p,V(-1.0f,1.7f,0),V(-1.35f,.8f,0),.09f,.17f),M_WOOD2);
 U(h,sph(a,V(1.38f,2.34f,.17f),.04f),M_IRON);
}
