"""Converte le grafiche dell'utente (assets_in) nei dati del gioco."""
import numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageEnhance
from scipy import ndimage
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boxes2 import sprites2
from boxes import boxes
rng=np.random.default_rng(5)
def load(n): return np.array(Image.open('assets_in/'+n).convert('RGB')).astype(float)
CAR,HUD,TT,SC,LOGO=(load(n) for n in ('car.jpg','hud.jpg','track_tex.jpg','scenery.jpg','logo.png'))
BCAR,BTT,BSC=(boxes('assets_in/'+n) for n in ('car.jpg','track_tex.jpg','scenery.jpg'))

def cut(img,thr=232,min_blob=12,holes=0):
    """ritaglia il soggetto su fondo bianco: (rgb, maschera)"""
    white=(img.min(2)>thr)
    lab,n=ndimage.label(white)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(edge))
    if holes and n:
        sz=ndimage.sum(white,lab,range(1,n+1))
        bg|=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>holes])
    a=~bg
    l2,k=ndimage.label(a)
    if k:
        s=ndimage.sum(a,l2,range(1,k+1)); a=np.isin(l2,[i+1 for i,v in enumerate(s) if v>=min_blob])
    return img,a
def trim(rgb,a):
    ys,xs=np.nonzero(a); return rgb[ys.min():ys.max()+1,xs.min():xs.max()+1],a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def resize(rgb,a,w,h):
    """riduzione con trasparenza netta"""
    al=np.array(Image.fromarray((a*255).astype(np.uint8)).resize((w,h),Image.BOX)).astype(float)/255
    pm=np.array(Image.fromarray((rgb*a[...,None]).astype(np.uint8)).resize((w,h),Image.BOX)).astype(float)
    out=np.clip(pm/np.maximum(al,.01)[...,None],0,255)
    out=np.array(ImageEnhance.Sharpness(Image.fromarray(out.astype(np.uint8))).enhance(1.5)).astype(float)
    return out,al>=.45
def fit(rgb,a,maxw,maxh):
    rgb,a=trim(rgb,a); h,w=a.shape; k=min(maxw/w,maxh/h)
    return resize(rgb,a,max(1,round(w*k)),max(1,round(h*k)))
def inner(img,b,m=4): return img[b[1]+m:b[3]-m,b[0]+m:b[2]-m]

# ================= scenario (36 riquadri) =================
def scen(n): return inner(SC,BSC[n-1],3).copy()
def gantry(n):
    im=scen(n); rgb,a=cut(im,232,30,holes=250)
    h,w=a.shape
    # via l'asfalto e la sabbia disegnati sotto il portale
    gray=(np.abs(im[...,0]-im[...,2])<30)&(im.mean(2)<190)
    sand=(im[...,0]-im[...,2]>55)&(im[...,0]>180)
    y0=int(h*.56); xa,xb=int(w*.19),int(w*.81)
    a[y0:,xa:xb]=False
    a[int(h*.86):]&=~(sand[int(h*.86):]|(gray[int(h*.86):]&False))
    a[int(h*.93):]=False
    return trim(rgb,a)
def arch():
    rgb,a=cut(scen(3),232,60)
    h,w=a.shape; white=rgb.min(2)>232
    for x in range(int(w*.27),int(w*.73)):              # il vano: dalla volta in giu' e' vuoto
        ys=np.nonzero(white[int(h*.3):int(h*.75),x])[0]
        if len(ys): a[int(h*.3)+ys[0]:,x]=False
    return trim(rgb,a)
SPR=[]; SPRN={}
def add(name,rgb,a,w,h,ww):
    """w,h: dimensione massima in pixel; ww: larghezza nel mondo (unita' di gioco)"""
    r,m=fit(rgb,a,w,h); SPRN[name]=len(SPR)
    SPR.append((name,r,m,ww,ww*m.shape[0]/m.shape[1]))
def std(n,holes=0): return cut(scen(n),232,14,holes)
add('GANTRY',*gantry(1),168,104,22)
add('CHECK',*gantry(2),168,96,22)
add('ARCH',*arch(),160,104,30)
add('CLIFFL',*std(4),72,100,10); add('CLIFFR',*std(5),72,100,10)
add('ROCKA',*std(6),64,56,6); add('ROCKB',*std(7),56,48,4.6); add('ROCKC',*std(8),56,32,4.4); add('ROCKD',*std(9),56,40,3.8)
add('PALMA',*std(10),56,100,5.2); add('PALMB',*std(11),56,88,4.6); add('PALMC',*std(12),48,56,3.4)
add('ACACIAA',*std(13,120),80,88,8.6); add('ACACIAB',*std(14,120),72,72,7)
add('SHRUB',*std(15),48,32,2.6); add('GRASS',*std(16),48,32,2.3); add('LOG',*std(17),56,32,3.6)
add('STAND',*std(18,200),128,80,11.5); add('TOWER',*std(19,200),48,88,4)
bd=cut(scen(20),232,200); lab,n=ndimage.label(ndimage.binary_dilation(bd[1],iterations=2))
obj=sorted([s for s in ndimage.find_objects(lab) if s[1].stop-s[1].start>60],key=lambda s:s[1].start)
for k,s in enumerate(obj[:4]): add('BOARD%d'%k,bd[0][s],bd[1][s],48,32,3.4)
add('TYRES',*std(21),56,40,3.8); add('FANS',*std(22,120),112,48,8.4)
add('ARROWL',*std(23),32,44,1.7); add('ARROWR',*std(24),32,44,1.7)
add('CHEVL',*std(25),48,40,2.8); add('CHEVR',*std(26),48,40,2.8)
add('WARN',*std(29),32,44,1.6); add('HAIR',*std(30),32,44,1.6)
def fixed(name,r,m,ww): SPRN[name]=len(SPR); SPR.append((name,r,m,ww,ww*m.shape[0]/m.shape[1]))
def heli():
    """una sola fusoliera per tutti i fotogrammi: si ridisegnano solo le pale"""
    rgb,a=cut(scen(32),232,14)
    # profilo della fusoliera (coordinate del riquadro ingrandito 2 volte): fuori restano le pale originali
    pts=[(650,250),(672,190),(712,150),(745,134),(788,124),(838,130),(862,150),(938,124),(948,72),(966,72),
         (966,122),(988,110),(988,188),(960,190),(944,166),(878,196),(862,232),(862,258),(882,272),(868,284),
         (782,306),(668,304),(662,290),(696,276),(660,268)]
    poly=Image.new('1',(a.shape[1],a.shape[0]),0)
    ImageDraw.Draw(poly).polygon([((x-524)/2,y/2) for x,y in pts],fill=1)
    a=a&np.array(poly)
    ys,xs=np.nonzero(a); k=36/(xs.max()-xs.min()+1)
    r,m=resize(rgb[ys.min():ys.max()+1,xs.min():xs.max()+1],a[ys.min():ys.max()+1,xs.min():xs.max()+1],36,max(1,round((ys.max()-ys.min()+1)*k)))
    h=int(round((124-xs.min())*k))+4                               # mozzo
    roof=int(np.nonzero(m[:,h-4])[0][0])+4
    for f,L in enumerate((18,11,5)):
        R=np.zeros((m.shape[0]+4,44,3)); M=np.zeros((m.shape[0]+4,44),bool)
        R[4:,4:40]=r; M[4:,4:40]=m
        M[roof-3:roof+1,h:h+2]=True; R[roof-3:roof+1,h:h+2]=(70,72,84)          # albero
        x0,x1=max(0,h-18),min(44,h+20); M[roof-3,x0:x1]=True; R[roof-3,x0:x1]=(178,188,204)   # disco
        x0,x1=max(0,h-L),min(44,h+L+2); M[roof-3,x0:x1]=True; R[roof-3,x0:x1]=(55,55,66)      # pale
        fixed('HELI%d'%f,R,M,7)
