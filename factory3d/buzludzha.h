/* ---------------- Buzludzha (1868-today): monument, props and hats ----------------
   unit for the monument = 5 m; its local origin is the middle of the saucer on the flattened peak, front toward +z */

/* revolved 2d profile (r,y) */
static float lathe(v3 p,const float*v,int n){return poly(hypotf(p.x,p.z),p.y,v,n);}
static void bz_body(v3 p,H*h){
 static const float B[]={-1,0, 3.55f,0, 3.55f,.62f, 3.75f,.7f, 6.0f,1.72f, 6.04f,1.8f, 5.72f,1.82f, 5.72f,2.2f, 6.12f,2.24f, 6.12f,2.42f, 5.9f,2.46f, -1,2.46f};
 float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);
 float d=lathe(p,B,12);
 /* shallow radial grooves in the underside cone and the plinth */
 if(p.y<1.7f){float st=6.2831853f/32;float a=fabsf(an-floorf(an/st+.5f)*st)*r;d=mx(d,-mx(a-.045f,(p.y<.62f?r-3.48f:(r-(3.75f+(p.y-.7f)*2.2f)+.07f))*-1));}
 int m=(p.y>1.81f&&p.y<2.21f&&r>5.45f)?M_WBAND:M_CONC;
 U(h,d,m);
 /* thin mullions standing just outside the window band */
 {float st=6.2831853f/48;float a=an-floorf(an/st+.5f)*st;v3 q=V(sinf(a)*r,p.y,cosf(a)*r);U(h,box(q,V(0,2.0f,5.76f),V(.035f,.22f,.06f),.01f),M_CONC);}
}
/* one sixteenth of the copper roof, centred on +z */
static float wedge_clip(v3 p,float a){return fabsf(p.x)*cosf(a)-p.z*sinf(a);}
static const float ROOF_PTS[][2]={{6.0f,2.46f},{5.2f,2.86f},{3.9f,3.34f},{2.5f,3.68f},{1.15f,3.84f}};
static float roofline(float r,float y){float d=1e3f;for(int i=0;i<4;i++){float ax=ROOF_PTS[i][0],ay=ROOF_PTS[i][1],ex=ROOF_PTS[i+1][0]-ax,ey=ROOF_PTS[i+1][1]-ay,wx=r-ax,wy=y-ay;
  float t=clampf((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1);d=mn(d,hypotf(wx-ex*t,wy-ey*t));}return d;}
static void bz_roofw(v3 p,H*h){float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);
 float d=roofline(r,p.y)-.075f;
 float st=6.2831853f/64;float a=fabsf(an-floorf(an/st+.5f)*st)*r;d=mn(d,mx(roofline(r,p.y-.07f)-.045f,a-.03f));  /* standing seams */
 d=mx(d,wedge_clip(p,6.2831853f/32-.002f));U(h,d,M_COPPER);}
static void bz_cap(v3 p,H*h){static const float C[]={-1,3.7f, 1.3f,3.78f, 1.1f,3.98f, .55f,4.1f, -1,4.13f};U(h,lathe(p,C,5),M_COPPER);
 U(h,tor(p,V(0,3.82f,0),1.24f,.05f),M_CONC);}
