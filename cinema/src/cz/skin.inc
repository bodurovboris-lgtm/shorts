// procedural skin in rest-pose space: colour (melanin + haemoglobin), meso/micro relief, two-lobe oil layer
inline uint32_t hsh(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
inline float h1(int x,int y,int z){return (hsh(x,y,z)&0xffffff)*(1.f/16777216);}
inline float ns(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);return mix(mix(mix(h1(x,y,z),h1(x+1,y,z),a),mix(h1(x,y+1,z),h1(x+1,y+1,z),a),b),mix(mix(h1(x,y,z+1),h1(x+1,y,z+1),a),mix(h1(x,y+1,z+1),h1(x+1,y+1,z+1),a),b),c);}
inline float fb(V p,int o){float s=0,a=.5f,t=0;for(int i=0;i<o;i++){s+=a*ns(p);t+=a;p=p*2.03f+V(7.1f,3.7f,1.9f);a*=.5f;}return s/t;}
struct Wo{float f1,f2;uint32_t id;};
inline Wo wor(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);Wo w{9,9,0};for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){int x=X+i,y=Y+j,z=Z+k;uint32_t h=hsh(x,y,z);V c(x+.1f+.8f*(h&1023)/1023.f,y+.1f+.8f*((h>>10)&1023)/1023.f,z+.1f+.8f*((h>>20)&1023)/1023.f);V d=c-p;float q=dot(d,d);if(q<w.f1){w.f2=w.f1;w.f1=q;w.id=h;}else if(q<w.f2)w.f2=q;}w.f1=sqrtf(w.f1);w.f2=sqrtf(w.f2);return w;}
inline float gs(float x,float s){return expf(-x*x/(s*s));}
inline float d3(V p,float x,float y,float z){V q=p-V(x,y,z);return len(q);}
struct Zone{float kn,ks;float face,nose,cheek,fore,crow,under,lid,neck,hand,lip,nail,ear,in,jaw,body;};
static Zone zone(const float*A){V p(A[0],A[1],A[2]);V e(fabsf(p.x),p.y,p.z);Zone z;z.lip=A[3];z.in=A[4];z.nail=A[5];z.ear=A[6];z.lid=A[7];z.face=ss(.55f,.95f,p.z)*ss(6.0f,6.3f,p.y)*ss(8.5f,8.1f,p.y)*ss(1.0f,.75f,e.x);z.body=ss(6.1f,5.7f,p.y);
 z.nose=gs(d3(e,.06f,6.95f,1.60f),.20f);z.cheek=gs(d3(e,.43f,6.95f,1.25f),.27f);z.fore=ss(7.55f,7.68f,p.y)*ss(8.25f,8.0f,p.y)*ss(.75f,.5f,e.x)*ss(.7f,1.f,p.z);z.crow=gs(d3(e,.60f,7.27f,1.18f),.13f);z.under=gs(len((e-V(.33f,7.13f,1.40f))*V(1,2.2f,1)),.16f);z.neck=ss(6.25f,6.0f,p.y)*ss(5.3f,5.7f,p.y)*ss(1.3f,1.0f,e.x);z.hand=ss(3.95f,4.2f,e.x)*ss(2.75f,2.45f,p.y);z.jaw=A[8];z.kn=A[14];z.ks=A[15];return z;}
