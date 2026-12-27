"""giostra del menu: l'auto ricostruita in 3D, con le viste delle tavole (fianchi, muso, coda, tetto) come texture"""
import numpy as np
from scipy import ndimage

NFR=96                      # fotogrammi per un giro
W,H,SS=128,64,4             # dimensione del fotogramma e sovracampionamento
ELEV=np.radians(11)         # si guarda un po' dall'alto, come nelle tavole

def clean(rgb,a):
    """sfondo riempito col colore d'auto piu' vicino: i bordi delle facce non pescano mai il bianco"""
    a=ndimage.binary_erosion(a)
    iy,ix=ndimage.distance_transform_edt(~a,return_distances=False,return_indices=True)
    return rgb[iy,ix].astype(float)

# misure di ogni modello, in pixel della sua vista di fianco (y = altezza da terra)
#  S: sezioni (x, tetto/cofano, cintura, mezza larghezza in basso, in alto)
HF4=dict(X0=93.5,scale=.585,YB=12,glass=(53,146),
    S=[(10,36,36,35,33),(14,43,43,40,36),(53,50,48,41,37),(83,72,49,41,29),(146,73,49,41,29),(175,47,45,40,35),(178,38,38,39,35)],
    left =lambda x,y,z:(x-5,115-5-y),     right=lambda x,y,z:(188-x-5,115-5-y),
    front=lambda x,y,z:(93.5+z*1.40-5,133-y*1.44-5), rear=lambda x,y,z:(94.5-z*1.38-5,130-y*1.41-5),
    top  =lambda x,y,z:(71-z*.70-5,133-(x-9)*.698-5),
    wheels=(41,150),R=16.5,zw=(30,43.5),hub=15)
GTST=dict(X0=95.5,scale=.55,YB=9,glass=(60,128),
    S=[(3,28,28,32,30),(12,35,35,40,36),(32,43,43,42,38),(60,50,46,43,37),(92,69,47,43,30),(128,69,47,43,30),(170,50,47,42,34),(188,47,47,39,35)],
    left =lambda x,y,z:(x+4,71+4-y),      right=lambda x,y,z:(192-x+4,71+4-y),
    front=lambda x,y,z:(67+z*1.44+4,112-y*1.52+4),   rear=lambda x,y,z:(66-z*1.44+4,108-y*1.48+4),
    top  =lambda x,y,z:(31+z*.58+4,3+(x-3)*.555+4),
    wheels=(43,153),R=16.5,zw=(31,45),hub=16)

HFS=dict(X0=93.5,scale=.56,YB=11,glass=(48,118),
    S=[(2,28,28,34,31),(16,32,32,42,38),(48,42,40,44,38),(82,61,43,44,29),(118,61,43,44,29),(140,49,44,44,32),(183,47,44,42,37)],
    left =lambda x,y,z:(x,66-y),          right=lambda x,y,z:(187-x,67-y),
    front=lambda x,y,z:(62+z*1.40,93-y*1.49),        rear=lambda x,y,z:(62-z*1.40,89-y*1.44),
    top  =lambda x,y,z:(37-z*.80,132-(x-2)*.718),
    wheels=(41,149),R=16,zw=(31,45),hub=15)

WRC=dict(X0=93.5,scale=.56,YB=10,glass=(55,134),
    S=[(2,34,34,33,31),(10,40,40,40,36),(55,48,45,43,37),(88,68,47,43,30),(134,68,47,43,30),(162,52,48,43,35),(185,47,46,40,35)],
    left =lambda x,y,z:(x,72-y),          right=lambda x,y,z:(187-x,72-y),
    front=lambda x,y,z:(63+z*1.44,109-y*1.51),       rear=lambda x,y,z:(63-z*1.42,105-y*1.50),
    top  =lambda x,y,z:(38+z*.74,3+(x-2)*.76),
    wheels=(40,149),R=15,zw=(31,45),hub=14.5)