/* the bare skeleton under one roof wedge */
static void bz_ribw(v3 p,H*h){float r=hypotf(p.x,p.z),an=atan2f(p.x,p.z);
 float st=6.2831853f/32;float a=fabsf(fabsf(an)-st*.5f)*r;
 float rib=mx(mx(roofline(r,p.y+.06f)-.07f,a-.04f),r-6.0f);
 float ring=1e3f;for(int i=1;i<4;i++){float rr=ROOF_PTS[i][0],yy=ROOF_PTS[i][1]-.07f;ring=mn(ring,hypotf(r-rr,p.y-yy)-.038f);}
 ring=mn(ring,hypotf(r-5.85f,p.y-2.5f)-.06f);
 float br=mx(mx(mn(fabsf(p.y-2.46f-(r-2.5f)*.25f),1e3f)-.02f,a-.02f),mx(2.5f-r,r-4.6f));
 U(h,mx(mn(mn(rib,ring),br),wedge_clip(p,6.2831853f/32+.004f)),M_IRON);
 for(int i=1;i<4;i++){float rr=ROOF_PTS[i][0],yy=ROOF_PTS[i][1]-.08f;float aa=fabsf(an)-st*.5f;v3 q=V(sinf(aa)*r,p.y,cosf(aa)*r);U(h,cap(q,V(0,2.42f,rr),V(0,yy,rr),.045f,.045f),M_IRON);}
}
static void bz_entry(v3 p,H*h){
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,box(p,V(0,.82f,4.0f),V(1.35f,.82f,.95f),.04f),M_CONC);
 /* doorway */
 h->d=mx(h->d,-box(p,V(0,.82f,4.95f),V(.62f,.5f,.34f),.03f));
 U(h,box(p,V(0,.82f,4.62f),V(.62f,.5f,.05f),.01f),M_IRON);
 U(h,box(p,V(0,.82f,4.68f),V(.022f,.5f,.03f),.005f),M_CONC);
 U(h,box(p,V(0,1.74f,4.25f),V(1.6f,.1f,1.0f),.03f),M_CONC);
 /* the two slabs that carried the giant concrete letters */
 {v3 q=V(a.x-2.35f,p.y,p.z-4.35f);float c=cosf(-.32f),s=sinf(-.32f);v3 r=V(q.x*c-q.z*s,q.y,q.x*s+q.z*c);
  U(h,box(r,V(0,.78f,0),V(.92f,.78f,.16f),.03f),M_CONC);
  /* rows of raised blocks, like lines of huge relief lettering seen from a distance */
  for(int j=0;j<4;j++){float x=-.78f,ly=.3f+j*.34f;for(int i=0;i<6&&x<.74f;i++){float w=.07f+.055f*((i*7+j*5)%4)*.9f;w=mn(w,.78f-x);
    if(w>.04f)U(h,box(r,V(x+w*.5f,ly,.18f),V(w*.5f-.022f,.095f,.035f),.01f),M_CONC);x+=w;}}}
}
static void bz_stairs(v3 p,H*h){
 for(int i=0;i<7;i++){float z=5.0f+i*.3f,top=.34f-i*.05f;U(h,box(p,V(0,top*.5f-.02f,z),V(1.5f+i*.09f,top*.5f+.03f,.17f),.012f),M_CONC);}
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,box(a,V(2.2f,.14f,5.9f),V(.1f,.17f,1.05f),.02f),M_CONC);
}
/* the 70 m tower: two concrete blades */
static void bz_tower(v3 p,H*h){
 v3 a=V(fabsf(p.x),p.y,p.z);float taper=1-clampf(p.y/14.f,0,1)*.12f;
 float d=box(V(a.x,p.y,p.z),V(.6f,7.0f,0),V(.43f*taper,7.0f,.62f*taper),.03f);
 d=mx(d,p.y-(13.9f-(a.x-.17f)*.9f));                       /* slanted crowns */
 U(h,d,M_CONC);
 for(int i=0;i<6;i++)U(h,box(p,V(0,1.0f+i*1.75f,0),V(.22f,.09f,.3f),.02f),M_CONC);
 U(h,box(p,V(0,11.6f,0),V(.2f,1.3f,.4f),.02f),M_CONC);
 U(h,box(p,V(0,.35f,0),V(1.5f,.35f,1.05f),.05f),M_CONC);
}
static const float STAR5[20]={0,1,.235f,.324f,.951f,.309f,.38f,-.124f,.588f,-.809f,0,-.4f,-.588f,-.809f,-.38f,-.124f,-.951f,.309f,-.235f,.324f};
static void bz_star(v3 p,H*h){float s=poly(p.x,p.y,STAR5,10);
 /* a faceted glass star: thicker toward the middle */
 float th=.05f+.13f*clampf(-s*2.2f,0,1);U(h,mx(s,fabsf(p.z)-th),M_REDGLASS);
 U(h,mx(fabsf(s+.01f)-.035f,fabsf(p.z)-.085f),M_GOLD);}
