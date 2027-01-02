from chars import *
V=macro(base()['V'].copy(),**M1['macro']);V=relaxed(V);F,M,uv,rest=topo(1);X0=M@V[:13380];N=normals(X0,F);print('normal out?',(N[rest[:,1]>7]*(X0[rest[:,1]>7]-[0,8.2,.4])).sum(1).mean())
f=lambda r:np.minimum(np.minimum(neckf(r,-.06),ry(r)+.15),(1.95-armt(r))*.8);g=f(rest);k=(g[F]>0).all(1);print('faces',k.sum())
for st in(0,1,5,20,70):
    G=garment(V,f,1.09,off=.045,steps=st,up=0);print(st,G['X'].min(0).round(2),G['X'].max(0).round(2),len(G['X']),np.unique(G['bd']).size)
G=top(V,1.95,-.06,-.15,1.09,off=.045,steps=70);print(G['X'].min(0),G['X'].max(0))
