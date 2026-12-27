/* GBA Rally: rally arcade in 3D per Game Boy Advance, con le grafiche dell'autore. */
#include "race.h"
#include "raster.h"
#include "art.h"
#include "audio.h"
#include "stage.h"
static const Gfx*GFX=&GFX_DESERT;
#define TEXD (GFX->texd)
#define PANOD (GFX->panod)
#define SHADE (GFX->shade)
#define PALETTE (GFX->pal)
#define SPR (GFX->spr)
#define BAN (GFX->ban)
#define ICON (GFX->icon)
#define DIALS (GFX->dial)
#define PART (GFX->part)
#define MINI (GFX->mini)
#define MINIXY (GFX->minixy)
#define OBJSTART (GFX->objstart)
#define OBJS (GFX->objs)
static const Stage STAGES[]={
  {"DESERT",&TRK_DESERT,&GFX_DESERT,SCR_MENU,PAL_MENU,0},
  {"FOREST",&TRK_FOREST,&GFX_FOREST,SCR_MENUF,PAL_MENUF,0},
  {"MOUNTAIN",&TRK_MOUNTAIN,&GFX_MOUNTAIN,SCR_MENUM,PAL_MENUM,0},
  {"LAKESIDE",&TRK_LAKESIDE,&GFX_LAKESIDE,SCR_MENUL,PAL_MENUL,1},      /* bonus: vincendo Mountain o col Konami Code */
};
#define NSTAGE ((int)(sizeof STAGES/sizeof *STAGES))
#define LEAN_T 5
#define REG(a) (*(volatile u16*)(a))
#define REG32(a) (*(volatile u32*)(a))
#define PAL ((volatile u16*)0x05000000)
#define TEXRAM ((u8*)0x02000000)
#define TEX(n) (TEXRAM+(n)*4096)
#define MINIRAM ((u8*)0x02010000)
#define INTROBG ((u16*)0x02020000)
#define ROM __attribute__((section(".text.rom"),noinline))
#define FOC 200
#define NEARZ U(1.2)
#define PITCH 23
#define CAMBACK U(7.5)
static s32 camx,camyy,camz,cs_,sn_,cp_,sp_;
typedef struct { s32 x,y,z,u,v; } V3;
static inline s32 bdiv(s32 n,s32 d){
  register s32 r0 __asm__("r0")=n; register s32 r1 __asm__("r1")=d;
  __asm__ volatile("swi 0x060000":"+r"(r0),"+r"(r1)::"r3");
  return r0;
}
static V3 view(s32 x,s32 y,s32 z){
  x-=camx; y-=camyy; z-=camz;
  s32 xr=(x*cs_-z*sn_)>>14, zr=(x*sn_+z*cs_)>>14;
  V3 r={xr,(y*cp_+zr*sp_)>>14,(zr*cp_-y*sp_)>>14,0,0};
  return r;
}
static inline s32 recip(s32 z){
  if(z>=(IZN-1)<<4) return bdiv(1<<24,z);
  s32 i=z>>4, a=IZ[i];
  return a-(((a-IZ[i+1])*(z&15))>>4);
}
static inline void project(const V3*p,s32*out){
  s32 iz=recip(p->z);
  out[0]=(120<<8)+(((p->x*(iz>>2))>>8)*(FOC>>2)>>4);
  out[1]=(80<<8)-(((p->y*(iz>>2))>>8)*(FOC>>2)>>4);
}
static void poly3(const V3*in,int n,const u8*tex,int color){
  V3 c[8]; int m=0; int front=0, outl=0, outr=0;
  for(int i=0;i<n;i++){ s32 lim=(in[i].z*5)>>3;
    front+=in[i].z>=NEARZ; outl+=in[i].x<-lim; outr+=in[i].x>lim; }
  if(!front||outl==n||outr==n)return;
  const V3*pv=in;
  if(front==n) m=n;
  else { pv=c;
  for(int i=0;i<n;i++){
    const V3*a=&in[i],*b=&in[(i+1==n)?0:i+1];
    int ia=a->z>=NEARZ, ib=b->z>=NEARZ;
    if(ia)c[m++]=*a;
    if(ia!=ib){
      s32 t=bdiv((NEARZ-a->z)<<8,b->z-a->z);
      #define L(f) q.f=a->f+(s32)(((long long)(b->f-a->f)*t)>>8)
      V3 q; L(x); L(y); L(u); L(v); q.z=NEARZ;
      #undef L
      c[m++]=q;
    }
  }
  }
  if(m<3)return;
  s32 s[32]; int left=0,right=0;
  for(int i=0;i<m;i++){ project(&pv[i],&s[i*4]); s[i*4+2]=pv[i].u; s[i*4+3]=pv[i].v;
    left+=s[i*4]<0; right+=s[i*4]>(240<<8); }
  if(left==m||right==m)return;
  draw_poly(s,m,tex,color);
}
static void quad(V3 a,V3 b,V3 c,V3 d,int col){ V3 q[4]={a,b,c,d}; poly3(q,4,0,col); }
/* a=alto sx, b=alto dx, c=basso dx, d=basso sx; texel orizzontali da u0 a u1 */
static void tquad(V3 a,V3 b,V3 c,V3 d,const u8*tex,int u0,int u1){
  a.u=u0<<16;a.v=0; b.u=u1<<16;b.v=0; c.u=u1<<16;c.v=64<<16; d.u=u0<<16;d.v=64<<16;
  V3 q[4]={a,b,c,d}; poly3(q,4,tex,0);
}
static inline int wrapn(int i){ while(i<0)i+=NSEG; while(i>=NSEG)i-=NSEG; return i; }
static V3 node(int i,s32 d,s32 h){
  i=wrapn(i);
  return view(TX[i]+((CS(TH[i])*d)>>14), TY[i]+h, TZ[i]-((SN(TH[i])*d)>>14));
}
static V3 mid(V3 a,V3 b){ V3 r={(a.x+b.x)>>1,(a.y+b.y)>>1,(a.z+b.z)>>1,0,0}; return r; }