static void bz_shard(v3 p,H*h){static const float S[]={-.5f,-.4f,.45f,-.55f,.6f,.1f,.05f,.62f};U(h,mx(poly(p.x,p.y,S,4),fabsf(p.z)-.07f),M_REDGLASS);}
static void bz_slab(v3 p,H*h){U(h,box(p,V(0,0,0),V(.5f,.5f,.5f),.02f),M_CONC);}
static void bz_rifle(v3 p,H*h){ /* grip at the origin, muzzle toward +x */
 static const float S[]={-1.55f,-.55f,-1.45f,-.02f,-.35f,.13f,.2f,.16f,.2f,-.02f,-.3f,-.1f,-.55f,-.14f,-1.3f,-.58f};
 U(h,mx(poly(p.x,p.y,S,8),fabsf(p.z)-.075f),M_WOOD);
 U(h,cap(p,V(.05f,.13f,0),V(1.95f,.16f,0),.052f,.045f),M_IRON);U(h,cap(p,V(.1f,.06f,0),V(1.35f,.09f,0),.075f,.055f),M_WOOD);
 U(h,tor(V(p.x,p.z,p.y),V(-.18f,0,-.17f),.12f,.022f),M_IRON);
 U(h,box(p,V(.62f,.1f,0),V(.05f,.1f,.095f),.01f),M_GOLD);U(h,box(p,V(1.3f,.12f,0),V(.04f,.09f,.08f),.01f),M_GOLD);
}
/* a small person for crowds: 1.75 units high, feet at y=0 */
static void bz_figure(v3 p,H*h,int hatk,int up){
 v3 a=V(fabsf(p.x),p.y,p.z);
 U(h,cap(a,V(.13f,.75f,0),V(.15f,.08f,0),.11f,.085f),M_PANTS);
 U(h,ell(a,V(.16f,.06f,.06f),V(.11f,.07f,.18f)),M_BOOT);
 U(h,cap(p,V(0,.82f,0),V(0,1.24f,0),.2f,.24f),M_COAT);
 if(up){U(h,cap(a,V(.26f,1.3f,0),V(.55f,1.58f,.05f),.085f,.07f),M_COAT);U(h,cap(a,V(.55f,1.58f,.05f),V(.62f,1.98f,.08f),.07f,.055f),M_COAT);U(h,sph(a,V(.63f,2.06f,.09f),.075f),M_SKIN);}
 else{U(h,cap(a,V(.27f,1.3f,0),V(.34f,.98f,.03f),.085f,.07f),M_COAT);U(h,cap(a,V(.34f,.98f,.03f),V(.35f,.7f,.08f),.065f,.055f),M_COAT);U(h,sph(a,V(.355f,.63f,.09f),.07f),M_SKIN);}
 U(h,sph(p,V(0,1.56f,.01f),.19f),M_SKIN);
 U(h,mx(sph(p,V(0,1.6f,-.02f),.2f),-(p.y-1.58f-mx(0,p.z)*.55f)),M_HAIR);
 if(hatk==1){U(h,mx(sph(p,V(0,1.64f,0),.23f),1.64f-p.y),M_HAT);U(h,cyl(p,V(0,1.645f,0),.27f,.022f,.01f),M_HAT);}
 if(hatk==2){U(h,cyl(p,V(0,1.78f,-.01f),.17f,.13f,.06f),M_FUR);}
 if(hatk==3){U(h,cyl(p,V(0,1.78f,0),.135f,.1f,.03f),M_BAND);U(h,cap(p,V(0,1.88f,0),V(.12f,1.74f,-.1f),.018f,.03f),M_IRON);}
}
static void bz_man(v3 p,H*h){bz_figure(p,h,0,0);}static void bz_manup(v3 p,H*h){bz_figure(p,h,0,1);}
static void bz_worker(v3 p,H*h){bz_figure(p,h,1,0);}static void bz_workerup(v3 p,H*h){bz_figure(p,h,1,1);}
static void bz_rebel(v3 p,H*h){bz_figure(p,h,2,0);}static void bz_soldier(v3 p,H*h){bz_figure(p,h,3,0);}
/* parachute with its jumper; the harness is at the origin */
static void bz_chute(v3 p,H*h){
 v3 c=V(0,2.6f,0);float r=len(sub(p,c)),an=atan2f(p.x,p.z);
 float st=6.2831853f/12;float g=an-floorf(an/st+.5f)*st;
 float R=1.55f-.07f*(g*g)/(st*st*.25f);
 float d=mx(fabsf(r-R)-.028f,3.05f-p.y-.05f*cosf(an*12));
 U(h,d,((int)floorf(an/st+.5f+24))&1?M_CLOTH:M_CLOTH2);
 for(int i=0;i<12;i++){float a=i*st+st*.5f;U(h,cap(p,V(sinf(a)*1.42f,3.08f,cosf(a)*1.42f),V(0,.25f,0),.012f,.012f),M_ROPE);}
 U(h,cap(p,V(0,.1f,0),V(0,-.35f,0),.16f,.14f),M_COAT);U(h,sph(p,V(0,.36f,0),.14f),M_SKIN);U(h,mx(sph(p,V(0,.4f,0),.17f),.4f-p.y),M_HAT);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,cap(a,V(.09f,-.35f,0),V(.2f,-.85f,.06f),.085f,.07f),M_PANTS);U(h,cap(a,V(.14f,.05f,0),V(.1f,.45f,0),.055f,.045f),M_COAT);
}
/* a lattice building crane: base at the origin, jib toward +x */
static float bz_lattice(v3 p,float x0,float x1,float y0,float y1,float half,float cell,float rad){
 if(p.x<x0-rad*3||p.x>x1+rad*3||p.y<y0-rad*3||p.y>y1+rad*3||fabsf(p.z)>half+rad*3){return box(p,V((x0+x1)*.5f,(y0+y1)*.5f,0),V((x1-x0)*.5f,(y1-y0)*.5f,half),0)+rad;}
 int horiz=(x1-x0)>(y1-y0);float d=1e3f;
 float u=horiz?p.x-x0:p.y-y0,vv=horiz?p.y-(y0+y1)*.5f:p.x-(x0+x1)*.5f,L=horiz?x1-x0:y1-y0,hh=horiz?(y1-y0)*.5f:(x1-x0)*.5f;
 float zz=fabsf(fabsf(p.z)-half);
 d=mn(d,mx(hypotf(fabsf(fabsf(vv)-hh),zz)-rad,mx(-u,u-L)));
 float uu=fabsf(fmodf(u,cell*2)-cell);float diag=fabsf(vv-(uu/cell*2-1)*hh)*.7f;
 d=mn(d,mx(hypotf(diag,zz)-rad*.6f,mx(mx(-u,u-L),fabsf(vv)-hh)));
 float uc=fabsf(fmodf(u+cell*.5f,cell)-cell*.5f);d=mn(d,mx(hypotf(uc,fabsf(vv)-hh)-rad*.6f,fabsf(p.z)-half));
 return d;}
