# eseguito dentro art.py: scenario, terreni e cielo dello stage Forest dalle tavole dell'utente
FOBJ=load('forest_obj.jpg'); FTT=load('forest_tex.jpg')
FOBJ[262:305,44:100]=255                                       # il numero "[01]" tocca il primo pino
def fcut(b,holes=0,thr=232,flip=False):
    x0,y0,x1,y1=b; im=FOBJ[y0:y1,x0:x1].copy()
    if flip: im=im[:,::-1]
    return cut(np.pad(im,((3,3),(3,3),(0,0)),constant_values=255),thr,14,holes)
FSPR=[]
def fadd(name,rgb,a,w,h,ww):
    r,m=fit(rgb,a,w,h); FSPR.append((name,r,m,ww,ww*m.shape[0]/m.shape[1]))
def opened(b,x0,x1,y0):
    """portale attraversabile: sotto la trave non resta niente fra i montanti"""
    rgb,a=fcut(b,250); h,w=a.shape; a=a.copy(); a[int(h*y0):,int(w*x0):int(w*x1)]=False
    return trim(rgb,a)
fadd('GANTRY',*opened((49,860,326,1062),.17,.83,.47),168,112,17)
fadd('CHECK',*opened((905,857,1171,1062),.19,.81,.45),168,112,17)
fadd('BGATE',*opened((353,853,610,1062),.19,.81,.27),128,104,14.5)
fadd('PINE',*fcut((47,273,219,609),300),56,104,5.4); fadd('PINEM',*fcut((233,337,376,609),300),48,88,4.8)
fadd('OAK',*fcut((390,344,590,609),300),72,88,7.4); fadd('BIRCH',*fcut((603,331,752,609),60),56,96,5.6)
fadd('TRUNK',*fcut((770,372,962,609),300),64,80,4.6); fadd('BUSH',*fcut((988,519,1170,609)),56,32,3.4)
fadd('TREELINE',*fcut((1192,374,1454,609)),96,96,13); fadd('LOGS',*fcut((1483,509,1680,609)),56,32,4)
fadd('CHALET',*fcut((47,1279,314,1504)),112,96,11); fadd('HOUSE',*fcut((580,1304,815,1504)),96,88,9.5)
fadd('BARN',*fcut((332,1349,561,1504)),96,72,9); fadd('STAND',*fcut((839,1340,1037,1502),120),96,80,8)
fadd('TENT',*fcut((1245,1330,1461,1502)),80,64,7); fadd('WALL',*fcut((1492,1309,1685,1397)),64,32,5)
fadd('RAIL',*fcut((1200,986,1416,1062),40,224),64,28,4.6); fadd('FENCE',*fcut((1492,1426,1685,1503),40,228),64,32,4.8)
fadd('CAUTION',*fcut((92,1739,212,1851),60),32,40,1.8); fadd('HAIR',*fcut((1217,1740,1362,1851),60),40,44,2.2)
fadd('CHEVR',*fcut((603,1744,810,1850),60),48,40,2.8); fadd('CHEVL',*fcut((603,1744,810,1850),60,flip=True),48,40,2.8)
fadd('PILE',*fcut((1451,1742,1657,1852)),64,40,3.8); fadd('FANS',*fcut((48,2078,422,2189),200),112,40,7.6)
fadd('MARSHAL',*fcut((515,2057,635,2189),60),32,40,2); fadd('PHOTO',*fcut((805,2079,918,2189),60),32,44,2.2)
fadd('TYRES',*fcut((990,2105,1245,2188)),64,32,4.8)
for n in ('ARROWL','ARROWR','BOARD0','BOARD1','BOARD2','BOARD3'):          # cartelli gialli e striscioni
    FSPR.append(next(s for s in SPR if s[0]==n))

def ftile(x0,y0,x1,y1,crop=1.0):
    t=FTT[y0+4:y1-4,x0+4:x1-4]; t=t[:,:int(t.shape[1]*crop)]
    return np.array(Image.fromarray(t.astype(np.uint8)).resize((64,64),Image.LANCZOS)).astype(float)
grass=ftile(258,1468,436,1646); needles=ftile(665,1468,842,1646); fdirt=ftile(1072,1468,1250,1646)
mud=ftile(1480,1468,1657,1646); asph=ftile(258,1722,436,1899,.72); planks=ftile(665,1722,842,1899)
river=ftile(1072,1722,1250,1899); stone=ftile(1480,1722,1657,1899)
def tarmac():
    t=np.clip(asph*.95,0,255).copy()
    t[:,2:5]=(214,214,206); t[:,59:62]=(214,214,206); t[4:34,31:33]=(222,222,212)
    return t
def fcrowd():
    f=next(s for s in FSPR if s[0]=='FANS'); r,m=f[1],f[2]; base=np.ones((64,64,3))*np.array((60,84,44))
    rr=np.array(Image.fromarray(r.astype(np.uint8)).resize((64,40),Image.BOX)).astype(float)
    mm=np.array(Image.fromarray((m*255).astype(np.uint8)).resize((64,40),Image.BOX))>100
    base[20:60][mm]=rr[mm]; return base
# 0 sterrato, 1 sterrato nel bosco, 2 fango, 3 asfalto, 4 tavole, 5 parete di pietra
FTEX=[ruts(fdirt*.92),ruts(fdirt*.7+needles*.3,.8),ruts(mud*.95,.75),tarmac(),planks,
      np.clip(np.concatenate([grass[:16]*1.05,stone[16:]*.9]),0,255)]
def fpano():
    im=FTT[263:439,890:1653].copy()
    im[:44,:80]=im[:44,80:160][:,::-1]                          # il numero del riquadro
    a=np.array(Image.fromarray(im.astype(np.uint8)).resize((256,56),Image.LANCZOS)).astype(float)[4:]
    return np.concatenate([a,a[:,::-1],a,a[:,::-1]],1)
FPANO=fpano()
def fminimap():
    return minimap(np.load('build/forest.npz'))
def fbackdrop(hz=86):
    top=np.array(Image.fromarray(FPANO[:,:120].astype(np.uint8)).resize((240,hz),Image.LANCZOS)).astype(float)
    out=np.zeros((160,240,3)); out[:hz]=top
    for y in range(hz,160):
        z=240.0/(y-hz+4)
        for x in range(240):
            u=(x-120)*z/120; tx=int((u/2.4+.5)*64); ty=int(z*26)&63
            if abs(u)<1.25: c=FTEX[0][ty,tx&63]
            elif abs(u)<1.4: c=needles[ty,x&63]
            else: c=grass[ty,int(u*30)&63]
            out[y,x]=np.clip(c,0,255)
    return out
