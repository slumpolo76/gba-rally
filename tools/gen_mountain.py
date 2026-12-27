"""Circuito Mountain: mezzeria ricalcata dalla mappa dell'utente (assets_in/mount_map.jpg)."""
import math, numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stagegen import emit,fuori
N=432; SEG=4.0
# zone: 0 partenza, 1 costone, 2 primo tunnel, 3 curve alte, 4 viadotto, 5 tornanti, 6 discesa, 7 galleria paravalanghe
P=[(315,1040,0),(315,950,0),(318,870,0),(335,810,1),(360,750,1),(365,700,1),(340,650,1),(300,595,1),(285,545,1),
(300,500,1),(345,465,1),(420,452,1),(500,455,1),(580,440,1),(640,400,1),(695,362,2),(745,320,2),(820,290,2),(900,295,2),
(990,345,2),(1060,400,4),(1110,435,4),(1190,455,3),(1270,450,3),(1340,430,3),(1400,420,3),(1470,450,3),(1505,500,3),
(1495,555,3),(1450,610,3),(1395,652,4),(1300,708,4),(1188,775,4),(1110,830,5),(1052,880,5),(1038,935,5),(1070,972,5),
(1140,985,5),(1250,965,5),(1360,955,5),(1450,970,5),(1515,1012,5),(1525,1065,5),(1490,1108,5),(1420,1125,5),(1320,1118,5),
(1220,1105,5),(1140,1128,5),(1118,1180,5),(1148,1222,5),(1198,1262,5),(1220,1312,5),(1185,1358,5),(1110,1375,5),
(1030,1355,7),(950,1305,7),(870,1255,6),(780,1215,6),(680,1200,6),(580,1215,6),(470,1210,6),(390,1180,6),(338,1128,0),(318,1090,0)]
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
cp1=seg_of(1400,425); cp2=seg_of(850,1245)
X=(X-cx)*K; Z=(Z-cz)*K
H=[round(math.atan2(X[(i+1)%N]-X[i],Z[(i+1)%N]-Z[i])*512/math.pi)&1023 for i in range(N)]
def first(z): return ZONE.index(z)
def last(z): return N-1-ZONE[::-1].index(z)
t0,t1=first(2),last(2)                  # primo tunnel
g0,g1=first(7),last(7)                  # galleria paravalanghe
# salita fino al tunnel, quota costante fino al viadotto, discesa fino al rientro
up0,top0,top1,dn1=20,t0-4,first(5),g0-6
def smooth(a): a=min(max(a,0),1); return a*a*(3-2*a)
def height(i):
    if i<top0: return 14*smooth((i-up0)/(top0-up0))
    if i<top1: return 14.0
    return 14*(1-smooth((i-top1)/(dn1-top1)))
Y=[height(i) for i in range(N)]
surf=[2]*N
curv=[((H[(i+1)%N]-H[i]+512)&1023)-512 for i in range(N)]
# chiamate: (tratto, icona/testo, voce). Testi extra: 12 TUNNEL, 13 BRIDGE, 14 FLAT OUT
def before(x,y,m): return (seg_of(x,y)-m)%N
CALLS=[(before(335,810,9),1,13),            # Easy right!
       (t0-8,12,19),                        # Caution! Tunnel!
       (before(820,290,6),3,20),            # Medium right! Tightens!
       (t1+1,13,21),                        # Over bridge! Straight!
       (before(1052,880,11),4,22),          # Hairpin left! Maybe!
       (before(1515,1012,10),5,23),         # Hard hairpin right!
       (before(1118,1180,9),4,22),
       (before(1220,1312,9),5,23),
       (g0-8,12,24),                        # Tunnel! Easy left!
       (before(390,1180,8),10,25),          # Hard right!
       (before(318,1090,3),14,26)]          # Flat out!
CALLS.sort()
np.savez('build/mountain.npz',X=X,Z=Z,H=H,ZONE=ZONE,surf=surf,curv=curv,Y=Y)
if __name__=='__main__':
    print('K',round(K,3),'curva massima',max(map(abs,curv)),'zone',[first(z) for z in range(8)],'cp',cp1,cp2,'tunnel',t0,t1,'galleria',g0,g1)
    print('chiamate',CALLS)

