# eseguito dentro art.py: scenario, terreni e cielo dello stage Lakeside dalle tavole dell'utente
LOBJ=load('lake_obj.jpg'); LTT=load('lake_tex.jpg')
def lcut(x0,y0,x1,y1,holes=0,thr=232,blob=30):
    """coordinate sulla tavola a 1660 pixel di larghezza"""
    k=LOBJ.shape[1]/1660
    im=LOBJ[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].copy()
    im[:4]=255; im[-4:]=255; im[:,:4]=255; im[:,-4:]=255
    return cut(np.pad(im,((3,3),(3,3),(0,0)),constant_values=255),thr,blob,holes)
LSPR=[]
def ladd(name,rgba,w,h,ww):
    r,m=fit(*rgba,w,h); LSPR.append((name,r,m,ww,ww*m.shape[0]/m.shape[1]))
def lopen(rgba,x0,x1,y0):
    rgb,a=trim(*rgba); h,w=a.shape; a=a.copy(); a[int(h*y0):,int(w*x0):int(w*x1)]=False
    return trim(rgb,a)
ladd('GANTRY',lopen(lcut(44,243,424,630,2500),.17,.83,.36),168,112,17)
ladd('CHECK',lopen(lcut(440,243,822,630,300),.17,.83,.40),168,112,17)
ladd('BOATHOUSE',lcut(44,790,356,1038,600),112,88,11)
ladd('CHALET',lcut(370,790,643,1038,600),112,96,11)
ladd('PAVILION',lcut(656,830,888,1038,200),80,72,7)
ladd('TOWER',lcut(900,790,1104,1038,200),56,88,5)
ladd('DOCK',lcut(1118,860,1364,1038,900),96,56,9)
ladd('GAZEBO',lcut(1378,860,1614,1038,300),80,72,7)
ladd('WILLOW',lcut(44,1185,292,1448,300),88,96,9)
ladd('PINE',lcut(308,1185,556,1448,300),80,104,8)
ladd('SHRUB',lcut(572,1260,822,1448),72,48,5)
ladd('BIRCH',lcut(838,1185,1086,1448,60),72,104,7.4)
ladd('REEDS',lcut(1102,1230,1352,1448),64,56,5)
ladd('LOG',lcut(1366,1260,1614,1448),72,40,5)
ladd('CAUTION',lcut(80,1600,220,1752,60),32,44,1.8)
ladd('CHEVR',lcut(286,1630,412,1752,60),48,48,3)
ladd('CHEVL',lcut(420,1630,546,1752,60),48,48,3)
ladd('D100',lcut(598,1625,697,1752,60),32,40,1.6)
ladd('D50',lcut(700,1625,800,1752,60),32,40,1.6)
ladd('BILL',lcut(856,1610,1040,1752,60),64,48,4.4)
ladd('BARRIER',lcut(1096,1610,1340,1752,40,228),72,48,4.6)
ladd('FENCE',lcut(1372,1610,1600,1752,40,228),72,48,4.8)
ladd('STAND',lcut(60,1920,372,2108,120),112,72,9.5)
ladd('FANS',lcut(420,1935,674,2108,120),88,64,6)
ladd('MARSHAL',lcut(706,1975,864,2108,60),40,44,2.6)
ladd('CAMERA',lcut(928,1920,1090,2108,60),48,72,3.4)
ladd('BUOYS',lcut(1140,1928,1348,2108),56,48,4.2)
ladd('TYRES',lcut(1390,1960,1610,2108),64,40,4.4)

def ltile(x0,y0,x1,y1):
    t=LTT[y0+3:y1-3,x0+3:x1-3]
    return np.array(Image.fromarray(t.astype(np.uint8)).resize((64,64),Image.LANCZOS)).astype(float)