// height in dm at rest position p
static float height(V p,const Zone&z,float fine){float age=SP[5];float h=0;V e(fabsf(p.x),p.y,p.z);V w=p+V(ns(p*9.f)-.5f,ns(p*9.f+V(5))-.5f,ns(p*9.f+V(11))-.5f)*.05f;
 h+=.0030f*(1-.6f*z.hand)*(fb(p*11.f,3)-.5f)*(.5f+.8f*age);// soft unevenness
 h+=.0011f*(ns(p*48.f)-.5f)*(1-z.lip)*(1-.7f*z.hand)*(1-z.nail);{float ed=z.nail*(1-z.nail)*4;h-=.0045f*ed*ed*z.hand;h+=.0030f*ss(.5f,1.f,z.nail);}
 // forehead lines
 if(z.fore>.01f){float am=.0007f+.0052f*age*age+.0022f*age;float y=w.y+.05f*cosf(p.x*4.2f)+.02f*sinf(p.x*11.f+SP[13]);float f=(y-7.60f)/.105f;float k=f-floorf(f)-.5f;float id=floorf(f);float br=ss(.25f,.6f,ns(V(p.x*3.2f+id*7.3f,id*3.1f,SP[13])));h-=z.fore*am*br*(gs(k,.085f)+.35f*gs(k,.26f));}
 // glabella
 {float g=gs(e.x-.075f-.02f*(p.y-7.45f),.011f)*gs(p.y-7.47f,.085f)*ss(1.2f,1.4f,p.z);h-=g*(.0010f+.0060f*age*age);}
 // crow's feet and lower-lid lines
 if(z.crow>.01f){float a=atan2f(w.y-7.28f,e.x-.47f),r=len(V(e.x-.47f,p.y-7.28f,0));float s=a*4.2f+.5f*ns(p*10.f);float k=s-floorf(s)-.5f;h-=z.crow*ss(.02f,.07f,r)*(.0005f+.0062f*age*age+.0015f*age)*gs(k,.13f);}
 if(z.under>.01f){float s=(w.y-7.10f+(e.x-.33f)*(e.x-.33f)*-.9f)/.033f;float k=s-floorf(s)-.5f;h-=z.under*(.0004f+.0030f*age)*gs(k,.2f)*ss(.2f,.6f,ns(p*14.f));}
 if(z.neck>.01f){float s=(w.y+.10f*p.x*p.x-5.60f)/.17f;float k=s-floorf(s)-.5f;h-=z.neck*(.0010f+.0050f*age)*gs(k,.045f)*ss(.3f,.6f,ns(V(p.x*2.f,floorf(s),3)));}
 // knuckle folds, tendons and veins on the back of the hand
 if(z.kn>.01f){float s=z.ks+.005f*(ns(p*18.f)-.5f);h-=z.kn*(1-z.nail)*(.0030f+.0024f*age)*(gs(s,.0045f)+.8f*gs(s-.026f,.005f)+.75f*gs(s+.027f,.005f)+.45f*gs(s-.048f,.004f)+.4f*gs(s+.050f,.004f))*(.65f+.5f*ns(p*14.f));h+=z.kn*.004f*gs(s,.035f);}
 if(z.hand>.01f){float v=fabsf(ns(w*V(5.5f,4.2f,5.5f)+V(1.3f))-.5f)+.35f*fabsf(ns(w*9.f+V(4))-.5f);h+=z.hand*(1-z.kn)*(1-z.nail)*(.0035f+.006f*age)*ss(.10f,.0f,v);}
 // lips: vertical creases
 if(z.lip>.01f){float s=p.x*74.f+1.5f*ns(V(p.x*9.f,p.y*14.f,2))+3.f*ns(V(p.x*26.f,p.y*5.f,6));float k=s-floorf(s)-.5f;h-=z.lip*.0015f*gs(k,.20f)*(.35f+.9f*ns(V(floorf(s),p.y*9.f,7)));h+=z.lip*.0008f*(ns(p*90.f)-.5f);}
 // pores (cheek, nose, forehead) and the fine polygonal line network everywhere
 if(fine>0){float pz=(1-z.kn)*cl(.30f*z.face+.75f*z.nose+.65f*z.cheek+.35f*z.fore+.35f*z.jaw)*(1-z.lip)*(1-z.lid);float sz=z.nose*.4f+.9f;Wo a=wor(p*(112.f/sz)+V(3.3f));float keep=.35f+.65f*((a.id>>5)&255)/255.f;h-=SP[15]*pz*keep*.0040f*gs(a.f1,.25f)*ss(.20f,.55f,ns(p*26.f)+.25f);
  Wo b=wor((w+V(.012f*ns(p*40.f)))*V(185.f,150.f,185.f));float ln=1-ss(.02f,.20f,b.f2-b.f1);h-=(1-z.lip)*(1-z.nail)*(.00030f*(.5f+ns(p*17.f))*(1-.5f*z.lid)+.0005f*age+.0006f*z.hand*(.6f+age)+.0004f*z.neck)*ln*fine;h+=.00022f*(ns(p*260.f)-.5f)*fine*(1-z.nail);
  if(z.hand>.01f){Wo c=wor(w*V(64.f,46.f,64.f)+V(1.7f));h-=z.hand*(1-z.nail)*.0007f*(.6f+1.4f*age)*(1-ss(.0f,.14f,c.f2-c.f1));}}
 return h;}
