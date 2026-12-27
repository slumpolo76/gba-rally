/* Logica di gara e guida da rally, senza accesso all'hardware (si collauda anche su PC). */
#include "race.h"
/* chiamate di rado: restano in ROM, la memoria veloce e' poca */
#define COLD __attribute__((section(".text.rom"),noinline))
const Track*TRK=&TRK_DESERT;
static int wrapseg(int i){ while(i<0)i+=NSEG; while(i>=NSEG)i-=NSEG; return i; }
/* distanza lungo il percorso fra due auto, anche con un giro di differenza */
static inline s32 along(s32 v){ while(v>TRACKL/2)v-=TRACKL; while(v<-TRACKL/2)v+=TRACKL; return v; }
int track_curve(int i){ i=wrapseg(i); return ((TH[wrapseg(i+1)]-TH[i]+512)&1023)-512; }
void track_point(s32 s,s32 d,s32*x,s32*y,s32*z,int*h){
  while(s<0)s+=TRACKL; while(s>=TRACKL)s-=TRACKL;
  int i=s>>10, j=wrapseg(i+1), f=s&1023;
  int hh=(TH[i]+((track_curve(i)*f)>>10))&1023;
  *x=TX[i]+(((TX[j]-TX[i])*f)>>10)+((CS(hh)*d)>>14);
  *z=TZ[i]+(((TZ[j]-TZ[i])*f)>>10)-((SN(hh)*d)>>14);
  *y=TY[i]+(((TY[j]-TY[i])*f)>>10);
  if(h)*h=hh;
}
int LEVEL=1;
/* medium e' la gara di riferimento: easy rallenta gli avversari e allunga il tempo, hard fa il contrario */
static const s16 LV_RIVAL[3]={-5000,0,2500};     /* velocita' massima degli avversari */
static const s16 LV_CHECK_[3]={3*60,0,-45};     /* tempo in piu o in meno a ogni checkpoint */
static const s16 LV_START_[3]={8*60,0,0};        /* tempo in piu' al via */
COLD void race_reset(Race*r,int manual){
  u8*p=(u8*)r; for(u32 i=0;i<sizeof*r;i++)p[i]=0;
  for(int i=1;i<NCAR;i++){ Car*c=&r->c[i];
    /* i primi della griglia sono i piu' veloci */
    c->s=U(20)+(NCAR-1-i)*U(8.5);
    c->d=c->lane=(i&1)?HALFW/2-U(0.2):U(0.2)-HALFW/2;
    c->skill=i==1?WRC_SKILL:48500-(i-1)*700; c->color=1+(i-1)%5;
  }
  r->c[0].s=U(10); r->c[0].d=0;
  r->count=200; r->left=T_START+LV_START_[LEVEL]; r->manual=manual; r->note=-1; r->cp=TRK->cp1*SEGL;
}
COLD int race_pos(const Race*r){
  int p=1; const Car*me=&r->c[0];
  for(int i=1;i<NCAR;i++){ const Car*c=&r->c[i];
    if(me->finish){ if(c->finish&&c->finish<me->finish)p++; }
    else if(c->finish||c->s>me->s)p++; }
  return p;
}
/* pilota automatico (dimostrazione e collaudo) */
COLD int ai_keys(const Race*r){
  const Car*c=&r->c[0]; int seg=(c->s>>10)%NSEG;
  int want=((-c->d)>>5) + track_curve(seg+2)*3;
  if(want>110)want=110; if(want<-110)want=-110;
  int psi=c->dir>>16, k=K_A;
  if(psi<want-5) k|=K_RIGHT; else if(psi>want+5) k|=K_LEFT;
  int sharp=track_curve(seg+3); if(sharp<0)sharp=-sharp;
  if(sharp>16&&c->v>34000) k=(k&~K_A)|K_B;
  return k;
}
static const s32 GVMAX[5]={15000,25000,34000,43000,52000};
static const s32 GACC[5]={230,180,135,100,75};
static void player(Race*r,int keys,int pressed){
  Car*c=&r->c[0];
  int stop=c->finish||r->over;
  if(stop){ int k=ai_keys(r); keys=k&(K_LEFT|K_RIGHT); pressed=0; }
  int steer=((keys&K_RIGHT)?1:0)-((keys&K_LEFT)?1:0);
  int seg=(c->s>>10)%NSEG;
  int air=c->h>0;
  s32 lat=c->d<0?-c->d:c->d;
  int off=lat>HALFW+U(0.3), sf=off?SF_DIRT:SURF[seg], wet=sf==SF_WATER;
  if(wet&&!r->wet&&c->v>15000) r->ev|=EV_WATER;
  r->wet=wet;
  /* cambio */
  if(r->manual){ if((pressed&K_R)&&c->gear<4)c->gear++; if((pressed&K_L)&&c->gear>0)c->gear--; }
  else { if(c->gear<4&&c->v>GVMAX[c->gear]-1800)c->gear++; if(c->gear>0&&c->v<GVMAX[c->gear-1]-5000)c->gear--; }
  c->braking=(keys&K_B)!=0 && c->v>3000;
  /* derapata: freno mentre si sterza (come nei rally da sala), oppure R con il cambio automatico */
  if(!air && steer && c->v>20000 && ((keys&K_B)||(!r->manual&&(keys&K_R)))) c->drift=steer;
  else if(c->drift && (c->v<14000 || (steer!=c->drift && !((c->psi-c->dir)>(25<<16)||(c->dir-c->psi)>(25<<16))))) c->drift=0;
  if(!air){
    s32 vm=GVMAX[c->gear], acc=GACC[c->gear];
    if(r->turbo){ vm+=vm>>5; acc+=acc>>4; }                 /* la WR-C: un po' piu' di punta e di spunto */
    if(off){ if(vm>26000)vm=26000; }
    if((keys&K_A)&&!stop){
      if(c->v<vm){ c->v+=acc; if(c->gear&&c->v<GVMAX[c->gear-1]-9000) c->v-=GACC[c->gear]>>1; }
      else c->v-=(c->v-vm)>>6;
    } else c->v-=stop?260:80;
    if(off&&c->v>26000) c->v-=380;
    if(keys&K_B) c->v-=c->drift?90:400;
    if(wet||sf==SF_MUD) c->v-=c->v>>11;
    if(c->drift) c->v-=25;
    if(c->v<0)c->v=0;
    /* sterzo: il muso gira subito, la traiettoria lo segue secondo il fondo */
    s32 rate=c->drift?265000:195000;
    if(c->v<14000) rate=(rate>>8)*(c->v>>6)/(14000>>6)*256;
    c->psi+=steer*rate;
    if(!steer){ c->psi+=(c->dir-c->psi)>>4; c->psi-=c->psi>>6; c->dir-=c->dir>>6; }
    int grip = c->drift? (sf==SF_ASPHALT?3:4) : wet? 4 : sf==SF_MUD? 5 : sf==SF_ASPHALT? 2 : 3;   /* piu' basso = piu' aderenza */
    c->dir+=(c->psi-c->dir)>>grip;
    s32 slip=c->psi-c->dir, lim=c->drift?(95<<16):(45<<16);
    if(slip>lim)c->psi=c->dir+lim; if(slip<-lim)c->psi=c->dir-lim;
  }
  s32 ds=(((c->v>>4)*CS(c->dir>>16))>>18);
  s32 dd=(((c->v>>4)*SN(c->dir>>16))>>18);
  s32 turn=(track_curve(seg)*ds)<<6;
  c->psi-=turn; c->dir-=turn;
  if(c->psi>(170<<16))c->psi=170<<16; if(c->psi<-(170<<16))c->psi=-(170<<16);
  if(c->dir>(150<<16))c->dir=150<<16; if(c->dir<-(150<<16))c->dir=-(150<<16);
  int seg0=seg;
  c->s+=ds; c->d+=dd;
  /* bordo duro: barriere e rocce */
  s32 sw=c->s%TRACKL; int iw=sw>>10, jw=wrapseg(iw+1), fw=sw&1023;
  for(int side=-1;side<=1;side+=2){
    const s16*w=side<0?TRK->wl:TRK->wr;
    s32 wall=w[iw]+(((w[jw]-w[iw])*fw)>>10);
    if(c->d*side<wall) continue;
    c->d=wall*side;
    if(c->dir*side>(28<<16)){ c->v-=c->v>>2; r->ev|=EV_HIT; }
    if(c->dir*side>0){ c->dir=0; if(c->v>24000) c->v-=110; }        /* strisciando si perde velocita' */
    if(c->psi*side>0) c->psi-=c->psi>>2;
  }
  /* ostacoli a bordo pista (gomme, rocce, tronchi, palme, cartelli, pubblico) */
  if(!c->h){
    s32 sm=c->s%TRACKL; int sg=sm>>10, hit=-1; s32 mv=0;
    for(int k=-1;k<=1;k++){ int i=wrapseg(sg+k);
      for(int j=SOLSTART[i];j<SOLSTART[i+1];j++){
        s32 ds_=sm-i*SEGL; if(ds_>TRACKL/2)ds_-=TRACKL; if(ds_<-TRACKL/2)ds_+=TRACKL;
        s32 len=SOLR[j]+U(0.5); if(len>U(2.4))len=U(2.4);
        if(ds_>len||ds_<-len)continue;
        s32 od=SOLD[j], reach=SOLR[j]+(CARW_>>1), gap=c->d-od; if(gap<0)gap=-gap;
        if(gap>=reach)continue;
        int in=od>0?-1:1;                      /* si viene respinti verso la strada */
        { s32 push=reach-gap; if(push>U(0.25))push=U(0.25); push*=in;      /* rientro morbido: le spinte di piu' ostacoli non si sommano */
          if(push>0?push>mv:push<mv)mv=push; } hit=j;
        if(c->dir*in<0) c->dir=0; if(c->psi*in<0) c->psi-=c->psi>>1;
      } }
    c->d+=mv;
    if(hit>=0){
      if(!r->solidT){ if(c->v>12000) r->ev|=EV_HIT; c->v-=c->v>>2; c->drift=0; }   /* la botta */
      else if(c->v>16000) c->v-=c->v>>6;                                          /* poi si struscia */
      r->solidT=30;
    } else if(r->solidT) r->solidT--;
  }
  /* dosso: ad alta velocita' si decolla */
  int seg1=(c->s>>10)%NSEG;
  if(seg0<JUMPSEG && seg1>=JUMPSEG && c->v>27000 && !c->h){ c->vh=(c->v>>10)+6; c->h=1; }
  if(c->h){ c->h+=c->vh>>1; c->vh-=2; if(c->h<=0){ c->h=0; c->vh=0; r->ev|=EV_LAND; c->v-=c->v>>5; } }
}
static void rival(Race*r,int i){
  Car*c=&r->c[i]; int seg=(c->s>>10)%NSEG;
  int cu=track_curve(seg+3), a=cu<0?-cu:cu;
  s32 vm=c->skill-TRK->ease+LV_RIVAL[LEVEL]-a*420; if(vm<20000)vm=20000;
  if(SURF[(c->s>>10)%NSEG]==SF_MUD) vm-=3000;
  if(c->finish) vm=20000;
  if(c->v<vm) c->v+=55+((vm-c->v)>>9); else c->v-=200;
  s32 want=c->lane+cu*40; s32 wm=HALFW-U(2); if(want>wm)want=wm; if(want<-wm)want=-wm;
  int busy=0;
  for(int j=0;j<NCAR;j++){ if(j==i)continue;
    const Car*o=&r->c[j]; s32 gs=along(o->s-c->s), gd=c->d-o->d;
    if(gs<=0||gs>U(14)||gd>CARW_+U(0.6)||gd<-CARW_-U(0.6))continue;
    int side=gd>=0?1:-1; if(o->d*side>U(1.5)) side=-side;      /* dal lato dove c'e' spazio */
    want=o->d+side*(CARW_+U(0.9)); busy=1; break;
  }
  wm=HALFW-U(1.4); if(want>wm)want=wm; if(want<-wm)want=-wm;
  s32 dd=(want-c->d)>>(busy?4:6); c->d+=dd;
  c->s+=c->v>>8;
  c->psi=(dd*3+cu*2)<<16;
  if(((r->t+i*131)&511)==0) c->lane=-c->lane;
}
/* le carrozzerie non si compenetrano: si separa sul lato dove la sovrapposizione e' minore */
static inline s32 cap(s32 v,s32 m){ return v>m?m:v; }
static void contacts(Race*r){
  Car*me=&r->c[0];
  for(int i=1;i<NCAR;i++){                                   /* giocatore contro avversari */
    Car*b=&r->c[i]; s32 gs=along(me->s-b->s), gd=me->d-b->d;
    s32 as=gs<0?-gs:gs, ad=gd<0?-gd:gd;
    if(me->h>U(0.4) || as>=CARL_ || ad>=HITW_) continue;
    s32 os=CARL_-as, od=HITW_-ad;
    int sg=gd>0?1:gd<0?-1:(b->d>0?-1:1);
    if((od>>2)*(CARL_>>6) < (os>>2)*(HITW_>>6)){             /* fianco contro fianco: ci si respinge senza scatti */
      s32 a=cap((od+1)>>1,U(0.14));
      me->d+=sg*a; b->d-=sg*a;
      me->kd=sg*U(0.07); b->kd=-sg*U(0.07);
      if(me->dir*sg<0){ if(me->dir*sg<-(20<<16)){ r->ev|=EV_HIT; me->v-=me->v>>4; } me->dir=0; }
      if(me->psi*sg<0) me->psi-=me->psi>>3;
    } else if(gs<0){                                         /* si tampona chi sta davanti */
      me->s-=cap(CARL_+gs,U(0.3));                            /* poco per volta: anche se gli si atterra addosso dopo il dosso */
      if(me->v>b->v){ s32 m=me->v-b->v; if(m>2500) r->ev|=EV_HIT; me->v=b->v-(m>>2); b->v+=m>>2; if(me->v<0)me->v=0; }
      if(ad>HITW_/4){ me->kd=sg*U(0.07); b->kd=-sg*U(0.04); }  /* colpo di spigolo: si scivola di fianco */
    } else {                                                 /* chi arriva da dietro rallenta e scarta */
      b->s+=gs-CARL_; if(b->v>me->v-600) b->v=me->v-600; if(b->v<0)b->v=0;
      b->kd=-sg*U(0.04);
    }
  }
  for(int i=1;i<NCAR;i++) for(int j=i+1;j<NCAR;j++){         /* avversari fra loro */
    Car*a=&r->c[i],*b=&r->c[j]; s32 gs=along(a->s-b->s), gd=a->d-b->d;
    if(gs>=CARL_||gs<=-CARL_||gd>=HITW_||gd<=-HITW_) continue;
    int sg=gd>0?1:gd<0?-1:((i&1)?1:-1);
    a->d+=sg*24; b->d-=sg*24;
    Car*back=gs<0?a:b,*front=gs<0?b:a;
    if(back->v>front->v-200) back->v=front->v-200;
  }
}
void race_step(Race*r,int keys,int pressed){
  r->ev=0;
  if(r->count){ r->count--; if(r->count==150||r->count==100||r->count==50)r->ev|=EV_BEEP; if(!r->count)r->ev|=EV_GO; return; }
  if(!r->over) r->t++;
  Car*me=&r->c[0];
  s32 before=me->s;
  for(int i=0;i<NCAR;i++){ Car*c=&r->c[i]; if(c->kd){ c->d+=c->kd; c->kd-=c->kd/6; if(c->kd<6&&c->kd>-6)c->kd=0; } }
  player(r,keys,pressed);
  for(int i=1;i<NCAR;i++){ rival(r,i);
    Car*c=&r->c[i]; if(!c->finish && c->s>=(s32)LAPS*TRACKL) c->finish=r->t; }
  contacts(r);
  /* checkpoint, giri, tempo */
  if(!me->finish && !r->over){
    if(before<r->cp && me->s>=r->cp){
      if(r->cp>=(s32)LAPS*TRACKL){ me->finish=r->t; r->ev|=EV_END;
        int t=r->t-r->lapstart; if(!r->best||t<r->best)r->best=t; }
      else {
        r->left+=T_CHECK+LV_CHECK_[LEVEL]; r->ev|=EV_CHECK;
        if(r->cp%TRACKL==0){ r->lap++; int t=r->t-r->lapstart; r->lapstart=r->t; if(!r->best||t<r->best)r->best=t;
          if(r->lap==LAPS-1) r->ev|=EV_FINALLAP; }
        int k=(r->cp%TRACKL)/SEGL;           /* traguardo successivo: un terzo di giro piu' avanti */
        r->cp+= (k==0?TRK->cp1 : k==TRK->cp1?TRK->cp2-TRK->cp1 : NSEG-TRK->cp2)*SEGL;
      }
    }
    if(!me->finish && --r->left<=0){ r->left=0; r->over=1; r->ev|=EV_OVER; }
  }
  /* navigatore: ogni chiamata scatta nel suo punto. Se sta per arrivare il checkpoint la curva ha la
     precedenza: si annuncia subito e la voce del checkpoint va in coda */
  int seg=(me->s>>10)%NSEG, ahead=(r->ev&EV_CHECK)?16:0;
  for(int n=0;n<NNOTE;n++){ int d=seg-NOTESEG[n]; if(d<0)d+=NSEG; if(d>NSEG/2)d-=NSEG;
    if(d>=-ahead && d<=3 && r->note!=n){ r->note=n; r->noteT=110; r->ev|=EV_NOTE; break; } }
  if(r->noteT)r->noteT--;
}