heli()
def birds():
    """stessa scala e corpo sempre nello stesso punto, cosi' battono le ali senza saltare"""
    for f,(n,cx,cy) in enumerate(((34,120,104),(35,138,108),(36,138,90))):
        rgb,a=cut(scen(n),232,14); k=.17
        if n==35: rgb,a=rgb[:,::-1],a[:,::-1]; cx=a.shape[1]-cx      # nel foglio guarda a destra
        h,w=a.shape; r,m=resize(rgb,a,round(w*k),round(h*k))
        W,H=48,36; R=np.zeros((H,W,3)); M=np.zeros((H,W),bool)
        ox,oy=W//2-round(cx*k),H//2-round(cy*k)
        sx,sy=max(0,-ox),max(0,-oy); dx,dy=max(0,ox),max(0,oy)
        cw,ch=min(W-dx,m.shape[1]-sx),min(H-dy,m.shape[0]-sy)
        R[dy:dy+ch,dx:dx+cw]=r[sy:sy+ch,sx:sx+cw]; M[dy:dy+ch,dx:dx+cw]=m[sy:sy+ch,sx:sx+cw]
        fixed('BIRD%d'%f,R,M,3)
birds()

# ================= terreni (64x64) =================
def tile(i):
    b=BTT[i]; t=inner(TT,b,3)
    return np.array(Image.fromarray(t.astype(np.uint8)).resize((64,64),Image.LANCZOS)).astype(float)
def ruts(t,depth=.82):
    """solchi delle ruote nel senso di marcia"""
    x=np.arange(64); k=np.ones(64)
    for c,w,d in ((17,5,depth),(47,5,depth),(9,2,.93),(55,2,.93),(32,6,1.06)):
        k*=1+(d-1)*np.exp(-((x-c)/w)**4)
    n=ndimage.zoom(rng.uniform(.94,1.06,(16,16)),4,order=1,mode='wrap')
    return np.clip(t*k[None,:,None]*n[...,None],0,255)
dirt,dirt2,gravel,water,rock,rock2=tile(19),tile(20),tile(21),tile(23),tile(25),tile(26)
road=ruts(dirt*.6+dirt2*.4); roadg=ruts(gravel*.7+dirt*.3,.85); wet=ruts(water*.8+dirt*.2,.9)
redroad=ruts(dirt*.55+rock*.45); dark=ruts(dirt*.62*np.array([1,.9,.82])+gravel*.1,.78)
def wall():
    im=ndimage.zoom(rock2[:32],(2,1,1),order=1)      # strati verticali di roccia
    x=np.arange(64); im=im*(1+.13*np.sin(x/64*2*math.pi*3+1.3)+.07*np.sin(x/64*2*math.pi*7))[None,:,None]
    im[:6]*=1.18; im[-10:]*=.82
    return np.clip(im,0,255)
def crowd():
    st=next(s for s in SPR if s[0]=='STAND')
    r,m=st[1],st[2]; base=np.ones((64,64,3))*np.array((120,80,50))
    rr=np.array(Image.fromarray(r.astype(np.uint8)).resize((64,64),Image.BOX)).astype(float)
    mm=np.array(Image.fromarray((m*255).astype(np.uint8)).resize((64,64),Image.BOX))>100
    base[mm]=rr[mm]; return base
TEX=[road,roadg,wet,redroad,dark,wall(),crowd()]

# ================= cielo e orizzonte (1024x52) =================
def pano():
    b=BTT[4]; im=TT[b[1]+44:b[3]-3,b[0]+4:b[2]-4]
    ys=np.nonzero((im.min(2)<225).mean(1)>.5)[0]; im=im[ys.min():ys.max()-3]
    xs=np.nonzero(im.mean((0,2))<226)[0]; im=im[:,xs.min()+4:xs.max()-3]
    a=np.array(Image.fromarray(im.astype(np.uint8)).resize((256,56),Image.LANCZOS)).astype(float)[4:]
    return np.concatenate([a,a[:,::-1],a,a[:,::-1]],1)
PANO=pano()

# ================= auto (sprite hardware) =================
def no_shadow(rgb,a,dark=False):
    """toglie l'ombra piatta disegnata sotto l'auto (grigio-blu): in gioco se ne proietta una vera"""
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]; lum=rgb.mean(2)
    yy=np.mgrid[0:a.shape[0],0:a.shape[1]][0]; ys=np.nonzero(a)[0]
    low=yy>ys.min()+(ys.max()-ys.min())*.62
    if dark: cand=a&low&(lum<62)&(b-r>19)&(b>36)                 # ombra blu scura della seconda tavola
    else: cand=a&low&(lum>58)&(lum<150)&(b-r>9)&(b-r<55)&(np.abs(g-(r+b)/2)<16)
    lab,n=ndimage.label(cand)
    edge=set(np.unique(lab[ndimage.binary_dilation(~a,iterations=2)&cand]))-{0}
    sh=np.isin(lab,[k for k in edge if (lab==k).sum()>40])
    sh=ndimage.binary_dilation(sh,iterations=1)&a&low&(b-r>(14 if dark else 4))&(lum<215)&(lum>(0 if dark else 50))
    out=a&~sh
    if dark:                                                     # filetti chiari rimasti sotto l'ombra, segni di gomma
        h=ys.max()-ys.min(); out&=~((yy>ys.max()-h*.11)&(lum>105)&((rgb.max(2)-rgb.min(2))<60))
    l2,k=ndimage.label(out)                                     # via le briciole rimaste
    if k>1:
        sz=ndimage.sum(out,l2,range(1,k+1)); out=np.isin(l2,[i+1 for i,v in enumerate(sz) if v>60])
    return out
# due modelli: 0 la HF-4 (tavola con i riquadri), 1 la GT-ST (seconda tavola)
CAR2=load('car2.png'); BC2=sprites2('assets_in/car2.png')
def cel(n): 
    x0,y0,x1,y1=BC2[n]; return np.pad(CAR2[y0:y1,x0:x1],((4,4),(4,4),(0,0)),constant_values=255)
def car_frame(n,m=0):
    if m==3: return cel4(n)
    if m==2: return cel3(n)
    if not m:
        rgb,a=cut(inner(CAR,BCAR[n],5).copy(),228,25); return rgb,no_shadow(rgb,a)
    rgb,a=cut(cel(n),228,25); a=no_shadow(rgb,a,True)
    if n==8:                                                     # nel salto resta solo l'auto, non l'ombra ovale
        lab,k=ndimage.label(a); sz=ndimage.sum(a,lab,range(1,k+1)); a=lab==1+int(np.argmax(sz))
    return rgb,a
# il terzo modello (HF-S): 0..42 in righe da otto celle, sotto il numero
CAR3=load('car3.jpg')
def cel3(n):
    r,c=(n-1)//8,(n-1)%8; t=(436,820,1205,1590,1974)[r]; W=(1693-35)/8; x=35+c*W
    rgb,a=cut(CAR3[t+50:t+212,int(x)+4:int(x+W)-3].copy(),232,25)
    a=no_shadow(rgb,a)
    ys=np.nonzero(a)[0]; yy=np.mgrid[0:a.shape[0],0:a.shape[1]][0]     # l'ombra piatta di questo foglio e' grigia neutra
    a&=~((yy>ys.max()-(ys.max()-ys.min())*.17)&(rgb.mean(2)>88)&((rgb.max(2)-rgb.min(2))<32))
    if n==8:
        lab,k=ndimage.label(a); sz=ndimage.sum(a,lab,range(1,k+1)); a=lab==1+int(np.argmax(sz))
    lab,k=ndimage.label(a)
    if k>1: sz=ndimage.sum(a,lab,range(1,k+1)); a=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>60])
    return rgb,a