def build(tex,m):
    """triangoli: (3 punti, 3 uv, texture, tinta). Assi: x dal muso (-) alla coda (+), y in alto, z di lato"""
    T=[]
    def quad(p,uv,t,tint=1.0):
        T.append((np.array(p[:3],float),np.array(uv[:3],float),t,tint))
        T.append((np.array([p[0],p[2],p[3]],float),np.array([uv[0],uv[2],uv[3]],float),t,tint))
    X0=m['X0']; YB=m['YB']; S=m['S']
    V=lambda x,y,z:(x-X0,y,z)
    def face(pts,name,tint=1.0):
        quad([V(*p) for p in pts],[m[name](*p) for p in pts],tex[name],tint)
    def flat(pts,col,tint=1.0):
        quad([V(*p) for p in pts],[(0,0)]*4,np.array(col,float)[None,None],tint)
    def box(x0,x1,y0,y1,z0,z1,col,side=None):
        side=side or col
        flat([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],col)
        for z in (z0,z1): flat([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],side)
        for x in (x0,x1): flat([(x,y0,z0),(x,y0,z1),(x,y1,z1),(x,y1,z0)],side)
    for (x0,t0,b0,w0,u0),(x1,t1,b1,w1,u1) in zip(S,S[1:]):
        for sg,name in ((1,'left'),(-1,'right')):
            face([(x0,YB,sg*w0),(x1,YB,sg*w1),(x1,b1,sg*w1),(x0,b0,sg*w0)],name)
            face([(x0,b0,sg*w0),(x1,b1,sg*w1),(x1,t1,sg*u1),(x0,t0,sg*u0)],name)
        p=[(x0,t0,u0),(x0,t0,-u0),(x1,t1,-u1),(x1,t1,u1)]
        face(p,'front' if x0==m['glass'][0] else 'rear' if x0==m['glass'][1] else 'top')
    for (x,t,b,w,u),name in ((S[0],'front'),(S[-1],'rear')):
        face([(x,YB,w),(x,YB,-w),(x,b,-w),(x,b,w)],name)
    x0,w0=S[0][0],S[0][3]; x1,w1=S[-1][0],S[-1][3]
    flat([(x0,YB,w0),(x1,YB,w1),(x1,YB,-w1),(x0,YB,-w0)],(30,36,52))
    ink=(40,48,70); white=(232,234,236)
    if m is HF4:
        for sg in (1,-1):
            flat([(143,72,sg*23),(150,72,sg*23),(156,75,sg*23),(150,75,sg*23)],ink)
        flat([(147,74,28),(147,74,-28),(158,76,-28),(158,76,28)],white)
        flat([(158,76,28),(158,76,-28),(158,72.5,-28),(158,72.5,28)],(60,70,96))
        mx=60; my=49
    elif m is HFS:
        mx=60; my=43
    elif m is WRC:
        blue=(36,78,158); dk=(24,44,96)
        box(170,185,62,66,-38,38,blue,dk)                                    # alettone blu
        for sg in (1,-1): box(172,183,48,62,sg*31,sg*36,blue,dk)
        box(96,109,68,72,-8,8,blue,dk)                                       # presa d'aria sul tetto
        mx=60; my=47
    else:
        box(170,186,61,65,-36,36,white,(150,156,170))                       # ala posteriore
        for sg in (1,-1): box(172,184,47,61,sg*31,sg*36,white,(170,176,188))
        box(96,108,69,73,-8,8,(200,40,40),white)                            # presa d'aria sul tetto
        mx=68; my=47
    for sg in (1,-1):
        box(mx,mx+5,my,my+7,sg*40,sg*50,(36,78,158) if m is WRC else white,ink if m is HF4 else (210,214,220) if m is GTST else (36,78,158) if m is WRC else (50,56,70))
    N=16; R=m['R']; hub=m['hub']
    for cx in m['wheels']:
        for sg,name in ((1,'left'),(-1,'right')):
            zi,zo=sg*m['zw'][0],sg*m['zw'][1]
            for k in range(N):
                a0,a1=2*np.pi*k/N,2*np.pi*(k+1)/N
                p0=(cx+R*np.cos(a0),R+R*np.sin(a0)); p1=(cx+R*np.cos(a1),R+R*np.sin(a1))
                flat([(p0[0],p0[1],zi),(p1[0],p1[1],zi),(p1[0],p1[1],zo),(p0[0],p0[1],zo)],(30,32,40))
                pts=[V(cx,R,zo),V(p0[0],p0[1],zo),V(p1[0],p1[1],zo)]
                uv=[m[name](x+X0,hub+(y-R)*.97,z) for x,y,z in pts]
                T.append((np.array(pts,float),np.array(uv,float),tex[name],1.0))
    return T

