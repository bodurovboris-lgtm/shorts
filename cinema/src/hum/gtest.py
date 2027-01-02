# reads the finished .glb only: skins it with new joint rotations + morph weights, renders it
from cast import *
import struct,json as js
def rd(p):
    d=open(p,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=js.loads(d[20:20+n]);b=d[28+n:];T={5126:np.float32,5123:np.uint16,5125:np.uint32};K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def a(i):q=J['accessors'][i];v=J['bufferViews'][q['bufferView']];k=K[q['type']];return np.frombuffer(b,T[q['componentType']],q['count']*k,v['byteOffset']).reshape(-1,k)
    return J,a,b
def posed(p,R,mw={}):
    J,a,b=rd(p);nd=J['nodes'];jn=J['skins'][0]['joints'];par={c:i for i,n in enumerate(nd) for c in n.get('children',[])};M={}
    def g(i):
        if i in M:return M[i]
        L_=np.eye(4);L_[:3,3]=nd[i]['translation'];L_[:3,:3]=R.get(nd[i]['name'],np.eye(3));M[i]=(g(par[i]) if i in par else np.eye(4))@L_;return M[i]
    ib=a(J['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);S=np.stack([g(i)@ib[k] for k,i in enumerate(jn)]);out=[]
    for m in J['meshes']:
        nm=m.get('extras',{}).get('targetNames',[])
        for p_ in m['primitives']:
            A=p_['attributes'];x=a(A['POSITION']).astype(float).copy()
            for k,w in mw.items():
                if 'targets' in p_:x+=w*a(p_['targets'][nm.index(k)]['POSITION'])
            W=np.einsum('nk,nkij->nij',a(A['WEIGHTS_0']),S[a(A['JOINTS_0'])]);x=np.einsum('nij,nj->ni',W,np.c_[x,np.ones(len(x))])[:,:3]*10;f=a(p_['indices']).reshape(-1,3).astype(int);uv=a(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None;out.append((x,f,p_['material'],uv,a(A['COLOR_0']) if 'COLOR_0' in A else None))
    return J,out,b
def render(p,R,mw,eye_,t,fov,W,H,spp=24):
    J,o,b=posed(p,R,mw);V=[];N=[];A=[];F=[];Mi=[];n=0;mt=np.zeros((32,16),f32)
    for x,f,m,uv,cl in o:
        key=np.round(x,4);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();c=np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]);nn=np.zeros((inv.max()+1,3));[np.add.at(nn,inv[f[:,k]],c) for k in range(3)];nn=nz(nn[inv]);nn=nn if cl is None else nn;V.append(x);N.append(nn);a=np.zeros((len(x),16),f32);a[:,:3]=x;A.append(a);F.append(f+n);Mi.append(np.full(len(f),m+10,np.uint8));n+=len(x);q=J['materials'][m]['pbrMetallicRoughness'];mt[m+10,:3]=q.get('baseColorFactor',[.62,.40,.30])[:3];mt[m+10,3]=q.get('roughnessFactor',.5);mt[m+10,4]=.035
        if cl is not None:mt[m+10,:3]=cl.mean(0)
    V,N,A,F,Mi=map(np.concatenate,(V,N,A,F,Mi));z=np.zeros((3,3),f32)-500;z[1,0]+=.01;z[2,1]+=.01;L.mesh(0,P(z),P(z),P(np.zeros((3,16),f32)),3,P(np.int32([0,1,2])),P(np.zeros(1,np.uint8)),1);L.mesh(1,P(C(V)),P(C(N)),P(C(A)),len(V),P(C(F,np.int32)),P(C(Mi,np.uint8)),len(F));L.hair(None,None,None,None,0);L.params(P(np.zeros(64,f32)),P(mt));light('soft',t,1.1);return grade(shot(eye_,t,fov,W,H,spp)[0],1.9)
if __name__=='__main__':
    r=lambda ax,d:rot(ax,np.radians(d));im=[];p='glb/M1.glb'
    walk={'upperleg01.L':r([1,0,0],-32),'lowerleg01.L':r([1,0,0],18),'upperleg01.R':r([1,0,0],20),'lowerleg01.R':r([1,0,0],35),'upperarm01.L':r([1,0,0],28)@r([0,0,1],-34),'upperarm01.R':r([1,0,0],-30)@r([0,0,1],34),'lowerarm01.R':r([1,0,0],-40),'lowerarm01.L':r([1,0,0],-25)}
    wave={'upperarm01.L':r([0,0,1],55),'lowerarm01.L':r([0,0,1],45),'upperarm01.R':r([0,0,1],30),'neck02':r([0,1,0],25),'spine03':r([0,0,1],5)}
    sit={'upperleg01.L':r([1,0,0],-80),'upperleg01.R':r([1,0,0],-80),'lowerleg01.L':r([1,0,0],80),'lowerleg01.R':r([1,0,0],80),'upperarm01.L':r([1,0,0],-25)@r([0,0,1],-28),'upperarm01.R':r([1,0,0],-25)@r([0,0,1],28),'lowerarm01.L':r([1,0,0],-45),'lowerarm01.R':r([1,0,0],-45)}
    for R in({},walk,wave,sit):im.append(render(p,R,{},(18,11,38),(0,8.9,.5),27,480,800))
    cv2.imwrite('out/rig.png',np.hstack(im))