/* ---- immagini ---- */
static inline void blit(const Img*m,int x,int y){ sprite(m->p,m->w,m->h,x,y,m->w,m->h,65536,65536); }
__attribute__((noinline)) static void billboard(const Img*m,V3 p){
  if(p.z<U(3.5))return;
  s32 s[2]; project(&p,s);
  int dw=bdiv((s32)m->ww*FOC,p.z), dh=bdiv((s32)m->wh*FOC,p.z);
  if(dw<3||dh<3||dw>620)return;
  int x=(s[0]>>8)-dw/2, y=(s[1]>>8)-dh+1;
  if(x>=240||x+dw<=0||y>=160||y+dh<=0)return;
  sprite(m->p,m->w,m->h,x,y,dw,dh,bdiv(m->w<<16,dw),bdiv(m->h<<16,dh));
}
__attribute__((noinline)) static void scenery(int i,int k){
  for(int j=OBJSTART[i];j<OBJSTART[i+1];j++){
    int t=OBJS[j].spr;
    if(k>(GFX->theme?14:20)){                    /* da lontano le cose basse non si disegnano */
      if(GFX->theme==3){ if(t==SL_REEDS||t==SL_SHRUB||t==SL_LOG||t==SL_TYRES||t==SL_BARRIER||t==SL_MARSHAL||t==SL_D100||t==SL_D50||t==SL_BUOYS||t==SL_CAUTION) continue; }
      else if(GFX->theme==2){ if(t==SM_SCRUB||t==SM_TYRES||t==SM_ARROWL||t==SM_ARROWR||t==SM_D100||t==SM_D50||t==SM_FALLS||t==SM_MARSHAL||t==SM_PHOTO) continue; }
      else if(GFX->theme==0){ if(t==SP_GRASS||t==SP_SHRUB||t==SP_ROCKC||t==SP_LOG||t==SP_TYRES||t==SP_ARROWL||t==SP_ARROWR) continue; }
      else if(t==SF_BUSH||t==SF_LOGS||t==SF_FENCE||t==SF_RAIL||t==SF_WALL||t==SF_TYRES||t==SF_PHOTO||t==SF_MARSHAL||t==SF_ARROWL||t==SF_ARROWR||t==SF_PILE) continue;
    }
    billboard(&SPR[t],node(i,OBJS[j].d,0));
  }
}
/* ---- Forest: terreno, fondo e strutture di un tratto ---- */
ROM static void forest_slice(int base,int n,int k0,int k1,V3 al,V3 ar,V3 bl,V3 br){
  int seg=wrapn(base+k0), zone=ZONE[seg], sf=SURF[seg], alt=(seg>>1)&1;
  s32 e=HALFW+U(0.6), w=HALFW+U(12);
  if(n<15){
    if(sf==SF_WOOD){                                   /* il torrente, piu' in basso, e la spalla di pietra */
      int c=alt?C_RIVER_A:C_RIVER_B;
      for(int s=-1;s<=1;s+=2){
        quad(node(base+k0,s*w,-U(3.5)),node(base+k1,s*w,-U(3.5)),node(base+k1,s*e,-U(3.5)),node(base+k0,s*e,-U(3.5)),c);
        quad(node(base+k0,s*e,0),node(base+k1,s*e,0),node(base+k1,s*e,-U(3.5)),node(base+k0,s*e,-U(3.5)),C_STONE);
      }
    } else if(alt || zone==4){          /* le altre strisce sono gia' il prato dello sfondo */
      int c= zone==4 ? (alt?C_DARK_B:C_GRASS_B) : C_GRASS_B;
      quad(node(base+k0,-w,0),node(base+k1,-w,0),bl,al,c);
      quad(ar,br,node(base+k1,w,0),node(base+k0,w,0),c);
    }
  }
  int t= sf==SF_ASPHALT?3 : sf==SF_MUD?2 : sf==SF_WOOD?4 : zone==1?1:0;
  if(n<9){
    const u8*tx=TEX(t);
    if(n<6){ V3 am=mid(al,ar), bm=mid(bl,br); tquad(bl,bm,am,al,tx,0,32); tquad(bm,br,ar,am,tx,32,64); }
    else tquad(bl,br,ar,al,tx,0,64);
  } else {
    int col= sf==SF_ASPHALT?C_ASPH_A : sf==SF_MUD?(alt?C_MUD_A:C_MUD_B) : sf==SF_WOOD?C_PLANK : (alt?C_DIRT_A:C_DIRT_B);
    quad(al,bl,br,ar,col);
  }
  if(n<10 && sf!=SF_WOOD){
    int cu=track_curve(seg); if(cu<0)cu=-cu;
    int bc= sf==SF_ASPHALT ? ((seg&1)?C_CURB_W:C_ROCK_L) : (cu>11&&zone==4)? ((seg&1)?C_CURB_R:C_CURB_W) : ((seg&1)?C_BERM:C_BERM_D);
    quad(node(base+k0,-e,0),node(base+k1,-e,0),bl,al,bc);
    quad(ar,br,node(base+k1,e,0),node(base+k0,e,0),bc);
  }
  if(n<14 && sf==SF_WOOD){                             /* parapetti del ponte */
    for(int s=-1;s<=1;s+=2){ s32 d=s*e;
      quad(node(base+k0,d,U(1.1)),node(base+k1,d,U(1.1)),node(base+k1,d,U(1.55)),node(base+k0,d,U(1.55)),C_PLANK);
      quad(node(base+k0,d,U(0.45)),node(base+k1,d,U(0.45)),node(base+k1,d,U(0.7)),node(base+k0,d,U(0.7)),C_DARK_A);
      quad(node(base+k0,d,U(1.7)),node(base+k0,d+s*U(0.45),U(1.7)),node(base+k0,d+s*U(0.45),0),node(base+k0,d,0),C_DARK_A);
    }
  }
  /* terrapieni di terra e pietra coperti d'erba lungo le prime curve veloci */
  if(n<14 && zone==1 && seg>=40 && seg<64){
    for(int s=-1;s<=1;s+=2){ s32 d=s*(HALFW+U(4.6));
      V3 a=node(base+k0,d,0), b=node(base+k1,d,0), at=node(base+k0,d+s*U(0.8),U(2.4)), bt=node(base+k1,d+s*U(0.8),U(2.4));
      if(n<9){ if(s<0) tquad(at,bt,b,a,TEX(5),0,64); else tquad(bt,at,a,b,TEX(5),0,64); }
      else quad(at,bt,b,a,alt?C_ROCK:C_ROCK_L);
    }
  }
}
static const u8 SHORE[10]={9,4,0,5,0,0,4,4,4,4};          /* Lakeside: metri di terra fra strada e acqua; 0 = ponte */
static int dkind_t;                                       /* fa scorrere i riflessi sull'acqua */
/* ---- Mountain: asfalto in quota, pareti di roccia, strapiombi, viadotto e gallerie ---- */
#define NSL 19
#define P0(d,h) node(base+k0,(d),(h))
#define P1(d,h) node(base+k1,(d),(h))
#define TUNW (HALFW+U(1.6))
#define TUNH U(6.5)
/* la facciata di roccia con la bocca ad arco, all'ingresso e all'uscita della galleria */
ROM static void portal(int i){
  s32 d=TUNW, o=d+U(0.9), W=HALFW+U(11), H=TUNH, T=U(12);
#define Q(dd,h) node(i,(dd),(h))
  tquad(Q(-W,T),Q(-o,T),Q(-o,0),Q(-W,0),TEX(3),0,64);
  tquad(Q(o,T),Q(W,T),Q(W,0),Q(o,0),TEX(3),0,64);
  tquad(Q(-o,T),Q(o,T),Q(o,H+U(1)),Q(-o,H+U(1)),TEX(3),0,64);
  for(int s=-1;s<=1;s+=2) quad(Q(s*d,H),Q(s*o,H),Q(s*o,0),Q(s*d,0),C_STONE);        /* ghiera di cemento */
  quad(Q(-o,H+U(1)),Q(o,H+U(1)),Q(o,H),Q(-o,H),C_STONE);
  for(int s=-1;s<=1;s+=2) quad(Q(s*d,H),Q(s*(d-U(2.2)),H),Q(s*d,H-U(2.2)),Q(s*d,H-U(2.2)),C_STONE);   /* angoli dell'arco */
#undef Q
}
ROM static void rock_wall(int base,int n,int k0,int k1,s32 d,s32 h,int alt){
  V3 a=P0(d,0), b=P1(d,0), at=P0(d,h), bt=P1(d,h);
  if(n<11){ if(d<0) tquad(at,bt,b,a,TEX(3),0,64); else tquad(bt,at,a,b,TEX(3),0,64); }
  else quad(at,bt,b,a,alt?C_ROCK:C_ROCK_L);
}
ROM static void mountain_slice(int base,int n,int k0,int k1,V3 al,V3 ar,V3 bl,V3 br){
  int seg=wrapn(base+k0), zone=ZONE[seg], alt=(seg>>1)&1;
  int tun=zone==2, shed=zone==7, via=zone==4;
  s32 e=HALFW+U(0.6), w=HALFW+U(13);
  int cu=track_curve(seg), acu=cu<0?-cu:cu;
  if(!tun){
    for(int s=-1;s<=1;s+=2){
      if(via || (s>0&&(zone==1||zone==3||shed))){              /* strapiombo: la valle molto piu' in basso */
        s32 far_=HALFW+U(via?60:30);
        quad(P0(s*far_,-U(8)),P1(s*far_,-U(8)),P1(s*e,-U(8)),P0(s*e,-U(8)),alt?C_RIVER_A:C_RIVER_B);
        quad(P0(s*e,0),P1(s*e,0),P1(s*e,-U(8)),P0(s*e,-U(8)),via?C_STONE:(alt?C_ROCK:C_ROCK_L));
      } else if(alt && n<15){                                  /* neve a strisce, per dare il senso della velocita' */
        if(s<0) quad(P0(-w,0),P1(-w,0),bl,al,C_SAND_B); else quad(ar,br,P1(w,0),P0(w,0),C_SAND_B);
      }
    }
  }
  if(n<9){
    const u8*tx=TEX(tun?1:via?2:0);
    if(n<6){ V3 am=mid(al,ar), bm=mid(bl,br); tquad(bl,bm,am,al,tx,0,32); tquad(bm,br,ar,am,tx,32,64); }
    else tquad(bl,br,ar,al,tx,0,64);
  } else quad(al,bl,br,ar,tun?C_ASPH_B:C_ASPH_A);
  if(n<10 && !tun && !via){
    int bc= acu>9 ? ((seg&1)?C_CURB_R:C_CURB_W) : ((seg&1)?C_BERM:C_BERM_D);
    quad(P0(-e,0),P1(-e,0),bl,al,bc);
    quad(ar,br,P1(e,0),P0(e,0),bc);
  }
  if(!tun && (zone==1||zone==3) && n<16) rock_wall(base,n,k0,k1,-(HALFW+U(3.8)),U(7.5),alt);
  if(!tun && n<12){                                            /* guardrail; sul viadotto doppio corrimano */
    for(int s=-1;s<=1;s+=2){
      if(!(via || (s>0&&(zone==1||zone==3||shed)) || (zone>=5&&acu>7&&(cu>0?-1:1)==s))) continue;
      s32 d=s*(e+U(0.3));
      quad(P0(d,U(0.55)),P1(d,U(0.55)),P1(d,U(1.2)),P0(d,U(1.2)),C_PLANK);
      quad(P0(d,U(1.2)),P0(d+s*U(0.3),U(1.2)),P0(d+s*U(0.3),0),P0(d,0),C_DARK_A);
      if(via) quad(P0(d,U(1.65)),P1(d,U(1.65)),P1(d,U(1.95)),P0(d,U(1.95)),C_STONE);
    }
  }
  if(tun){
    s32 d=TUNW, H=TUNH;
    quad(P0(-d,H),P1(-d,H),P1(d,H),P0(d,H),(seg&2)?C_DARK_B:C_DARK_A);
    for(int s=-1;s<=1;s+=2){
      V3 a=P0(s*d,0), b=P1(s*d,0), at=P0(s*d,H), bt=P1(s*d,H);
      if(n<8){ if(s<0) tquad(at,bt,b,a,TEX(4),0,64); else tquad(bt,at,a,b,TEX(4),0,64); }
      else quad(at,bt,b,a,(seg&2)?C_DARK_A:C_DARK_B);
      if(!(seg&3) && n<14){ V3 am=mid(P0(s*d,U(4.3)),P1(s*d,U(4.3))), bm=mid(P0(s*d,U(5)),P1(s*d,U(5)));
        quad(P0(s*d,U(5)),bm,am,P0(s*d,U(4.3)),C_RED_A); }          /* lampade */
    }
    if(n==NSL-1 && ZONE[wrapn(base+k1)]==2) quad(P1(-d,H),P1(d,H),P1(d,0),P1(-d,0),C_CHECK);
  }
  if(shed && n<14){                                            /* paravalanghe: roccia, tetto di travi, pali sul vuoto */
    rock_wall(base,n,k0,k1,-TUNW,U(6),alt);
    quad(P0(-TUNW,U(6)),P1(-TUNW,U(6)),P1(TUNW,U(6)),P0(TUNW,U(6)),alt?C_MUD_A:C_MUD_B);
    quad(P0(-TUNW,U(6.7)),P0(TUNW,U(6.7)),P0(TUNW,U(5.6)),P0(-TUNW,U(5.6)),C_MUD_B);
    quad(P0(TUNW-U(0.6),U(6)),P0(TUNW,U(6)),P0(TUNW,0),P0(TUNW-U(0.6),0),C_MUD_A);
  }
  for(int k=k1-1;k>=k0;k--){ int i=wrapn(base+k);             /* bocche della galleria */
    if((ZONE[i]==2)!=(ZONE[wrapn(i-1)]==2)) portal(i); }
}
/* ---- Lakeside: il lago e' a destra, a sinistra prato; ponti di legno e di pietra ---- */
/* tutta l'acqua va stesa prima: quella di un tratto vicino non deve coprire la strada piu' lontana */
ROM static void lake_water(int base,int n,int k0,int k1){
  int seg=wrapn(base+k0), zone=ZONE[seg], alt=(seg>>1)&1;
  s32 e=HALFW+U(0.6), in=SHORE[zone]?HALFW+(SHORE[zone]<<8):e, far_=HALFW+U(46);
  for(int s=-1;s<=1;s+=2){
    if(s<0 && SHORE[zone] && zone!=3){
      if(alt&&n<15) quad(P0(-HALFW-U(13),0),P1(-HALFW-U(13),0),P1(-e,0),P0(-e,0),C_SAND_B);
      continue;
    }
    s32 a=s<0?HALFW+U(6):in; if(!SHORE[zone])a=e;
    quad(P0(s*a,-U(1.2)),P1(s*a,-U(1.2)),P1(s*far_,-U(1.2)),P0(s*far_,-U(1.2)),((seg>>1)+(dkind_t>>3))&1?C_RIVER_A:C_RIVER_B);
    if(SHORE[zone]&&n<14){                                   /* la battigia e il gradino sull'acqua */
      quad(P0(s*e,0),P1(s*e,0),P1(s*a,0),P0(s*a,0),C_SAND_C);
      quad(P0(s*a,0),P1(s*a,0),P1(s*a,-U(1.2)),P0(s*a,-U(1.2)),C_ROCK);
    }
  }
}
ROM static void lake_slice(int base,int n,int k0,int k1,V3 al,V3 ar,V3 bl,V3 br){
  int seg=wrapn(base+k0), zone=ZONE[seg], sf=SURF[seg];
  s32 e=HALFW+U(0.6);
  int cu=track_curve(seg), acu=cu<0?-cu:cu;
  int wood=zone==2||zone==4, stone=zone==5;
  int t= wood?1 : sf==SF_WATER?2 : sf==SF_DIRT?3 : 0;
  if(n<9){
    const u8*tx=TEX(t);
    if(n<6){ V3 am=mid(al,ar), bm=mid(bl,br); tquad(bl,bm,am,al,tx,0,32); tquad(bm,br,ar,am,tx,32,64); }
    else tquad(bl,br,ar,al,tx,0,64);
  } else quad(al,bl,br,ar, wood?C_PLANK : sf==SF_DIRT?C_DIRT_A : sf==SF_WATER?C_WET_A : C_ASPH_A);
  if(n<10 && !wood && !stone){
    int bc= sf==SF_DIRT ? ((seg&1)?C_BERM:C_BERM_D) : acu>7 ? ((seg&1)?C_CURB_R:C_CURB_W) : ((seg&1)?C_BERM:C_BERM_D);
    quad(P0(-e,0),P1(-e,0),bl,al,bc);
    quad(ar,br,P1(e,0),P0(e,0),bc);
  }
  if((wood||stone) && n<16){
    for(int s=-1;s<=1;s+=2){ s32 d=s*e;
      quad(P0(d,0),P1(d,0),P1(d,-U(1.2)),P0(d,-U(1.2)),wood?C_MUD_B:C_STONE);
      if(stone){                                               /* parapetto di pietra */
        if(n<8){ if(s<0) tquad(P0(d,U(1.3)),P1(d,U(1.3)),P1(d,0),P0(d,0),TEX(4),0,64); else tquad(P1(d,U(1.3)),P0(d,U(1.3)),P0(d,0),P1(d,0),TEX(4),0,64); }
        else quad(P0(d,U(1.3)),P1(d,U(1.3)),P1(d,0),P0(d,0),C_STONE);
        quad(P0(d,U(1.3)),P1(d,U(1.3)),P1(d+s*U(0.5),U(1.3)),P0(d+s*U(0.5),U(1.3)),C_WHITE);
      } else {                                                 /* corrimano e pali di legno */
        quad(P0(d,U(1.25)),P1(d,U(1.25)),P1(d,U(1.6)),P0(d,U(1.6)),C_PLANK);
        quad(P0(d,U(0.55)),P1(d,U(0.55)),P1(d,U(0.8)),P0(d,U(0.8)),C_MUD_A);
        quad(P0(d,U(1.8)),P0(d+s*U(0.4),U(1.8)),P0(d+s*U(0.4),0),P0(d,0),C_MUD_B);
      }
    }
  } else if(n<12 && (zone==1||zone==8) && acu>3){              /* guardrail lungo il lago */
    s32 d=e+U(0.5);
    quad(P0(d,U(0.55)),P1(d,U(0.55)),P1(d,U(1.15)),P0(d,U(1.15)),C_WHITE);
    quad(P0(d,U(1.15)),P0(d+U(0.3),U(1.15)),P0(d+U(0.3),0),P0(d,0),C_STONE);
  }
}
/* ---- la strada, dal fondo verso la camera ---- */

