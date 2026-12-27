"""scrive src/stage_<nome>.c: percorso, note, oggetti e ingombri solidi di un circuito"""
import numpy as np
N=432
def arr(t,nm,v): return 'static const %s %s[%d]={%s};\n'%(t,nm,len(v),','.join(str(int(x)) for x in v))
def walls(tag,tr,HW):
    """fin dove arriva il centro dell'auto, a sinistra e a destra, tratto per tratto: segue
    parapetti, guardrail e gallerie disegnati in main.c (stesse condizioni!)"""
    free=HW+2.2
    L=[free]*N; R=[free]*N
    H,Z,surf=tr['H'],tr['ZONE'],tr['surf']
    for i in range(N):
        z=Z[i]; cu=((H[(i+1)%N]-H[i]+512)&1023)-512
        if tag=='forest' and surf[i]==4: L[i]=R[i]=HW-0.6                     # ponte
        if tag=='lakeside':
            if z in (2,4,5): L[i]=R[i]=HW-0.6                                 # ponti
            elif z in (1,8) and abs(cu)>3: R[i]=HW-0.1                        # guardrail sul lago
        if tag=='mountain':
            if z==2: L[i]=R[i]=HW+0.4                                         # galleria
            if z==4: L[i]=R[i]=HW-0.3                                         # viadotto
            if z in (1,3,7): R[i]=HW-0.3                                      # guardrail sullo strapiombo
            if z==7: L[i]=HW+0.4                                              # paravalanghe, lato roccia
            if z>=5 and abs(cu)>7:                                            # guardrail esterno in curva
                if cu>0: L[i]=min(L[i],HW-0.3)
                else: R[i]=min(R[i],HW-0.3)
    # imbuto: ci si avvicina al parapetto poco per volta, senza scatti
    f=lambda W:[min(W[(i+k)%N]+0.55*k for k in range(6)) for i in range(N)]
    return f(L),f(R)
def fuori(OBJ,shift={},least={}):
    """sposta oggetti verso l'esterno: shift = di quanto, least = distanza minima dal centro strada"""
    for j,o in enumerate(OBJ):
        a=abs(o[2])
        if o[1] in shift: a+=shift[o[1]]
        if o[1] in least: a=max(a,least[o[1]])
        if a!=abs(o[2]): OBJ[j]=(o[0],o[1],a if o[2]>0 else -a)+tuple(o[3:])
def emit(tag,pref,OBJ,RAD,HW,tr,calls,k):
    OBJ.sort(key=lambda o:(o[0],-abs(o[2])))
    start=[0]*(N+1)
    for o in OBJ: start[o[0]+1]+=1
    start=np.cumsum(start)
    # l'ingombro non entra mai in carreggiata: al piu' si tocca con la carrozzeria 60 cm oltre il bordo
    SOL=[(o[0],o[2],max(0.2,min(RAD[o[1]],abs(o[2])-HW-0.6))) for o in OBJ if o[1] in RAD and abs(o[2])-RAD[o[1]]<HW+3.6]
    post=k['post']                        # i montanti dei portali: mezza luce libera
    for o in OBJ:
        if o[1] in ('GANTRY','CHECK'):
            SOL+=[(o[0],-(post+0.7),0.7),(o[0],post+0.7,0.7)]
    SOL.sort()
    wl,wr=walls(tag,tr,HW)
    ss=[sum(1 for q in SOL if q[0]<i) for i in range(N+1)]
    T=tag.upper()
    with open('src/stage_%s.c'%tag,'w') as f:
        f.write('#include "race.h"\n#include "art.h"\n#include "stage.h"\n')
        f.write(arr('s32','tx',np.round(tr['X']*256))+arr('s32','tz',np.round(tr['Z']*256))+arr('s32','ty',[round(v*256) for v in tr['Y']])
          +arr('s16','th',tr['H'])+arr('u8','zone',tr['ZONE'])+arr('u8','surf',tr['surf'])
          +arr('s8','notevox',[c for a,b,c in calls])+arr('s16','noteseg',[a for a,b,c in calls])+arr('u8','noteic',[b for a,b,c in calls])
          +arr('s16','walll',[round(v*256) for v in wl])+arr('s16','wallr',[round(v*256) for v in wr])
          +arr('u16','solstart',ss)+arr('s16','sold',[round(q[1]*256) for q in SOL])+arr('s16','solr',[round(q[2]*256) for q in SOL]))
        f.write('const Track TRK_%s={tx,tz,ty,th,zone,surf,notevox,noteseg,noteic,%d,solstart,sold,solr,%d,%d,%d,%d,%d,%d,%d,walll,wallr};\n'
          %(T,len(calls),k['jump'],k['cp1'],k['cp2'],round(HW*256),k['tstart'],k['tcheck'],k.get('ease',0)))
        f.write('const u16 OBJSTART_%s[%d]={%s};\n'%(T,N+1,','.join(map(str,start))))
        f.write('const Obj OBJS_%s[%d]={%s};\n'%(T,len(OBJ),','.join('{%s%s,%d}'%(pref,n,round(d*256)) for _,n,d,_ in OBJ)))
    print(tag,'oggetti',len(OBJ),'solidi',len(SOL))