struct SkinOut{V n,nd,alb,mfp;float ro,ro2,sp;};
static V skinAlbedo(V p,const float*A,const Zone&z){float age=SP[5];V b(SP[0],SP[1],SP[2]);float dark=ss(.35f,.12f,SP[1]);
 float red=SP[4]*(1.05f*z.cheek+1.0f*z.nose+.75f*z.ear+.25f*z.face+.40f*z.hand*ss(.35f,.7f,ns(p*3.1f))+.35f*z.fore*.5f);red*=.55f+.9f*fb(p*7.f,3);red+=SP[4]*.55f*(fb(p*17.f+V(3),3)-.5f)+.28f*SP[4]*(ns(p*60.f)-.5f);
 red+=(.55f*z.lid+.30f*z.under)*(1-.75f*dark)+.22f*z.kn;// thin lids
 float mel=SP[3]*(1.3f*(fb(p*5.f+V(9),4)-.5f)+.5f*(fb(p*28.f,2)-.5f))+.30f*z.under*(1+dark)+.22f*z.lid+.16f*dark*z.fore+.12f*z.neck;mel+=.10f*z.jaw;
 // dead-cell speckle
 b=b*vexp(V(-.10f,-.44f,-.34f)*red)*vexp(V(-.34f,-.52f,-.70f)*mel);b*=V(1+.07f*(ns(p*120.f)-.5f));
 // vessels near nose wings, blue-ish temples
 {float v=fabsf(fb(p*V(24,24,24)+V(2),3)-.5f);b*=vexp(V(-.06f,-.34f,-.26f)*((1-ss(.0f,.022f,v))*(.3f+.9f*age)*(z.nose*.6f+z.cheek*.5f)*SP[4]));}
 // freckles, lentigines, moles
 {Wo f=wor(p*15.f+V(SP[13]));float s=(f.id&255)/255.f;float k=SP[7]*(z.face+.3f*z.hand+.2f*z.body)*ss(.45f,.75f,ns(p*4.f)+.25f);if(s<k){float r=.09f+.17f*((f.id>>9)&255)/255.f;b*=vexp(V(-.22f,-.42f,-.55f)*ss(r,r*.35f,f.f1+.10f*ns(p*90.f)));}
  Wo g=wor(p*5.f+V(SP[13]*3));s=(g.id&1023)/1023.f;if(s<age*.5f*(z.face+z.hand+.3f)){float r=.10f+.2f*((g.id>>12)&255)/255.f;b*=vexp(V(-.20f,-.34f,-.42f)*ss(r,r*.5f,g.f1+.12f*ns(p*30.f)));}
  Wo m=wor(p*2.6f+V(SP[13]*5+1));if((m.id&1023)/1023.f<SP[16]*(1-z.lip)){float r=.020f+.022f*((m.id>>12)&255)/255.f;b*=vexp(V(-.9f,-1.35f,-1.5f)*ss(r,r*.5f,m.f1+.008f*ns(p*60.f)));}}
 // lips
 {V l(SP[9],SP[10],SP[11]);l*=V(.82f+.36f*fb(p*V(30,12,20),3));float t=ss(.15f,.95f,z.lip+.25f*(ns(p*26.f)-.5f));b=mix(b,l,t*.92f);}
 b=mix(b,V(.42f,.13f,.11f),z.in);b=mix(b,b*V(1.02f,.66f,.62f),A[13]*.8f);
 // shaved beard / scalp shadow
 {float be=max(z.jaw*SP[8],A[9]*SP[20]);if(be>.01f){Wo s=wor(p*84.f+V(8));float fol=ss(.26f,.10f,s.f1);V hc(SP[17],SP[18],SP[19]);b=mix(b,b*V(.80f,.82f,.88f),be*.55f);b*=V(1-.55f*A[9]*SP[20]);b=mix(b,hc,fol*be*.75f);}}
 {V nb=mix(b*1.12f,V(.64f,.395f,.335f),.60f-.35f*dark);nb=mix(nb,V(.74f,.62f,.55f)*(1-.25f*dark),.55f*ss(.35f,.75f,A[12]));b=mix(b,nb,ss(.35f,.65f,z.nail));b*=V(1-.22f*gs(z.nail-.5f,.22f)*z.hand);}return b;}