static void bz_crane(v3 p,H*h){
 U(h,bz_lattice(p,-.3f,.3f,0,9.0f,.3f,.55f,.055f),M_GOLD);
 U(h,bz_lattice(p,-2.2f,7.0f,9.0f,9.55f,.2f,.55f,.045f),M_GOLD);
 U(h,box(p,V(.42f,8.75f,.3f),V(.34f,.3f,.3f),.04f),M_GOLD);U(h,box(p,V(.62f,8.8f,.45f),V(.16f,.18f,.17f),.02f),M_IRON);
 U(h,box(p,V(-1.85f,8.72f,0),V(.35f,.3f,.3f),.03f),M_CONC);
 U(h,cap(p,V(0,10.6f,0),V(0,9.5f,0),.07f,.1f),M_GOLD);U(h,cap(p,V(0,10.6f,0),V(5.2f,9.55f,0),.018f,.018f),M_IRON);U(h,cap(p,V(0,10.6f,0),V(-2.0f,9.55f,0),.018f,.018f),M_IRON);
 U(h,box(p,V(0,.12f,0),V(.75f,.12f,.75f),.03f),M_CONC);
}
static void bz_scaffold(v3 p,H*h){ /* one bay 2 x 1.6 x .8, base at the origin */
 v3 a=V(fabsf(p.x),p.y,fabsf(p.z));
 U(h,cap(a,V(1,0,.4f),V(1,1.6f,.4f),.04f,.04f),M_IRON);
 U(h,cap(p,V(-1,0,.4f),V(1,1.55f,.4f),.024f,.024f),M_IRON);
 U(h,cap(a,V(0,1.55f,.4f),V(1,1.55f,.4f),.03f,.03f),M_IRON);U(h,cap(a,V(1,1.55f,0),V(1,1.55f,.4f),.03f,.03f),M_IRON);
 U(h,box(p,V(0,1.6f,0),V(1.02f,.035f,.44f),.008f),M_WOOD);
}
static void bz_detonator(v3 p,H*h){
 U(h,box(p,V(0,.45f,0),V(.55f,.45f,.4f),.05f),M_WOOD);
 U(h,box(p,V(0,.45f,.0f),V(.57f,.07f,.42f),.01f),M_IRON);U(h,box(p,V(0,.92f,0),V(.58f,.035f,.43f),.01f),M_IRON);
 v3 a=V(fabsf(p.x),p.y,p.z);U(h,cyl(a,V(.32f,1.0f,0),.06f,.07f,.015f),M_GOLD);
}
static void bz_plunger(v3 p,H*h){U(h,cap(p,V(0,0,0),V(0,.85f,0),.045f,.045f),M_IRON);U(h,cap(p,V(-.4f,.88f,0),V(.4f,.88f,0),.085f,.085f),M_WOOD);U(h,sph(p,V(0,.88f,0),.1f),M_GOLD);}
static void bz_dynamite(v3 p,H*h){for(int i=0;i<5;i++){v3 c=V((i-2)*.19f,.0f,(i&1)*.1f);U(h,cyl(p,V(c.x,.4f,c.z),.085f,.4f,.02f),M_BAND);U(h,cap(p,V(c.x,.8f,c.z),V(c.x*.4f,1.02f,0),.014f,.014f),M_ROPE);}
 U(h,box(p,V(0,.42f,.04f),V(.52f,.06f,.2f),.02f),M_IRON);}
static void bz_envelope(v3 p,H*h){U(h,box(p,V(0,0,0),V(.8f,.5f,.035f),.012f),M_PAPER);
 U(h,cap(p,V(-.77f,.47f,.045f),V(0,-.05f,.05f),.016f,.016f),M_WOOD);U(h,cap(p,V(.77f,.47f,.045f),V(0,-.05f,.05f),.016f,.016f),M_WOOD);
 U(h,cyl(V(p.x,p.z,p.y),V(0,.06f,-.06f),.13f,.028f,.008f),M_BAND);}