static const u8 OFF[NSL+1]={0,1,2,3,4,5,6,7,8,10,12,14,16,19,22,25,28,31,35,40};
typedef struct { V3 l,r; } Edge2;
__attribute__((noinline)) static void draw_world(int base){
  Edge2*const e=(Edge2*)0x02031000;              /* in EWRAM: lascia spazio allo stack */
  for(int k=0;k<=NSL;k++){ e[k].l=node(base+OFF[k],-HALFW,0); e[k].r=node(base+OFF[k],HALFW,0); }
  if(GFX->theme==3) for(int n=NSL-1;n>=0;n--) lake_water(base,n,OFF[n],OFF[n+1]);
  for(int n=NSL-1;n>=0;n--){
    int k0=OFF[n],k1=OFF[n+1]; int seg=wrapn(base+k0), zone=ZONE[seg];
    V3 al=e[n].l,ar=e[n].r,bl=e[n+1].l,br=e[n+1].r;
    int alt=(seg>>1)&1;
    if(!(al.z<NEARZ&&ar.z<NEARZ&&bl.z<NEARZ&&br.z<NEARZ)){
      if(GFX->theme==1) forest_slice(base,n,k0,k1,al,ar,bl,br); else if(GFX->theme==2) mountain_slice(base,n,k0,k1,al,ar,bl,br); else if(GFX->theme==3) lake_slice(base,n,k0,k1,al,ar,bl,br); else {
      /* terreno ai lati: erba nell'oasi, roccia nel canyon, chiazze di sabbia altrove */
      int side=-1;
      if(zone==3) side=alt?C_GRASS_A:C_GRASS_B; else if(zone==2) side=alt?C_RED_A:C_RED_B;
      else if(seg&1) side=C_SAND_B;
      if(side>=0 && n<15){
        s32 w=(zone==2||zone==3)?HALFW+U(13):HALFW+U(3.5);
        quad(node(base+k0,-w,0),node(base+k1,-w,0),bl,al,side);
        quad(ar,br,node(base+k1,w,0),node(base+k0,w,0),side);
      }
      /* fondo stradale */
      static const u8 RT[6]={0,0,3,1,4,0};
      int wet=SURF[seg]==SF_WATER, t=wet?2:RT[zone];
      if(n<9){
        const u8*tx=TEX(t);
        if(n<6){ V3 am=mid(al,ar), bm=mid(bl,br);
          tquad(bl,bm,am,al,tx,0,32); tquad(bm,br,ar,am,tx,32,64); }
        else tquad(bl,br,ar,al,tx,0,64);
      } else {
        int col= wet?(alt?C_WET_A:C_WET_B): zone==2?C_RED_A: zone==4?C_DARK_A:(alt?C_DIRT_A:C_DIRT_B);
        quad(al,bl,br,ar,col);
      }
      if(n<12){
        int cu=track_curve(seg); if(cu<0)cu=-cu;
        int bc= (cu>9&&zone!=3)? ((seg&1)?C_CURB_R:C_CURB_W) : ((seg&1)?C_BERM:C_BERM_D);
        quad(node(base+k0,-HALFW-U(0.6),0),node(base+k1,-HALFW-U(0.6),0),bl,al,bc);
        quad(ar,br,node(base+k1,HALFW+U(0.6),0),node(base+k0,HALFW+U(0.6),0),bc);
      }
      }
      if(seg==0 && n<14) for(int x=0;x<8;x+=1){ s32 a=-HALFW+x*(HALFW>>2), st=HALFW>>2;
        quad(node(0,a,0),node(0,a+st,0),node(0,a+st,0),node(0,a,0),C_WHITE);
        V3 p0=node(0,a,8),p1=node(0,a+st,8);
        V3 q0={p0.x,p0.y,p0.z+U(1),0,0},q1={p1.x,p1.y,p1.z+U(1),0,0};
        quad(p0,q0,q1,p1,(x&1)?C_WHITE:C_CHECK); }
      /* pareti del canyon */
      if(zone==2 && GFX->theme==0){
        for(int s=-1;s<=1;s+=2){
          s32 d=s*(HALFW+U(5));
          V3 a=node(base+k0,d,0), b=node(base+k1,d,0), at=node(base+k0,d+s*U(1),U(5.5)), bt=node(base+k1,d+s*U(1),U(5.5));
          if(n<10){ if(s<0) tquad(at,bt,b,a,TEX(5),0,64); else tquad(bt,at,a,b,TEX(5),0,64); }
          else quad(at,bt,b,a,alt?C_ROCK:C_ROCK_L);
        }
      }
    }
    for(int k=k1-1;k>=k0;k--){ if(k<(GFX->theme?30:36)) scenery(wrapn(base+k),k); }
  }
}
/* ---- cielo e terreno ---- */
static void dma16(const void*s,void*d,int n){
  REG32(0x040000D4)=(u32)s; REG32(0x040000D8)=(u32)d; REG32(0x040000DC)=0x80000000u|n;
}
__attribute__((noinline)) static void background(int yaw,int cseg){
  int ground_=GFX->theme==2&&ZONE[cseg]==4?C_RIVER_B:GFX->theme==3&&!SHORE[ZONE[cseg]]?C_RIVER_B:C_SAND_A;          /* sul viadotto sotto c'e' solo la valle */
  int hz=80-bdiv(FOC*sp_,cp_);
  int off=(yaw&1023)&~1;
  for(int y=0;y<hz;y++){
    int row_=y+52-hz; if(row_<0){ fill_span(y,0,240,C_SKYTOP); continue; }
    const u8*row=PANOD+row_*1024;
    int n=1024-off; if(n>240)n=240;
    dma16(row+off,fb+y*120,n>>1);
    if(n<240) dma16(row,fb+y*120+(n>>1),(240-n)>>1);
  }
  for(int y=hz;y<160;y++) fill_span(y,0,240,ground_);
}
/* ---- ombra proiettata: scurisce quello che c'e' sotto, terreno o acqua ---- */
__attribute__((noinline)) static void shade_span(int y,int x0,int x1){
  if(y<0||y>=160)return; if(x0<0)x0=0; if(x1>240)x1=240;
  u16*row=fb+y*120; int x=x0;
  if(x<x1&&(x&1)){ u16 v=row[x>>1]; row[x>>1]=(v&255)|(SHADE[v>>8]<<8); x++; }
  for(;x+1<x1;x+=2){ u16 v=row[x>>1]; row[x>>1]=SHADE[v&255]|(SHADE[v>>8]<<8); }
  if(x<x1){ u16 v=row[x>>1]; row[x>>1]=SHADE[v&255]|(v&0xff00); }
}
ROM static void shadow(int cx,int cy,int rx,int ry){
  static const u8 ELL[17]={255,254,253,251,247,243,236,229,221,211,199,184,168,148,123,90,40};  /* sqrt(1-(i/16)^2) */
  if(ry<1)ry=1;
  for(int dy=-ry;dy<=ry;dy++){
    int k=bdiv((dy<0?-dy:dy)*16,ry+1), w=(rx*ELL[k])>>8;
    shade_span(cy+dy,cx-w,cx+w);
    if(k<10){ int c=(w*11)>>4; shade_span(cy+dy,cx-c,cx+c); }          /* cuore piu' scuro */
  }
}
/* ombra dell'auto del giocatore: segue la linea d'appoggio del fotogramma, fino alla ruota anteriore.
   left, top: angolo dello sprite 128x64 sullo schermo. */
