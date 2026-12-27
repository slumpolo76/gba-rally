"""Circuito Desert: linea di mezzeria ricalcata dalla mappa dell'utente (assets_in/map.jpg)."""
import math, numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.makedirs('build',exist_ok=True)
N=432; SEG=4.0; K=0.37            # unita' di gioco per pixel della mappa
# (x, y sulla mappa, zona): 0 partenza, 1 curva a destra, 2 canyon, 3 oasi, 4 tornante, 5 ritorno
P=[(232,640,0),(232,545,0),(233,450,0),(240,370,1),(262,295,1),(305,232,1),(375,185,1),(465,156,1),(570,146,1),(655,166,1),
(722,210,2),(752,270,2),(735,325,2),(695,375,2),(690,428,2),(725,468,2),(795,488,2),(875,474,2),(945,432,2),
(1005,385,3),(1065,325,3),(1130,300,3),(1200,318,3),(1242,375,3),(1228,448,3),(1185,505,3),(1145,560,3),(1152,612,3),
(1205,645,4),(1295,655,4),(1385,672,4),(1450,715,4),(1474,782,4),(1448,848,4),(1385,884,4),(1295,882,4),
(1190,862,5),(1060,845,5),(930,845,5),(820,862,5),(700,890,5),(590,935,5),(490,958,5),(395,945,5),
(315,900,0),(255,825,0),(235,735,0)]
pts=np.array([(x,-y) for x,y,z in P],float); zn=[z for _,_,z in P]; n=len(P)
dense=[]; dz=[]
for i in range(n):                                  # Catmull-Rom chiusa
    p0,p1,p2,p3=(pts[(i+k-1)%n] for k in range(4))
    for t in np.linspace(0,1,60,endpoint=False):
        dense.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)); dz.append(zn[i])
dense=np.array(dense+[dense[0]]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(dense,axis=0),axis=1))])
s=np.arange(N)*L[-1]/N
K=N*SEG/L[-1]
X=np.interp(s,L,dense[:,0]); Z=np.interp(s,L,dense[:,1])
ZONE=[dz[min(np.searchsorted(L,v),len(dz)-1)] for v in s]
cx,cz=(X.max()+X.min())/2,(Z.max()+Z.min())/2
X=(X-cx)*K; Z=(Z-cz)*K
H=[round(math.atan2(X[(i+1)%N]-X[i],Z[(i+1)%N]-Z[i])*512/math.pi)&1023 for i in range(N)]
def first(z): return ZONE.index(z)
oa,ob=first(3),first(4); rt=first(5)
water=[i for i in range(N) if ZONE[i]==3 and (math.hypot(X[i]/K+cx-1185,-(Z[i]/K+cz)-500)<52 or math.hypot(X[i]/K+cx-1150,-(Z[i]/K+cz)-600)<22)]
JUMP=rt+int((N-rt)*.28)
def height(i):
    h=0.0
    if oa-6<=i<ob+6: h-=5*math.sin(math.pi*(i-(oa-6))/(ob-oa+12))**2          # la conca dell'oasi
    if i>=rt: h+=5*math.sin(math.pi*(i-rt)/(N-rt))**2                           # la piega in salita
    d=i-JUMP
    if -7<=d<=0: h+=1.6*math.sin((d+7)/7*math.pi/2)**2                         # il dosso
    if 0<d<=3: h+=1.6*(1-d/3)**2
    return h
Y=[height(i) for i in range(N)]
surf=[1 if i in water else 0 for i in range(N)]
# note del navigatore: (tratto, icona) calcolate dalla curvatura
curv=[((H[(i+1)%N]-H[i]+512)&1023)-512 for i in range(N)]
sm=[sum(curv[(i+k)%N] for k in range(-2,3))/5 for i in range(N)]
runs=[]; i=0
while i<N:
    if abs(sm[i])>4:
        sg=1 if sm[i]>0 else -1; j=i; tot=0
        while j<N and sm[j]*sg>4: tot+=abs(curv[j]); j+=1
        deg=tot*360/1024
        if deg>28: runs.append((i,j,sg,deg,max(abs(c) for c in sm[i:j])))
        i=j
    else: i+=1
# icone: 0/1 facile sx/dx, 2/3 media, 4/5 tornante, 6 dosso, 7 guado, 8 dritto, 9/10 secca, 11 chicane
notes=[]
for i0,j,sg,deg,pk in runs:
    r=1 if sg>0 else 0
    ic=(4+r) if deg>150 else (9+r) if deg>95 and pk>20 else (2+r) if deg>65 else r
    if ZONE[min(i0+4,N-1)]==2: ic=3 if r else 0            # le S del canyon
    elif ZONE[min(i0+4,N-1)]!=4 and ic in(4,5): ic=9+r        # "tornante" e' solo quello vero
    notes.append((i0,ic))
if water: notes.append((water[0],7))
notes.append((JUMP,6))
notes.sort()
# chiamate del navigatore: (tratto a cui scattano, circa 1,7 s prima della curva; icona; voce)
VOCE={'LONG':8,'EASYL':9,'MEDR':10,'WATER':11,'HAIR':12}
CALLS=[(14,1,8),(56,10,-1),(95,0,9),(149,3,10),(187,7,11),(197,9,-1),(227,5,12),(290,0,9),(325,6,-1),(357,3,-1)]
notes=[(a,b) for a,b,c in CALLS]
np.savez('build/desert.npz',X=X,Z=Z,H=H,ZONE=ZONE,surf=surf,curv=curv,JUMP=JUMP,water=water,Y=Y)
print('lunghezza',N*SEG,'curva massima',max(map(abs,curv)),'zone',[first(z) for z in range(6)],'acqua',water[:1],len(water),'salto',JUMP)

