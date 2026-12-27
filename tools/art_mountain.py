# eseguito dentro art.py: scenario, terreni e cielo dello stage Mountain dalle tavole dell'utente
MOBJ=load('mount_obj.jpg'); MTT=load('mount_tex.jpg'); MBOX=boxes('assets_in/mount_obj.jpg')
def mpanel(n): return MBOX[n-1 if n<=6 else n+1 if n<=12 else n+2]
def mcut(n,holes=0,thr=232,top=62,bot=100,flip=False):
    x0,y0,x1,y1=mpanel(n); im=MOBJ[y0+top:y1-bot,x0+7:x1-7].copy()
    if flip: im=im[:,::-1]
    return cut(np.pad(im,((3,3),(3,3),(0,0)),constant_values=255),thr,30,holes)
MSPR=[]
def madd(name,rgb,a,w,h,ww):
    r,m=fit(rgb,a,w,h); MSPR.append((name,r,m,ww,ww*m.shape[0]/m.shape[1]))
def mopen(rgba,x0,x1,y0):
    rgb,a=rgba; rgb,a=trim(rgb,a); h,w=a.shape; a=a.copy(); a[int(h*y0):,int(w*x0):int(w*x1)]=False
    return trim(rgb,a)
madd('GANTRY',*mopen(mcut(1,2500),.17,.83,.36),168,112,17)
madd('CHECK',*mopen(mcut(2,200),.17,.83,.30),168,112,17)
madd('PINE',*mcut(13,300),56,104,5.4); madd('SPINE',*mcut(14,300),48,88,4.6)
madd('PINES',*mcut(15,200),88,96,9); madd('DEAD',*mcut(16,120),56,80,4.6)
madd('SCRUB',*mcut(17),64,32,3.8); madd('BOULDER',*mcut(9),72,48,5.6)
madd('CRAG',*mcut(12),80,56,7); madd('STAND',*mcut(22,120),96,80,8)
madd('TOWER',*mcut(23,900,bot=110),48,88,4); madd('TYRES',*mcut(24,bot=110),56,32,4.2)
madd('BILLA',*mcut(25,bot=110),56,40,3.8); madd('BILLB',*mcut(26,bot=110),56,40,3.8)
madd('ARROWR',*mcut(27,bot=110),32,48,1.7); madd('ARROWL',*mcut(28,bot=110),32,48,1.7)
madd('CHEVR',*mcut(29,bot=110),48,44,2.8); madd('CHEVL',*mcut(30,bot=110),48,44,2.8)
madd('D100',*mcut(31,bot=110),32,32,1.6); madd('D50',*mcut(32,bot=110),32,32,1.6)
madd('FALLS',*mcut(33,bot=110),32,44,1.8); madd('NARROW',*mcut(34,bot=110),32,44,1.8)
madd('FANS',*mcut(35),96,64,6.4); madd('MARSHAL',*mcut(36,60),32,48,2.2)
madd('PHOTO',*mcut(37,60),48,40,3.2); madd('MEDIC',*mcut(38),72,56,5.5)

def mtile(x0,y0,x1,y1):
    t=MTT[y0+3:y1-3,x0+3:x1-3]
    return np.array(Image.fromarray(t.astype(np.uint8)).resize((64,64),Image.LANCZOS)).astype(float)
masph=mtile(50,1580,235,1720); mrock=mtile(465,1580,650,1720); msnow=mtile(879,1580,1063,1720)
mwall=mtile(465,1778,649,1918); mgrav=mtile(879,1777,1063,1918); mgrass=mtile(1293,1581,1477,1720)
def mroad(t,k,line=(214,214,208),mid=(214,214,206)):
    t=np.clip(t*k,0,255).copy()
    t[:,2:5]=line; t[:,59:62]=line; t[4:34,31:33]=mid
    return t
def mrockwall():
    t=np.clip((mrock-mrock.mean())*1.35+mrock.mean()*.92,0,255); t[:5]=(232,238,246); t[5:8]=t[5:8]*.5+np.array((232,238,246))*.5; t[-8:]*=.8
    return np.clip(t,0,255)
# 0 asfalto, 1 asfalto in galleria, 2 viadotto, 3 parete di roccia, 4 parete della galleria, 5 ghiaia
MTEX=[mroad(masph,1.0),mroad(masph,.55,(150,150,146),(150,150,140)),mroad(masph,1.22,mid=(232,186,50)),
      mrockwall(),np.clip(mwall*.62,0,255),mgrav]
def mpano():
    im=MTT[543:741,52:848].copy()
    a=np.array(Image.fromarray(im.astype(np.uint8)).resize((256,56),Image.LANCZOS)).astype(float)[4:]
    return np.concatenate([a,a[:,::-1],a,a[:,::-1]],1)
MPANO=mpano()
def mminimap():
    return minimap(np.load('build/mountain.npz'))
def mbackdrop(hz=86):
    top=np.array(Image.fromarray(MPANO[:,:120].astype(np.uint8)).resize((240,hz),Image.LANCZOS)).astype(float)
    out=np.zeros((160,240,3)); out[:hz]=top
    for y in range(hz,160):
        z=240.0/(y-hz+4)
        for x in range(240):
            u=(x-120)*z/120; tx=int((u/2.4+.5)*64); ty=int(z*26)&63
            if abs(u)<1.25: c=MTEX[0][ty,tx&63]
            elif abs(u)<1.4: c=mgrav[ty,x&63]
            else: c=msnow[ty,int(u*30)&63]
            out[y,x]=np.clip(c,0,255)
    return out