ROM static void footshadow(const u8*ft,int left,int top){
  int x0=0,x1=127; while(x0<127&&!ft[x0])x0++; while(x1>x0&&!ft[x1])x1--;
  for(int r=48;r<=65;r++){
    int a=x0,b=x1; while(a<=b&&ft[a]+3<r)a++; while(b>=a&&ft[b]+3<r)b--;
    if(a>b)continue;
    int t=r>=64?5:r>=62?2:r==48?3:0;                                 /* angoli smussati */
    shade_span(top+r,left+a-2+t,left+b+3-t);
    if(r>=55&&b-a>16) shade_span(top+r,left+a+6,left+b-5);          /* cuore piu' scuro */
  }
}
/* lo stesso per gli avversari: la figura e' centrata in (cx,cy) e larga dw punti invece di 128 */
ROM static void rivshadow(const u8*ft,int cx,int cy,int dw){
  int x0=0,x1=127; while(x0<127&&!ft[x0])x0++; while(x1>x0&&!ft[x1])x1--;
  int k=bdiv(128<<8,dw), m=dw>>5, a=x0, b=x1;                       /* righe dell'immagine per riga di schermo, 8.8 */
  for(int y=cy+((15*dw)>>7);y<=cy+((33*dw)>>7);y++){
    int r=32+(((y-cy)*k)>>8);
    while(a<=b&&ft[a]+3<r)a++; while(b>=a&&ft[b]+3<r)b--;
    if(a>b)break;
    int t=(r>=64?5:r>=62?2:0)*dw>>7, l=cx+(((a-66)*dw)>>7)+t, q=cx+(((b-61)*dw)>>7)-t;
    shade_span(y,l,q);
    if(b-a>16) shade_span(y,l+m,q-m);                              /* cuore piu' scuro */
  }
}
/* ---- acqua: ventagli di spruzzi ai lati, gocce che ricadono ---- */
#define NDROP 72
typedef struct { short x,y,vx,vy; u8 life,col; } Drop;
#define drop ((Drop*)0x02030800)                                   /* in EWRAM: lascia spazio allo stack */
static int dnext, dkind; static u32 seed=12345;
static inline int rnd(int n){ seed=seed*1103515245+12345; return ((seed>>16)&0x7fff)*n>>15; }
ROM static void splash_emit(int x,int y,int side,int power){
  int i=dnext; dnext=(dnext+1)%NDROP;
  drop[i].x=(x+rnd(9)-4)<<4; drop[i].y=(y-rnd(6))<<4;
  drop[i].vx=side*(8+rnd(40)); drop[i].vy=-(16+rnd(power));
  drop[i].life=14+rnd(14); drop[i].col=dkind*3+rnd(3);
}
ROM static void drops_step(void){
  for(int i=0;i<NDROP;i++) if(drop[i].life){ drop[i].life--;
    drop[i].x+=drop[i].vx; drop[i].y+=drop[i].vy; drop[i].vy+=3; }
}
ROM static void drops_draw(void){
  for(int i=0;i<NDROP;i++) if(drop[i].life){
    int x=drop[i].x>>4, y=drop[i].y>>4; if(x<0||x>237||y<0||y>156)continue;
    int cl=drop[i].col, n=drop[i].life>12?3:2;
    int c= cl<3 ? (cl==2?C_WET_B:C_WHITE) : cl<6 ? (cl==5?C_MUD_A:C_MUD_B) : (cl==8?C_DARK_B:C_GRASS_A);
    for(int k=0;k<n;k++) fill_span(y+k,x+(k==0),x+n-(k==n-1&&n>2),c);
  }
}
/* ventaglio d'acqua largo w con la base in (x,y) */
ROM static void spray(int x,int y,int w,int frame){
  const Img*m=&PART[4+(frame&3)]; if(w<6)return;
  int h=bdiv(w*m->h,m->w)+(w>>3);
  sprite(m->p,m->w,m->h,x-w/2,y-h,w,h,bdiv(m->w<<16,w),bdiv(m->h<<16,h));
}
/* ---- auto e polvere: sprite hardware ---- */
#define OAM ((volatile u16*)0x07000000)
#define OBJTILES ((u8*)0x06014000)
#define oam ((u16*)0x02030000)          /* 1 KB: in EWRAM, per lasciare spazio allo stack */
static struct { const u8*src; u8*dst; int bytes; } job[12];
static const u8*loaded[8];
static int njob,nobj,naff;
static void dma32(const void*s,void*d,int bytes){
  REG32(0x040000D4)=(u32)s; REG32(0x040000D8)=(u32)d; REG32(0x040000DC)=0x84000000u|(bytes>>2);
}
static void load(int slot,const u8*src,int tile,int bytes){
  if(loaded[slot]==src)return;
  loaded[slot]=src; job[njob].src=src; job[njob].dst=OBJTILES+(tile-512)*32; job[njob].bytes=bytes; njob++;
}
static void obj_begin(void){ for(int i=0;i<128;i++)oam[i*4]=0x200; nobj=0; naff=0; njob=0; }
static void obj_add(int a0,int a1,int a2){ oam[nobj*4]=a0; oam[nobj*4+1]=a1; oam[nobj*4+2]=a2; nobj++; }
static int affine(int pa){ oam[naff*16+3]=pa; oam[naff*16+7]=0; oam[naff*16+11]=0; oam[naff*16+15]=pa; return naff++; }
static void obj_flush(void){
  for(int i=0;i<njob;i++) dma32(job[i].src,job[i].dst,job[i].bytes);
  dma32(oam,(void*)OAM,1024);
}
/* le 16 tavolozze sprite sono tutte occupate. La 8 e' della WR-C (un colore solo); la 0 fa da HF-4 bianca e la
   prende in prestito il giocatore quando guida la HF-S o la GT-ST bianca. color = colore + 8*modello */
#define WRC_BANK 8
static inline int objbank(int color){
  if(color>=24)return WRC_BANK;
  return color>=16||color==8?0:color; }
ROM static void car3pal(int model,int car){
  static int cur=-1; int want= model==2?car : model==1&&car==0?6 : -1;
  if(want==cur)return; cur=want;
  const u16*p= want<0?OBJPAL : want==6?OBJPAL+8*16 : CAR3PAL+want*16;
  for(int i=0;i<16;i++)((volatile u16*)0x05000200)[i]=p[i];
}
static void player_obj(int ix,int pal,int sx,int sy){
  load(0,CARPL+ix*4096,512,4096);                        /* pal: colore + 8*modello */
  obj_add((sy-62)&255, ((sx-64)&511)|(3<<14), 512|(objbank(pal)<<12));
  obj_add((sy-62)&255, (sx&511)|(3<<14), 576|(objbank(pal)<<12));
}
/* avversari: i tre piu' vicini a figura grande, altri tre piccoli */
__attribute__((noinline)) static void rivals_obj(const Race*r,int camyaw){
  V3 p[NCAR]; int ang[NCAR], ord[NCAR], n=0;
  for(int i=1;i<NCAR;i++){
    const Car*c=&r->c[i];
    s32 rel=c->s-r->c[0].s; rel%=TRACKL; if(rel>TRACKL/2)rel-=TRACKL; if(rel<-TRACKL/2)rel+=TRACKL;
    if(rel>U(130)||rel<-U(3))continue;
    s32 x,y,z; int h; track_point(c->s,c->d,&x,&y,&z,&h);
    p[i]=view(x,y,z); if(p[i].z<U(3.5)||p[i].z>U(120))continue;
    ang[i]=h+(c->psi>>16)-camyaw - bdiv(p[i].x*163,p[i].z);
    int k=n++; while(k>0 && p[ord[k-1]].z>p[i].z){ ord[k]=ord[k-1]; k--; } ord[k]=i;
  }
  int big=1, small=0;
  for(int k=0;k<n;k++){
    int i=ord[k]; const Car*c=&r->c[i]; s32 s[2]; project(&p[i],s);
    int sx=s[0]>>8, sy=s[1]>>8, pal=c->color;
    int a=((ang[i]+512)&1023)-512, m=a<0?-a:a;
    int v= m<28?0: m<92?1: m<162?2: m<228?3:4; if(a<0&&v) v+=4;
    int dw=bdiv(U(5.0)*FOC,p[i].z)&~1; if(dw<8)continue; if(dw>240)dw=240;
    int dh=dw>>1, cy=sy-dh+2+(dh>>1);                /* le ruote poggiano sul fondo dell'immagine */
    if(sx+dw/2<0||sx-dw/2>240||cy-dh/2>160)continue;
    if((dw>70&&big<3)||small<3){
      if(SURF[(c->s>>10)%NSEG]==SF_WATER){ spray(sx-dw/4,sy+2,dw*3/8,(r->t>>2)+i); spray(sx+dw/4,sy+2,dw*3/8,(r->t>>2)+i+2); }
      if(dw>=24) rivshadow(RIVFOOT+((pal>>3)*9+v)*128,sx,cy,dw>128&&!(dw>70&&big<3)?128:dw); else shadow(sx,sy-dw/48,(dw*(m>100?36:27))/100,dw/20); }
    if(dw>70 && big<3){
      int tile=512+big*128; load(big,CARBIG+((pal>>3)*9+v)*4096,tile,4096); big++;
      int mm=affine(bdiv(128<<8,dw));
      for(int h=0;h<2;h++){ int cx=sx+(h?dw/4:-dw/4);
        obj_add(((cy-64)&255)|0x300, ((cx-64)&511)|(mm<<9)|(3<<14), (tile+h*64)|(objbank(pal)<<12)); }
    } else if(small<3){
      if(dw>128)dw=128;
      int tile=896+small*32; load(3+small,CARSMALL+((pal>>3)*9+v)*1024,tile,1024); small++;
      int mm=affine(bdiv(64<<8,dw));
      obj_add(((cy-32)&255)|0x300|(1<<14), ((sx-64)&511)|(mm<<9)|(3<<14), tile|(objbank(pal)<<12));
    }
  }
}
/* ---- testo e riquadri ---- */
ROM static int width(const Font*f,const char*s){
  int n=0; for(;*s;s++){ int k=*s-32; n+= (*s==' '||!f->w[k])? f->space+1 : f->w[k]-2; } return n;
}
ROM static void text(int x,int y,const char*s,const Font*f,int st,int sc){
  for(;*s;s++){
    int k=*s-32;
    if(*s==' '||!f->w[k]){ x+=(f->space+1)*sc; continue; }
    int w=f->w[k], h=f->h; const u8*g=f->data+f->off[k];
    u32 hi=UI_OUT|(st<<8)|((st+2)<<16), lo=UI_OUT|((st+1)<<8)|((st+2)<<16);
    int m=h/2; glyph(x,y,w,m,g,hi,sc); glyph(x,y+m*sc,w,h-m,g+m*w,lo,sc);
    x+=(w-2)*sc;
  }
}
static void center(int y,const char*s,const Font*f,int st,int sc){ text(120-width(f,s)*sc/2,y,s,f,st,sc); }
static void right(int x,int y,const char*s,const Font*f,int st){ text(x-width(f,s),y,s,f,st,1); }
ROM static void slant(int x0,int y0,int x1,int y1,int col,int k){
  for(int y=y0;y<y1;y++){ int o=(y1-1-y)>>k; fill_span(y,x0+o,x1+o,col); }
}
ROM static void panel(int x0,int y0,int x1,int y1){
  slant(x0,y0,x1,y1,UI_PANEL,3);
  int o=(y1-y0)>>3;
  for(int y=y0;y<y1;y++){ int d=(y1-1-y)>>3; fill_span(y,x0+d,x0+d+3,UI_RED); }
  fill_span(y0,x0+o,x1+o,ST_GOLD); fill_span(y0+1,x0+o,x1+o,ST_GOLD+1);
  fill_span(y1-1,x0,x1,UI_RED);
}
ROM static char*num(char*d,int v,int digits){ for(int i=digits-1;i>=0;i--){ d[i]='0'+v%10; v/=10; } d[digits]=0; return d; }
ROM static void timestr(char*s,int f){ int cc=(f%60)*100/60, sec=f/60; if(sec>599)sec=599;
  num(s,sec/60,1); s[1]='\''; num(s+2,sec%60,2); s[4]='"'; num(s+5,cc,2); }