static void skin(const float*A,V p0,V n,V wo,bool prim,SkinOut&o,const Surf*sf=nullptr){V p(A[0],A[1],A[2]);Zone z=zone(A);o.alb=skinAlbedo(p,A,z);V nn=n,nd=n;
 if(prim){V t,b;basis(n,t,b);const float e=.0009f;auto H=[&](V q){return height(q,z,1);};// rest space and posed space share orientation closely enough for isotropic detail
  V tr=sf?restT(*sf,t):t,br=sf?restT(*sf,b):b;float h0=H(p),hx=(H(p+tr*e)-h0)/e,hy=(H(p+br*e)-h0)/e;float s=SP[21]*(.25f+.75f*ss(.05f,.55f,dot(n,wo)));nn=nrm(n-t*(hx*s)-b*(hy*s));nd=nrm(n-t*(hx*s*.55f)-b*(hy*s*.55f));
  float lnk=cl((h0)*-120.f);o.alb*=V(1-.10f*lnk);}
 float oil=SP[6]*(.55f*z.nose+.45f*z.fore+.25f*z.cheek+.15f);float rr=.47f-.14f*oil+.10f*(fb(p*20.f,2)-.5f);o.ro=mix(mix(rr,.40f,z.lip),.27f,z.nail);o.ro=mix(o.ro,.16f,z.in);o.ro=mix(o.ro,.13f,A[13]);o.ro2=o.ro*.55f;o.sp=(1.15f+.55f*oil)*(.85f+.3f*fb(p*33.f,2));o.sp=mix(o.sp,.95f,z.lip*.8f);o.sp=mix(o.sp,1.5f,A[13]);
 float m=SP[14];o.mfp=V(.0135f,.0058f,.0032f)*m;o.mfp*=V(1-.62f*max(z.lid,z.under)*ss(.35f,.12f,SP[1]));o.mfp=mix(o.mfp,V(.012f,.0045f,.0035f)*m,z.lip);o.n=nn;o.nd=nd;(void)p0;(void)wo;}
