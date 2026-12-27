"""Circuito Lakeside: mezzeria ricalcata dalla mappa dell'utente (assets_in/lake_map.jpg)."""
import math, numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stagegen import emit,fuori
N=432; SEG=4.0
# zone: 0 lungolago, 1 curva nord, 2 primo ponte di legno, 3 isolotto sterrato, 4 ponte di legno, 5 ponte di pietra,
#       6 uscita sterrata, 7 costa est, 8 esse sud, 9 waterfront turn
P=[(195,900,0),(195,780,0),(195,660,0),(200,560,1),(230,480,1),(290,420,1),(380,390,1),(520,385,1),(660,392,1),(745,420,1),
(800,465,1),(830,530,1),(842,585,2),(870,648,2),(885,700,3),(920,738,3),(962,757,4),(1040,792,4),(1082,810,5),(1180,850,5),
(1242,886,6),(1300,935,6),(1350,985,7),(1420,1040,7),(1500,1100,7),(1540,1180,7),(1545,1280,7),(1505,1380,7),(1430,1470,7),
(1320,1505,7),(1200,1500,8),(1100,1450,8),(1000,1362,8),(900,1302,8),(800,1310,8),(720,1380,8),(640,1440,8),(540,1475,9),
(420,1478,9),(320,1470,9),(240,1430,9),(198,1350,9),(190,1240,0),(195,1080,0)]
pts=np.array([(x,-y) for x,y,z in P],float); zn=[z for _,_,z in P]; n=len(P)
dense=[]; dz=[]
for i in range(n):
    p0,p1,p2,p3=(pts[(i+k-1)%n] for k in range(4))
    for t in np.linspace(0,1,60,endpoint=False):
        dense.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)); dz.append(zn[i])
