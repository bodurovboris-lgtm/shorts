/* Timothy Dexter and the Times Square ball: animals, odd cargo and the 1904 tower */
/* a sitting cat facing +z, base at y 0, about 1.8 tall; coat colour FUR, chest WHITE */
static void catm(v3 p,H*h){ v3 a=V(fabsf(p.x),p.y,p.z);
 float b=ell(p,V(0,.55f,-.14f),V(.43f,.56f,.52f));b=smin(b,ell(p,V(0,.76f,.13f),V(.32f,.44f,.3f)),.18f);
 b=smin(b,sph(a,V(.3f,.3f,-.22f),.3f),.12f);
 b=smin(b,cap(a,V(.17f,.62f,.3f),V(.17f,.08f,.4f),.13f,.095f),.08f);
 b=smin(b,ell(a,V(.17f,.07f,.48f),V(.13f,.08f,.17f)),.05f);
 b=smin(b,ell(a,V(.36f,.08f,.02f),V(.14f,.09f,.3f)),.05f);
 b=smin(b,cap(p,V(0,.9f,.16f),V(0,1.2f,.28f),.24f,.22f),.1f);
 float hd=sph(p,V(0,1.3f,.3f),.37f);hd=smin(hd,sph(a,V(.18f,1.19f,.47f),.2f),.1f);
 {v3 q=V(a.x,a.y,(a.z-.28f)*1.9f+.28f);float e=cap(q,V(.21f,1.52f,.28f),V(.34f,1.9f,.28f),.17f,.012f)*.6f;hd=smin(hd,e,.05f);}
 b=smin(b,hd,.07f);
 b=smin(b,cap(p,V(0,.2f,-.55f),V(.55f,.12f,-.42f),.13f,.11f),.08f);b=smin(b,cap(p,V(.55f,.12f,-.42f),V(.72f,.48f,-.05f),.11f,.095f),.03f);b=smin(b,cap(p,V(.72f,.48f,-.05f),V(.6f,.95f,.02f),.095f,.075f),.03f);
 b+=sinf(p.x*41+sinf(p.y*17)*2)*sinf(p.y*37)*sinf(p.z*39)*.005f;
 U(h,b,M_FUR);
 U(h,ell(p,V(0,.74f,.38f),V(.19f,.27f,.08f)),M_WHITE);
 U(h,ell(a,V(.09f,1.18f,.64f),V(.12f,.09f,.08f)),M_WHITE);
 U(h,sph(a,V(.15f,1.36f,.62f),.095f),M_GOLD);U(h,ell(a,V(.15f,1.36f,.715f),V(.026f,.068f,.02f)),M_IRON);U(h,sph(a,V(.125f,1.39f,.722f),.018f),M_WHITE);
 U(h,ell(p,V(0,1.24f,.72f),V(.055f,.038f,.035f)),M_LIP);
 for(int i=0;i<3;i++)U(h,cap(a,V(.13f,1.18f-i*.035f,.7f),V(.58f,1.24f-i*.1f,.6f),.008f,.006f),M_WHITE);
 for(int i=0;i<3;i++){float y=1.56f-i*.02f,x=-.13f+i*.13f;U(h,cap(p,V(x,y,.6f),V(x*1.4f,1.66f,.45f),.02f,.012f),M_LEATHER);}
}
/* a rat facing +z, base at y 0, about 1 long */
static void ratm(v3 p,H*h){ v3 a=V(fabsf(p.x),p.y,p.z);
 float b=ell(p,V(0,.3f,-.12f),V(.27f,.27f,.46f));b=smin(b,cap(p,V(0,.34f,.2f),V(0,.26f,.68f),.2f,.045f),.14f);
 b+=sinf(p.x*47+sinf(p.y*19)*2)*sinf(p.y*43)*sinf(p.z*41)*.004f;U(h,b,M_FUR);
 {v3 q=V(a.x,a.y,(a.z-.3f)*2.2f+.3f);U(h,sph(q,V(.16f,.56f,.3f),.12f)*.6f,M_FUR);U(h,sph(q,V(.165f,.56f,.37f),.075f)*.6f,M_LIP);}
 U(h,sph(a,V(.11f,.39f,.48f),.045f),M_IRON);U(h,sph(a,V(.095f,.41f,.515f),.013f),M_WHITE);U(h,sph(p,V(0,.27f,.7f),.055f),M_LIP);
 for(int i=0;i<2;i++)U(h,cap(a,V(.06f,.27f-i*.04f,.66f),V(.35f,.3f-i*.1f,.62f),.006f,.004f),M_WHITE);
 float t=cap(p,V(0,.22f,-.52f),V(.22f,.07f,-.86f),.05f,.04f);t=smin(t,cap(p,V(.22f,.07f,-.86f),V(.02f,.04f,-1.18f),.04f,.028f),.02f);t=smin(t,cap(p,V(.02f,.04f,-1.18f),V(-.24f,.04f,-1.3f),.028f,.012f),.02f);U(h,t,M_LIP);
 U(h,ell(a,V(.2f,.04f,.24f),V(.08f,.05f,.13f)),M_LIP);U(h,ell(a,V(.23f,.05f,-.3f),V(.1f,.06f,.18f)),M_LIP);
}
/* a knitted mitten, cuff at y 0, thumb toward +x, about 1.2 tall */
static void mittenm(v3 p,H*h){ v3 q=V(p.x,p.y,p.z*1.7f);
 float m=cap(q,V(0,.42f,0),V(0,.86f,0),.31f,.29f);m=smin(m,cap(q,V(.18f,.45f,0),V(.47f,.72f,0),.14f,.12f),.09f);m*=.62f;
 m+=sinf(p.x*46)*sinf(p.y*52)*.006f;U(h,m,M_CLOTH);
 float c=box(p,V(0,.15f,0),V(.29f,.16f,.19f),.09f);c+=sinf(p.x*60)*.008f;U(h,c,M_WHITE);
 U(h,mx(m-.012f,fabsf(p.y-.6f)-.05f),M_WHITE);
}
/* a brass warming pan: the round pan at the origin lies flat, the long wooden handle runs toward +x */
static void warmpanm(v3 p,H*h){
 U(h,cyl(p,V(0,0,0),.62f,.15f,.09f),M_GOLD);
 {float lid=smax(ell(p,V(0,.13f,0),V(.56f,.22f,.56f)),.14f-p.y,.02f);U(h,lid,M_GOLD);}
 U(h,tor(p,V(0,.14f,0),.6f,.045f),M_GOLD);U(h,tor(p,V(0,.31f,0),.24f,.022f),M_GOLD);
 for(int i=0;i<7;i++){float an=i*.8976f;U(h,sph(p,V(cosf(an)*.38f,.3f,sinf(an)*.38f),.045f),M_IRON);}
 U(h,sph(p,V(0,.37f,0),.07f),M_GOLD);
 U(h,cap(p,V(.58f,.02f,0),V(1.05f,.02f,0),.085f,.06f),M_GOLD);
 U(h,cap(p,V(1.05f,.02f,0),V(2.55f,.02f,0),.062f,.08f),M_WOOD);U(h,sph(p,V(2.63f,.02f,0),.11f),M_WOOD);
}
/* the slim 1904 Times Tower: base at y 0, about 16 tall, front toward +z */
static void timestowerm(v3 p,H*h){
 U(h,box(p,V(0,7.0f,0),V(1.3f,7.0f,.95f),.05f),M_STONE);
 if(p.y>1.3f&&p.y<13.2f){
  float yy=p.y-1.3f;yy-=floorf(yy/.62f)*.62f;yy-=.31f;
  {float xx=p.x+1.2f;xx-=floorf(xx/.4f)*.4f;xx-=.2f;float d=mx(mx(fabsf(xx)-.11f,fabsf(yy)-.19f),mx(fabsf(fabsf(p.z)-.95f)-.035f,fabsf(p.x)-1.2f));U(h,d,M_WINDOW);}
  {float zz=p.z+.8f;zz-=floorf(zz/.4f)*.4f;zz-=.2f;float d=mx(mx(fabsf(zz)-.11f,fabsf(yy)-.19f),mx(fabsf(fabsf(p.x)-1.3f)-.035f,fabsf(p.z)-.8f));U(h,d,M_WINDOW);}
 }
 for(int i=-3;i<=3;i++)U(h,box(p,V(i*.4f,7.2f,.97f),V(.035f,5.9f,.035f),.01f),M_STONE);
 U(h,box(p,V(0,1.15f,0),V(1.42f,.12f,1.07f),.04f),M_MARBLE);
 U(h,box(p,V(0,11.55f,0),V(1.4f,.09f,1.05f),.03f),M_MARBLE);
 U(h,box(p,V(0,13.4f,0),V(1.5f,.17f,1.15f),.05f),M_MARBLE);
 U(h,box(p,V(0,14.4f,0),V(1.1f,.65f,.8f),.04f),M_STONE);
 for(int i=-2;i<=2;i++)U(h,box(p,V(i*.4f,14.35f,.8f),V(.09f,.34f,.04f),.02f),M_WINDOW);
 U(h,box(p,V(0,15.1f,0),V(1.22f,.11f,.92f),.04f),M_MARBLE);
 U(h,box(p,V(0,15.45f,0),V(.75f,.26f,.55f),.04f),M_STONE);
 for(int i=-1;i<=1;i+=2){U(h,box(p,V(i*.42f,.55f,.96f),V(.2f,.55f,.04f),.02f),M_WINDOW);}
 U(h,box(p,V(0,.5f,.98f),V(.15f,.5f,.04f),.02f),M_WOOD2);
}