def render(T,yaw,scale):
    w,h=W*SS,H*SS; c,s=np.cos(yaw),np.sin(yaw); ce,se=np.cos(ELEV),np.sin(ELEV)
    img=np.zeros((h,w,3)); zb=np.full((h,w),-1e9); am=np.zeros((h,w),bool)
    k=scale*SS
    for p,uv,tex,tint in T:
        x=p[:,0]*c+p[:,2]*s; z=-p[:,0]*s+p[:,2]*c; y=p[:,1]             # z positivo = verso chi guarda
        sx=w/2+x*k
        sy=h-11*SS-(y*ce-z*se)*k
        depth=z*ce+y*se
        x0,x1=max(0,int(sx.min())),min(w,int(sx.max())+2); y0,y1=max(0,int(sy.min())),min(h,int(sy.max())+2)
        d=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2])
        if x1<=x0 or y1<=y0 or abs(d)<1e-6: continue
        gy,gx=np.mgrid[y0:y1,x0:x1]+.5
        l0=((sy[1]-sy[2])*(gx-sx[2])+(sx[2]-sx[1])*(gy-sy[2]))/d
        l1=((sy[2]-sy[0])*(gx-sx[2])+(sx[0]-sx[2])*(gy-sy[2]))/d
        l2=1-l0-l1
        dep=l0*depth[0]+l1*depth[1]+l2*depth[2]
        m=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4)&(dep>zb[y0:y1,x0:x1])
        if not m.any(): continue
        u=np.clip((l0*uv[0,0]+l1*uv[1,0]+l2*uv[2,0])[m].astype(int),0,tex.shape[1]-1)
        v=np.clip((l0*uv[0,1]+l1*uv[1,1]+l2*uv[2,1])[m].astype(int),0,tex.shape[0]-1)
        n=np.cross(np.array([x[1]-x[0],y[1]-y[0],z[1]-z[0]]),np.array([x[2]-x[0],y[2]-y[0],z[2]-z[0]]))
        n=n/(np.linalg.norm(n)+1e-9)
        if n[2]<0: n=-n
        light=.80+.22*max(0,n@np.array([-.25,.55,.80]))
        sub=img[y0:y1,x0:x1]; sub[m]=np.clip(tex[v,u]*tint*light,0,255)
        zb[y0:y1,x0:x1][m]=dep[m]; am[y0:y1,x0:x1][m]=True
    a=am.reshape(H,SS,W,SS).sum((1,3))
    col=(img*am[...,None]).reshape(H,SS,W,SS,3).sum((1,3))/np.maximum(a,1)[...,None]
    mask=a>=SS*SS*.5
    # contorno scuro come nelle tavole
    edge=ndimage.binary_dilation(mask,structure=ndimage.generate_binary_structure(2,1))&~mask
    col[edge]=(22,28,48)
    return col,mask|edge

def frames(tex,m):
    T=build(tex,m)
    # primo fotogramma: fianco sinistro, muso a sinistra; poi gira
    return [render(T,-2*np.pi*i/NFR,m['scale']) for i in range(NFR)]