static const char*const NOTENAME[15]={"EASY LEFT","EASY RIGHT","MEDIUM LEFT","MEDIUM RIGHT","HAIRPIN LEFT","HAIRPIN RIGHT",
  "JUMP","WATER","STRAIGHT","HARD LEFT","HARD RIGHT","CHICANE","TUNNEL","OVER BRIDGE","FLAT OUT"};
ROM static void hud(const Race*r,int rpm){
  const Car*c=&r->c[0]; char s[24];
  /* tempo rimasto, grande al centro */
  { int sec=(r->left+59)/60; if(sec>99)sec=99;
    center(1,"TIME",&F_SMALL,ST_WHITE,1); num(s,sec,2); center(9,s,&F_BIG,sec<=10&&(r->left&16)?ST_PINK:ST_GOLD,1); }
  int pos=race_pos(r);
  num(s,pos,pos>9?2:1); text(3,2,s,&F_BIG,ST_GOLD,1);
  text(3+width(&F_BIG,s)+1,8,"/15",&F_SMALL,ST_WHITE,1); text(3,19,"POS",&F_SMALL,ST_CYAN,1);
  { char g[]="LAP 1/3"; g[4]='1'+(r->lap<LAPS?r->lap:LAPS-1); right(237,2,g,&F_MENU,ST_WHITE); }
  timestr(s,r->t-r->lapstart); right(237,16,s,&F_SMALL,ST_CYAN);
  /* contagiri, marcia e velocita' */
  blit(&DIALS[0],192,112);
  { int a=640-((rpm*27*1024)/3600); s32 cx=(192+23)<<14, cy=(112+23)<<14;
    for(int k=2;k<19;k++){ int x=(cx+CS(a)*k)>>14, y=(cy-SN(a)*k)>>14; fill_span(y,x,x+2,UI_RED); } }
  int kmh=(c->v*300)>>16; num(s,kmh,3); right(190,135,s,&F_BIG,ST_WHITE); right(190,151,"KM/H",&F_SMALL,ST_CYAN);
  { char g[2]={'1'+c->gear,0}; slant(141,136,155,156,UI_PANEL,3); text(145,139,g,&F_MENU,ST_GOLD,1); }
  /* mappa con le auto */
  sprite(MINIRAM,56,40,3,117,56,40,65536,65536);
  for(int i=NCAR-1;i>=0;i--){ int sg=(r->c[i].s>>10)%NSEG;
    int px=3+MINIXY[sg*2], py=117+MINIXY[sg*2+1];
    if(i) fill_span(py,px,px+2,UI_RED);
    else for(int k=-1;k<3;k++) fill_span(py+k,px-1,px+3,(k==-1||k==2)?UI_OUT:ST_GOLD); }
}
static void picture(const u8*img){ REG32(0x040000D4)=(u32)img; REG32(0x040000D8)=(u32)fb; REG32(0x040000DC)=0x84000000u|9600; }
static const u16*curpal;
static void palette(const u16*p){ if(p==curpal)return; curpal=p; for(int i=0;i<240;i++)PAL[i]=p[i]; }
static void vsync(void){
  while(REG(0x04000006)>=160){}
  while(REG(0x04000006)<160){}
}
enum { S_TITLE, S_MENU, S_HELP, S_RACE, S_PAUSE, S_INTRO, S_INFO, S_MODE, S_UNLOCK, S_PASS };
/* ---- WR-C: SELECT tre volte di fila apre la schermata della password ---- */
ROM static int select3(int b){
  static int n;
  if(!b)return 0;
  if(b!=K_SEL){ n=0; return 0; }
  if(++n<3)return 0;
  n=0; return 1;
}
static const u8 PASSWORD[10]={0,0,7,3,7,3,5,9,6,3};
ROM static int pass_ok(const u8*d){ for(int i=0;i<10;i++) if(d[i]!=PASSWORD[i])return 0; return 1; }
/* msg: 0 si sta scrivendo, 1 sbagliata, 2 accettata */
ROM static void pass_screen(const u8*d,int cur,int msg_,int blink){
  picture(SCR_PASS);
  for(int i=0;i<10;i++){
    int x=47+i*13+(i>=3?8:0)+(i>=6?8:0); char t[2]={'0'+d[i],0};
    if(i==cur&&msg_!=2){ fill_span(79,x,x+12,ST_GOLD); fill_span(80,x,x+12,ST_GOLD);
      fill_span(98,x,x+12,ST_GOLD); fill_span(99,x,x+12,ST_GOLD); }
    text(x+6-width(&F_MENU,t)/2,82,t,&F_MENU,i==cur&&msg_!=2?ST_GOLD:ST_WHITE,1); }
  if(msg_==2) center(105,"WR-C UNLOCKED!",&F_MENU,ST_GOLD,1);
  else if(msg_==1) center(105,"WRONG CODE",&F_MENU,ST_PINK,1);
  else center(107,"ARROWS  A OK  B BACK",&F_SMALL,ST_CYAN,1);
  if(msg_==2&&(blink&32)) center(146,"PRESS A",&F_MENU,ST_GOLD,1);
}
/* ---- intro: l'auto arriva lungo la strada, prende la curva in primo piano, poi entra il logo ---- */
#define I_S0 196                 /* tratto da cui guarda la telecamera: la discesa nell'oasi */
#define I_FLASH 205
#define I_LOGO 215
#define I_END 330
static inline int lerp(int a,int b,int t,int n){ return a+bdiv((b-a)*t,n); }
ROM static void intro_scene(void){        /* lo sfondo si calcola una volta sola */
  s32 x,y,z; int h; track_point((s32)I_S0*SEGL,U(1.5),&x,&y,&z,&h);
  camx=x; camz=z; camyy=y+U(2.6); int yaw=h&1023;
  cs_=CS(yaw); sn_=SN(yaw); cp_=CS(PITCH); sp_=SN(PITCH);
  background(yaw,I_S0); draw_world(I_S0);
  REG32(0x040000D4)=(u32)fb; REG32(0x040000D8)=(u32)INTROBG; REG32(0x040000DC)=0x84000000u|9600;
}
/* traiettoria dell'intro: (istante, centro, base, altezza dell'auto); curva continua fra i punti */
static const short IK[10][4]={{0,196,56,11},{30,180,62,17},{58,156,75,28},{82,134,99,46},{104,126,125,68},
  {124,124,146,86},{144,108,155,94},{164,58,157,98},{184,-48,158,100},{204,-190,159,102}};