rng=np.random.default_rng(11); HW=5.0; OBJ=[]
def put(i,name,d,up=0): OBJ.append((i%N,name,d,up))
put(0,'GANTRY',0); put(cp1,'CHECK',0); put(cp2,'CHECK',0)
SIDES=(-1,1)
def tunnel(i): return t0-2<=i<=t1+1 or g0-1<=i<=g1+1
for i in range(N):
    z=ZONE[i]; near=min(abs(i-c) for c in [0,N,cp1,cp2])
    cu=sum(curv[(i+k)%N] for k in range(-3,4))/7
    r=rng.integers(0,1000,12)
    if tunnel(i) or z==4: continue
    if z==0:
        for side in SIDES:
            if i%6==2: put(i,'STAND' if side<0 else 'FANS',side*(HW+(7.5 if side<0 else 4.4)))
            elif i%6==5: put(i,['PINE','PINES','SPINE'][r[side+2]%3],side*(HW+7+r[side+3]/250))
            if i%11==6: put(i,['BILLA','BILLB'][(i//11+(side>0))%2],side*(HW+2.2))
        if i%20==9: put(i,'MEDIC',-(HW+7.5))
        if i%20==3: put(i,'MARSHAL',HW+2.0)
        if i%24==15: put(i,'PHOTO',HW+3.0)
        if i%30==21: put(i,'TOWER',HW+7)
    elif z==1:                      # costone: parete a sinistra, strapiombo a destra
        if i%9==4: put(i,['DEAD','SPINE','SCRUB','BOULDER'][r[0]%4],-(HW+2.6))
        if i%31==12: put(i,'FALLS',HW+1.2)
        if i%14==7: put(i,['BILLA','BILLB'][(i//14)%2],-(HW+2.2))
    else:
        outside=-1 if cu>0 else 1
        sharp=abs(cu)>9
        if z==5 and sharp:
            if i%3==0: put(i,'TYRES',outside*(HW+2.8))
            if i%8==4: put(i,'FANS',outside*(HW+6.4))
        for side in SIDES:
            if z==3 and side>0: continue            # a destra c'e' lo strapiombo
            if sharp and side==outside: continue
            if (i+(side>0)*3)%6==1: put(i,['PINE','SPINE','PINES','CRAG','BOULDER'][r[side+1]%5],side*(HW+5.5+r[side+3]/220))
            if (i+(side>0))%9==2: put(i,['SCRUB','SCRUB','DEAD'][r[side+5]%3],side*(HW+2.4))
        if z==6 and i%13==5: put(i,['BILLA','BILLB'][(i//13)%2],(-1 if r[0]<500 else 1)*(HW+2.2))
        if z==6 and i%17==8: put(i,'FANS',(-1 if r[1]<500 else 1)*(HW+4.4))
    if abs(cu)>11 and i%3==0 and near>3:
        put(i,('CHEVR' if cu>0 else 'CHEVL'),(-1 if cu>0 else 1)*(HW+1.9))
for seg,ic,v in CALLS:
    if ic in (1,3): put(seg+5,'ARROWR',HW+1.6)
    if ic in (4,5): put(seg+2,'D100',HW+1.5); put(seg+6,'D50',HW+1.5)
put(t0-12,'NARROW',HW+1.4); put(t0-12,'NARROW',-(HW+1.4))
# abeti con i rami fino a terra: fuori dalla portata dell'auto
fuori(OBJ,least={'PINES':HW+7.5,'PINE':HW+5.7})
RAD={'TYRES':2.1,'STAND':4.0,'FANS':3.2,'TOWER':1.5,'PINE':.7,'SPINE':1.6,'PINES':2.0,'DEAD':.5,'BOULDER':2.4,'CRAG':3.0,
 'CHEVL':.9,'CHEVR':.9,'ARROWL':.5,'ARROWR':.5,'D100':.4,'D50':.4,'FALLS':.5,'NARROW':.5,'BILLA':1.4,'BILLB':1.4,
 'MEDIC':2.6,'MARSHAL':.6,'PHOTO':1.4}
emit('mountain','SM_',OBJ,RAD,HW,dict(X=X,Z=Z,Y=Y,H=H,ZONE=ZONE,surf=surf),CALLS,
     dict(post=5.6,jump=600,cp1=cp1,cp2=cp2,tstart=45*60,tcheck=34*30,ease=3600))