// ---- everything that is not skin. MAT[m]: 0-2 colour, 3 rough, 4 f0, 5 sheen, 6 pattern, 7 scale, 8-10 colour2, 11 bump
static void other(Surf&s,V&n,V&dn,V&alb,float&ro,float&f0,float&sp,V&sheen,V&mfp,Rng&r,bool prim){const float*M=MAT[s.m];alb=V(M[0],M[1],M[2]);ro=M[3];f0=M[4];sheen=V(M[5])*mix(alb,V(1),.35f);dn=n;int pt=(int)M[6];V q(s.A[0],s.A[1],s.A[2]);(void)mfp;(void)r;
 if(pt==1){// eye, local unit coordinates; A4-6 x axis, A7-9 gaze axis
  V X(s.A[4],s.A[5],s.A[6]),Z(s.A[7],s.A[8],s.A[9]);X=nrm(X);Z=nrm(Z);V Y=cross(Z,X);V pl=q;float rr=sqrtf(q.x*q.x+q.y*q.y);const float lim=.415f;f0=.045f;ro=.055f;
  float lb=ss(lim+.050f,lim-.030f,rr)*(q.z>0);V vl=V(-dot(s.wo,X),-dot(s.wo,Y),-dot(s.wo,Z)),nl=V(dot(s.n,X),dot(s.n,Y),dot(s.n,Z));
  // sclera
  float a=atan2f(q.y,q.x);V sc(.64f,.585f,.54f);{float v=fabsf(fb(V(cosf(a)*5.f,sinf(a)*5.f,rr*2.6f)*1.6f+V(s.A[3]*9),4)-.5f);float vs=(1-ss(.0f,.020f,v))*ss(.46f,.85f,rr);sc*=vexp(V(-.10f,-.75f,-.70f)*(vs*M[11]));sc*=vexp(V(-.03f,-.30f,-.34f)*(ss(.70f,1.0f,fabsf(q.x))*.75f));sc*=V(.94f+.1f*fb(q*6.f,2));}
  V ir(0);if(lb>0){float et=1/1.376f,c=-dot(vl,nl),k=1-et*et*(1-c*c);V t=vl*et+nl*(et*c-sqrtf(max(0.f,k)));float zi=.86f;if(t.z<-1e-3f){float d=(q.z-zi)/-t.z;pl=q+t*d;}float R=sqrtf(pl.x*pl.x+pl.y*pl.y)/lim;float an=atan2f(pl.y,pl.x);float pu=M[7];
   V c1(M[0],M[1],M[2]),c2(M[8],M[9],M[10]);float fi=ns(V(cosf(an)*17.f,sinf(an)*17.f,R*1.7f+s.A[3]*5))*.6f+ns(V(cosf(an)*42.f,sinf(an)*42.f,R*3.f))*.4f;float co=ss(pu+.20f,pu+.07f,R+.10f*(ns(V(cosf(an)*9.f,sinf(an)*9.f,1))-.5f));ir=mix(c1,c2,co)*(.35f+1.35f*fi*fi+.25f*fi);ir*=V(1-.45f*(1-ss(.0f,.06f,fabsf(R-pu-.16f+.03f*fi)))*.35f);float cr=ns(V(cosf(an)*6.f,sinf(an)*6.f,R*7.f));ir*=V(.72f+.5f*cr);ir*=V(1-.80f*ss(.80f,1.0f,R));ir=mix(ir,V(.0015f),1-ss(pu-.025f,pu+.02f,R));
   V rd=nrm(X*pl.x+Y*pl.y);dn=nrm(mix(s.n,nrm(Z-rd*.35f),lb));if(R>1.06f)ir=V(.05f,.04f,.035f);}
  alb=mix(sc,ir,lb);ro=mix(.09f,.035f,lb);if(prim&&lb<.99f){V t,b;basis(n,t,b);n=nrm(n+t*((ns(q*26.f)-.5f)*.05f*(1-lb))+b*((ns(q*26.f+V(4))-.5f)*.05f*(1-lb)));}}
 else if(pt==2||pt==3||pt==4||pt==7){// woven / knitted / denim cloth, A10-11 uv in dm
  if(pt==7&&q.z>.1f&&q.y>2.2f&&q.y<6.3f){float e=fabsf(q.x),lw=cl((q.y-2.75f)/3.05f,0,1.05f),ed=.03f+lw*.43f*(1-.34f*gs(q.y-4.05f,.95f)),wd=.06f+.46f*powf(max(0.f,sinf(PI*cl((q.y-2.2f)/3.9f))),.8f),u_=e-ed;if(u_<0&&q.y>2.72f){alb=V(M[8],M[9],M[10]);alb*=V(1-.55f*gs(u_,.05f));}else{float no=fabsf(q.y-4.9f-.30f*(e-.5f));alb*=V(1-.45f*gs(u_-wd,.014f)*(q.y>2.5f));if(u_<wd)alb*=V(1-.45f*gs(no,.012f)*(u_>wd*.45f));alb*=V(1+.25f*gs(u_-.012f,.012f));}}
  float u=s.A[10]*M[7],v=s.A[11]*M[7];V t,b;basis(n,t,b);float cu=u-floorf(u),cv=v-floorf(v);int iu=floorf(u),iv=floorf(v);float h=0;float yr=h1(iu,0,1)*.5f+h1(iv,1,2)*.5f;
  if(pt==2||pt==7){bool o=(iu+iv)&1;h=o?sinf(PI*cu):sinf(PI*cv);n=nrm(n+t*(cosf(PI*cu)*.28f*o)+b*(cosf(PI*cv)*.28f*!o));alb*=V(.80f+.25f*h)*(.90f+.2f*yr);}
  else if(pt==3){float k=fabsf(cu-.5f)*2;float y=cv+ (1-k)*.5f;y-=floorf(y);h=sinf(PI*y)*(1-.6f*k*k);n=nrm(n+t*((cu-.5f)*.5f)+b*(cosf(PI*y)*.25f));alb*=V(.72f+.34f*h)*(.92f+.16f*yr);}
  else{float dg=u+v;dg-=floorf(dg);h=sinf(PI*dg);n=nrm(n+(t+b)*(cosf(PI*dg)*.2f));alb=mix(V(M[8],M[9],M[10]),alb,.45f+.55f*h*(.6f+.5f*yr));}
  float de=s.A[12];if(M[12]>0&&prim){float k=(fabsf(de-M[12]))/.007f;if(k<1){float w=(s.A[10]+s.A[11])*3.2f;w-=floorf(w);float on=ss(.12f,.25f,w)*ss(.88f,.75f,w);alb=mix(alb,alb*V(M[13]),on);}alb*=V(1-.35f*gs(de-M[12],.016f));}
  if(prim&&M[15]>0&&fabsf(s.A[14])<.2f){float q_=fabsf(s.A[14]);V g_(0);alb*=V(1-.42f*gs(q_,.0055f));float w=(s.A[10]+s.A[11])*3.0f;w-=floorf(w);float on=ss(.10f,.24f,w)*ss(.90f,.76f,w);alb=mix(alb,alb*V(M[13]),on*ss(.0055f,.0030f,fabsf(q_-.024f)));alb*=V(1-.16f*gs(q_-.024f,.012f));(void)g_;}
  if(s.A[13]>.01f){float w=s.A[10]*M[14];w-=floorf(w);float rb=sinf(2*PI*w);n=nrm(n+t*(rb*.45f*s.A[13]));alb*=V(1-.28f*s.A[13]*(.5f-.5f*cosf(2*PI*w)));}
  alb*=V(.90f+.2f*fb(V(s.A[10],s.A[11],0)*6.f,3));dn=nrm(mix(s.n,n,.6f));}
 else if(pt==5){if(M[15]>0){float q_=fabsf(s.A[14]);alb*=V(1-.6f*gs(q_,.006f));float w=(s.A[0]+s.A[2])*9.f;w-=floorf(w);alb=mix(alb,V(.20f,.14f,.08f),ss(.2f,.35f,w)*ss(.8f,.65f,w)*ss(.005f,.0025f,fabsf(q_-.020f))*.6f);}
  V t,b;basis(n,t,b);Wo w=wor(q*M[7]);float l=1-ss(0.f,.2f,w.f2-w.f1);n=nrm(n+t*((ns(q*M[7]*1.7f)-.5f)*.05f)+b*((ns(q*M[7]*1.7f+V(3))-.5f)*.10f));alb*=V(1-.35f*l);}
 (void)sp;}
