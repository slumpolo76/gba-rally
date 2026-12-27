"""Circuito Forest: linea di mezzeria ricalcata dalla mappa dell'utente (assets_in/forest_map.jpg)."""
import math, numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stagegen import emit,fuori
N=432; SEG=4.0
# (x, y sulla mappa, zona): 0 partenza, 1 curve veloci nel bosco, 2 villaggio, 3 ponte, 4 fango e tornante, 5 chicane
P=[(360,590,0),(450,520,0),(540,458,0),(640,436,1),(740,450,1),(830,500,1),(930,545,1),(1040,562,1),(1130,525,1),
(1220,462,1),(1310,418,1),(1400,406,1),(1480,440,1),(1520,510,1),(1505,575,1),(1442,620,2),(1380,662,2),(1352,722,2),
(1372,792,2),(1435,835,2),(1500,875,2),(1508,940,2),(1462,1000,2),(1390,1048,2),(1310,1090,3),(1215,1130,3),(1120,1185,3),
(1030,1238,3),(950,1266,3),(870,1255,3),(800,1212,4),(735,1182,4),(655,1182,4),(590,1215,4),(525,1270,4),(470,1345,4),
(405,1390,4),(325,1385,4),(258,1352,4),(216,1295,4),(208,1232,4),(245,1190,4),(330,1138,4),(420,1075,4),
(474,1005,5),(490,935,5),(455,872,5),(385,832,5),(300,805,5),(228,762,5),(196,700,5),(212,635,5),(275,600,5)]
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
cp1=seg_of(1370,718); cp2=seg_of(815,1218)
br0,br1=seg_of(1215,1130),seg_of(1035,1236)              # il tavolato
JUMP=seg_of(1185,485)
X=(X-cx)*K; Z=(Z-cz)*K
H=[round(math.atan2(X[(i+1)%N]-X[i],Z[(i+1)%N]-Z[i])*512/math.pi)&1023 for i in range(N)]
def first(z): return ZONE.index(z)
ch=first(5)
def height(i):
    h=0.0
    if i<first(1): h+=2.0*math.sin(math.pi*i/first(1))**2                       # leggera salita al via
    if first(1)<=i<JUMP-14: h+=2.4*math.sin(math.pi*(i-first(1))/(JUMP-14-first(1))*2)*math.sin(math.pi*(i-first(1))/(JUMP-14-first(1)))
    if br0-8<=i<br1+8: h+=1.0*math.sin(math.pi*(i-(br0-8))/(br1-br0+16))**2      # il ponte a schiena
    if i>=ch: h+=3.5*math.sin(math.pi*(i-ch)/(N-ch))**2                          # uscita in salita
    d=i-JUMP
    if -7<=d<=0: h+=1.6*math.sin((d+7)/7*math.pi/2)**2
    if 0<d<=3: h+=1.6*(1-d/3)**2
    return h
Y=[height(i) for i in range(N)]
# fondo: 0 sterrato, 2 asfalto, 3 fango, 4 legno
asph0=seg_of(1425,628); mud0=cp2
surf=[4 if br0<=i<=br1 else 2 if asph0<=i<mud0 else 3 if mud0<=i<first(5) else 0 for i in range(N)]
curv=[((H[(i+1)%N]-H[i]+512)&1023)-512 for i in range(N)]
sm=[sum(curv[(i+k)%N] for k in range(-2,3))/5 for i in range(N)]
runs=[]; i=0
while i<N:
    if abs(sm[i])>4:
        sg=1 if sm[i]>0 else -1; j=i; tot=0
        while j<N and sm[j]*sg>4: tot+=abs(curv[j]); j+=1
        deg=tot*360/1024
        if deg>28: runs.append((i,j,sg,round(deg),round(max(abs(c) for c in sm[i:j]))))
        i=j
    else: i+=1