# il quarto modello (WR-C, segreta): tavola a riquadri di otto celle, piu' la fila delle viste dall'alto
CAR4=load('car4.jpg')
def cel4(n,strip=True):
    r,c=(n-1)//8,(n-1)%8; y=(484,863,1242,1618,1993)[r]; X=(27,236,445,654,864,1073,1282,1491,1700)
    if n==33: x0,x1=X[0],X[1]
    else: x0,x1=X[c],X[c+1]
    if n==33: im=CAR4[y+4:y+207,x0+55:x1-20].copy()              # vista dall'alto: piu' alta, col numero a sinistra
    else: im=CAR4[y+56:y+207,x0+5:x1-4].copy()
    rgb,a=cut(im,228,25)
    ys=np.nonzero(a)[0]; chroma=rgb.max(2)-rgb.min(2); lum=rgb.mean(2)
    yy=np.mgrid[0:a.shape[0],0:a.shape[1]][0]
    if strip and n<33:                                           # ombra piatta grigia: si scava dal fondo verso l'auto
        cand=a&(yy>ys.max()-(ys.max()-ys.min())*.42)&(chroma<50)&(lum>66)
        lab,k=ndimage.label(cand)
        edge=set(np.unique(lab[ndimage.binary_dilation(~a,iterations=2)&cand]))-{0}
        sh=np.isin(lab,[i for i in edge if (lab==i).sum()>30])
        if n==15: sh&=~ndimage.binary_dilation((rgb[...,0]>170)&(rgb[...,0]-rgb[...,2]>50)&(rgb[...,1]<170),iterations=9)     # la fiammata resta intera
        a&=~sh
        a&=~((yy>ys.max()-(ys.max()-ys.min())*.12)&(chroma<60)&(lum>66))
    for _ in range(2):                                           # alone chiaro del fondo lungo il bordo
        a&=~(ndimage.binary_dilation(~a)&(lum>165)&(chroma<60))
    lab,k=ndimage.label(a)
    if k>1:
        sz=ndimage.sum(a,lab,range(1,k+1))
        a=lab==1+int(np.argmax(sz)) if n==8 else np.isin(lab,[i+1 for i,v in enumerate(sz) if v>60])
    return rgb,a