lasph=ltile(54,1496,236,1669); lwater=ltile(468,1496,650,1669); lsand=ltile(1078,1496,1260,1669)
lgrass=ltile(1296,1496,1478,1669); lplank=ltile(54,1724,236,1897); lstone=ltile(468,1724,650,1897)
def lroad(t,k):
    t=np.clip(t*k,0,255).copy(); t[:,2:5]=(214,214,208); t[:,59:62]=(214,214,208); t[4:34,31:33]=(214,214,206)
    return t
def lplanks():
    t=lplank.copy(); t[:,:4]*=.6; t[:,-4:]*=.6
    return t
# 0 asfalto, 1 tavole del ponte, 2 pozzanghera, 3 ghiaia e terra battuta, 4 pietra, 5 acqua
LTEX=[lroad(lasph,1.0),lplanks(),np.clip(lwater*.75+lasph*.3,0,255),ruts(lsand*.86,.8),lstone,lwater]
def lpano():
    im=LTT[519:726,55:844].copy()
    a=np.array(Image.fromarray(im.astype(np.uint8)).resize((256,56),Image.LANCZOS)).astype(float)[4:]
    return np.concatenate([a,a[:,::-1],a,a[:,::-1]],1)
LPANO=lpano()
def lminimap():
    return minimap(np.load('build/lakeside.npz'))
def lbackdrop(hz=86):
    top=np.array(Image.fromarray(LPANO[:,:120].astype(np.uint8)).resize((240,hz),Image.LANCZOS)).astype(float)
    out=np.zeros((160,240,3)); out[:hz]=top
    for y in range(hz,160):
        z=240.0/(y-hz+4)
        for x in range(240):
            u=(x-120)*z/120; tx=int((u/2.4+.5)*64); ty=int(z*26)&63
            if abs(u)<1.25: c=LTEX[0][ty,tx&63]
            elif abs(u)<1.4: c=lsand[ty,x&63]
            elif u>2.1: c=lwater[ty,int(u*24)&63]
            else: c=lgrass[ty,int(u*30)&63]
            out[y,x]=np.clip(c,0,255)
    return out
def pass_screen():
    """schermata della password WR-C: la scena dell'immagine 4:3 ritagliata a 3:2, col riquadro svuotato
    (le cifre, il cursore e i comandi li disegna il gioco, coi suoi caratteri)"""
    im=Image.open('assets_in/password.png').convert('RGB'); d=ImageDraw.Draw(im)
    bg=im.getpixel((200,480))
    d.rectangle((192,400,958,578),fill=bg)
    im=im.crop((0,24,1152,792)).resize((240,160),Image.LANCZOS); d=ImageDraw.Draw(im)
    for i in range(10):
        x=47+i*13+(8 if i>=3 else 0)+(8 if i>=6 else 0)
        d.rectangle((x,81,x+11,97),fill=(20,44,70),outline=(92,132,164))
    for x in (87,134): d.rectangle((x,88,x+3,89),fill=(232,236,240))
    return np.array(im).astype(float)
def unlock_screen():
    """Schermata del Konami Code: l'immagine e' 4:3, il GBA 3:2. Il riquadro si allarga
    ripetendo una colonna di sfondo per lato, senza deformare scritte e auto."""
    im=Image.open('assets_in/konami.png').convert('RGB'); W,H=im.size
    ext=(H*3//2-W)//2; x0,x1=60,W-48
    big=Image.new('RGB',(W+2*ext,H))
    big.paste(im.crop((0,0,x0,H)),(0,0))
    big.paste(im.crop((x0,0,x0+1,H)).resize((ext,H),Image.NEAREST),(x0,0))
    big.paste(im.crop((x0,0,x1,H)),(x0+ext,0))
    big.paste(im.crop((x1,0,x1+1,H)).resize((ext,H),Image.NEAREST),(x1+ext,0))
    big.paste(im.crop((x1,0,W,H)),(x1+2*ext,0))
    return np.array(big.resize((240,160),Image.LANCZOS)).astype(float)