# chiamate: (tratto in cui scattano, icona, voce). Icone: 0/1 facile sx/dx, 2/3 media, 5 tornante dx, 6 dosso, 9 secca sx, 11 chicane
CALLS=[(4,1,13),            # Easy right!
       (48,2,14),           # Medium left!
       (JUMP-17,6,15),      # Over jump! Maybe!
       (JUMP-4,3,16),       # Long medium right!
       (131,0,-1),(159,1,-1),
       (245,9,17),          # Caution! Hard left!  (la sinistra cieca dopo il ponte)
       (277,5,12),          # Hairpin right!
       (342,2,14),          # Medium left!
       (376,11,18)]         # Easy right! Finish!
CALLS.sort()
np.savez('build/forest.npz',X=X,Z=Z,H=H,ZONE=ZONE,surf=surf,curv=curv,JUMP=JUMP,Y=Y)
print('lunghezza',N*SEG,'K',round(K,3),'curva massima',max(map(abs,curv)),'zone',[first(z) for z in range(6)],'cp',cp1,cp2,'ponte',br0,br1,'salto',JUMP)
print('curve',runs); print('chiamate',CALLS)

# ---------------- oggetti, settore per settore ----------------
rng=np.random.default_rng(8); HW=5.0; OBJ=[]
def put(i,name,d,up=0): OBJ.append((i%N,name,d,up))
put(0,'GANTRY',0); put(cp1,'CHECK',0); put(cp2,'CHECK',0)
put(br0-1,'BGATE',0); put(br1+2,'BGATE',0)
SIDES=(-1,1)
for i in range(N):
    z=ZONE[i]; near=min(abs(i-c) for c in [0,N,cp1,cp2,br0,br1])
    cu=sum(curv[(i+k)%N] for k in range(-3,4))/7
    r=rng.integers(0,1000,12)
    bridge=br0-3<=i<=br1+3
    start=z==0 or i>N-16
    # muro di alberi in fondo: chiude la vista
    for side in SIDES:
        if not bridge and (i+(side>0)*7)%14==0 and z!=2: put(i,'PINE',side*(HW+13+r[side+1]/250))
    if start:
        for side in SIDES:
            if i%6==2: put(i,'STAND',side*(HW+7.5))
            if i%6==2: put(i,'FANS',side*(HW+5.2))
            elif i%6==5: put(i,['PINE','OAK'][r[side+2]%2],side*(HW+5+r[side+3]/300))
            if i%9==4: put(i,['BOARD0','BOARD2','BOARD0','BOARD2'][(i//9+(side>0))%4],side*(HW+2.0))
        if i%22==10: put(i,'TENT',(-1 if r[0]<500 else 1)*(HW+6.5))
        if i%22==3: put(i,'MARSHAL',(-1 if r[1]<500 else 1)*(HW+2.0))
        if i%26==17: put(i,'PHOTO',(-1 if r[2]<500 else 1)*(HW+2.6))
    elif z==1:
        for side in SIDES:
            q=3+side
            if (i+(side>0)*3)%6==0: put(i,['PINE','PINE','PINEM','OAK','BIRCH'][r[q]%5],side*(HW+4.3+r[q+4]/220))
            if (i+(side>0))%7==2: put(i,['BUSH','BUSH','LOGS','TRUNK'][r[q+1]%4] if abs(cu)<9 else 'BUSH',side*(HW+2.2+r[q+5]/500))
        if i%17==6: put(i,'FENCE',(-1 if cu>0 else 1)*(HW+2.0))
        if i%13==4 and abs(cu)<6: put(i,'FANS',(-1 if r[0]<500 else 1)*(HW+4.6))
    elif z==2:                                          # villaggio
        for side in SIDES:
            q=2+side
            if not bridge and i%9==(1 if side<0 else 5): put(i,['CHALET','HOUSE','BARN','HOUSE'][r[q]%4],side*(HW+8.5+r[q+4]/300))
            if not bridge and i%4==0 and near>3: put(i,'WALL' if (i//15+(side>0))%2 else 'RAIL',side*(HW+2.3))
            if not bridge and i%11==(7 if side<0 else 2): put(i,'PINE' if r[q+1]<600 else 'BIRCH',side*(HW+4.6))
        if i%12==8: put(i,'FANS',(-1 if r[0]<500 else 1)*(HW+4.0))
    elif z==3:                                          # ponte e strettoia
        if not bridge:
            for side in SIDES:
                if i%3==0: put(i,'RAIL',side*(HW+1.8))
                if (i+(side>0)*2)%5==0: put(i,['PINE','PINEM','OAK'][r[side+1]%3],side*(HW+4.5+r[side+3]/250))
                if i%5==3: put(i,'BUSH',side*(HW+3.0))
        else:
            for side in SIDES:
                if i%6==(2 if side<0 else 5) and not (br0<=i<=br1): put(i,'PINEM',side*(HW+10))
    elif z==4:                                          # fango e tornante
        outside=-1 if cu>0 else 1
        sharp=abs(cu)>8
        if sharp and i%3==0: put(i,'TYRES',outside*(HW+2.7))
        if sharp and i%9==4: put(i,'FANS',outside*(HW+6.0))
        if i%9==7: put(i,'PILE',-outside*(HW+3.0))
        for side in SIDES:
            if (i+(side>0)*3)%6==1 and not (sharp and side==outside): put(i,['PINE','PINEM','OAK','TRUNK'][r[side+1]%4],side*(HW+5+r[side+3]/240))
            if (i+(side>0))%8==2 and not sharp: put(i,'BUSH',side*(HW+2.2))
        if i%14==3: put(i,'PINE',outside*(HW+8))
    else:                                               # chicane
        for side in SIDES:
            if (i+(side>0)*3)%6==0: put(i,['PINE','PINEM','PINE','OAK'][r[side+1]%4],side*(HW+5.2+r[side+3]/250))
            if i%10==(3 if side<0 else 8): put(i,['BOARD0','BOARD2','BOARD0','BOARD2'][r[side+5]%4],side*(HW+2.0))
        if i%12==5: put(i,'FANS',(-1 if r[0]<500 else 1)*(HW+4.6))
    if abs(cu)>9 and i%(2 if z==4 else 3)==0 and near>3 and z!=2:          # frecce all'esterno
        put(i,('CHEVR' if cu>0 else 'CHEVL'),(-1 if cu>0 else 1)*(HW+1.8))
for seg,ic,v in CALLS:                                   # cartelli gialli dopo la chiamata
    if ic<4: put(seg+6,'ARROWR' if ic%2 else 'ARROWL',HW+1.6)
put(br0-9,'CAUTION',HW+1.2); put(br0-6,'CAUTION',-(HW+1.2))
hp=[c[0] for c in CALLS if c[1]==5][0]; put(hp+3,'HAIR',HW+1.4)
# recinti: ingombro largo quanto il disegno, spostati in fuori altrettanto (l'urto resta nello stesso punto)
fuori(OBJ,shift={'RAIL':1.4,'WALL':1.1,'FENCE':1.2})
RAD={'TYRES':2.4,'STAND':4.0,'FANS':3.6,'TOWER':1.5,'PINE':.7,'PINEM':.6,'OAK':.8,'BIRCH':.5,'TRUNK':1.4,'LOGS':1.6,'PILE':1.6,
 'CHEVL':.9,'CHEVR':.9,'ARROWL':.5,'ARROWR':.5,'CAUTION':.5,'HAIR':.5,'BOARD0':1.4,'BOARD1':1.4,'BOARD2':1.4,'BOARD3':1.4,
 'CHALET':5,'HOUSE':4.5,'BARN':4.5,'WALL':2.0,'RAIL':2.0,'FENCE':2.0,'TENT':3,'MARSHAL':.6,'PHOTO':.8}
emit('forest','SF_',OBJ,RAD,HW,dict(X=X,Z=Z,Y=Y,H=H,ZONE=ZONE,surf=surf),CALLS,
     dict(post=5.6,jump=JUMP,cp1=cp1,cp2=cp2,tstart=45*60,tcheck=30*30,ease=3200))