dense=np.array(dense+[dense[0]]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(dense,axis=0),axis=1))])
s=np.arange(N)*L[-1]/N
K=N*SEG/L[-1]
X=np.interp(s,L,dense[:,0]); Z=np.interp(s,L,dense[:,1])
ZONE=[dz[min(np.searchsorted(L,v),len(dz)-1)] for v in s]
cx,cz=(X.max()+X.min())/2,(Z.max()+Z.min())/2
X0,Z0=X.copy(),Z.copy()
def seg_of(x,y): return int(np.argmin((X0-x)**2+(Z0+y)**2))
cp1=seg_of(775,440); cp2=seg_of(690,1400)
X=(X-cx)*K; Z=(Z-cz)*K
H=[round(math.atan2(X[(i+1)%N]-X[i],Z[(i+1)%N]-Z[i])*512/math.pi)&1023 for i in range(N)]
def first(z): return ZONE.index(z)
def last(z): return N-1-ZONE[::-1].index(z)
JUMP=(first(5)+last(5))//2                      # la schiena d'asino del ponte di pietra
def hump(i,c,w,h): d=(i-c)/w; return h*math.cos(d*math.pi/2)**2 if abs(d)<1 else 0
Y=[hump(i,(first(2)+last(2))//2,10,1.6)+hump(i,JUMP,14,3.0)+hump(i,seg_of(1500,1100),22,2.6)+hump(i,seg_of(900,1302),26,3.0)
   +hump(i,seg_of(230,480),20,1.5) for i in range(N)]
surf=[4 if z in (2,4) else 0 if z in (3,6) else 2 for z in ZONE]
for x,y,m in ((1545,1270,3),(1150,1475,3),(760,1345,2),(270,1450,2)):       # pozzanghere vicino alla battigia
    c=seg_of(x,y)
    for i in range(c,c+m): surf[i%N]=1
curv=[((H[(i+1)%N]-H[i]+512)&1023)-512 for i in range(N)]
def before(x,y,m): return (seg_of(x,y)-m)%N
# chiamate: (tratto, icona/testo, voce)
CALLS=[(before(200,560,9),1,27),             # Easy right! Flat out!
       (before(842,585,11),2,28),            # Caution! Water! Medium left!
       (before(962,757,6),13,21),            # Over bridge! Straight!
       (before(1242,886,1),3,16),            # Long medium right!
       (before(420,1478,6),10,29)]           # Hard right! Maybe!
CALLS.sort()
np.savez('build/lakeside.npz',X=X,Z=Z,H=H,ZONE=ZONE,surf=surf,curv=curv,Y=Y)
if __name__=='__main__':
    print('K',round(K,3),'curva massima',max(map(abs,curv)),'zone',[first(z) for z in range(10)],'cp',cp1,cp2,'salto',JUMP,'chiamate',CALLS)

rng=np.random.default_rng(21); HW=5.0; OBJ=[]
def put(i,name,d,up=0): OBJ.append((i%N,name,d,up))
put(0,'GANTRY',0); put(cp1,'CHECK',0); put(cp2,'CHECK',0)
BRIDGE=(2,4,5)
def bridge(i): return any(ZONE[(i+k)%N] in BRIDGE for k in range(-1,2))
boat=seg_of(1420,1050)
for i in range(N):
    z=ZONE[i]; near=min(abs(i-c) for c in [0,N,cp1,cp2])
    cu=sum(curv[(i+k)%N] for k in range(-3,4))/7
    r=rng.integers(0,1000,12)
    if bridge(i):
        if i%9==4: put(i,'BUOYS',(1 if (i//9)&1 else -1)*(HW+13))
        continue
    if z==0:                                          # tribune sull'acqua, moli e barche
        if i%6==2: put(i,'STAND',-(HW+7.0)); put(i,'FANS' if i%12==2 else 'PAVILION',HW+5.4)
        if i%11==7: put(i,'DOCK',HW+15)
        if i%20==5: put(i,'GAZEBO',-(HW+4.5))
        if i%24==15: put(i,'MARSHAL',HW+2.0)
        if i%9==0 and near>2: put(i,'BARRIER',-(HW+2.2))
        continue
    if z==3:                                          # isolotto
        for side in (-1,1):
            if i%3==(side>0): put(i,['PINE','BIRCH','SHRUB','PINE'][r[side+1]%4],side*(HW+3.6+r[side+3]/600))
        continue
    # lato terra (sinistra)
    if i%6==1: put(i,['PINE','BIRCH','PINE','PINE'][r[0]%4],-(HW+6+r[1]/200))
    if i%9==4: put(i,['SHRUB','LOG','SHRUB','FENCE'][r[2]%4],-(HW+2.4))
    if z in (7,8) and i%4==0 and abs(cu)<8: put(i,'FENCE',-(HW+2.3))
    if i%23==9: put(i,['STAND','FANS','CHALET','STAND'][r[3]%4],-(HW+8.5))
    if i%31==17: put(i,'BILL',-(HW+2.6))
    if i%41==22: put(i,'CAMERA',-(HW+3.4))
    # lato lago (destra)
    if i%13==3: put(i,['WILLOW','REEDS','REEDS','WILLOW'][r[4]%4],HW+3.4+r[5]/700)
    if i%7==5: put(i,'REEDS',HW+4.6)
    if i%17==11: put(i,'BUOYS',HW+14+r[6]/100)
    if i%37==20: put(i,'DOCK',HW+11)
    if abs(cu)>8 and i%3==0 and near>3:
        put(i,('CHEVR' if cu>0 else 'CHEVL'),(-1 if cu>0 else 1)*(HW+1.9))
        if z==9 and cu>0: put(i+1,'TYRES',-(HW+2.9))
for k in (-2,0,2): put(boat+k*4,'BOATHOUSE' if k==0 else 'DOCK',HW+9.5 if k==0 else HW+12)
put(first(2)-9,'CAUTION',-(HW+1.3)); put(first(2)-5,'D100',-(HW+1.4)); put(first(2)-2,'D50',-(HW+1.4))
w=[c[0] for c in CALLS if c[2]==29][0]; put(w+3,'D100',-(HW+1.5)); put(w+7,'D50',-(HW+1.5))
put(seg_of(720,1385),'TOWER',-(HW+6))
# recinti larghi quanto il disegno; alberi fuori portata, tranne sull'isolotto (li' sono solidi: piu' in fuori c'e' l'acqua)
isola=[o for o in OBJ if ZONE[o[0]]==3]; OBJ=[o for o in OBJ if ZONE[o[0]]!=3]
fuori(OBJ,shift={'FENCE':1.2},least={'PINE':HW+6.7,'BIRCH':HW+6.2}); OBJ+=isola
RAD={'TYRES':2.2,'STAND':4.2,'FANS':3.0,'TOWER':2.0,'PINE':3.3,'BIRCH':2.8,'WILLOW':1.6,'SHRUB':1.8,'LOG':2.0,'FENCE':2.0,
 'CHEVL':.9,'CHEVR':.9,'D100':.4,'D50':.4,'CAUTION':.5,'BILL':1.6,'BARRIER':1.6,'PAVILION':3,'GAZEBO':3,'CHALET':5,
 'MARSHAL':.6,'CAMERA':1.4,'REEDS':1.2,'BOATHOUSE':5,'DOCK':3}
emit('lakeside','SL_',OBJ,RAD,HW,dict(X=X,Z=Z,Y=Y,H=H,ZONE=ZONE,surf=surf),CALLS,
     dict(post=5.6,jump=JUMP,cp1=cp1,cp2=cp2,tstart=45*60,tcheck=31*30,ease=1200))