# ---------------- oggetti a bordo pista, settore per settore ----------------
rng=np.random.default_rng(21); HW=6.0; OBJ=[]
def put(i,name,d,up=0): OBJ.append((i%N,name,d,up))
CP=[N//3,2*N//3]
put(0,'GANTRY',0); 
for c in CP: put(c,'CHECK',0)
canyon=first(2); arch=canyon+int((first(3)-canyon)*.55)
put(arch,'ARCH',0)
for i in range(N):
    z=ZONE[i]; near=min(abs(i-c) for c in CP+[0,N,arch])
    cu=sum(curv[(i+k)%N] for k in range(-3,4))/7
    r=rng.integers(0,1000,8)
    if z==0 or (z==5 and i>N-18):                       # partenza e traguardo: tribune e pubblico
        for side in (-1,1):
            if i%5==2: put(i,'STAND',side*(HW+7.5))
            elif i%5==0: put(i,'FANS',side*(HW+4.5))
            elif i%5==4: put(i,'BOARD%d'%((i//5+(side>0))%4),side*(HW+2.2))
        if i%20==9: put(i,'TOWER',(-1 if r[0]<500 else 1)*(HW+5))
    elif z==1:                                          # savana a sinistra, rocce rosse a destra
        if i%5==0: put(i,'ACACIAA' if r[0]<600 else 'ACACIAB',-(HW+4+r[1]/120))
        if i%3==1: put(i,['SHRUB','GRASS','GRASS','LOG'][r[2]%4],-(HW+2+r[3]/200))
        if i%5==2: put(i,['ROCKA','ROCKB','ROCKD'][r[4]%3],HW+4.5+r[5]/300)
        if i%8==3 and i>first(1)+10: put(i,'CLIFFR',HW+11)
    elif z==2:                                          # canyon
        if near>4:
            if i%6==0: put(i,'CLIFFL',-(HW+7+r[0]/400))
            if i%6==3: put(i,'CLIFFR',HW+7+r[1]/400)
        if i%9==4: put(i,'ACACIAB' if r[2]<500 else 'SHRUB',(-1 if r[3]<500 else 1)*(HW+3.2))
        if i%7==1: put(i,'ROCKB',(-1 if r[4]<500 else 1)*(HW+2.4))
    elif z==3:                                          # oasi
        for side in (-1,1):
            if (i+(side>0)*2)%4==0: put(i,['PALMA','PALMB','PALMC'][r[side+1]%3],side*(HW+2.5+r[3]/220))
            if (i+(side>0))%3==0: put(i,'GRASS',side*(HW+1.4))
        if i%11==5: put(i,'PALMA',(-1 if r[5]<500 else 1)*(HW+9))
    elif z==4:                                          # tornante: gomme e pubblico
        outside=-1 if cu>0 else 1
        if i%3==0: put(i,'TYRES',outside*(HW+2.6))
        if i%8==4: put(i,'FANS',outside*(HW+5.5))
        if i%9==2: put(i,'TOWER',outside*(HW+8))
        if i%6==1: put(i,'ROCKC',-outside*(HW+3.5))
    else:                                               # ritorno
        for side in (-1,1):
            if (i+(side>0)*4)%8==0: put(i,['ACACIAA','PALMB','ACACIAB','SHRUB'][r[side+1]%4],side*(HW+5+r[2]/150))
            if (i+(side>0)*3)%5==0: put(i,['GRASS','ROCKB','SHRUB','ROCKD'][r[side+2]%4],side*(HW+2.2+r[4]/400))
    if abs(cu)>9 and z in(1,2,4) and i%(2 if z==4 else 3)==0 and near>3:           # frecce all'esterno delle curve
        s=-1 if cu>0 else 1
        put(i,('CHEVR' if cu>0 else 'CHEVL'),s*(HW+1.9))
for seg,ic in notes:                                     # cartelli prima delle note
    if ic<6 or ic in(9,10): put(seg+9,'ARROWR' if ic%2==1 and ic<9 or ic==10 else 'ARROWL',HW+1.6)
put(JUMP-12,'WARN',HW+1.1)
if water: put(water[0]-9,'WARN',-(HW+1.1))
put(first(4)-4,'HAIR',HW+1.2)
from stagegen import emit
RAD={'TYRES':1.6,'STAND':5.0,'FANS':3.6,'TOWER':1.5,'ROCKA':2.3,'ROCKB':1.7,'ROCKC':1.7,'ROCKD':1.4,
 'PALMA':.6,'PALMB':.6,'PALMC':.5,'ACACIAA':.7,'ACACIAB':.6,'LOG':1.4,'CHEVL':.9,'CHEVR':.9,
 'ARROWL':.5,'ARROWR':.5,'WARN':.5,'HAIR':.5,'BOARD0':1.4,'BOARD1':1.4,'BOARD2':1.4,'BOARD3':1.4}
emit('desert','SP_',OBJ,RAD,HW,dict(X=X,Z=Z,Y=Y,H=H,ZONE=ZONE,surf=surf),CALLS,
     dict(post=6.8,jump=JUMP,cp1=N//3,cp2=2*N//3,tstart=42*60,tcheck=27*30))
open('src/tables.c','w').write('#include "race.h"\nconst s16 SIN[1024]={'+','.join(str(round(math.sin(i*math.pi/512)*16384)) for i in range(1024))+
 '};\nconst u16 RDY[512]={'+','.join(str(min(65535,65536//max(i,1))) for i in range(512))+'};\n'
 +'const u16 IZ[IZN]={'+','.join(str(min(65535,(1<<24)//max(i*16,1))) for i in range(3200))+'};\n')