# nella tavola tutte le viste mostrano il fianco sinistro: per curvare a destra si specchiano
PLAYER4=[(1,0),(2,1),(3,1),(5,1),(2,0),(3,0),(5,0),(9,0),(3,1),(3,0),(8,0),(1,0)]
VIEWS4=[(1,0),(3,1),(4,1),(22,1),(21,0),(3,0),(4,0),(22,0),(21,1)]
def fiammata(f,a):
    """lo scoppio allo scarico della WR-C: la tavola lo disegna solo di tre quarti, qui va sulla vista dritta"""
    f,a=f.copy(),a.copy(); yy,xx=np.mgrid[0:64,0:128]
    cols=np.nonzero(a.any(0))[0]; cx=cols.min()+(cols.max()-cols.min())*.30
    low=np.nonzero(a)[0].max(); cy=low-7
    for rx,ry,col in ((6,4.5,(200,44,40)),(4.5,3.2,(238,206,70)),(2,1.6,(232,234,236))):
        m=((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1; f[m]=col; a|=m
    return f,a
PLAYER3=[(1,0),(6,0),(7,0),(12,1),(2,0),(3,0),(12,0),(9,0),(10,1),(10,0),(8,0),(15,0)]
SCALE=.52
def canvas(n,w,h,sc,flip=False,m=0):
    rgb,a=trim(*car_frame(n,m))
    nw,nh=max(1,round(a.shape[1]*sc)),max(1,round(a.shape[0]*sc))
    k=min(1,w/nw,(h-1)/nh)
    r,m=resize(rgb,a,round(nw*k),round(nh*k))
    if flip: r,m=r[:,::-1],m[:,::-1]
    out=np.zeros((h,w,3)); am=np.zeros((h,w),bool)
    y=h-1-m.shape[0]; x=(w-m.shape[1])//2
    out[y:y+m.shape[0],x:x+m.shape[1]]=r; am[y:y+m.shape[0],x:x+m.shape[1]]=m
    return out,am
# il giocatore: dritto, destra 1/2, derapata destra, sinistra 1/2, derapata sinistra,
# freno, freno destra, freno sinistra, salto, scoppio di scarico
PLAYER=[(1,0),(6,0),(4,0),(12,1),(2,0),(7,0),(12,0),(9,0),(11,1),(11,0),(8,0),(15,0)]
# avversari: angoli 0, +20, +45, +70, +90 (muso a destra), poi -20..-90
PLAYER2=[(1,0),(6,0),(7,0),(4,0),(3,0),(11,0),(5,0),(9,0),(7,0),(13,0),(8,0),(15,0)]
VIEWS=[(1,0),(17,1),(18,1),(19,1),(20,1),(17,0),(18,0),(19,0),(20,0)]
def footprint(a):
    """riga d'appoggio di ogni colonna: l'inviluppo che unisce i punti piu' bassi (ruote dietro e davanti).
    0 dove l'auto non c'e'. Serve all'ombra, che cosi' arriva sotto la ruota anteriore."""
    pts=[(x,int(np.nonzero(a[:,x])[0].max())) for x in range(a.shape[1]) if a[:,x].any()]
    hull=[]
    for p in pts:
        while len(hull)>1 and (hull[-1][0]-hull[-2][0])*(p[1]-hull[-2][1])-(hull[-1][1]-hull[-2][1])*(p[0]-hull[-2][0])>=0: hull.pop()
        hull.append(p)
    out=np.zeros(a.shape[1],np.uint8); xs=[p[0] for p in hull]
    out[xs[0]:xs[-1]+1]=np.round(np.interp(np.arange(xs[0],xs[-1]+1),xs,[p[1] for p in hull]))
    return out
def warp(frame,xs,side,f):
    """side=+1: fiancata a destra di xs; -1: a sinistra. f: quanta fiancata (1 = com'e')"""
    rgb,a=frame
    if side<0: rgb,a=rgb[:,::-1],a[:,::-1]; xs=128-xs
    cols=np.nonzero(a.any(0))[0]; x1=cols.max()+1; L=x1-xs
    nl=max(1,round(L*f))
    bot=footprint(a); rise=max(0,int(bot[xs])-int(bot[x1-6]))
    out=np.zeros((64,160,3)); m=np.zeros((64,160),bool)
    out[:,:xs]=rgb[:,:xs]; m[:,:xs]=a[:,:xs]
    for u in range(nl):
        s=xs+min(L-1,int((u+.5)*L/nl))
        dy=int(round((1-f)*rise*(u+.5)/nl))
        c=np.roll(rgb[:,s],dy,0); k=np.roll(a[:,s],dy,0)
        if dy>0: k[:dy]=False
        elif dy<0: k[dy:]=False
        out[:,xs+u]=c; m[:,xs+u]=k
    ys,cx=np.nonzero(m); w=cx.max()-cx.min()+1; x0=cx.min()
    res=np.zeros((64,128,3)); rm=np.zeros((64,128),bool); o=(128-w)//2
    res[:,o:o+w]=out[:,x0:x0+w]; rm[:,o:o+w]=m[:,x0:x0+w]
    low=np.nonzero(rm)[0].max(); d=62-low; res=np.roll(res,d,0); rm=np.roll(rm,d,0)
    if side<0: res,rm=res[:,::-1],rm[:,::-1]
    return res,rm
def car_palette(frames):
    px=np.concatenate([f[a] for f,a in frames]).astype(np.uint8)
    n=len(px)//256*256
    q=Image.fromarray(px[:n].reshape(-1,256,3)).quantize(15,method=Image.MEDIANCUT,kmeans=4)
    p=np.array(q.getpalette()[:45],float).reshape(-1,3)
    return np.vstack([p,np.zeros((15-len(p),3))])
def to4(f,a,pal,pieces,pw,ph):
    d=((f[...,None,:]-pal[None,None])**2*np.array([3,4,2])).sum(-1)
    ix=np.where(a,d.argmin(-1)+1,0).astype(np.uint8); out=[]
    for k in range(pieces):
        sub=ix[:,k*pw:(k+1)*pw]
        t=sub.reshape(ph//8,8,pw//8,8).transpose(0,2,1,3).reshape(-1,8,8)
        out.append((t[:,:,0::2]|(t[:,:,1::2]<<4)).reshape(-1))
    return np.concatenate(out)
def variants(pal):
    """tinte delle altre vetture: si colora la carrozzeria chiara, le strisce e le luci restano"""
    import colorsys
    out=[pal]
    for hue,sat,val in ((.36,.60,.82),(.12,.75,1.0),(.77,.42,.88),(.065,.78,1.0),(0,0,.34)):
        p=pal.copy()
        for i,c in enumerate(pal):
            h,s,v=colorsys.rgb_to_hsv(*(c/255))
            if s<.22 and v>.55:
                p[i]=np.array(colorsys.hsv_to_rgb(hue,sat,v*val))*255
        out.append(p)
    return out

# ---- giostra del menu: 96 viste di ogni auto ricostruita in 3D ----
import turn
def turn_tex(n,m,strip=True):
    if m==3: return turn.clean(*trim(*cel4(n,strip and n!=33)))
    if m==2: return turn.clean(*trim(*cel3(n)))
    if m:
        rgb,a=cut(cel(n),228,25); a=no_shadow(rgb,a,True) if strip else a
    else:
        rgb,a=cut(inner(CAR,BCAR[n],5).copy(),228,25); a=no_shadow(rgb,a) if strip else a
    return turn.clean(rgb,a)
TURN=[turn.frames({'left':turn_tex(20,m),'right':turn_tex(24,m),'front':turn_tex(25,m),'rear':turn_tex(1,m),
                   'top':turn_tex(33,m,False)},spec) for m,spec in enumerate((turn.HF4,turn.GTST,turn.HFS,turn.WRC))]
def model_palette(frames,keep):
    """una tavolozza per modello, valida per gara, avversari e giostra: i colori piccoli ma importanti sono riservati"""
    px=np.concatenate([f[a] for f,a in frames]).astype(np.uint8); n=len(px)//256*256
    k=15-len(keep)
    q=Image.fromarray(px[:n].reshape(-1,256,3)).quantize(k,method=Image.MEDIANCUT,kmeans=4)
    return np.vstack([np.array(q.getpalette()[:3*k],float).reshape(-1,3),keep])

# ================= HUD: scritte grandi, frecce, contagiri, polvere =================
def banner(x0,y0,x1,y1,w,h):
    im=HUD[y0:y1,x0:x1].copy()
    im[:52,:66]=255                                       # il numero del riquadro
    rgb,a=cut(im,236,30,holes=1500)
    return fit(rgb,a,w,h)
BAN=[banner(48,1435,253,1580,40,40),banner(259,1435,464,1580,40,40),banner(470,1435,654,1580,40,40),
     banner(660,1435,1135,1580,104,40),banner(1141,1435,1681,1580,176,30),banner(48,1586,588,1731,184,30),
     banner(595,1586,1135,1731,168,30),banner(1141,1586,1681,1731,168,34),banner(48,1739,910,1884,200,34),
     banner(916,1739,1681,1884,192,34)]
def icons():
    """le 12 icone del navigatore, nell'ordine del foglio"""
    reg=HUD[811:1345]; sat=(reg.max(2)-reg.min(2))>90
    lab,n=ndimage.label(ndimage.binary_closing(sat,iterations=3))
    obj=[s for s in ndimage.find_objects(ndimage.label(ndimage.binary_fill_holes(lab>0))[0])
         if s[0].stop-s[0].start>100 and s[1].stop-s[1].start>100]
    obj.sort(key=lambda s:(s[0].start//200,s[1].start))
    assert len(obj)==12,len(obj)
    out=[]
    for s in obj:
        r=reg[s]; a=np.ones(r.shape[:2],bool)
        a[:8,:8]=a[:8,-8:]=a[-8:,:8]=a[-8:,-8:]=False
        out.append(resize(r,a,28,28))
    return out
ICON=icons()
def dial():
    im=HUD[265+8:265+312,66:356].copy()
    g=im.mean(2)
    h,w=g.shape
    # centro e raggio del quadrante
    red=(im[...,0]>150)&(im[...,1]<90)&(im[...,2]<90)
    rgb,a=cut(im,236,400)
    rgb,a=trim(rgb,a); h,w=a.shape
    yy,xx=np.mgrid[0:h,0:w]; cx,cy=w/2,h/2; r=np.hypot(xx-cx,yy-cy)/(w/2)
    red=(rgb[...,0]>140)&(rgb[...,1]<100)&(rgb[...,2]<100)
    needle=ndimage.binary_dilation(red&(r<.66),iterations=4)&(r<.7)
    rgb=rgb.copy(); rgb[needle]=(236,238,240)
    a=r<1.0
    return resize(rgb,a,46,46)
DIAL=dial()
def particles(i,n,size=32):
    b=BTT[i]; im=TT[b[1]+52:b[3]-6,b[0]+8:b[2]-8]
    rgb,a=cut(im.copy(),244,3)
    col=ndimage.binary_dilation(a,iterations=6).any(0); runs=[];x=0
    while x<len(col):
        if col[x]:
            s=x
            while x<len(col) and col[x]: x+=1
            runs.append((s,x))
        else: x+=1
    w=len(col)/n; out=[]
    ys=np.nonzero(a.any(1))[0]; y0,y1=ys.min(),ys.max()+1
    for k in range(4):
        xa,xb=int(k*w),int((k+1)*w)
        sub,m=rgb[y0:y1,xa:xb],a[y0:y1,xa:xb]
        sc=size/max(m.shape[1],m.shape[0])
        r,mm=resize(sub,m,max(1,round(m.shape[1]*sc)),max(1,round(m.shape[0]*sc)))
        o=np.zeros((size,size,3)); am=np.zeros((size,size),bool)
        o[size-mm.shape[0]:,:mm.shape[1]]=r; am[size-mm.shape[0]:,:mm.shape[1]]=mm
        out.append((o,am))
    return out
PART=particles(32,6)+particles(34,6)          # polvere, acqua

# ================= font (lettere gialle del foglio) =================
def yellow(y0,y1,x0=40,x1=1700):
    r=HUD[y0:y1,x0:x1]; return (r[...,0]>185)&(r[...,1]>135)&(r[...,2]<170)
def rows():
    m=yellow(1975,2175); r=m.sum(1)>3; out=[];y=0
    while y<len(r):
        if r[y]:
            s=y
            while y<len(r) and r[y]: y+=1
            if y-s>25: out.append((s+1975,y+1975))
        else: y+=1
    return out
def glyphs(y0,y1):
    m=yellow(y0,y1); col=m.any(0); out=[];x=0
    while x<len(col):
        if col[x]:
            s=x
            while x<len(col) and col[x]: x+=1
            out.append(m[:,s:x])
        else: x+=1
    return out
def fonts():
    R=rows(); up=glyphs(*R[0]); dg=glyphs(*R[-1])
    assert len(up)==26,(len(up),R)
    syms='0123456789/:!.-+?%='
    print('cifre e segni trovati',len(dg))
    out={}
    for name,cap in (('BIG',15),('MENU',11),('SMALL',8)):
        f={}
        def scale(g,full):
            k=cap/full
            w=max(1,round(g.shape[1]*k)); h=max(1,round(g.shape[0]*k))
            v=np.array(Image.fromarray((g*255).astype(np.uint8)).resize((w,h),Image.BOX))/255.0
            return np.where(v>.5,2,np.where(v>.28,3,0))
        hu=R[0][1]-R[0][0]; hd=R[-1][1]-R[-1][0]
        for i,g in enumerate(up): f[chr(65+i)]=scale(g,hu)
        for i,ch in enumerate(syms):
            if i<len(dg): f[ch]=scale(dg[i],hd)
        def hand(rows_): return np.array([[2 if c=='#' else 0 for c in r] for r in rows_],np.uint8)
        t=2 if cap>8 else 1
        def pad(r): return hand(r+['.'*len(r[0])]*(cap-len(r)))
        f['.']=pad(['.'*t]*(cap-t)+['#'*t]*t)
        f[':']=pad(['.'*t]*(cap//4)+['#'*t]*t+['.'*t]*(cap-cap//4*2-t*2)+['#'*t]*t)
        f['!']=pad(['#'*t]*(cap-t-2)+['.'*t]*2+['#'*t]*t)
        w=cap//2+1
        f['/']=hand(['.'*int((cap-1-y)*(w-t)/(cap-1)+.5)+'#'*t+'.'*(w-t-int((cap-1-y)*(w-t)/(cap-1)+.5)) for y in range(cap)])
        f[',']=hand(['.'*(t+1)]*(cap-t-2)+['.'+'#'*t]*(t+1)+['#'*t+'.'])
        f['-']=pad(['.'*w]*(cap//2)+['#'*w])
        f["'"]=pad(['#'*t]*3); f['"']=pad(['#'*t+'.'+'#'*t]*3)
        def tri(left):
            n=cap if cap%2 else cap-1; hw=n//2+1
            return pad([('.'*(hw-(hw-abs(y-n//2)))+'#'*(hw-abs(y-n//2))) if left else ('#'*(hw-abs(y-n//2))+'.'*abs(y-n//2)) for y in range(n)])
        f['<']=tri(True); f['>']=tri(False)
        out[name]=(f,cap)
    return out
def outlined(g,h):
    g=g[:h] if len(g)>=h else np.pad(g,((0,h-len(g)),(0,0)))
    p=np.pad(g,((1,2),(1,2))); ink=p>0
    ring=ndimage.binary_dilation(ink,np.ones((3,3))); shadow=np.roll(ring,(1,1),(0,1))
    return np.where(ink,p,np.where(ring|shadow,1,0)).astype(np.uint8)

# ================= minimappa =================
TR=np.load('build/desert.npz')
def minimap(tr=None):
    tr=TR if tr is None else tr
    X,Z=tr['X'],tr['Z']; S=4; W,H=56,40
    k=min((W-7)/(X.max()-X.min()),(H-7)/(Z.max()-Z.min()))
    mx=lambda x:(x-X.min())*k+3.5+((W-7)-(X.max()-X.min())*k)/2
    mz=lambda z:(Z.max()-z)*k+3.5+((H-7)-(Z.max()-Z.min())*k)/2
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
    pts=[(mx(x)*S,mz(z)*S) for x,z in zip(X,Z)]; pts+=pts[:2]
    d.line(pts,fill=128,width=5*S,joint='curve'); d.line(pts,fill=255,width=2*S+2,joint='curve')
    a=np.array(im.resize((W,H),Image.BOX))
    ix=np.where(a>170,2,np.where(a>50,1,0)).astype(np.uint8)
    xy=[(int(mx(x)),int(mz(z))) for x,z in zip(X,Z)]
    return ix,xy

# ================= interfaccia: colori, logo, schermate =================
UI=[(30,18,14),
    (255,255,255),(214,222,238),(128,130,150),
    (255,236,110),(255,166,24),(150,96,30),
    (190,240,255),(50,160,235),(40,90,140),
    (255,140,110),(224,40,40),(130,36,30),
    (34,26,38),(78,62,66),(216,36,44)]
def c15(c): return (int(c[0])>>3)|((int(c[1])>>3)<<5)|((int(c[2])>>3)<<10)
TINY={'A':'010101111101101','B':'110101110101110','C':'011100100100011','D':'110101101101110','E':'111100110100111',
 'G':'011100101101011','H':'101101111101101','I':'111010010010111','L':'100100100100111','M':'101111111101101',
 'N':'110101101101101','O':'010101101101010','P':'110101110100100','R':'110101110101101','S':'011100010001110',
 'T':'111010010010010','V':'101101101101010','Y':'101101010010010'}
MID={'A':'01110100011000111111100011000110001','C':'01110100011000010000100001000101110',
 'H':'10001100011000111111100011000110001','I':'111010010010010010111','M':'10001110111010110101100011000110001',
 'N':'10001110011100110101100111001110001','O':'01110100011000110001100011000101110',
 'P':'11110100011000111110100001000010000','S':'01111100001000001110000010000111110'}
def letters(dst,al,text,font,gh,x,y,col,gap=1,curve=None):
    """scrive con un font a pixel; curve(x) sposta ogni lettera in verticale (testo ad arco)"""
    ws=[len(font[c])//gh if c!=' ' else 2 for c in text]; tot=sum(ws)+gap*(len(text)-1); px=x-tot//2
    for c,w in zip(text,ws):
        if c!=' ':
            g=np.array([int(v) for v in font[c]],bool).reshape(gh,w)
            oy=y+(round(curve(px+w/2-x)) if curve else 0)
            dst[oy:oy+gh,px:px+w][g]=col; al[oy:oy+gh,px:px+w][g]=True
        px+=w+gap
YELLOW,INK=(255,222,80),(28,26,44)
def logo(width):
    src=LOGO.copy()
    # via le scritte piccole dall'originale: ridotte diventano illeggibili, si riscrivono a pixel
    def erase(x0,y0,x1,y1,sel,fill,maxw):
        reg=src[y0:y1,x0:x1]; lab,n=ndimage.label(sel(reg))
        mk=np.zeros(lab.shape,bool)
        for k,o in enumerate(ndimage.find_objects(lab)):
            if o[1].stop-o[1].start<maxw and o[0].stop-o[0].start<maxw: mk|=lab==k+1
        mk=ndimage.binary_dilation(mk,iterations=5)
        reg[mk]=np.median(reg[fill(reg)],0)
    yellow=lambda r:(r[...,0]>170)&(r[...,1]>100)&(r[...,2]<190)
    red=lambda r:(r[...,0]>130)&(r[...,1]<70)
    erase(262,180,762,335,yellow,red,110)
    erase(296,722,730,838,yellow,red,110)
    for x in range(258,767):                                   # interno del nastro, che e' ad arco
        yc=662+24*((x-512)/260)**2; src[round(yc)-32:round(yc)+31,x]=(233,235,242)
    rgb,a=cut(src,236,500,holes=6000)
    a=ndimage.binary_erosion(a,iterations=3)                   # via l'alone chiaro sul bordo
    ys,xs=np.nonzero(a); x0,y0=xs.min(),ys.min()
    rgb,a=trim(rgb,a); k=width/a.shape[1]
    rgb,a=resize(rgb,a,width,round(a.shape[0]*k))
    P=lambda x,y:(round((x-x0)*k),round((y-y0)*k))
    if width>120:
        cx,cy=P(512,220); letters(rgb,a,'GAME BOY ADVANCE',TINY,5,cx,cy-2,YELLOW,2,lambda d:(d/(222*k))**2*86*k)
        cx,cy=P(512,803); letters(rgb,a,'INTERNATIONAL RALLY',TINY,5,cx,cy,YELLOW,1,lambda d:-(d/(195*k))**2*66*k)
        cx,cy=P(512,662); letters(rgb,a,'CHAMPIONSHIP',MID,7,cx,cy-3,INK,1,lambda d:(d/(260*k))**2*24*k)
    else:
        cx,cy=P(512,662); letters(rgb,a,'CHAMPIONSHIP',TINY,5,cx,cy-2,INK,1,lambda d:(d/(260*k))**2*24*k)
    return rgb,a
def paste(dst,rgb,a,x,y,outline=None):
    h,w=a.shape
    if outline is not None:
        o=ndimage.binary_dilation(np.pad(a,1),np.ones((3,3)))
        paste(dst,np.tile(np.array(outline,float),(h+2,w+2,1)),o,x-1,y-1)
    x0,y0=max(0,x),max(0,y); x1,y1=min(240,x+w),min(160,y+h)
    m=a[y0-y:y1-y,x0-x:x1-x]
    dst[y0:y1,x0:x1][m]=rgb[y0-y:y1-y,x0-x:x1-x][m]
def backdrop(hz=86):
    """deserto: cielo e mesas dal foglio, strada di terra in prospettiva"""
    b=BTT[4]; im=TT[b[1]+44:b[3]-3,b[0]+4:b[2]-4]
    ys=np.nonzero((im.min(2)<225).mean(1)>.5)[0]; im=im[ys.min():ys.max()-3]
    xs=np.nonzero(im.mean((0,2))<226)[0]; im=im[:,xs.min()+4:xs.max()-3]
    top=np.array(Image.fromarray(im.astype(np.uint8)).resize((240,hz),Image.LANCZOS)).astype(float)
    out=np.zeros((160,240,3)); out[:hz]=top
    for y in range(hz,160):
        z=240.0/(y-hz+4)
        for x in range(240):
            u=(x-120)*z/120
            tx=int((u/2.4+.5)*64); ty=int(z*26)&63
            if abs(u)<1.25: c=road[ty,tx&63]
            elif abs(u)<1.4: c=dark[ty,x&63]
            else: c=dirt2[ty,int(u*30)&63]*1.06
            out[y,x]=np.clip(c,0,255)
    return out
def title_logo():
    """il logo del titolo col suo contorno, a parte per farlo entrare in scena"""
    lr,la=logo(168); h,w=la.shape
    a=ndimage.binary_dilation(np.pad(la,1),np.ones((3,3)))
    r=np.tile(np.array(INK,float),(h+2,w+2,1)); r[1:-1,1:-1][la]=lr[la]
    return r,a
def screens():
    bg=backdrop()
    t=bg.copy()
    r_,a_=title_logo(); paste(t,r_,a_,120-a_.shape[1]//2,5)
    mm=bg*.78
    lr,la=logo(86); paste(mm,lr,la,178-la.shape[1]//2,1,INK)
    yy,xx=np.mgrid[0:160,0:240]; q=np.hypot((xx-178)/58,(yy-128)/13)
    mm[q<1]=(62,40,30); mm[(q<1)&(q>.86)]=(255,190,40)
    h=bg*.6
    return {'TITLE':t,'MENU':mm,'HELP':h,'BG':bg}

def quant(pix,n):
    px=pix.astype(np.uint8); k=len(px)//256*256
    q=Image.fromarray(px[:k].reshape(-1,256,3)).quantize(n,method=Image.MEDIANCUT,kmeans=4)
    p=np.array(q.getpalette(),float).reshape(-1,3)[:n]
    return np.vstack([p,np.zeros((n-len(p),3))])
def index(rgb,pal):
    a=rgb.reshape(-1,3).astype(np.uint8)
    u,inv=np.unique(a,axis=0,return_inverse=True)
    d=np.empty(len(u),int)
    for s in range(0,len(u),4000):
        d[s:s+4000]=((u[s:s+4000,None,:].astype(float)-pal[None])**2*np.array([3,4,2])).sum(2).argmin(1)
    return (d+1)[inv.ravel()].reshape(rgb.shape[:2]).astype(np.uint8)

def arr_(out,hdr,t,name,d,ex=True):
    d=np.asarray(d).ravel()
    out.append('const %s %s[%d] __attribute__((aligned(4)))={%s};'%(t,name,len(d),','.join(map(str,d.tolist()))))
    if ex: hdr.append('extern const %s %s[];'%(t,name))
COLS=['WHITE','SAND_A','SAND_B','SAND_C','GRASS_A','GRASS_B','RED_A','RED_B','DIRT_A','DIRT_B','WET_A','WET_B','DARK_A','DARK_B',
      'BERM','BERM_D','CURB_R','CURB_W','ROCK','ROCK_L','SHADOW','INK','SKYTOP','CHECK','ASPH_A','ASPH_B','MUD_A','MUD_B',
      'PLANK','RIVER_A','RIVER_B','STONE']
def stage(out,hdr,tag,pref,flat,TEX,PANO,SPR,mm,forest):
    """tutto quello che e' indicizzato sulla tavolozza di gioco di un circuito (suffisso _tag)"""
    def arr(t,name,d,ex=True): arr_(out,hdr,t,name+'_'+tag,d,ex)
    pix=[t.reshape(-1,3) for t in TEX]+[PANO.reshape(-1,3)]*2
    pix+=[r[m] for _,r,m,_,_ in SPR]+[r[m] for r,m in BAN]*1+[r[m] for r,m in ICON]*2+[DIAL[0][DIAL[1]]]*3+[r[m] for r,m in PART]*2
    pix+=[np.tile(np.array(c,float),(600,1)) for c in flat.values()]
    intro=[]
    if not forest:                # auto in primo piano per l'intro: frontale, leggera, 45 gradi, profilo
        for n,wmax in ((25,180),(26,200),(28,220),(20,240)):
            rgb,a=cut(inner(CAR,BCAR[n],5).copy(),228,25); a=ndimage.binary_erosion(no_shadow(rgb,a)); intro.append(fit(rgb,a,wmax,100))
        pix+=[r[m] for r,m in intro]
    allp=np.concatenate(pix); allp=allp[rng.permutation(len(allp))]
    pal=quant(allp,239)
    arr('u8','TEXD',np.stack([index(t,pal) for t in TEX]),False); arr('u8','PANOD',index(PANO,pal),False)
    arr('u16','PALETTE',[0]+[c15(c) for c in pal])
    sh=index((pal*np.array([.66,.64,.70]))[None],pal)[0]               # colore in ombra di ogni colore
    arr('u8','SHADE',[0]+[int(v) for v in sh]+list(range(240,256)),False)
    arr('u8','COL',[index(np.array([[flat[k]]],float),pal)[0,0] for k in COLS],False)
    def img(name,r,m,ww=0,wh=0):
        ix=np.where(m,index(r,pal),0); arr('u8','D_'+name,ix,False)
        return '{D_%s_%s,%d,%d,%d,%d}'%(name,tag,m.shape[1],m.shape[0],round(ww*256),round(wh*256))
    def table(name,items): out.append('const Img %s_%s[%d]={%s};'%(name,tag,len(items),','.join(items)))
    table('SPR',[img('s_'+n,r,m,ww,wh) for n,r,m,ww,wh in SPR])
    for i,(n,*_) in enumerate(SPR): hdr.append('#define %s%s %d'%(pref,n,i))
    table('BAN',[img('ban%d'%i,r,m) for i,(r,m) in enumerate(BAN)])
    table('ICON',[img('ic%d'%i,r,m) for i,(r,m) in enumerate(ICON)])
    table('DIALS',[img('dial',*DIAL)])
    table('PART',[img('pt%d'%i,r,m) for i,(r,m) in enumerate(PART)])
    if not forest:
        out.append('const Img INCAR[%d]={%s};'%(len(intro),','.join(img('in%d'%i,r,m) for i,(r,m) in enumerate(intro)))); hdr.append('extern const Img INCAR[];')
    ix,xy=mm; arr('u8','MINI',ix,False); arr('u8','MINIXY',np.array(xy).ravel(),False)
    T=tag
    out.append('const Gfx GFX_%s={TEXD_%s,PANOD_%s,SHADE_%s,COL_%s,PALETTE_%s,SPR_%s,BAN_%s,ICON_%s,DIALS_%s,PART_%s,MINI_%s,MINIXY_%s,OBJSTART_%s,OBJS_%s,%d,%d};'
      %((T,)+(T,)*12+(T,T,len(TEX),forest)))

def main():
    out=['#include "race.h"','#include "art.h"','#include "stage.h"']
    hdr=['#ifndef ART_H','#define ART_H','typedef struct { int h,space; const unsigned char*data; const unsigned short*off; const unsigned char*w; } Font;',
         'typedef struct { const unsigned char*p; unsigned short w,h; short ww,wh; } Img;']
    def arr(t,name,d,ex=True): arr_(out,hdr,t,name,d,ex)
    flat={'WHITE':(246,244,236),'SAND_A':(226,184,116),'SAND_B':(206,160,98),'SAND_C':(240,204,140),'GRASS_A':(128,156,62),'GRASS_B':(100,132,52),
      'RED_A':(188,104,66),'RED_B':(160,82,54),'DIRT_A':(204,148,88),'DIRT_B':(186,132,78),'WET_A':(70,140,196),'WET_B':(96,170,214),
      'DARK_A':(146,104,70),'DARK_B':(130,92,62),'BERM':(232,196,136),'BERM_D':(150,104,66),'CURB_R':(206,44,40),'CURB_W':(240,238,232),
      'ROCK':(176,88,54),'ROCK_L':(214,124,78),'SHADOW':(96,66,44),'INK':(34,24,22),'SKYTOP':tuple(PANO[0].mean(0)),'CHECK':(30,26,28),
      'ASPH_A':(112,112,116),'ASPH_B':(98,98,104),'MUD_A':(92,66,46),'MUD_B':(76,54,40),'PLANK':(150,104,62),
      'RIVER_A':(44,104,128),'RIVER_B':(64,132,150),'STONE':(116,112,104)}
    stage(out,hdr,'DESERT','SP_',flat,TEX,PANO,SPR,minimap(),0)
    exec(open('tools/art_forest.py').read(),globals())
    ffl=dict(flat)
    g1=grass.reshape(-1,3).mean(0); n1=needles.reshape(-1,3).mean(0)
    ffl.update({'SAND_A':tuple(g1*.9),'SAND_B':tuple(g1*.78),'SAND_C':tuple(g1*1.1),'GRASS_A':tuple(g1*.95),'GRASS_B':tuple(g1*.8),
      'DIRT_A':tuple(FTEX[0].reshape(-1,3).mean(0)),'DIRT_B':tuple(FTEX[0].reshape(-1,3).mean(0)*.9),
      'DARK_A':tuple(FTEX[1].reshape(-1,3).mean(0)),'DARK_B':tuple(n1),'BERM':(128,130,70),'BERM_D':tuple(n1),
      'SHADOW':(34,30,22),'ROCK':(100,100,94),'ROCK_L':(140,138,128),'SKYTOP':tuple(FPANO[0].mean(0))})
    stage(out,hdr,'FOREST','SF_',ffl,FTEX,FPANO,FSPR,fminimap(),1)
    exec(open('tools/art_mountain.py').read(),globals())
    mfl=dict(flat); gr=mgrav.reshape(-1,3).mean(0)
    mfl.update({'SAND_A':(226,233,242),'SAND_B':(204,215,230),'SAND_C':(240,245,252),'GRASS_A':(118,140,96),'GRASS_B':(96,118,82),
      'RED_A':(250,206,74),'DIRT_A':(146,146,152),'DIRT_B':(128,128,134),'DARK_A':(58,58,64),'DARK_B':(34,32,38),
      'BERM':tuple(gr*1.06),'BERM_D':tuple(gr*.82),'CURB_R':(204,42,40),'SHADOW':(46,48,58),'ROCK':tuple(mrock.reshape(-1,3).mean(0)*.86),'ROCK_L':tuple(mrock.reshape(-1,3).mean(0)*1.06),
      'ASPH_A':tuple(MTEX[0][:,8:28].reshape(-1,3).mean(0)),'ASPH_B':tuple(MTEX[0][:,8:28].reshape(-1,3).mean(0)*.55),
      'MUD_A':(132,92,56),'MUD_B':(96,66,42),'PLANK':(196,204,214),'RIVER_A':(84,96,116),'RIVER_B':(104,118,138),'STONE':(152,150,146),
      'SKYTOP':tuple(MPANO[0].mean(0))})
    stage(out,hdr,'MOUNTAIN','SM_',mfl,MTEX,MPANO,MSPR,mminimap(),2)
    exec(open('tools/art_lake.py').read(),globals())
    lfl=dict(flat); gm=lgrass.reshape(-1,3).mean(0); wm=lwater.reshape(-1,3).mean(0); sm=lsand.reshape(-1,3).mean(0)
    am=LTEX[0][:,8:28].reshape(-1,3).mean(0); pm=lplank.reshape(-1,3).mean(0)
    lfl.update({'SAND_A':tuple(gm),'SAND_B':tuple(gm*.86),'SAND_C':tuple(sm),'GRASS_A':tuple(gm*1.05),'GRASS_B':tuple(gm*.8),
      'DIRT_A':tuple(sm*.86),'DIRT_B':tuple(sm*.76),'BERM':tuple(sm*.92),'BERM_D':tuple(sm*.72),'CURB_R':(204,42,40),
      'SHADOW':(36,50,44),'ASPH_A':tuple(am),'ASPH_B':tuple(am*.9),'PLANK':tuple(pm*1.05),'MUD_A':tuple(pm*.7),'MUD_B':tuple(pm*.5),
      'RIVER_A':tuple(wm),'RIVER_B':tuple(wm*.88),'WET_A':tuple(wm*1.1),'WET_B':(150,200,232),'ROCK':(128,96,62),'ROCK_L':(160,124,82),
      'STONE':tuple(lstone.reshape(-1,3).mean(0)),'SKYTOP':tuple(LPANO[0].mean(0))})
    stage(out,hdr,'LAKESIDE','SL_',lfl,LTEX,LPANO,LSPR,lminimap(),3)
    # auto
    cars=[]
    for m,(pl,sc) in enumerate(((PLAYER,SCALE),(PLAYER2,.465),(PLAYER3,.47),(PLAYER4,.485))):
        big=[canvas(n,128,64,sc,f,m) for n,f in pl]
        if m==3: big[11]=fiammata(*big[11])
        vw=VIEWS4 if m==3 else VIEWS
        ob=[canvas(n,128,64,sc,f,m) for n,f in vw]
        osm=[canvas(n,64,32,sc/2,f,m) for n,f in vw]
        keep=([(250,208,70),(214,135,40)],[(208,45,42),(34,122,72),(225,150,45)],[(36,140,84),(22,90,62),(214,48,42),(156,34,38),(226,186,72),(160,124,48)],
              [(238,206,70),(176,136,48),(200,44,40),(232,234,236),(24,40,92),(40,84,166)])[m]
        cars.append((big,ob,osm,model_palette(big+ob+TURN[m][::4],keep)))
    # pose intermedie dagli sprite di sterzo: per ogni auto mezza e larga a destra, poi a sinistra
    # (48+4*modello). I due numeri sono la colonna dove la coda lascia il posto alla fiancata, a destra e a sinistra.
    plf=[(f,a,c[3]) for c in cars for f,a in c[0]]
    for c,(xr,xl) in zip(cars,((71,50),(75,53),(71,56),(88,40))):
        b=c[0]
        plf+=[(f,a,c[3]) for f,a in (warp(b[1],xr,1,.5),warp(b[1],xr,1,1.4),warp(b[4],xl,-1,.5),warp(b[4],xl,-1,1.4))]
    arr('u8','CARFOOT',np.stack([footprint(a) for f,a,p in plf]))
    arr('u8','RIVFOOT',np.stack([footprint(a) for c in cars for f,a in c[1]]))      # lo stesso per gli avversari
    arr('u8','CARPL',np.stack([to4(f,a,p,2,64,64) for f,a,p in plf]))
    arr('u8','CARBIG',np.stack([to4(f,a,c[3],2,64,64) for c in cars for f,a in c[1]]))
    arr('u8','CARSMALL',np.stack([to4(f,a,c[3],1,64,32) for c in cars for f,a in c[2]]))
    arr('u8','CARTURN',np.stack([to4(f,a,c[3],2,64,64) for m,c in enumerate(cars) for f,a in TURN[m]]))
    op=[]
    for p in variants(cars[0][3]): op+=[0]+[c15(c) for c in p]        # 0-5: colori della HF-4
    # particelle come sprite hardware 32x32: tavolozze 6 (polvere) e 7 (acqua)
    for base,(lo,hi) in enumerate(((0,4),(4,8))):
        pp=car_palette(PART[lo:hi]); op+=[0]+[c15(c) for c in pp]
        arr('u8','DUST' if base==0 else 'SPLASH',np.stack([to4(r,m,pp,1,32,32) for r,m in PART[lo:hi]]))
    for p in variants(cars[1][3]): op+=[0]+[c15(c) for c in p]        # 8-13: colori della GT-ST
    op+=[0]+[c15(c*np.array([.52,.40,.30])) for c in car_palette(PART[0:4])]   # 14: schizzi di fango
    op+=[0]+[c15(np.full(3,min(255,c.mean()*1.15))) for c in car_palette(PART[0:4])]   # 15: fumo sull'asfalto
    arr('u16','OBJPAL',op)
    arr('u16','CAR3PAL',[v for p in variants(cars[2][3]) for v in [0]+[c15(c) for c in p]])   # HF-S: va nella tavolozza 0 quando serve
    arr('u16','CAR4PAL',[0]+[c15(c) for c in cars[3][3]])                  # WR-C: un colore solo, tavolozza 8
    # schermata d'apertura
    import splash
    sp=splash.make()
    for k_,t_ in (('RPOS','u16'),('RCOL','u8'),('GPOS','u16'),('GCOL','u8'),('VPOS','u16'),('VCOL','u8')): arr(t_,'SPL_'+k_,sp[k_])
    arr('u16','SPL_N',[len(sp['RPOS']),len(sp['GPOS']),len(sp['VPOS'])])
    # font
    F=fonts()
    for name,(f,cap) in F.items():
        data=[];off=[];wid=[];H=cap+3
        for k in range(32,91):
            ch=chr(k)
            if ch in f:
                g=outlined(f[ch],cap); off.append(len(data)); wid.append(g.shape[1]); data+=g.ravel().tolist()
            else: off.append(0); wid.append(0)
        arr('u8','FD_'+name,data,False); arr('u16','FO_'+name,off,False); arr('u8','FW_'+name,wid,False)
        out.append('const Font F_%s={%d,%d,FD_%s,FO_%s,FW_%s};'%(name,H,cap//2 if cap>8 else 5,name,name,name))
        hdr.append('extern const Font F_%s;'%name)
    # schermate con tavolozza propria
    pv=[]; tpal=None
    for name,im in screens().items():
        pix=im.reshape(-1,3)
        if name=='TITLE': pix=np.concatenate([pix]+[im[4:134,36:204].reshape(-1,3)]*3)
        p=np.vstack([quant(pix,236),[YELLOW,INK,(255,255,255)]])      # colori esatti per le scritte
        if name=='BG': p=tpal                       # stessa tavolozza del titolo
        ii=index(im,p); arr('u8','SCR_'+name,ii)
        if name!='BG': arr('u16','PAL_'+name,[0]+[c15(c) for c in p])
        if name=='TITLE':
            tpal=p; lr_,la_=title_logo()
            li=np.where(la_,index(lr_,p).reshape(la_.shape),0)
            arr('u8','LOGOIMG',li); hdr+=['#define LOGOW %d'%li.shape[1],'#define LOGOH %d'%li.shape[0]]
        pv.append(np.vstack([[0,0,0],p])[ii])
    fm=fbackdrop()*.78
    lr,la=logo(86); paste(fm,lr,la,178-la.shape[1]//2,1,INK)
    yy,xx=np.mgrid[0:160,0:240]; q=np.hypot((xx-178)/58,(yy-128)/13)
    fm[q<1]=(34,40,26); fm[(q<1)&(q>.86)]=(255,190,40)
    p=np.vstack([quant(fm.reshape(-1,3),236),[YELLOW,INK,(255,255,255)]]); ii=index(fm,p)
    arr('u8','SCR_MENUF',ii); arr('u16','PAL_MENUF',[0]+[c15(c) for c in p]); pv.append(np.vstack([[0,0,0],p])[ii])
    fm=mbackdrop()*.8
    lr,la=logo(86); paste(fm,lr,la,178-la.shape[1]//2,1,INK)
    yy,xx=np.mgrid[0:160,0:240]; q=np.hypot((xx-178)/58,(yy-128)/13)
    fm[q<1]=(58,62,74); fm[(q<1)&(q>.86)]=(255,190,40)
    p=np.vstack([quant(fm.reshape(-1,3),236),[YELLOW,INK,(255,255,255)]]); ii=index(fm,p)
    arr('u8','SCR_MENUM',ii); arr('u16','PAL_MENUM',[0]+[c15(c) for c in p]); pv.append(np.vstack([[0,0,0],p])[ii])
    fm=lbackdrop()*.82
    lr,la=logo(86); paste(fm,lr,la,178-la.shape[1]//2,1,INK)
    yy,xx=np.mgrid[0:160,0:240]; q=np.hypot((xx-178)/58,(yy-128)/13)
    fm[q<1]=(30,52,66); fm[(q<1)&(q>.86)]=(255,190,40)
    for nm,im_ in (('MENUL',fm),('UNLOCK',unlock_screen()),('PASS',pass_screen())):
        p=np.vstack([quant(im_.reshape(-1,3),236),[YELLOW,INK,(255,255,255)]]); ii=index(im_,p)
        arr('u8','SCR_'+nm,ii); arr('u16','PAL_'+nm,[0]+[c15(c) for c in p]); pv.append(np.vstack([[0,0,0],p])[ii])
    arr('u16','UIPAL',[c15(c) for c in UI])
    for k,v in {'WHITE':241,'GOLD':244,'CYAN':247,'PINK':250}.items(): hdr.append('#define ST_%s %d'%(k,v))
    hdr+=['#define UI_OUT 240','#define UI_PANEL 253','#define UI_PANEL2 254','#define UI_RED 255','#endif']
    open('src/art.c','w').write('\n'.join(out)+'\n'); open('src/art.h','w').write('\n'.join(hdr)+'\n')
    # anteprima di controllo
    W=Image.new('RGB',(960,2400),(90,0,90)); x=y=0; rowh=0
    def put(r,m):
        nonlocal x,y,rowh
        h,w=m.shape
        if x+w>960: x=0; y+=rowh+3; rowh=0
        W.paste(Image.fromarray(r.astype(np.uint8)),(x,y),Image.fromarray((m*255).astype(np.uint8))); x+=w+3; rowh=max(rowh,h)
    for _,r,m,_,_ in SPR+FSPR+MSPR+LSPR: put(r,m)
    for r,m in BAN+ICON+[DIAL]+PART+big+ob: put(r,m)
    for t in TEX+FTEX+MTEX+LTEX: put(t,np.ones((64,64),bool))
    put(PANO,np.ones(PANO.shape[:2],bool)); put(FPANO,np.ones(FPANO.shape[:2],bool))
    for p in pv: put(p,np.ones((160,240),bool))
    W.crop((0,0,960,y+rowh+2)).save('build/art_preview.png')
if __name__=='__main__': main()