ROM static void intro_at(int t,int*cx,int*base,int*h){
  int i=0; while(i<8&&t>=IK[i+1][0])i++;
  int t0=IK[i][0], d=IK[i+1][0]-t0, u=bdiv((t-t0)<<8,d); if(u>256)u=256; if(u<0)u=0;
  int u2=(u*u)>>8, u3=(u2*u)>>8, out[3];
  for(int k=1;k<4;k++){
    int p0=IK[i][k], p1=IK[i+1][k];
    int m0= i? bdiv((p1-IK[i-1][k])*d,IK[i+1][0]-IK[i-1][0]) : p1-p0;
    int m1= i<8? bdiv((IK[i+2][k]-p0)*d,IK[i+2][0]-t0) : p1-p0;
    out[k-1]=((2*u3-3*u2+256)*p0+(u3-2*u2+u)*m0+(3*u2-2*u3)*p1+(u3-u2)*m1)>>8;
  }
  *cx=out[0]; *base=out[1]>159?159:out[1]; *h=out[2];
}
/* uno sbuffo lasciato a terra: nasce piccolo, si allarga, sale e sparisce */
ROM static void puff(int born,int t,int side){
  int age=t-born; if(born<0||age<0||age>=34)return;
  int cx,base,h; intro_at(born,&cx,&base,&h);
  int wet=born<62, w=(h*(wet?11:9)/16)*(16+age)/28; if(age>24) w=w*(34-age)/10; if(w<5)return;
  const Img*m=&PART[(wet?4:0)+((age>>3)&3)];
  int ph=bdiv(w*m->h,m->w), x=cx+(born<120?side*h/2:h/2+side*h/4)-w/2, y=base-ph+2-(age>>2);
  sprite(m->p,m->w,m->h,x,y,w,ph,bdiv(m->w<<16,w),bdiv(m->h<<16,ph));
}
ROM static void intro_car(int t,int frame){
  int cx,base,h; intro_at(t,&cx,&base,&h);
  int f= t<62?0: t<116?1: t<150?2:3;
  const Img*m=&INCAR[f]; if(h<4)return;
  int dh=h, dw=bdiv(h*m->w,m->h);
  int first=(t-34)/7*7;
  for(int b=first;b<=t-4;b+=7) puff(b,t,(b/7&1)?1:-1);              /* scia dietro l'auto */
  int bob=(frame&4)&&h>30?1:0;
  shadow(cx+dw/24,base-h/20,(dw*12)/25,h/8+1);
  if(cx+dw/2>0) sprite(m->p,m->w,m->h,cx-dw/2,base-dh+bob,dw,dh,bdiv(m->w<<16,dw),bdiv(m->h<<16,dh));
  if(h>24){                                                        /* getto davanti alle ruote */
    int w=h*(t>=144?13:9)/20; const Img*p=&PART[(t<62?4:0)+((t>>3)&3)]; int ph=bdiv(w*p->h,p->w);
    for(int k=-1;k<=1;k+=2){ int x=cx+k*(dw*3/10)-w/2+(t>=144?w/2:0);
      sprite(p->p,p->w,p->h,x,base-ph+5,w,ph,bdiv(p->w<<16,w),bdiv(p->h<<16,ph)); } }
}
ROM static void intro_logo(int k){            /* il logo piomba al suo posto, con un rimbalzo */
  static const u16 ZOOM[12]={560,500,444,392,344,300,268,246,238,244,252,256};
  int i=k>>2; int z=i<12?ZOOM[i]:256;
  int dw=(LOGOW*z)>>8, dh=(LOGOH*z)>>8;
  sprite(LOGOIMG,LOGOW,LOGOH,120-dw/2,5+LOGOH/2-dh/2,dw,dh,bdiv(LOGOW<<16,dw),bdiv(LOGOH<<16,dh));
}
static const char*const CNAME[6]={"WHITE","GREEN","GOLD","PURPLE","ORANGE","BLACK"};
/* colore + 8*modello; gli avversari sono meta' HF-4 e meta' GT-ST. La HF-S e' solo del giocatore */
static void paint(Race*g,int model,int car){
  g->c[0].color=model*8+(model==3?0:car);
  int skip=model==2?0:model==3?-1:car;       /* la HF-S usa la tavolozza 0: gli avversari non la toccano */
  g->c[1].color=24;                          /* il primo avversario e' sempre la WR-C */
  for(int i=2,k=0;i<NCAR;i++,k++){ if(k%6==skip)k++; int m=(i^model)&1; if(k%6==0)m=0;   /* bianca: solo HF-4 */
    g->c[i].color=m*8+k%6; }
}
ROM static void info_screen(void){
  static const struct { short y; const char*s; const u8 st; } L[9]={
    {29,"A HOMEBREW BY GBA REVIVE PROJECT",0},{45,"UNOFFICIAL FAN GAME",1},{55,"FREE - NOT FOR SALE",1},
    {71,"INSPIRED BY SEGA RALLY.",0},{81,"NOT AFFILIATED WITH OR ENDORSED BY",0},{91,"SEGA, NINTENDO, ANY CAR MAKER",0},
    {101,"OR SPONSOR.",0},{115,"ALL TRADEMARKS BELONG TO",0},{125,"THEIR RESPECTIVE OWNERS.",0}};
  picture(SCR_HELP);
  panel(2,5,236,155);
  center(10,"GBA RALLY",&F_BIG,ST_GOLD,1);
  for(int i=0;i<9;i++) center(L[i].y,L[i].s,&F_SMALL,i==0?ST_CYAN:L[i].st?ST_GOLD:ST_WHITE,1);
  center(141,"B BACK",&F_SMALL,ST_CYAN,1);
}
/* primi tre per passare al circuito seguente; al bonus si arriva solo da primi. -1: la corsa finisce qui */
ROM static int arcade_next(int stage,const Race*g){
  if(!g->c[0].finish||g->over)return -1;
  int p=race_pos(g), n=stage+1;
  if(n>=NSTAGE)return -1;
  return p<=(STAGES[n].bonus?1:3)?n:-1;
}
static char*cat_(char*d,const char*a){ while(*a)*d++=*a++; *d=0; return d; }
ROM static void arcade_result(int stage,const Race*g){
  char t[32]; const char*l1,*l2="";
  int p=race_pos(g), n=arcade_next(stage,g), last=stage+1>=NSTAGE||STAGES[stage+1].bonus;
  if(g->over){ l1="TIME OVER"; }
  else if(STAGES[stage].bonus){ l1=p==1?"LAKESIDE CHAMPION!":"ARCADE CLEAR!"; }
  else if(n>=0){ l1=STAGES[n].bonus?"BONUS STAGE UNLOCKED!":"QUALIFIED!"; cat_(cat_(t,"NEXT STAGE: "),STAGES[n].name); l2=t; }
  else if(p>3){ l1="TOP 3 NEEDED TO GO ON"; }
  else { l1="ARCADE CLEAR!";
    if(stage+1<NSTAGE) l2="WIN TO UNLOCK THE BONUS";
    else if(last&&NSTAGE<4) l2="MORE STAGES COMING SOON"; }
  center(100,l1,&F_SMALL,ST_GOLD,1); center(113,l2,&F_SMALL,ST_CYAN,1);
}
/* il Konami Code: 2 = completato, 1 = tasto da non passare al menu (B e A finali) */
ROM static int konami(int b){
  static const u8 SEQ[10]={K_UP,K_UP,K_DOWN,K_DOWN,K_LEFT,K_RIGHT,K_LEFT,K_RIGHT,K_B,K_A};
  static int k;
  if(!b)return 0;
  if(b==SEQ[k]){ if(++k==10){ k=0; return 2; } return k==9; }
  k= b==K_UP ? (k==2?2:1) : 0; return 0;
}
static inline int bmod6(int v){ return v>=6?v-6:v; }
/* porta in memoria il circuito scelto: percorso, grafica, mappa */
ROM static void load_stage(int n){
  TRK=STAGES[n].trk; GFX=STAGES[n].gfx; curpal=0;
  for(int i=0;i<GFX->ntex*4096/4;i++) ((u32*)TEXRAM)[i]=((const u32*)TEXD)[i];
  for(int i=0;i<56*40;i+=2){ int a=MINI[i],b=MINI[i+1];
    a= a==2?C_WHITE:a==1?UI_OUT:0; b= b==2?C_WHITE:b==1?UI_OUT:0;
    *(volatile u16*)(MINIRAM+i)=a|(b<<8); }
}
/* ---- apertura: il contorno rosso si disegna, poi "GBA" e "REVIVE PROJECT" ---- */
ROM static void plot2(int pos,int c){
  volatile u16*p=(volatile u16*)0x06000000+(pos>>1); u16 v=*p;
  *p=(pos&1)?(v&255)|(c<<8):(v&0xff00)|c;
}
static inline u16 rgb5(int r,int g,int b,int k){ return ((r*k)>>8)>>3|((((g*k)>>8)>>3)<<5)|((((b*k)>>8)>>3)<<10); }
ROM static void ramps(int kr,int kg,int kv){              /* luminosita' 0..256 di contorno, GBA, scritta */
  for(int i=0;i<16;i++){
    PAL[i]=rgb5(i*228/15,i*3/15,i*19/15,kr);
    PAL[16+i]=rgb5(i*17,i*17,i*17,kg); PAL[32+i]=rgb5(i*17,i*17,i*17,kv); }
  PAL[48]=rgb5(255,190,180,kr);                           /* punta luminosa del tratto */
}
ROM static int fade(int f,int from,int len){ int t=f-from; return t<=0?0:t>=len?256:bdiv(t<<8,len); }
ROM static void splash(void){
  #define S_DRAW 12
  #define S_DLEN 34
  for(int i=0;i<240*160/2;i++) ((volatile u16*)0x06000000)[i]=0;
  ramps(256,0,0); vsync(); REG(0x04000000)=4|0x400;
  int head=0, tail=0, n=SPL_N[0], prev=0x3ff, shown=0;
  for(int f=0;f<196;f++){
    vsync();
    int keys=(~REG(0x04000130))&0x3ff;
    if(f>15 && f<172 && (keys&~prev&(K_A|K_START))) f=172;      /* si puo' saltare */
    prev=keys;
    int kr=256-fade(f,176,18);
    ramps(kr,(fade(f,S_DRAW+S_DLEN,12)*kr)>>8,(fade(f,S_DRAW+S_DLEN+16,18)*kr)>>8);
    if(!shown){ shown=1;                                        /* le scritte ci sono gia', ancora nere */
      for(int i=0;i<SPL_N[1];i++) plot2(SPL_GPOS[i],SPL_GCOL[i]);
      for(int i=0;i<SPL_N[2];i++) plot2(SPL_VPOS[i],SPL_VCOL[i]); }
    int to=bdiv(fade(f,S_DRAW,S_DLEN)*n,256), t2=f>S_DRAW+S_DLEN+2?n:to-n/14;
    while(head<to){ plot2(SPL_RPOS[head],48); head++; }
    while(tail<t2){ plot2(SPL_RPOS[tail],SPL_RCOL[tail]); tail++; }
    if(f==S_DRAW) snd_sfx(SFX_TURBO);
    if(f==S_DRAW+S_DLEN) snd_sfx(SFX_SELECT);
  }
  curpal=0;
}
ROM int main(void){
  REG(0x04000204)=0x4317;
  for(u32 i=0;i<16;i++)PAL[240+i]=UIPAL[i];
  palette(PAL_TITLE);
  for(u32 i=0;i<16*16;i++)((volatile u16*)0x05000200)[i]=OBJPAL[i];
  for(u32 i=0;i<16;i++)((volatile u16*)0x05000200)[WRC_BANK*16+i]=CAR4PAL[i];
  load_stage(0);
  snd_init();
  REG(0x04000108)=0; REG(0x0400010A)=0x83;
  static Race g; race_reset(&g,0); g.count=0;
  int itime=0, ready=0, lastcount=0, entered=0;
  int page=0, state=S_INTRO, prev=0, sel=0, psel=0, car=0, model=0, manual=0, turn=0, stage=0, arcade=0, msel=0, unlocked=0, utime=0, cheat=0, wrc=0, pcur=0, pmsg=0, ptime=0;
  static u8 code[10];
  static int best[NSTAGE];
  int msg=-1, msgT=0, hitwait=0, endT=0, steerT=0, shiftT=0, lastgear=0, lean=0;
  u16 last=0; u32 acc=0, frame=0;
  splash();
  prev=(~REG(0x04000130))&0x3ff;                    /* un tasto ancora premuto non salta l'intro */
  snd_music(1);
  for(;;){
    int keys=(~REG(0x04000130))&0x3ff;
    u16 now=REG(0x04000108); acc+=(u16)(now-last)*60u; last=now;
    int steps=acc/16384; acc%=16384; if(steps>6)steps=6;
    int pressed=keys&~prev; prev=keys; frame++;
    int start=0;
    if(state==S_TITLE||state==S_MODE){ int kk=konami(pressed);
      if(kk==2){ unlocked=1; cheat=1; state=S_UNLOCK; utime=0; snd_sfx(SFX_FINISH); }
      if(kk) pressed=0; }
    if((state==S_TITLE||state==S_MODE||state==S_MENU) && select3(pressed)){
      state=S_PASS; for(int i=0;i<10;i++)code[i]=0; pcur=0; pmsg=0; snd_sfx(SFX_SELECT); pressed=0; }
    if(state==S_PASS){
      if(pmsg==2){ ptime+=steps; if(ptime>30&&(pressed&(K_A|K_B|K_START))){ state=S_MODE; msel=1; snd_sfx(SFX_SELECT); pressed=0; } }
      else {
        if(pressed&K_LEFT){ pcur=pcur?pcur-1:9; pmsg=0; snd_sfx(SFX_MOVE); }
        if(pressed&K_RIGHT){ pcur=pcur<9?pcur+1:0; pmsg=0; snd_sfx(SFX_MOVE); }
        if(pressed&K_UP){ code[pcur]=code[pcur]<9?code[pcur]+1:0; pmsg=0; snd_sfx(SFX_MOVE); }
        if(pressed&K_DOWN){ code[pcur]=code[pcur]?code[pcur]-1:9; pmsg=0; snd_sfx(SFX_MOVE); }
        if(pressed&(K_A|K_START)){
          if(pass_ok(code)){ pmsg=2; wrc=1; ptime=0; snd_sfx(SFX_FINISH); } else { pmsg=1; snd_sfx(SFX_BACK); } }
        else if(pressed&K_B){ state=S_MODE; snd_sfx(SFX_BACK); }
      }
      pressed=0;
    } else if(state==S_UNLOCK){                              /* codice accettato: pista e auto bonus; si chiude con un tasto */
      utime+=steps;
      if(utime>45&&(pressed&(K_A|K_B|K_START))){ state=S_MODE; msel=1; snd_sfx(SFX_SELECT); pressed=0; }
    } else if(state==S_INTRO){
      if(ready) itime+=steps;
      if((pressed&(K_START|K_A))||itime>=I_END){ state=S_TITLE; pressed=0; }
    } else if(state==S_TITLE){
      if(pressed&(K_START|K_A)){ state=S_MODE; msel=0; snd_sfx(SFX_SELECT); }
    } else if(state==S_MODE){
      if(pressed&K_DOWN){ msel=(msel+1)&3; snd_sfx(SFX_MOVE); }
      if(pressed&K_UP){ msel=(msel+3)&3; snd_sfx(SFX_MOVE); }
      if(pressed&(K_A|K_START)){
        snd_sfx(SFX_SELECT);
        if(msel<2){ arcade=msel==0; if(arcade){ stage=0; if(model==3)model=0; } sel=0; state=S_MENU; }
        else state=msel==2?S_HELP:S_INFO;
      } else if(pressed&K_B){ state=S_TITLE; snd_sfx(SFX_BACK); }
    } else if(state==S_MENU){
      if(pressed&K_DOWN){ sel=bmod6(sel+1); if(arcade&&sel==1)sel=2; snd_sfx(SFX_MOVE); }
      if(pressed&K_UP){ sel=bmod6(sel+5); if(arcade&&sel==1)sel=0; snd_sfx(SFX_MOVE); }
      int dir=((pressed&(K_RIGHT|K_A))?1:0)-((pressed&K_LEFT)?1:0);
      if(sel==1&&(dir||(pressed&K_A))){                  /* i circuiti bonus compaiono solo se sbloccati */
        do{ stage+=dir?dir:1; if(stage<0)stage=NSTAGE-1; if(stage>=NSTAGE)stage=0; }while(STAGES[stage].bonus&&!unlocked);
        snd_sfx(SFX_MOVE); }
      if(sel==2&&dir){ LEVEL+=dir; if(LEVEL<0)LEVEL=2; if(LEVEL>2)LEVEL=0; snd_sfx(SFX_MOVE); }
      if(sel==3&&dir){ manual^=1; snd_sfx(SFX_MOVE); }
      if(sel==4&&(dir||(pressed&K_A))){                  /* HF-S solo col Konami Code; WR-C solo con la password e in Free Race */
        do{ model+=dir<0?-1:1; if(model>3)model=0; if(model<0)model=3; }while((model==2&&!cheat)||(model==3&&(!wrc||arcade)));
        snd_sfx(SFX_MOVE); }
      if(sel==5&&dir&&model!=3){ car+=dir; if(car<0)car=5; if(car>5)car=0; snd_sfx(SFX_MOVE); }
      if(sel==0&&(pressed&(K_A|K_START))){ start=1; snd_sfx(SFX_SELECT); }
      else if(pressed&K_B){ state=S_MODE; snd_sfx(SFX_BACK); }
    } else if(state==S_HELP||state==S_INFO){
      if(pressed&(K_A|K_B|K_START)){ state=S_MODE; snd_sfx(SFX_BACK); }
    } else if(state==S_PAUSE){
      if(pressed&(K_UP|K_DOWN)){ psel^=1; snd_sfx(SFX_MOVE); }
      if(pressed&(K_A|K_START)){
        if(psel&&(pressed&K_A)){ state=arcade?S_MODE:S_MENU; sel=0; snd_sfx(SFX_BACK); } else { state=S_RACE; snd_sfx(SFX_SELECT); } }
      pressed=0;
    } else if(pressed&K_START){
      if(g.c[0].finish||g.over){
        if(endT>150){ snd_sfx(SFX_SELECT);
          if(arcade){ int n=arcade_next(stage,&g); if(n>=0){ stage=n; start=1; } else state=S_MODE; }
          else { state=S_MENU; sel=0; } } }
      else { state=S_PAUSE; psel=0; snd_hush(); snd_sfx(SFX_BACK); }
      pressed=0;
    }
    if(start){ for(int i=0;i<NDROP;i++)drop[i].life=0; entered=0; load_stage(stage); race_reset(&g,manual); g.turbo=model==3; g.best=best[stage]; snd_music(1); lastcount=0; paint(&g,model,car); state=S_RACE; msg=-1; msgT=0; endT=0; pressed=0; steps=0; }
    /* ---- simulazione ---- */
    for(int i=0;i<steps&&state==S_RACE;i++){
#ifdef BOT
      keys=ai_keys(&g); pressed=keys&~prev;
#endif
      race_step(&g,keys,pressed); pressed=0;
      if(g.count!=lastcount){                       /* "3, 2, 1" insieme alle cifre */
        if(g.count==150)snd_say(V_3); else if(g.count==100)snd_say(V_2); else if(g.count==50)snd_say(V_1);
        lastcount=g.count; }
      if(g.ev&EV_GO) snd_say(V_GO);
      if((g.ev&EV_NOTE)&&!g.over&&!g.c[0].finish){ if(NOTEVOX[g.note]>=0) snd_say(NOTEVOX[g.note]); else snd_sfx(SFX_MOVE); }
      if(g.ev&EV_FINALLAP){ snd_say(V_FINALLAP); msg=6; msgT=150; }
      else if(g.ev&EV_CHECK){ snd_say(V_CHECK); msg=4; msgT=150; }
      if(g.ev&EV_END){ snd_hush(); snd_say(V_FINISH); msg=7; msgT=150; }
      if(g.ev&EV_OVER){ snd_hush(); snd_say(V_GAMEOVER); msg=8; msgT=150; }
      if(g.ev&EV_WATER){ snd_sfx(SFX_TURBO); entered=1; }
      if(g.ev&(EV_HIT|EV_LAND)){ if(!hitwait) snd_sfx(SFX_CRASH); hitwait=30; }
      if(hitwait)hitwait--;
      if(msgT)msgT--;
      if(g.c[0].finish||g.over){ endT++;
        if(arcade){ int n=arcade_next(stage,&g);
          if(n>=0&&STAGES[n].bonus)unlocked=1;
          if(endT==150&&n<0&&!g.over&&!STAGES[stage].bonus&&race_pos(&g)>3) snd_say(V_GAMEOVER); } }
      int st=((keys&K_RIGHT)?1:0)-((keys&K_LEFT)?1:0);
      steerT= st? (steerT<40?steerT+1:steerT) : 0;
      if(g.c[0].gear>lastgear) shiftT=8; lastgear=g.c[0].gear; if(shiftT)shiftT--;
    }
    static const s32 GV[5]={15000,25000,34000,43000,52000};
    int rpm=10;                                     /* in decimi: 10 = 1000 giri */
    if(state==S_RACE){
      const Car*c=&g.c[0];
      rpm=12+bdiv(c->v*75,GV[c->gear]); if(g.count) rpm=(keys&K_A)?70+(frame&3):15; if(rpm>98)rpm=98;
      s32 slip=(c->psi-c->dir)>>16; if(slip<0)slip=-slip;
      snd_engine(120+rpm*4,(keys&K_A)&&!c->finish&&!g.over?26:15);
      snd_skid(!c->h&&c->v>15000&&(c->drift||slip>24)?28:0);
    } else { snd_engine(256,0); snd_skid(0); }

    /* ---- disegno ---- */
    fb=(u16*)(page?0x0600A000:0x06000000);
    obj_begin();
    int flash=0;
    if(state==S_INTRO){
      if(!ready){ intro_scene(); ready=1; last=REG(0x04000108); acc=0; }
      if(itime<I_LOGO){
        REG32(0x040000D4)=(u32)INTROBG; REG32(0x040000D8)=(u32)fb; REG32(0x040000DC)=0x84000000u|9600;
        if(itime<I_FLASH) intro_car(itime,frame); else flash=1;
      } else { picture(SCR_BG); intro_logo(itime-I_LOGO); }
    } else if(state==S_PASS){
      pass_screen(code,pcur,pmsg,frame);
    } else if(state==S_UNLOCK){
      picture(SCR_UNLOCK);
    } else if(state==S_TITLE){
      picture(SCR_TITLE);
      if(frame&32) center(146,"PRESS START",&F_MENU,ST_GOLD,1);
    } else if(state==S_MENU||state==S_MODE){
      int mode=state==S_MODE, sc_=mode?0:stage;
      picture(STAGES[sc_].menu);
      static const char*const item[6]={"START RACE","STAGE","LEVEL","GEARBOX","CAR","COLOR"};
      static const char*const lname[3]={"EASY","MEDIUM","HARD"};
      static const char*const mitem[4]={"ARCADE","FREE RACE","HOW TO PLAY","INFO"};
      int ni=mode?4:6, cur=mode?msel:sel;
      for(int i=0;i<ni;i++){
        int y=mode?61+i*17:56+i*14, h=mode?14:12;
        if(i==cur){ slant(3,y-2,118,y+h,UI_RED,2); fill_span(y+h,3,118,ST_GOLD+1); }
        else slant(3,y-2,118,y+h,UI_PANEL,2);
        text(9,y-1,mode?mitem[i]:item[i],&F_MENU,i==cur?ST_GOLD:ST_WHITE,1);
      }
      if(!mode){
        text(9,38,arcade?"ARCADE":"FREE RACE",&F_MENU,ST_CYAN,1);
        right(116,72,STAGES[stage].name,&F_SMALL,arcade?ST_PINK:ST_CYAN);
        right(116,86,lname[LEVEL],&F_SMALL,ST_CYAN);
        right(116,100,manual?"MT":"AT",&F_SMALL,ST_CYAN);
        right(116,114,model==3?"WR-C":model==2?"HF-S":model?"GT-ST":"HF-4",&F_SMALL,ST_CYAN);
        right(116,128,model==3?"BLUE":CNAME[car],&F_SMALL,ST_CYAN);
      }
      center(150,"A SELECT  B BACK",&F_SMALL,ST_WHITE,1);
      /* l'auto gira sulla pedana: un giro intero in 96 fotogrammi, uno ogni 3 quadri video */
      turn+=steps; while(turn>=288)turn-=288; int v=bdiv(turn,3);
      load(0,CARTURN+(model*96+v)*4096,512,4096);
      obj_add(76,(114&511)|(3<<14),512|(objbank(model==3?24:model*8+car)<<12)); obj_add(76,178|(3<<14),576|(objbank(model==3?24:model*8+car)<<12));
    } else if(state==S_INFO){
      info_screen();
    } else if(state==S_HELP){
      picture(SCR_HELP);
      panel(8,6,216,147);
      center(12,"HOW TO PLAY",&F_BIG,ST_GOLD,1);
      static const char*const l[6][2]={{"A","ACCELERATE"},{"B","BRAKE"},{"LEFT/RIGHT","STEER"},
        {"B + STEER","DRIFT"},{"R / L","GEAR UP/DOWN"},{"START","PAUSE"}};
      for(int i=0;i<6;i++){ text(24,36+i*13,l[i][0],&F_SMALL,ST_GOLD,1); text(112,36+i*13,l[i][1],&F_SMALL,ST_WHITE,1); }
      center(117,"REACH CHECKPOINTS IN TIME!",&F_SMALL,ST_CYAN,1);
      center(128,"ARCADE: FINISH TOP 3 TO GO ON",&F_SMALL,ST_GOLD,1);
      center(139,"B BACK",&F_SMALL,ST_WHITE,1);
    } else {
      const Car*c=&g.c[0];
      s32 sc=c->s-CAMBACK; s32 x,y,z; int h,h2;
      track_point(sc,(c->d*3)>>2,&x,&y,&z,&h);
      { s32 ax,ay,az; track_point(c->s-U(1),0,&ax,&ay,&az,&h2); }
      int camyaw=(h+((((h2-h+512)&1023)-512)*3>>2)+(c->dir>>18))&1023;
      camx=x; camz=z; camyy=y+U(2.7);
      cs_=CS(camyaw); sn_=SN(camyaw); cp_=CS(PITCH); sp_=SN(PITCH);
      int cseg=(int)(((sc+TRACKL)>>10)%NSEG);
      dkind_t=g.t; background(camyaw,cseg);
      draw_world(cseg);
      if(GFX->theme==0)
      /* elicottero subito dopo il via, aquile nel canyon: fermi rispetto al cielo, volano verso sinistra */
      { static int yaw0, eagle=-1000, eyaw, prevt;
        if(g.t<prevt) eagle=-1000; prevt=g.t;                 /* nuova gara */
        if(g.count) yaw0=camyaw;
        if(!g.count && g.t<230){
          const Img*m=&SPR[SP_HELI0+(frame%3)];
          int turn_=((camyaw-yaw0+512)&1023)-512;
          blit(m,240-((g.t*21)>>4)-turn_,16+((SN(g.t*9)*2)>>14)); }
        if(ZONE[cseg]==2 && g.t-eagle>900){ eagle=g.t; eyaw=camyaw; }
        int age=g.t-eagle;
        if(age<180){ int turn_=((camyaw-eyaw+512)&1023)-512;
          static const u8 FLAP[4]={0,1,2,1};
          for(int k=0;k<2;k++){ const Img*m=&SPR[SP_BIRD0+FLAP[((g.t>>3)+k*2)&3]];
            int x=236+k*30-((age*29)>>4)-(turn_>>1);
            blit(m,x,12+k*13+((SN(g.t*5+k*400)*3)>>14)); } }
      }
      /* posizione del giocatore sullo schermo */
      s32 px,py,pz; int ph; track_point(c->s,c->d,&px,&py,&pz,&ph);
      V3 me=view(px,py,pz); s32 sp[2]={120<<8,140<<8}; if(me.z>NEARZ) project(&me,sp);
      int mx=sp[0]>>8, ground=(sp[1]>>8)+2; if(ground>156)ground=156;
      int my=ground-((c->h*26)>>8);
      if(c->h) for(int k=-3;k<=3;k++) fill_span(ground-4+k,mx-28+k*k*2,mx+28-k*k*2,C_SHADOW);
      int done=c->finish||g.over;
      /* sprite: polvere o schizzi davanti, poi la propria auto, poi le altre.
         Con un riquadro aperto niente sprite, altrimenti lo coprirebbero. */
      int cover=state==S_PAUSE||(done&&endT>150);
      int wet_=g.wet&&!c->h&&c->v>7000, live=state==S_RACE;
      int sf_=SURF[(c->s>>10)%NSEG], offr=c->d>HALFW||c->d<-HALFW, mud_=sf_==SF_MUD&&!offr&&!c->h&&c->v>7000;
      int leaf_=GFX->theme==1&&offr&&!c->h&&c->v>9000;
      int hard=(sf_==SF_ASPHALT||sf_==SF_WOOD)&&!offr;            /* sul duro niente polvere, se non in derapata */
      /* posa dell'auto: si passa sempre da quelle intermedie, un gradino ogni LEAN_T tic */
      int f=0, ix;
      { int st=((keys&K_RIGHT)?1:0)-((keys&K_LEFT)?1:0); if(done||state!=S_RACE)st=0;
        int top=4, lv=0;                                    /* mezza, leggera, stretta, derapata */
        if(c->drift) lv=c->drift>0?top:-top;
        else if(st) lv=st*(steerT>14?top-1:top-2);
        int d=steps<LEAN_T?steps:LEAN_T, want=lv*LEAN_T;
        lean+= want-lean>d?d: want-lean<-d?-d: want-lean;
        int l=lean>0?(lean+LEAN_T/2)/LEAN_T:-((LEAN_T/2-lean)/LEAN_T);
        if(l>top)l=top; if(l<-top)l=-top;
        static const u8 P4[9]={6,15,4,14,0,12,1,13,3};
        if(c->h) f=10;
        else if(c->braking && !c->drift) f=l>0?8:l<0?9:7;
        else if(l) f=P4[l+4];
        else if(shiftT) f=11;
        ix=f<12?model*12+f:48+model*4+f-12;                 /* 12..15: pose intermedie */
      }
      if(!cover && !c->h)                                       /* ombra */
        footshadow(CARFOOT+ix*128,mx-64,ground-62);
      else if(!cover) shadow(mx,ground-2,37-(c->h>>7),6-(c->h>>9));
      if(live){                                                 /* gocce: nascono alle ruote e ricadono */
        int pw=24+(c->v>>10);
        for(int q=0;q<steps;q++){ drops_step();
          if(wet_) for(int n=0;n<2;n++){ splash_emit(mx-30,ground-2,-1,pw); splash_emit(mx+30,ground-2,1,pw); }
          if(mud_){ dkind=1; splash_emit(mx-30,ground-2,-1,pw); splash_emit(mx+30,ground-2,1,pw); dkind=0; }
          if(leaf_ && (frame&1)){ dkind=2; splash_emit(mx-32,ground-6,-1,pw); splash_emit(mx+32,ground-6,1,pw); dkind=0; } }
        if(entered) for(int n=0;n<NDROP*2/3;n++) splash_emit(mx+((n&1)?34:-34),ground-4,(n&1)?1:-1,pw+34);
        entered=0;
      }
      if(!cover && wet_){
        int w=34+(c->v>>10);
        spray(mx-44-(c->drift<0?8:0),ground+5,w+(c->drift>0?20:0),frame>>1);
        spray(mx+44+(c->drift>0?8:0),ground+5,w+(c->drift<0?20:0),(frame>>1)+2);
        for(int k_=0;k_<6;k_++){ int q=(k_*5+(g.t>>1))%18, y=ground+1+(q>>1);       /* scia di schiuma */
          fill_span(y,mx-30-q*2,mx-24-q,C_WHITE); fill_span(y,mx+24+q,mx+30+q*2,C_WHITE); }
      }
      if(!cover) drops_draw();
      if(!cover && !c->h && c->v>9000 && (c->drift||g.wet||mud_||offr||(!hard&&c->v>30000))){
        int snow=GFX->theme==2&&offr, tar=(GFX->theme==2||(GFX->theme==3&&sf_==SF_ASPHALT))&&!offr;
        const u8*src=(g.wet||snow?SPLASH:DUST)+((frame>>1)&3)*512;
        load(6,src,992,512);
        int big=c->drift||g.wet||mud_, mm=affine(g.wet?128:big?150:256), pal=g.wet||snow?7:tar?15:mud_?14:6;
        for(int k=-1;k<=1;k+=2){
          int cx=mx+k*34-(c->drift*10), cy=ground-(big?18:12);
          obj_add(((cy-32)&255)|0x300, ((cx-32)&511)|(mm<<9)|(2<<14), 992|(pal<<12));
        }
      }
      {
        int bump=(c->v>12000&&!c->h&&(frame&2))?1:0;
        if(!cover) player_obj(ix,c->color,mx,my+bump); }
      if(!cover) rivals_obj(&g,camyaw);
      best[stage]=g.best;
      if(state==S_PAUSE){
        panel(58,40,170,116); center(46,"PAUSE",&F_BIG,ST_GOLD,1);
        slant(68,psel?88:68,164,psel?104:84,UI_RED,2);
        center(70,"RESUME",&F_MENU,psel?ST_WHITE:ST_GOLD,1); center(90,"QUIT",&F_MENU,psel?ST_GOLD:ST_WHITE,1);
      } else {

        if(!done) hud(&g,rpm);
        if(g.count){ int n=(g.count+49)/50; if(n<=3) blit(&BAN[3-n],120-BAN[3-n].w/2,arcade?40:32);
          if(arcade){ char t[24]="STAGE 1 - TOP 3"; t[6]='1'+stage; if(STAGES[stage].bonus)cat_(t,"BONUS STAGE");
            center(27,t,&F_SMALL,ST_WHITE,1); } }
        else if(g.t<50) blit(&BAN[3],120-BAN[3].w/2,32);
        if(!done && !msgT && !g.count && g.noteT && g.note>=0){
          int ic=NOTEIC[g.note];
          if(g.noteT>20||(frame&2)){ blit(&ICON[ic<12?ic:8],106,25); text(138,34,NOTENAME[ic],&F_SMALL,ST_WHITE,1); } }
        if(msgT){
          int y=done?30:28;
          int b=(msg==4&&msgT<75)?5:msg;          /* prima CHECKPOINT, poi TIME EXTENDED */
          blit(&BAN[b],120-BAN[b].w/2,y);
        }
        if(done && endT>150){
          char s[16];
          int out=g.over||(arcade&&race_pos(&g)>3&&!STAGES[stage].bonus);
          const Img*b=&BAN[out?8:9]; blit(b,120-b->w/2,4);
          panel(24,42,216,arcade?128:104);
          if(arcade) arcade_result(stage,&g);
          int p=race_pos(&g);
          text(58,48,"POS",&F_MENU,ST_WHITE,1); num(s,p,p>9?2:1); right(184,48,s,&F_MENU,ST_GOLD);
          timestr(s,c->finish?c->finish:g.t); text(58,66,"TIME",&F_MENU,ST_WHITE,1); right(184,66,s,&F_MENU,ST_CYAN);
          text(58,84,"BEST",&F_MENU,ST_WHITE,1);
          if(g.best){ timestr(s,g.best); right(184,84,s,&F_MENU,ST_CYAN); } else right(184,84,"--",&F_MENU,ST_CYAN);
          center(144,"PRESS START",&F_MENU,ST_GOLD,1);
        }
      }
    }
    vsync();
    REG(0x04000000)=4|0x40|0x400|0x1000|(page?0x10:0);
    if(flash){ for(int i=0;i<240;i++)PAL[i]=0x7fff; curpal=0; }
    else palette(state==S_PASS?PAL_PASS:state==S_UNLOCK?PAL_UNLOCK:state==S_INTRO?(itime<I_LOGO?PALETTE:PAL_TITLE):state==S_TITLE?PAL_TITLE:state==S_MENU?STAGES[stage].menupal:state==S_MODE?STAGES[0].menupal:state==S_HELP||state==S_INFO?PAL_HELP:PALETTE);
    car3pal(model,car);
    obj_flush();
    page^=1;
  }
}
